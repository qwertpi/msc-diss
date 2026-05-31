#!/usr/bin/env bash

uv run benchmark_clairs-to.py ffpe/baseline data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz data/groundtruth_vcfs/seqc2/High-Confidence_Regions_v1.2.bed data/bams/FFG_IL_T_6h.bwa.dedup.bam ilmn_ssrs >/dev/null
cd ffpe/baseline
bash submit.bash
