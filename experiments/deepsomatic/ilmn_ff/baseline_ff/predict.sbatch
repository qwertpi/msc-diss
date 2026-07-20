#!/usr/bin/env bash

#SBATCH --array=0-3
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=8:00:00
#SBATCH --output=slurm_%A_%a.out
#SBATCH --error=slurm_%A_%a.err
REFERENCE=/home/s2889856/diss-code/data/bams/GRCh38_no_alt_analysis_set.fasta
TUMOUR_BAM=/home/s2889856/diss-code/data/bams/S1395_WGS_NS_T_1.bwa.dedup.bam

CHROMS=(chr1 chr11 chr12 chr13)
CHROM=${CHROMS[${SLURM_ARRAY_TASK_ID}]}

hostname

date
echo "Running DeepSomatic ${CHROM}"
apptainer run --bind /usr/lib/locale/ \
/home/s2889856/diss-code/models/deepsomatic_1.10.0-gpu.sif run_deepsomatic \
--model_type=WGS_TUMOR_ONLY \
--ref=${REFERENCE} \
--reads_tumor=${TUMOUR_BAM} \
--regions=${CHROM} \
--num_shards=${SLURM_CPUS_PER_TASK} \
--use_default_pon_filtering=true \
--output_vcf=output/${CHROM}.vcf.gz \
--logging_dir=logs_${CHROM}

date
echo "${CHROM} done"
