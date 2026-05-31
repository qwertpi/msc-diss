#!/usr/bin/env bash

#SBATCH --array=0-23
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --output=slurm_%A_%a.out
#SBATCH --error=slurm_%A_%a.err
DEEPSOMATIC_BIN=/home/s2889856/diss-code/models/deepsomatic_1.10.0-gpu.sif
REFERENCE=/home/s2889856/diss-code/data/bams/GRCh38_no_alt_analysis_set.fasta
TUMOUR_BAM=/home/s2889856/diss-code/data/bams/FFG_IL_T_6h.bwa.dedup.bam

CHROMS=(chr1 chr2 chr3 chr4 chr5 chr6 chr7 chr8 chr9 chr10 chr11 chr12 chr13 chr14 chr15 chr16 chr17 chr18 chr19 chr20 chr21 chr22 chrX chrY)
CHROM=${CHROMS[${SLURM_ARRAY_TASK_ID}]}

hostname

date
echo "Running DeepSomatic ${CHROM}"
apptainer run --bind /usr/lib/locale/ \
${DEEPSOMATIC_BIN} run_deepsomatic \
--model_type=FFPE_WGS_TUMOR_ONLY \
--ref=${REFERENCE} \
--reads_tumor=${TUMOUR_BAM} \
--regions=${CHROM} \
--use_default_pon_filtering=true \
--num_shards=${SLURM_CPUS_PER_TASK} \
--output_vcf=output/${CHROM}.vcf.gz \
--logging_dir=logs_${CHROM}

date
echo "${CHROM} done"
