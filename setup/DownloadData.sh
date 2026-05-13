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
# gcloud storage cp -r gs://deepvariant/deepsomatic-case-studies/SEQC2-S1395-truth

