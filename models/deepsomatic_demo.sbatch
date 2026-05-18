#!/bin/bash
#SBATCH --ntasks=1
#SBATCH --time=48:00:00
#SBATCH --output=slurm_%j.out
#SBATCH --cpus-per-task=8
#SBATCH --error=slurm_%j.err
#SBATCH --mem=32G

mkdir -p /disk/scratch/$USER/tools/
mkdir -p /disk/scratch/$USER/input/
mkdir -p /disk/scratch/$USER/truth/
mkdir -p /disk/scratch/$USER/output/

date
echo "Copying files onto scratch disk"
# BAM itself is too large for the local file system, but DeepSomatic is designed to be able to copy with BAM on network filesystem
cp deepsomatic_1.10.0-gpu.sif /disk/scratch/$USER/tools/deepsomatic_1.10.0-gpu.sif
cp ../tools/happy.sif /disk/scratch/$USER/tools/happy.sif
cp ../data/bams/GRCh38* /disk/scratch/$USER/input/
cp ../data/groundtruth_vcfs/HCC1395_DeepSomatic_HCC1395-model_somatic-only.vcf.gz /disk/scratch/$USER/truth/truth.vcf.gz

date
echo "Running DeepSomatic ch21"
apptainer run --bind /disk/scratch /disk/scratch/$USER/tools/deepsomatic_1.10.0-gpu.sif run_deepsomatic \
--model_type=FFPE_WGS_TUMOR_ONLY \
--ref=/disk/scratch/$USER/input/GRCh38_no_alt_analysis_set.fasta \
--reads_tumor=../data/bams/FFG_IL_T_6h.bwa.dedup.bam \
--output_vcf=/disk/scratch/$USER/output/test_21.vcf.gz \
--num_shards=$(nproc) \
--intermediate_results_dir=/disk/scratch/$USER/workdir/cache_21 \	
--logging_dir=/disk/scratch/$USER/workdir/logs_21 \
--regions=chr21 \
--use_default_pon_filtering=true 

date
echo "Running som.py ch21"
apptainer run --bind /disk/scratch /disk/scratch/$USER/tools/happy.sif /opt/hap.py/bin/som.py \
-N /disk/scratch/$USER/truth/truth.vcf.gz \
/disk/scratch/$USER/output/test_21.vcf.gz \
-r /disk/scratch/$USER/input/GRCh38_no_alt_analysis_set.fasta \
-o /disk/scratch/$USER/output/test_21_sompy.out \
-l chr21 \
--feature-table generic 

date
echo "Copying results to network filesystem"
cp -r /disk/scratch/$USER/output .
cp -r /disk/scratch/$USER/workdir .
rm -r /disk/scratch/$USER/*
date
echo "All done"
