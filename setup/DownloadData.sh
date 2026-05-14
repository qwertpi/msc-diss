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
../tools/google-cloud-sdk/bin/gcloud storage cp --manifest-path=download_log_ref.csv gs://deepvariant/deepsomatic-case-studies/*.fasta* .
../tools/google-cloud-sdk/bin/gcloud storage cp --manifest-path=download_log_1395.csv gs://deepvariant/deepsomatic-case-studies/*wgs*/*_T_* gs://deepvariant/deepsomatic-case-studies/deepsomatic-wgs-case-study/*tumor* gs://deepvariant/deepsomatic-case-studies/*ont*/*Tumor* gs://deepvariant/deepsomatic-case-studies/*pac*/*tumor* .
