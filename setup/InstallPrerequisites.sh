#!/usr/bin/env bash
set -euo pipefail
source ~/.bashrc

cd ..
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
cd ..

echo "Installing DeepSomatic"
mkdir -p models
cd models
apptainer pull docker://google/deepsomatic:1.10.0-gpu

echo "Finished"
