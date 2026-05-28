#!/usr/bin/env python3

from abc import ABC, abstractmethod
import pathlib

ROOT = pathlib.Path.home() / "diss-code"


class CallerBenchmarker(ABC):
    MODEL_EXPERIMENTS_DIR: str
    NUM_CALLING_HOURS: int
    MODEL_NAME: str
    CALLER_INVOCATION: str
    SEQUENCING_PLATFORM_FLAG: str
    REFERENCE_FLAG: str
    TUMOUR_FLAG: str
    CHROMOSOME_FLAG: str
    THREADS_FLAG: str
    EXTRA_FLAGS: list[str]

    @staticmethod
    def make_absolute_path(relative_path: str) -> pathlib.Path:
        abs_path = ROOT / relative_path
        if not abs_path.exists():
            raise FileNotFoundError(f"{abs_path} does not exist")
        return abs_path

    @abstractmethod
    def enumerate_vcfs_paths(self) -> list[pathlib.Path]:
        pass

    def main(
        self,
        experiment_path: pathlib.Path,
        truth_vcf_str: str,
        restriction_bed_str: str,
        tumour_bam_str: str,
        sequencing_platform: str,
    ):

        REFERENCE = self.make_absolute_path(
            "data/bams/GRCh38_no_alt_analysis_set.fasta"
        )
        BCFTOOLS_BIN = self.make_absolute_path("tools/bcftools.sif")
        HAPPY_BIN = self.make_absolute_path("tools/happy.sif")
        truth_vcf = self.make_absolute_path(truth_vcf_str)
        restriction_bed = self.make_absolute_path(restriction_bed_str)
        tumour_bam = self.make_absolute_path(tumour_bam_str)

        self.experiment_path = (
            ROOT / "experiments" / self.MODEL_EXPERIMENTS_DIR / experiment_path
        )
        (experiment_path / "output").mkdir(parents=True)

        predict_sbatch_path = experiment_path / "predict.sbatch"
        with predict_sbatch_path.open("w") as f:
            f.write("#!/usr/bin/env bash\n")
            f.write("\n")
            f.write("#SBATCH --array=0-23\n")
            f.write("#SBATCH --ntasks=1\n")
            f.write("#SBATCH --cpus-per-task=8\n")
            f.write("#SBATCH --mem=16G\n")
            f.write(f"#SBATCH --time={self.NUM_CALLING_HOURS}:00:00\n")
            f.write("#SBATCH --output=slurm_%A_%a.out\n")
            f.write("#SBATCH --error=slurm_%A_%a.err\n")
            f.write(f"REFERENCE={REFERENCE}\n")
            f.write(f"TUMOUR_BAM={tumour_bam}\n")
            f.write("\n")
            f.write(
                f"CHROMS=({' '.join((f'chr{i}' for i in range(1, 23)))} chrX chrY)\n"
            )
            f.write("CHROM=${CHROMS[${SLURM_ARRAY_TASK_ID}]}\n")
            f.write("\n")
            f.write("hostname\n")
            f.write("\n")
            f.write("date\n")
            f.write(f'echo "Running {self.MODEL_NAME} ${{CHROM}}"\n')
            f.write(f"apptainer run {self.CALLER_INVOCATION} \\\n")
            f.write(f"{self.SEQUENCING_PLATFORM_FLAG}={sequencing_platform} \\\n")
            f.write(f"{self.REFERENCE_FLAG}=${{REFERENCE}} \\\n")
            f.write(f"{self.TUMOUR_FLAG}=${{TUMOUR_BAM}} \\\n")
            f.write(f"{self.CHROMOSOME_FLAG}=${{CHROM}} \\\n")
            f.write(f"{self.THREADS_FLAG}=${{SLURM_CPUS_PER_TASK}} \\\n")
            f.write(" \\\n".join(self.EXTRA_FLAGS))
            f.write("\n\n")
            f.write("date\n")
            f.write('echo "${CHROM} done"\n')

        vcfs_paths_listings = self.enumerate_vcfs_paths()

        for i, vcf_paths_listing in enumerate(vcfs_paths_listings):
            eval_sbatch_path = experiment_path / f"eval_{i}.sbatch"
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
                f.write(f"BCFTOOLS_BIN={BCFTOOLS_BIN}\n")
                f.write(f"HAPPY_BIN={HAPPY_BIN}\n")
                f.write(f"REFERENCE={REFERENCE}\n")
                f.write(f"TRUTH_VCF={truth_vcf}\n")
                f.write(f"RESTRICTION_BED={restriction_bed}\n")
                f.write(f"PREDICTED_VCF=output/all_{i}.vcf.gz\n")
                f.write("\n")
                f.write("date\n")
                f.write('echo "Merging VCFs"\n')
                f.write("# --naive-force tells it it can blindly concatenate them\n")
                f.write(
                    "# without the overhead of checking they come from the same source\n"
                )
                f.write("apptainer run ${BCFTOOLS_BIN} bcftools concat \\\n")
                f.write(f"-f {vcf_paths_listing} \\\n")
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
                    f.write(
                        f'echo "Running som.py {region_label}, {chromosome_label}"\n'
                    )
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
                    f.write(
                        f"-o output/sompy_{i}_{region_label}_{chromosome_label}.out\n"
                    )
                    f.write("\n")
                f.write("date\n")
                f.write('echo "All done"\n')

        submit_script_path = experiment_path / "submit.bash"
        with submit_script_path.open("w") as f:
            f.write("#!/usr/bin/env bash\n")
            f.write("\n")
            f.write("ARRAY_JOB_ID=$(sbatch --parsable predict.sbatch)\n")
            for i in range(len(vcfs_paths_listings)):
                f.write(f"sbatch --dependency=afterok:${{ARRAY_JOB_ID}} eval_{i}.sbatch\n")
        print("Slurm scripts generated")
        print(
            f'When you are ready please "cd {experiment_path}" then "bash submit.bash" to submit the jobs to the cluster'
        )
