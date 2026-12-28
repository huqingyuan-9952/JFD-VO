"""Demo: JFD-VO on KITTI odometry 09 and 10 with the released networks, compared with docs/Results.png."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, ROOT]

from evaluate import evaluate  # noqa: E402
from tools.evaluation.odometry.kitti_odometry import KittiEvalOdom  # noqa: E402

DATA = os.environ.get("DATA_DIR", "/data")
SEQS = os.environ.get("SEQS", "10 09").split()
SEEDS = os.environ.get("SEEDS", "4869 1 2").split()
EVAL_ONLY = bool(os.environ.get("EVAL_ONLY"))  # evaluate the trajectories already in /out
EXTRA = os.environ.get("RUN_ARGS", "").split()
GT = os.path.join(DATA, "gt_poses")
KEYS = ["t_err", "r_err", "ate", "rpe_m", "rpe_deg"]
TABLE = {"09": [1.48, 0.23, 4.81, 0.037, 0.049], "10": [1.23, 0.27, 2.28, 0.036, 0.048]}
OTHERS_ATE = {"09": {"DF-VO": 11.02, "KPDepth-VO": 6.01}, "10": {"DF-VO": 3.37, "KPDepth-VO": 2.34}}
ROW = "{:<34}" + "{:>9.3f}" * 5


def repository_metrics(folder, seq):
    """The same metrics from the repository's evaluation tool, in full precision."""
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        KittiEvalOdom().eval(GT, folder, folder, alignment="6dof", seqs=[seq])
    values = dict(line.split(": ", 1) for line in text.getvalue().splitlines() if ": " in line)
    return [float(values[k]) for k in ("Translational error (%)", "Rotational error (deg/100m)",
                                       "ATE (m)", "RPE (m)", "RPE (deg)")]


def main():
    """Run, evaluate, compare."""
    out_dir = os.environ.get("OUT_DIR") or ("/out" if os.access("/out", os.W_OK) else tempfile.mkdtemp())
    passed = True
    print("{:<34}{:>9}{:>9}{:>9}{:>9}{:>9}".format("6DoF alignment", "t_err %", "r_err", "ATE m", "RPE m", "RPE deg"))
    for seq in SEQS:
        runs, agree = [], True
        for seed in SEEDS:
            name = "seed{}{}".format(seed, "".join(EXTRA).replace("/", "_"))
            folder = os.path.join(out_dir, name)
            os.makedirs(folder, exist_ok=True)
            command = [sys.executable, os.path.join(HERE, "run_jfdvo.py"), "--seq", seq, "--data", DATA,
                       "--out", folder, "--seed", seed] + EXTRA
            if not EVAL_ONLY:
                with open(os.path.join(folder, seq + ".log"), "w") as log:
                    subprocess.check_call(command, stdout=log, stderr=log)
            files = os.path.join(folder, seq + ".txt"), os.path.join(GT, seq + ".txt")
            mine, scaled = evaluate(*files, "6dof"), evaluate(*files, "7dof")
            ours, repo = [mine[k] for k in KEYS], repository_metrics(folder, seq)
            agree = agree and all(abs(a - b) <= 0.01 * a for a, b in zip(ours[:4], repo[:4])) \
                and abs(ours[4] - repo[4]) <= 0.001
            runs.append(ours)
            print(ROW.format("{} {}".format(seq, name), *ours) + "   {} frames".format(mine["frames"]))
            print(ROW.format("   repository evaluator", *repo))
            print(ROW.format("   7DoF (not scored)", *[scaled[k] for k in KEYS])
                  + "   scale {:.4f}".format(scaled["scale"]), flush=True)
        mean, table = np.mean(runs, axis=0), TABLE[seq]
        limits = [table[0] + 0.5, table[1] + 0.1, 1.3 * table[2], 1.2 * table[3], 1.2 * table[4]]
        accurate = [bool(a <= b) for a, b in zip(mean, limits)]
        claim = {k: bool(mean[2] < v) for k, v in OTHERS_ATE[seq].items()}
        passed = passed and all(accurate) and all(claim.values()) and agree
        print(ROW.format("{} mean of {} runs".format(seq, len(runs)), *mean))
        print(ROW.format("{} table of the authors".format(seq), *table))
        print(ROW.format("{} limits (C1)".format(seq), *limits))
        print("{} C1 accuracy {}  C2 ATE lower than {}  C3 evaluators agree {}".format(seq, accurate, claim, agree),
              flush=True)
    print("[demo] RESULT: {}".format("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
