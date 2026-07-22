#!/usr/bin/env bash

uv run shap_deepsomatic.py pacbio/shap data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz data/groundtruth_vcfs/seqc2/High-Confidence_Regions_v1.2.bed data/bams/HCC1395.pacbio.tumor.GRCh38.bam PACBIO_TUMOR_ONLY chr1 >/dev/null
cd pacbio/shap
bash submit.bash

