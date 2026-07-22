#!/usr/bin/env bash

uv run shap_deepsomatic.py ont/shap data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz data/groundtruth_vcfs/seqc2/High-Confidence_Regions_v1.2.bed data/bams/1395_Tumor_ONT.50x.GRCh38.sorted.bam ONT_TUMOR_ONLY chr1 >/dev/null
cd ont/shap
bash submit.bash

