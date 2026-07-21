#!/usr/bin/env python3

import pathlib

import click

ROOT = pathlib.Path.home() / "diss-code"


def make_absolute_path(relative_path: str) -> pathlib.Path:
    abs_path = ROOT / relative_path
    if not abs_path.exists():
        raise FileNotFoundError(f"{abs_path} does not exist")
    return abs_path


@click.command()
@click.argument("experiment_path", type=click.Path(path_type=pathlib.Path))
@click.argument("truth_vcf_str", type=click.Path(path_type=pathlib.Path))
@click.argument("restriction_bed_str", type=click.Path(path_type=pathlib.Path))
@click.argument("tumour_bam_str", type=click.Path(path_type=pathlib.Path))
@click.argument("sequencing_platform", type=str)
@click.argument("chromosome", type=str)
def main(
    experiment_path: pathlib.Path,
    truth_vcf_str: str,
    restriction_bed_str: str,
    tumour_bam_str: str,
    sequencing_platform: str,
    chromosome: str,
):
    REFERENCE = make_absolute_path("data/bams/GRCh38_no_alt_analysis_set.fasta")
    DEEPSOMATIC_PATH = make_absolute_path("models/deepsomatic_1.10.0-gpu.sif")

    truth_vcf = make_absolute_path(truth_vcf_str)
    restriction_bed = make_absolute_path(restriction_bed_str)
    tumour_bam = make_absolute_path(tumour_bam_str)

    experiment_path = ROOT / "experiments" / "deepsomatic" / experiment_path
    # (experiment_path / "workdir").mkdir(parents=True)
    pile_ups_data_path = (
        experiment_path / "workdir" / "make_examples_somatic.tfrecord@8.gz"
    )
    predictions_path = (
        experiment_path / "workdir" / "call_variants_output.tfrecord.gz"
    )
    model_path = pathlib.Path("/opt/models/deepsomatic") / sequencing_platform.lower()
    make_pileups_sbatch_path = experiment_path / "make_pileups.sbatch"
    with make_pileups_sbatch_path.open("w") as f:
        f.write("#!/usr/bin/env bash\n")
        f.write("\n")
        f.write("#SBATCH --ntasks=1\n")
        f.write("#SBATCH --cpus-per-task=8\n")
        f.write("#SBATCH --mem=8G\n")
        f.write("#SBATCH --time=4:00:00\n")
        f.write("#SBATCH --output=slurm_%A_%a.out\n")
        f.write("#SBATCH --error=slurm_%A_%a.err\n")
        f.write("\n")
        f.write("hostname\n")
        f.write("\n")
        f.write("date\n")
        f.write(
            f"apptainer run --bind /usr/lib/locale/ {DEEPSOMATIC_PATH} \\\n"
            + "bash -c 'time seq 0 7 | parallel -q --halt 2 \\\n"
            + "--line-buffer /opt/deepvariant/bin/make_examples_somatic \\\n"
            + f"--mode calling --ref {REFERENCE} \\\n"
            + f"--reads_tumor {tumour_bam} \\\n"
            + f"--examples {pile_ups_data_path} \\\n"
            + f"--checkpoint {model_path} \\\n"
            + f"--checkpoint_json {model_path / 'model.example_info.json'} \\\n"
            + f"--regions {chromosome} --task {{}}'\n"
        )
        f.write("\n")
        f.write("date\n")
        f.write("echo Done\n")
    explain_sbatch_path = experiment_path / "explain.sbatch"
    with explain_sbatch_path.open("w") as f:
        f.write("#!/usr/bin/env bash\n")
        f.write("\n")
        f.write("#SBATCH --ntasks=1\n")
        f.write("#SBATCH --cpus-per-task=1\n")
        f.write("#SBATCH --mem=16G\n")
        f.write("#SBATCH --time=48:00:00\n")
        f.write("#SBATCH --output=slurm_%A_%a.out\n")
        f.write("#SBATCH --error=slurm_%A_%a.err\n")
        f.write("\n")
        f.write("hostname\n")
        f.write("\n")
        f.write("date\n")
        f.write("echo Constructing explanation programme\n")
        f.write(
            f"apptainer run --bind /usr/lib/locale/ {DEEPSOMATIC_PATH} \\\n"
            + "cp /opt/deepvariant/bin/call_variants.zip .\n"
        )
        f.write("rm -rf runfiles\n")
        f.write(
            "unzip call_variants.zip runfiles/com_google_deepvariant/deepvariant/call_variants.py\n"
        )
        f.write(
            "patch runfiles/com_google_deepvariant/deepvariant/call_variants.py \\\n"
            + f"{ROOT / 'experiments' / 'shap_utils' / 'call_variants.patch'}\n"
        )
        f.write(
            "zip -rmq call_variants.zip runfiles/com_google_deepvariant/deepvariant/call_variants.py\n"
        )
        f.write("rm -r runfiles\n")
        f.write("\n")
        f.write("date\n")
        f.write("echo Running explanation programme\n")
        f.write("mkdir -p shap_out\n")
        f.write(
            f"time apptainer run --bind /usr/lib/locale/ {DEEPSOMATIC_PATH} \\\n"
            + "python3 call_variants.zip \\\n"
            + f"--outfile {predictions_path} \\\n"
            + f"--examples {pile_ups_data_path} --checkpoint {model_path} \\\n"
            + f"--truth_vcf {truth_vcf} \\\n"
            + f"--truth_bed {restriction_bed} --explain_proportion 1\n"
        )
        f.write("\n")
        f.write("date\n")
        f.write("echo Done\n")

    submit_script_path = experiment_path / "submit.bash"
    with submit_script_path.open("w") as f:
        f.write("#!/usr/bin/env bash\n")
        f.write("\n")
        f.write(f"JOB_ID=$(sbatch --parsable {make_pileups_sbatch_path})\n")
        f.write(f"sbatch --dependency=afterok:${{JOB_ID}} {explain_sbatch_path}\n")
    print("Slurm scripts generated")
    print(
        f'When you are ready please "cd {experiment_path}" then "bash submit.bash" to submit the jobs to the cluster'
    )


if __name__ == "__main__":
    main()
