#!/usr/bin/env bash

#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=1:00:00
#SBATCH --output=slurm_%A.out
#SBATCH --error=slurm_%A.err

hostname
date
uv run plot_shap_violin.py
date
echo "$Done"
