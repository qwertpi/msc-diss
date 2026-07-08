#!/usr/bin/env bash

#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=48:00:00
#SBATCH --output=slurm_%A.out
#SBATCH --error=slurm_%A.err

hostname

# date
# echo "Making pile-up images"
# apptainer run --bind /usr/lib/locale/ /home/s2889856/diss-code/models/deepsomatic_1.10.0-gpu.sif time seq 0 7 | parallel -q --halt 2 --line-buffer /opt/deepvariant/bin/make_examples_somatic --mode calling --ref "/home/s2889856/diss-code/data/bams/GRCh38_no_alt_analysis_set.fasta" --reads_tumor "/home/s2889856/diss-code/data/bams/FFG_IL_T_6h.bwa.dedup.bam" --examples "out/make_examples_somatic.tfrecord@8.gz" --checkpoint "/opt/models/deepsomatic/ffpe_wgs_tumor_only" --checkpoint_json "/opt/models/deepsomatic/ffpe_wgs_tumor_only/model.example_info.json" --regions "chr1" --task {}

date
echo "Variant calling and explaining"
apptainer run --bind /usr/lib/locale/ /home/s2889856/diss-code/models/deepsomatic_1.10.0-gpu.sif cp /opt/deepvariant/bin/call_variants.zip .
rm -rf runfiles
unzip call_variants.zip runfiles/com_google_deepvariant/deepvariant/call_variants.py
patch runfiles/com_google_deepvariant/deepvariant/call_variants.py call_variants.patch
zip -rmq call_variants.zip runfiles/com_google_deepvariant/deepvariant/call_variants.py
rm -r runfiles
mkdir -p shap_out
mkdir -p plots
time apptainer run --bind /usr/lib/locale/ /home/s2889856/diss-code/models/deepsomatic_1.10.0-gpu.sif python3 call_variants.zip --outfile "out/call_variants_output.tfrecord.gz" --examples "out/make_examples_somatic.tfrecord@8.gz" --checkpoint "/opt/models/deepsomatic/ffpe_wgs_tumor_only" --truth_vcf "/home/s2889856/diss-code/data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz" --truth_bed "/home/s2889856/diss-code/data/groundtruth_vcfs/seqc2/High-Confidence_Regions_v1.2.bed" --explain_proportion 1

date
echo "Done"
