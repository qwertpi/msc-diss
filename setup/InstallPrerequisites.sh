#!/usr/bin/env bash
set -euo pipefail
source ~/.bashrc

cd ..

python3 -m pip install uv
uv venv .venv
uv sync
source .venv/bin/activate

mkdir -p tools
cd tools

echo "Installing Google Cloud CLI"
curl -O https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-linux-x86_64.tar.gz
pv google-cloud-cli-linux-x86_64.tar.gz | tar -xz
rm google-cloud-cli-linux-x86_64.tar.gz
./google-cloud-sdk/install.sh --quiet
# Fix from https://stackoverflow.com/a/30130161
./google-cloud-sdk/bin/gcloud config set disable_usage_reporting False
# We don't need to log-in, as we are downloading from public buckets
./google-cloud-sdk/bin/gcloud config set auth/disable_credentials True

echo "Installing Nextflow"
# FFPErase uses deprecated syntax that causes v26 of Nextflow to error
curl -s https://get.nextflow.io | NXF_VER=25.10.4 bash
cd ..

echo "Installing DeepSomatic"
mkdir -p models
cd models
apptainer pull docker://google/deepsomatic:1.10.0-gpu
echo "Installing ClairS-TO"
apptainer pull docker://hkubal/clairs-to:v0.4.4
echo "Installing FFPErase"
../tools/nextflow pull papaemmelab/nf-ffperase -r b0dd56cbd0a939896a966b9ce30c4d719b158170
../tools/nextflow run papaemmelab/nf-ffperase -r b0dd56cbd0a939896a966b9ce30c4d719b158170 --help
cd ..

echo "Installing hap.py"
cd tools
# The docker image uses Schema 1 which is too old for apptainer to use directly
apptainer run docker://quay.io/skopeo/stable:latest copy docker://pkrusche/hap.py docker-archive:happy.tar
apptainer build happy.sif docker-archive:happy.tar
rm happy.tar

echo "Installing bcftools"
apptainer pull bcftools.sif docker://quay.io/biocontainers/bcftools:1.23.1--hb2cee57_0
echo "Finished"
