"""Turn the task results in data/parts into the notebook's cache files. Run from the repository folder:
    python jobs/merge.py GROUP...      (GROUP: dyn, dynfine, coarse, pa)
Results are matched to the notebook's current task list by their task, so every listed task must be present.
"""
import os, sys, glob, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import task as T

CACHE = {"dyn": "dynamics_ext", "dynfine": "dynamics_ext_fine", "coarse": "coarsening", "pa": "equilibrium_rules"}
COLLECT = {"dyn": T.collect_dynamics, "dynfine": T.collect_dynamics, "coarse": T.collect_coarsening, "pa": T.collect_pa}

for group in sys.argv[1:]:
    saved = {}
    for path in glob.glob(str(T.DATA / "parts" / f"{group}_*.pkl")):
        with open(path, "rb") as f:
            task, result = pickle.load(f)
        saved[tuple(task)] = result
    tasks = T.TASKS[group]()
    missing = [t for t in tasks if tuple(t) not in saved]
    assert not missing, (group, len(missing), missing[:3])
    path = T.DATA / f"{CACHE[group]}_{T.TAG}.npz"
    np.savez_compressed(path, **COLLECT[group](tasks, [saved[tuple(t)] for t in tasks]))
    print(f"{group}: {len(tasks)} tasks -> {path}")
