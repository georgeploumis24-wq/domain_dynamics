"""One task of the extended simulations, run with the notebook's own functions (used by Slurm job arrays).

Usage, from the repository folder:  python jobs/task.py GROUP INDEX
GROUP is dyn (long chains), dynfine (short chains), coarse (quenches) or pa (per-rule snapshots).
The result is saved as data/parts/GROUP_INDEX.pkl; jobs/merge.py then writes the notebook's cache files.
"""
import os, sys, pickle
import nbformat

sys.path.insert(0, os.getcwd())    # the notebook's folder, for exact.py

NB = nbformat.read("domain_dynamics.ipynb", as_version=4)

def run_cell(marker):
    # Execute the notebook's code cell that contains `marker`, in this module's namespace.
    cells = [c.source for c in NB.cells if c.cell_type == "code" and marker in c.source]
    assert len(cells) == 1, marker
    exec(compile(cells[0], marker, "exec"), globals())

run_cell('QUICK = os.environ.get("QUICK"')    # setup
cached = lambda name, compute: {}              # define the functions only: load and compute nothing
for marker in ("def metropolis(", "def domain_shapes(", "def rule_snapshots(", "def run_chain(", "def quench("):
    run_cell(marker)

TASKS = {"dyn": lambda: dynamics_tasks(DYN_EXT, ext=True),
         "dynfine": lambda: dynamics_tasks(DYN_EXT, fine=True, ext=True),
         "coarse": coarsening_tasks, "pa": pa_tasks}
RUN = {"dyn": run_chain, "dynfine": run_chain, "coarse": quench, "pa": rule_snapshots}

if __name__ == "__main__":
    group, index = sys.argv[1], int(sys.argv[2])
    parts = DATA / "parts"
    parts.mkdir(exist_ok=True)
    path = parts / f"{group}_{index:04d}.pkl"
    if path.exists():                  # already done by another job: nothing to do
        print("skip", path)
        sys.exit(0)
    task = TASKS[group]()[index]
    result = RUN[group](task)
    with open(f"{path}.tmp", "wb") as f:
        pickle.dump((task, result), f)
    os.replace(f"{path}.tmp", path)
    print("saved", path, "task", task[:3])
