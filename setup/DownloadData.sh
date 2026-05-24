#!/usr/bin/env bash
set -euo pipefail

cd ..
mkdir -p data
cd data

echo "Downloading ground truth VCFs"
curl -o GroundTruth.tar.gz https://zenodo.org/records/16595168/files/variant_calls_and_benchmarks.tar.gz?download=1
pv GroundTruth.tar.gz | tar -xz
rm GroundTruth.tar.gz
mv private/groups/patenlab/jimin/data/VCF/files_to_upload/deepsomatic-training-set groundtruth_vcfs
rm -r private
mkdir groundtruth_vcfs/seqc2/
../tools/google-cloud-sdk/bin/gcloud storage cp gs://deepvariant/deepsomatic-case-studies/SEQC2-S1395-truth/* groundtruth_vcfs/seqc2/

echo "Downloading BEDs"
../tools/google-cloud-sdk/bin/gcloud storage cp --manifest-path=download_log_beds.csv gs://brain-genomics-public/publications/park2024_deepsomatic/benchmarking/DeepSomatic_multicancer-model_benchmark/beds_v2/*{1395,1437,1937,1954,2009}_high-confidence-regions*.bed groundtruth_vcfs/ 

echo "Downloading reference genome"
mkdir -p bams
../tools/google-cloud-sdk/bin/gcloud storage cp --manifest-path=download_log_ref.csv gs://deepvariant/deepsomatic-case-studies/*.fasta* bams/

echo "Downloading BAMs"
../tools/google-cloud-sdk/bin/gcloud storage cp --manifest-path=download_log_1395_bams.csv gs://deepvariant/deepsomatic-case-studies/*wgs*/*_T_* gs://deepvariant/deepsomatic-case-studies/deepsomatic-wgs-case-study/*tumor* gs://deepvariant/deepsomatic-case-studies/*ont*/*Tumor* gs://deepvariant/deepsomatic-case-studies/*pac*/*tumor* bams/
../tools/google-cloud-sdk/bin/gcloud storage cp --manifest-path=download_log_bams.csv gs://brain-genomics-public/publications/park2024_deepsomatic/bams/illumina/bwa_mem2_grch38_bams/bwa_mem2_grch38_bams/{1437,1937,1954,2009}*Tumor* gs://brain-genomics-public/publications/park2024_deepsomatic/bams/HiFi/pbmm2_grch38_bams/{1437,1937,1954,2009}*Tumor* gs://brain-genomics-public/publications/park2024_deepsomatic/bams/ONT/minimap2_grch38_bams/minimap2_grch38_bams/{1437,1937,1954,2009}*Tumor* bams/

echo "Finished"
