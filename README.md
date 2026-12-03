# Domain shape dynamics in the 2D Ising model

Code for the PHYS 212 paper *The Dynamics of Domain Shape in the Two Dimensional Ising Model*.
`domain_dynamics.ipynb` runs every simulation and makes Figs. 1–8 of the paper
(`figures/fig1_snapshot.pdf` to `figures/fig8_shape_distributions.pdf`).

| File | Contents |
|---|---|
| `domain_dynamics.ipynb` | simulations, analysis and figures |
| `exact.py` | exact 2D Ising results used by the notebook (Onsager energy, Kaufman finite-L thermodynamics) |
| `jobs/` | scripts that run the longest simulations as one-core Slurm jobs |
| `requirements.txt` | package versions used (Python 3.13) |

## Setup

```bash
pip install -r requirements.txt
```

Run every command below from this folder. The notebook creates `data/` (cached results) and `figures/`.

## Quick test

```bash
jupyter nbconvert --to notebook --execute --inplace domain_dynamics.ipynb
```

`QUICK` defaults to 1, which uses tiny lattices. The run takes under a minute on 16 CPUs, its numbers
mean nothing, and its figures are saved with a `_quick` suffix.

## Full run

```bash
QUICK=0 jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 domain_dynamics.ipynb
```

Results are cached in `data/*_full.npz`. When a cache file is missing, the notebook runs that
simulation in parallel over `SLURM_CPUS_PER_TASK` processes (at most 8 outside Slurm). From scratch
this takes about 1 h on 16 CPUs, plus about 80 CPU-hours for the larger lattices and the long
quenches. Once the cache files exist, a re-run only redoes the analysis and figures (a few minutes).

## Long simulations as Slurm jobs

To avoid running those 80 CPU-hours inside one job, run them as one-core array jobs first. Submit
them with the Python environment active:

```bash
mkdir -p logs
sbatch --array=0-79 -t 01:30:00 -J fp-dyn     -o logs/%x_%a.out jobs/array.sh dyn
sbatch --array=0-79 -t 00:45:00 -J fp-dynfine -o logs/%x_%a.out jobs/array.sh dynfine
sbatch --array=0-47 -t 01:00:00 -J fp-pa      -o logs/%x_%a.out jobs/array.sh pa
sbatch --array=0-41 -t 05:00:00 -J fp-coarse  -o logs/%x_%a.out jobs/array.sh coarse
python jobs/merge.py dyn dynfine pa coarse    # once every task has finished
```

Each task saves its result in `data/parts/` and skips itself if that result already exists, so an
array with timed-out tasks can be resubmitted unchanged. `merge.py` writes the cache files. The
full-run command above then computes the remaining simulations (about 40 min on 16 CPUs) and makes
the figures.
