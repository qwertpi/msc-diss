#!/bin/bash
#SBATCH --array=0-23
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=48:00:00
#SBATCH --output=slurm_%A_%a.out
#SBATCH --error=slurm_%A_%a.err
DEEPSOMATIC_BIN=deepsomatic_1.10.0-gpu.sif
REFERENCE=../data/bams/GRCh38_no_alt_analysis_set.fasta
TUMOUR_BAM=../data/bams/FFG_IL_T_6h.bwa.dedup.bam

CHROMS=(chr1 chr2 chr3 chr4 chr5 chr6 chr7 chr8 chr9 chr10 chr11 chr12 chr13 chr14 chr15 chr16 chr17 chr18 chr19 chr20 chr21 chr22 chrX chrY)
CHROM=${CHROMS[${SLURM_ARRAY_TASK_ID}]}

hostname

date
echo "Running DeepSomatic ${CHROM}"
mkdir -p output
mkdir -p workdir
apptainer run --env TF_CPP_MIN_LOG_LEVEL=2 --bind /usr/lib/locale/ ${DEEPSOMATIC_BIN} run_deepsomatic \
--model_type=FFPE_WGS_TUMOR_ONLY \
--ref=${REFERENCE} \
--reads_tumor=${TUMOUR_BAM} \
--regions=${CHROM} \
--use_default_pon_filtering=true \
--num_shards=${SLURM_CPUS_PER_TASK} \
--output_vcf=output/${CHROM}.vcf.gz \
--intermediate_results_dir=workdir/cache_${CHROM} \
--logging_dir=workdir/logs_${CHROM} 

date
echo "${CHROM} done"
