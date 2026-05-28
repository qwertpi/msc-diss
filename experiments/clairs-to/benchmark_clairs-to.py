#!/usr/bin/env python3

import sys

sys.path.insert(0, "..")

import itertools
import pathlib

import click

from benchmark_caller import CallerBenchmarker  # type: ignore


class ClairSTOBenchmarker(CallerBenchmarker):
    def __init__(self):
        super().__init__()
        self.MODEL_EXPERIMENTS_DIR = "clairs-to"
        self.NUM_CALLING_HOURS = 48
        self.MODEL_NAME = "ClairS-TO"
        self.CALLER_INVOCATION = f"{self.make_absolute_path('models/clairs-to_v0.4.4.sif')} /opt/bin/run_clairs_to"
        self.SEQUENCING_PLATFORM_FLAG = "-p"
        self.REFERENCE_FLAG = "-R"
        self.TUMOUR_FLAG = "-T"
        self.CHROMOSOME_FLAG = "-c"
        self.THREADS_FLAG = "-t"
        self.EXTRA_FLAGS = [
            "--remove_intermediate_dir",
            "-o=output/${CHROM}",
        ]

    def enumerate_vcfs_paths(self) -> list[pathlib.Path]:
        snv_listing_path = self.experiment_path / "snv_vcfs.txt"
        with open(snv_listing_path, "w") as f:
            f.writelines(
                [
                    f"output/chr{chrom}/snv.vcf.gz\n"
                    for chrom in itertools.chain(range(1, 23), ("X", "Y"))
                ]
            )
        indel_listing_path = self.experiment_path / "indel_vcfs.txt"
        with open(indel_listing_path, "w") as f:
            f.writelines(
                [
                    f"output/chr{chrom}/indel.vcf.gz\n"
                    for chrom in itertools.chain(range(1, 23), ("X", "Y"))
                ]
            )

        return [snv_listing_path, indel_listing_path]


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
    ClairSTOBenchmarker().main(
        experiment_path,
        truth_vcf_str,
        restriction_bed_str,
        tumour_bam_str,
        sequencing_platform,
    )


if __name__ == "__main__":
    main()
