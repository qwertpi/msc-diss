#!/bin/bash
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=00:30:00
#SBATCH --output=slurm_%j.out
#SBATCH --error=slurm_%j.err

BCFTOOLS_BIN=../tools/bcftools.sif
HAPPY_BIN=../tools/happy.sif
REFERENCE=../data/bams/GRCh38_no_alt_analysis_set.fasta
TRUTH_VCF=../data/groundtruth_vcfs/HCC1395_DeepSomatic_HCC1395-model_somatic-only.vcf.gz
RESTRICTION_BED=../data/groundtruth_vcfs/HCC1395_high-confidence-regions_DeepSomatic-multicancer-model-v2.bed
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
echo "Running som.py all all"
apptainer run --env HGREF=${REFERENCE} ${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--normalize-all \
--feature-table generic \
-o output/sompy_all_all.out

date
echo "Running som.py all chr1"
apptainer run --env HGREF=${REFERENCE} ${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--location chr1 \
--normalize-all \
--feature-table generic \
-o output/sompy_all_chr1.out

date
echo "Running som.py high confidence ground truth all"
apptainer run --env HGREF=${REFERENCE} ${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--restrict-regions ${RESTRICTION_BED} \
--normalize-all \
--feature-table generic \
-o output/sompy_regions_all.out

date
echo "Running som.py high confidence ground truth chr1"
apptainer run --env HGREF=${REFERENCE} ${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--restrict-regions ${RESTRICTION_BED} \
--location chr1 \
--normalize-all \
--feature-table generic \
-o output/sompy_regions_chr1.out

date
echo "All done"
