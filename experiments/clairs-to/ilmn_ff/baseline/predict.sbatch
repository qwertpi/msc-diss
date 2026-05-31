#!/usr/bin/env bash

#SBATCH --array=0-23
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=48:00:00
#SBATCH --output=slurm_%A_%a.out
#SBATCH --error=slurm_%A_%a.err
REFERENCE=/home/s2889856/diss-code/data/bams/GRCh38_no_alt_analysis_set.fasta
TUMOUR_BAM=/home/s2889856/diss-code/data/bams/S1395_WGS_NS_T_1.bwa.dedup.bam

CHROMS=(chr1 chr2 chr3 chr4 chr5 chr6 chr7 chr8 chr9 chr10 chr11 chr12 chr13 chr14 chr15 chr16 chr17 chr18 chr19 chr20 chr21 chr22 chrX chrY)
CHROM=${CHROMS[${SLURM_ARRAY_TASK_ID}]}

hostname

date
echo "Running ClairS-TO ${CHROM}"
apptainer run /home/s2889856/diss-code/models/clairs-to_v0.4.4.sif /opt/bin/run_clairs_to \
-p=ilmn_ssrs \
-R=${REFERENCE} \
-T=${TUMOUR_BAM} \
-c=${CHROM} \
-t=${SLURM_CPUS_PER_TASK} \
--remove_intermediate_dir \
-o=output/${CHROM}

date
echo "${CHROM} done"
