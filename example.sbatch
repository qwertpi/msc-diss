#!/bin/bash
#SBATCH --ntasks=1
#SBATCH --job-name=torch-test
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --time=00:30:00
#SBATCH --output=slurm_%j.out
#SBATCH --error=slurm_%j.err
. /home/htang2/toolchain-20251006/toolchain.rc
uv run example.py
