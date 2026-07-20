#!/usr/bin/env bash

#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:05:00
#SBATCH --output=slurm_%A.out
#SBATCH --error=slurm_%A.err

hostname
date
uv run plot_shap_bar_error.py
date
echo "$Done"
