#!/bin/bash
#SBATCH --partition=normal
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --hint=nomultithread
#SBATCH --mem=2G
# One task per array element (one physical core). Submit from the repository folder with the Python
# environment active:  sbatch --array=A-B -t HH:MM:SS -J NAME -o LOG jobs/array.sh GROUP
cd "$SLURM_SUBMIT_DIR"
export QUICK=${QUICK:-0} OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python jobs/task.py "$1" "$SLURM_ARRAY_TASK_ID"
