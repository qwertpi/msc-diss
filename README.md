## Usage
### Setup
#### Install global pre-requisites
* [Python3 (3.10 or later)](https://www.python.org/)
* [Apptainer](https://apptainer.org/)
* Slurm cluster (access to CPUs is sufficent, GPU is not required)
* [pv](https://www.ivarch.com/programs/pv.shtml) (optional)
#### Download models and tools
`bash setup/InstallPrerequisites.sh`
#### Download CASTLE data
`bash setup/DownloadData.sh`
### Baseline benchmarks
#### Example: DeepSomatic FF model FFPE CASTLE data
NB: Our pipeline calls every chromosome in order to represent what would be done on other data, then produces two evaluations: one across all chromosomes and one specific to chromosome 1. This is because on other data all choromsomes can be considered to improve statistical power but when using DeepSomatic to call CASTLE data only the evaluation on chromosome 1 should be paid attention to (as the other chromosomes were used by Google to train DeepSomatic). When using ClairS-TO, all choromosomes can be evaluated in the case of HCC1395, for other CASTLE data the situation is the same as DeepSomatic.

The below steps are further automated for our specific experiments by the bash scripts found in experiments/\<MODEL\>/ (for this example [experiments/deepsomatic/deepsomatic_ff_ffpe.bash](experiments/deepsomatic/deepsomatic_ff_ffpe.bash))
1. `cd experiments/deepsomatic/`
2. Generating sbatch files and a launch script to submit them to the cluster: `uv run benchmark_deepsomatic.py ffpe/baseline_ff data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz data/groundtruth_vcfs/seqc2/High-Confidence_Regions_v1.2.bed data/bams/FFG_IL_T_6h.bwa.dedup.bam WGS_TUMOR_ONLY`. Note that the path to create for the experiment is relative to the current directory whereas the paths to the ground truth VCF and associated BED and to the tumour BAM are all given relative to the base directory of the project
3. `cd ffpe/baseline_ff && bash submit.bash` to submit prediction jobs and evaluation job waiting on prediction jobs.
4. Once the jobs have finished, read the `slurm_<JOB_ID>.out` file of the evaluation job for precision and recall.
5. Optional: Calculate runtime statistics from output files of prediciton job array by `uv run diss-code/experiments/calculate_durations.py . 1234` where `.` tells bash that the output files can be found in the current directory but 1234 should be replaced by the job id of the array (slurm_1234_0.out etc).

## Code structure
### experiments/benchmark_caller.py
The generic template for the benchmarking sbatch files and launch script. Not ran directly. This is the place where the resource requests of the slurm jobs can be altered.  This is also the place where the reference genome used can be changed if using BAMs aligned to a different one.
### experiments/\<MODEL\>/benchmark_\<MODEL\>.py
Runs `benchmark_caller.py` and provides it with values to fill in the gaps in the template. Is ran at the command line to setup a model evaluation experiment. This is the place where the time limit on the prediction jobs can be modified. Configuring the data used does not require modifying the code as this configuration occurs through the already exposed command line arguments as previously demonstrated.
### experiments/\<MODEL\>/\<DATA\>/shap_\<MODEL\>/
SHAP feature attribution. In the process of being converted into a generic script like benchmarking.  
- `explain.sbatch` to run the model and the explanation. Caution: The job may keep on running if an error occurs, so it is advisable to keep an eye on the logs at least until the first batch of explanations occurs and saves.  
- `merge.sbatch` to combine the many small files of saved explanations produced into fewer larger files (partioned by variant type and error type).  
- `plot_shap_<PLOT_TYPE>.py` (`plot_<PLOT_TYPE>.sbatch`) to produce plots from the merged explanations.  
