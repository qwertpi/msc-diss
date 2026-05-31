#!/usr/bin/env bash

ARRAY_JOB_ID=$(sbatch --parsable predict.sbatch)
sbatch --dependency=afterok:${ARRAY_JOB_ID} eval_0.sbatch
sbatch --dependency=afterok:${ARRAY_JOB_ID} eval_1.sbatch
