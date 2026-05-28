#!/usr/bin/env python3

import sys

sys.path.insert(0, "..")

import itertools
import pathlib

import click

from benchmark_caller import CallerBenchmarker  # type: ignore


class DeepSomaticBenchmarker(CallerBenchmarker):
    def __init__(self):
        super().__init__()
        self.MODEL_EXPERIMENTS_DIR = "deepsomatic"
        self.NUM_CALLING_HOURS = 8
        self.MODEL_NAME = "DeepSomatic"
        self.CALLER_INVOCATION = (
            "--bind /usr/lib/locale/ \\\n"
            + f"{self.make_absolute_path('models/deepsomatic_1.10.0-gpu.sif')} run_deepsomatic"
        )
        self.SEQUENCING_PLATFORM_FLAG = "--model_type"
        self.REFERENCE_FLAG = "--ref"
        self.TUMOUR_FLAG = "--reads_tumor"
        self.CHROMOSOME_FLAG = "--regions"
        self.THREADS_FLAG = "--num_shards"
        self.EXTRA_FLAGS = [
            "--use_default_pon_filtering=true",
            "--output_vcf=output/${CHROM}.vcf.gz",
            "--logging_dir=logs_${CHROM}",
        ]

    def enumerate_vcfs_paths(self) -> list[pathlib.Path]:
        listing_path = self.experiment_path / "vcfs.txt"
        with open(listing_path, "w") as f:
            f.writelines(
                [
                    f"output/chr{chrom}.vcf.gz\n"
                    for chrom in itertools.chain(range(1, 23), ("X", "Y"))
                ]
            )
        return [listing_path]


@click.command()
@click.argument("experiment_path", type=click.Path(path_type=pathlib.Path))
@click.argument("truth_vcf_str", type=click.Path(path_type=pathlib.Path))
@click.argument("restriction_bed_str", type=click.Path(path_type=pathlib.Path))
@click.argument("tumour_bam_str", type=click.Path(path_type=pathlib.Path))
@click.argument("sequencing_platform", type=str)
def main(
    experiment_path: pathlib.Path,
    truth_vcf_str: str,
    restriction_bed_str: str,
    tumour_bam_str: str,
    sequencing_platform: str,
):
    DeepSomaticBenchmarker().main(
        experiment_path,
        truth_vcf_str,
        restriction_bed_str,
        tumour_bam_str,
        sequencing_platform,
    )


if __name__ == "__main__":
    main()
