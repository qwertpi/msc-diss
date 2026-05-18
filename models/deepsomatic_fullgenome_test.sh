#!/usr/bin/env bash

ARRAY_JOB_ID=$(sbatch --parsable deepsomatic_fullgenome_test_predict.sbatch)
sbatch --dependency=afterok:${ARRAY_JOB_ID} deepsomatic_fullgenome_test_eval.sbatch

