#!/usr/bin/env bash

uv run benchmark_deepsomatic.py ilmn_ff/baseline_ffpe data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz data/groundtruth_vcfs/seqc2/High-Confidence_Regions_v1.2.bed data/bams/S1395_WGS_NS_T_1.bwa.dedup.bam FFPE_WGS_TUMOR_ONLY >/dev/null
cd ilmn_ff/baseline_ffpe
bash submit.bash
