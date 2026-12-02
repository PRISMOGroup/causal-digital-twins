"""Execute the paper notebooks in fresh kernels from the repository root."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = {
    "generate": "Generate_REQUITE_like_data_v3_continuous_with_effect.ipynb",
    "1": "Experiment_1_exploratory_observational.ipynb",
    "2": "Experiment_2_agreement_v3_weight_sensitivity.ipynb",
    "3-s1": "Experiment_3_S1_Stochastic_Intervention_updated.ipynb",
    "3-all": "Experiment_3_All_Adjustment_Sets_Stochastic_Intervention.ipynb",
    "4": "Experiment_4_Prescribed_to_Effective_Stochastic_Intervention_confusion_matrix.ipynb",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", nargs="?", default="all", choices=("all", *NOTEBOOKS))
    parser.add_argument("--list", action="store_true", help="show the execution order without running notebooks")
    args = parser.parse_args()
    if args.list:
        for key, name in NOTEBOOKS.items():
            print(key, name)
        return
    stages = list(NOTEBOOKS) if args.stage == "all" else [args.stage]
    if args.stage in ("1","2"):
        prefix = "synthetic_dag_data_noisy_requite_v3_continuous"
        cohort = prefix + ("_missing.csv" if args.stage == "2" else ".csv")
        if not all((ROOT / n).is_file() for n in (cohort,prefix + "_edge_weights.csv")):
            stages.insert(0,"generate")
    out = ROOT / "executed"
    out.mkdir(exist_ok=True)
    env = os.environ.copy()
    env.setdefault("PYTHONHASHSEED","0")
    env.setdefault("MPLBACKEND","Agg")
    for stage in stages:
        name = NOTEBOOKS[stage]
        print(f"Running {name}", flush=True)
        subprocess.run(
            [sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute",
             "--ExecutePreprocessor.timeout=-1", "--ExecutePreprocessor.kernel_name=python3",
             "--output-dir", str(out), name], cwd=ROOT, env=env, check=True,
        )


if __name__ == "__main__":
    main()
