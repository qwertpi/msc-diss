#!/usr/bin/env python3

import pathlib

import click


@click.command()
@click.argument("experiment_path", type=click.Path(path_type=pathlib.Path))
@click.argument("truth_vcf", type=click.Path(exists=True))
@click.argument("restriction_bed", type=click.Path(exists=True))
@click.argument("tumour_bam", type=click.Path(exists=False))
@click.argument("model_type", type=str)
def main(
    experiment_path: pathlib.Path,
    truth_vcf: str,
    restriction_bed: str,
    tumour_bam: str,
    model_type: str,
):
    REFERENCE = "../data/bams/GRCh38_no_alt_analysis_set.fasta"
    experiment_path.mkdir(parents=True)
    (experiment_path / "output").mkdir()
    (experiment_path / "workdir").mkdir()

    predict_sbatch_path = experiment_path / "predict.sbatch"
    with predict_sbatch_path.open("w") as f:
        f.write("#!/usr/bin/env bash\n")
        f.write("\n")
        f.write("#SBATCH --array=0-23\n")
        f.write("#SBATCH --ntasks=1\n")
        f.write("#SBATCH --cpus-per-task=8\n")
        f.write("#SBATCH --mem=16G\n")
        f.write("#SBATCH --time=00:04:00\n")
        f.write("#SBATCH --output=slurm_%A_%a.out\n")
        f.write("#SBATCH --error=slurm_%A_%a.err\n")
        f.write("DEEPSOMATIC_BIN=deepsomatic_1.10.0-gpu.sif\n")
        f.write(f"REFERENCE={REFERENCE}\n")
        f.write(f"TUMOUR_BAM={tumour_bam}\n")
        f.write("\n")
        f.write(f"CHROMS=({' '.join((f'chr{i}' for i in range(1, 23)))} chrX chrY)\n")
        f.write("CHROM=${CHROMS[${SLURM_ARRAY_TASK_ID}]}\n")
        f.write("\n")
        f.write("hostname\n")
        f.write("\n")
        f.write("date\n")
        f.write('echo "Running DeepSomatic ${CHROM}"\n')
        f.write("apptainer run --bind /usr/lib/locale/ \\\n")
        f.write("${DEEPSOMATIC_BIN} run_deepsomatic \\\n")
        f.write(f"--model_type={model_type} \\\n")
        f.write("--ref=${REFERENCE} \\\n")
        f.write("--reads_tumor=${TUMOUR_BAM} \\\n")
        f.write("--regions=${CHROM} \\\n")
        f.write("--use_default_pon_filtering=true \\\n")
        f.write("--num_shards=${SLURM_CPUS_PER_TASK} \\\n")
        f.write("--output_vcf=output/${CHROM}.vcf.gz \\\n")
        f.write("--intermediate_results_dir=workdir/cache_${CHROM} \\\n")
        f.write("--logging_dir=workdir/logs_${CHROM}\n")
        f.write("\n")
        f.write("date\n")
        f.write('echo "${CHROM} done"\n')

    eval_sbatch_path = experiment_path / "eval.sbatch"
    with eval_sbatch_path.open("w") as f:
        f.write("#!/usr/bin/env bash\n")
        f.write("\n")
        f.write("#SBATCH --ntasks=1\n")
        f.write("#SBATCH --cpus-per-task=8\n")
        f.write("#SBATCH --mem=8G\n")
        f.write("#SBATCH --time=00:15:00\n")
        f.write("#SBATCH --output=slurm_%j.out\n")
        f.write("#SBATCH --error=slurm_%j.err\n")
        f.write("\n")
        f.write("BCFTOOLS_BIN=../tools/bcftools.sif\n")
        f.write("HAPPY_BIN=../tools/happy.sif\n")
        f.write(f"REFERENCE={REFERENCE}\n")
        f.write(f"TRUTH_VCF={truth_vcf}\n")
        f.write(f"RESTRICTION_BED={restriction_bed}\n")
        f.write("PREDICTED_VCF=output/all_chroms.vcf.gz\n")
        f.write("\n")
        f.write("date\n")
        f.write('echo "Merging VCFs"\n')
        f.write(f"CHROMS=({' '.join((f'chr{i}' for i in range(1, 23)))} chrX chrY)\n")
        f.write("rm vcfs_paths.txt\n")
        f.write('for CHROM in "${CHROMS[@]}"; do\n')
        f.write('    echo "output/${CHROM}.vcf.gz" >> vcfs_paths.txt\n')
        f.write("done\n")
        f.write("\n")
        f.write("# --naive-force tells it it can blindly concatenate them\n")
        f.write("# without the overhead of checking they come from the same source\n")
        f.write("apptainer run ${BCFTOOLS_BIN} bcftools concat \\\n")
        f.write("-f vcfs_paths.txt \\\n")
        f.write("--naive-force \\\n")
        f.write("--threads ${SLURM_CPUS_PER_TASK} \\\n")
        f.write("-o ${PREDICTED_VCF}\n")
        f.write("\n")
        for restrict_region, restrict_chromosome in (
            (False, False),
            (False, True),
            (True, False),
            (True, True),
        ):
            f.write("date\n")
            region_label = ["all", "highconf"][restrict_region]
            chromosome_label = ["all", "chr1"][restrict_chromosome]
            f.write(f'echo "Running som.py {region_label}, {chromosome_label}"\n')
            f.write("apptainer run --env HGREF=${REFERENCE} \\\n")
            f.write("${HAPPY_BIN} /opt/hap.py/bin/som.py \\\n")
            f.write("${TRUTH_VCF} \\\n")
            f.write("${PREDICTED_VCF} \\\n")
            if restrict_region:
                f.write("--restrict-regions ${RESTRICTION_BED} \\\n")
            if restrict_chromosome:
                f.write("--location chr1 \\\n")
            f.write("--normalize-all \\\n")
            f.write("--feature-table generic \\\n")
            f.write(f"-o output/sompy_{region_label}_{chromosome_label}.out\n")
            f.write("\n")
        f.write("date\n")
        f.write('echo "All done"\n')
        f.write("\n")
        f.write("\n")

    submit_script_path = experiment_path / "submit.bash"
    with submit_script_path.open("w") as f:
        f.write("#!/usr/bin/env bash\n")
        f.write("\n")
        f.write("ARRAY_JOB_ID=$(sbatch --parsable predict.sbatch)\n")
        f.write("sbatch --dependency=afterok:${ARRAY_JOB_ID} eval.sbatch\n")


if __name__ == "__main__":
    main()
