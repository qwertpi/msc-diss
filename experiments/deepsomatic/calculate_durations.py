#!/usr/bin/env python3

from datetime import datetime
import statistics
from typing import Dict

import click


@click.command()
@click.argument("path", type=click.Path(exists=True))
@click.argument("jobid", type=int)
def main(path: str, jobid: int):
    durations: Dict[int, float] = {}
    # Ignoring Y chromosome
    for chrom in range(1, 23):
        with open(f"{path}/slurm_{jobid}_{chrom}.out") as f:
            lines = f.read().splitlines()

        start = datetime.strptime(lines[1], "%a %b %d %I:%M:%S %p %Z %Y")
        end = datetime.strptime(lines[-2], "%a %b %d %I:%M:%S %p %Z %Y")

        duration = end - start
        durations[chrom] = duration.seconds / 3600

    print("Statistics (hours):")
    print(
        f"\tMin: Chrom {min(durations, key=durations.get)} -> {min(durations.values())}"
    )
    print(
        f"\tMax: Chrom {max(durations, key=durations.get)} -> {max(durations.values())}"
    )
    print("\tMean: ", statistics.mean(durations.values()))
    print("\tQuartiles: ", statistics.quantiles(durations.values()))
    print("\tVariance: ", statistics.variance(durations.values()))


if __name__ == "__main__":
    main()
