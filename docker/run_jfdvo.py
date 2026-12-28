"""Run apis/run.py headless on one sequence. Only paths, sequence, seed and window are set by default."""
import argparse
import functools
import os
import runpy
import sys
import tempfile

import torch
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, "options/examples/default_configuration.yml")


def align_corners_by_default():
    """Give F.grid_sample the default of PyTorch 1.2 and older (used by the flow consistency check)."""
    original = torch.nn.functional.grid_sample

    def grid_sample(input, grid, mode="bilinear", padding_mode="zeros", align_corners=True):
        return original(input, grid, mode, padding_mode, align_corners)

    torch.nn.functional.grid_sample = grid_sample


def keep_keypoint_network():
    """JFDVO.tracking() builds and loads the keypoint network again for every frame; keep the first one."""
    from libs import jfdvo
    jfdvo.KeypointResnet = functools.lru_cache(maxsize=None)(jfdvo.KeypointResnet)
    torch.load = functools.lru_cache(maxsize=None)(torch.load)


def main():
    """Write a configuration on top of the authors' one, then run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seq", required=True)
    parser.add_argument("--data", default="/data")
    parser.add_argument("--out", required=True)
    parser.add_argument("--seed", type=int, default=4869)
    parser.add_argument("--images", default="odom_data_192", help="folder below the data folder")
    parser.add_argument("--old-grid-sample", action="store_true",
                        help="align_corners=True also in the forward-backward check of the flow")
    parser.add_argument("--reload-keypoint-network", action="store_true",
                        help="build and load it for every frame, as the code does by itself (same result, slower)")
    parser.add_argument("--max-depth", type=float, help="instead of the 50 m in the configuration")
    args = parser.parse_args()

    models = os.path.join(args.data, "models")
    cfg = {
        "seed": args.seed,
        "directory": {"result_dir": args.out, "img_seq_dir": os.path.join(args.data, args.images),
                      "gt_pose_dir": os.path.join(args.data, "gt_poses")},
        "depth": {"deep_depth": {"pretrained_model": os.path.join(models, "depth/depth_model")}},
        "deep_flow": {"flow_net_weight": os.path.join(models, "optical_flow/network-default.pytorch")},
        "keypoint_model": os.path.join(models, "keypoint/keypoint_resnet.ckpt"),
        "visualization": {"enable": False},
    }
    if args.max_depth is not None:
        cfg["depth"]["max_depth"] = args.max_depth
    if args.old_grid_sample:
        align_corners_by_default()
    os.chdir(ROOT)  # run.py puts the working directory on the module path
    with tempfile.TemporaryDirectory() as tmp:
        custom = os.path.join(tmp, "custom.yml")
        with open(custom, "w") as out:
            yaml.safe_dump(cfg, out)
        sys.path.insert(0, ROOT)
        if not args.reload_keypoint_network:
            keep_keypoint_network()
        sys.argv = ["run.py", "-s", args.seq, "-d", DEFAULT, "-c", custom, "--no_confirm"]
        runpy.run_path(os.path.join(ROOT, "apis/run.py"), run_name="__main__")


if __name__ == "__main__":
    main()
