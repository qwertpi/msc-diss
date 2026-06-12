#!/usr/bin/env bash

#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=48:00:00
#SBATCH --output=slurm_%A.out
#SBATCH --error=slurm_%A.err

hostname
date
mkdir -p runfiles/com_google_deepvariant/deepvariant/ && cp call_variants.py runfiles/com_google_deepvariant/deepvariant/ && zip -rmq call_variants.zip runfiles/com_google_deepvariant/deepvariant/call_variants.py && rm -r runfiles
time apptainer run --bind /usr/lib/locale/ /home/s2889856/diss-code/models/deepsomatic_1.10.0-gpu.sif python3 call_variants.zip --outfile "out/call_variants_output.tfrecord.gz" --examples "out/make_examples_somatic.tfrecord@8.gz" --checkpoint "/opt/models/deepsomatic/ffpe_wgs_tumor_only"
date
echo "$Done"
