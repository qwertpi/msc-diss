#!/bin/bash
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=48:00:00
#SBATCH --output=slurm_%j.out
#SBATCH --error=slurm_%j.err

BCFTOOLS_BIN=../tools/bcftools.sif
HAPPY_BIN=../tools/happy.sif
REFERENCE=../data/bams/GRCh38_no_alt_analysis_set.fasta
TRUTH_VCF=../data/groundtruth_vcfs/HCC1395_DeepSomatic_HCC1395-model_somatic-only.vcf.gz
PREDICTED_VCF=output/all_chroms.vcf.gz

date
echo "Merging VCFs"
CHROMS=(chr1 chr2 chr3 chr4 chr5 chr6 chr7 chr8 chr9 chr10 chr11 chr12 chr13 chr14 chr15 chr16 chr17 chr18 chr19 chr20 chr21 chr22 chrX chrY)
rm vcfs_paths.txt
for CHROM in "${CHROMS[@]}"; do
    echo "output/${CHROM}.vcf.gz" >> vcfs_paths.txt
done

# --naive-force tells it it can blindly concatenate them without the overhead of checking they come from the same source
apptainer run ${BCFTOOLS_BIN} bcftools concat \
-f vcfs_paths.txt \
--naive-force \
--threads ${SLURM_CPUS_PER_TASK} \
-o ${PREDICTED_VCF}

date
echo "Running som.py"
apptainer run ${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--reference ${REFERENCE} \
--normalize-all \
--feature-table generic \
-o output/sompy.out

date
echo "All done"
