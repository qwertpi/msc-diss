#!/usr/bin/env bash

#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=8G
#SBATCH --time=00:15:00
#SBATCH --output=slurm_%j.out
#SBATCH --error=slurm_%j.err

BCFTOOLS_BIN=/home/s2889856/diss-code/tools/bcftools.sif
HAPPY_BIN=/home/s2889856/diss-code/tools/happy.sif
REFERENCE=/home/s2889856/diss-code/data/bams/GRCh38_no_alt_analysis_set.fasta
TRUTH_VCF=/home/s2889856/diss-code/data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz
RESTRICTION_BED=/home/s2889856/diss-code/data/groundtruth_vcfs/seqc2/High-Confidence_Regions_v1.2.bed
PREDICTED_VCF=output/all_0.vcf.gz

date
echo "Merging VCFs"
# --naive-force tells it it can blindly concatenate them
# without the overhead of checking they come from the same source
apptainer run ${BCFTOOLS_BIN} bcftools concat \
-f /home/s2889856/diss-code/experiments/deepsomatic/ilmn_ff/baseline_ffpe/vcfs.txt \
--naive-force \
--threads ${SLURM_CPUS_PER_TASK} \
-o ${PREDICTED_VCF}

date
echo "Running som.py all, all"
apptainer run --env HGREF=${REFERENCE} \
${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--normalize-all \
--feature-table generic \
-o output/sompy_0_all_all.out

date
echo "Running som.py all, chr1"
apptainer run --env HGREF=${REFERENCE} \
${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--location chr1 \
--normalize-all \
--feature-table generic \
-o output/sompy_0_all_chr1.out

date
echo "Running som.py highconf, all"
apptainer run --env HGREF=${REFERENCE} \
${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--restrict-regions ${RESTRICTION_BED} \
--normalize-all \
--feature-table generic \
-o output/sompy_0_highconf_all.out

date
echo "Running som.py highconf, chr1"
apptainer run --env HGREF=${REFERENCE} \
${HAPPY_BIN} /opt/hap.py/bin/som.py \
${TRUTH_VCF} \
${PREDICTED_VCF} \
--restrict-regions ${RESTRICTION_BED} \
--location chr1 \
--normalize-all \
--feature-table generic \
-o output/sompy_0_highconf_chr1.out

date
echo "All done"
