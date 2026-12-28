---
venue: ICRA
year: 2026
repo: huqingyuan-9952__JFD-VO
url: https://github.com/huqingyuan-9952/JFD-VO
commit: fadfef0
paper: "Monocular Visual Odometry via Diffusion-Based Joint Learning of Optical Flow and Depth"
languages: Python
ros: none
upstream_docker: none
replication_files: Dockerfile, docker/fetch_data.py, docker/check_models.py, docker/run_jfdvo.py, docker/run_demo.py, docker/evaluate.py
base_image: nvidia/cuda:11.6.2-runtime-ubuntu20.04
gpu_required: "yes"
data: "downloaded: the authors' networks (266 MB); KITTI odometry 09 and 10 from the raw data server (2.3 GB, left colour images only)"
demo: runs the released system on KITTI 10 and 09 with three seeds, evaluates with two evaluators and compares with the authors' table
run_command: "docker build -t jfdvo:demo . && docker run --rm --gpus all --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD/data:/data:ro -v $PWD/out:/out jfdvo:demo"
result: partial
result_detail: "The flow network released is the original LiteFlowNet file of DF-VO, not a jointly trained one. Fixed criterion not met (mean of 3 seeds): KITTI 09 ATE 4.74 m (table 4.81) and translation error 1.70 % (1.48), but rotation error 0.63 deg/100 m (0.23); KITTI 10 ATE 4.48 m (2.28), 2.60 % (1.23), 1.09 deg/100 m (0.27)"
fixes: "package versions chosen (the repository names only PyTorch 1.13); fastrlock pinned; no window; keypoint network kept in memory instead of loaded for every frame (same output); ground truth poses taken from DF-VO; sequences 09 and 10 made from the KITTI raw data"
image_size: 7.06 GB
build_minutes: 8
work_minutes: 180
date: "2026-12-28"
---

## Summary

JFD-VO estimates the motion of one camera from learned depth, learned optical flow and learned keypoints. The code is DF-VO (ICRA 2020)
with a new depth network and a keypoint module. The released networks were run on KITTI odometry sequences 09 and 10, three seeds each. Nothing was trained.

- **One of the two networks of the paper is missing.** The paper trains depth and flow together. The flow file in the authors' folder is
  byte for byte the original LiteFlowNet file that DF-VO distributes. The depth network is new. There is no training or diffusion code.
- **Sequence 09:** the ATE equals the authors' table (4.74 m, table 4.81 m) and the translation error is close (1.70 %, table 1.48 %).
  The rotation error is almost three times the table (0.63 instead of 0.23 degrees per 100 m).
- **Sequence 10:** ATE and translation error are twice the table (4.48 m instead of 2.28 m, 2.60 % instead of 1.23 %) and the rotation error four times (1.09 instead of 0.27).
- **The criterion fixed in advance is not met.**
- **What the rotation error is.** A small constant tilt (pitch) of 0.007 to 0.009 degrees in every frame. On sequence 10 it falls from 0.0087 to 0.0028 degrees when the released flow network gets
  the images in full size instead of 640x192: then the translation error is 1.09 %, the ATE 2.49 m and the rotation error 0.49 (one run, not the authors' setting, not scored).

## Repository

- Python. `apis/run.py` runs a sequence, `tools/evaluation/odometry` evaluates it. No Docker files, no tests, no ROS, no list of packages.
- The networks are in a public Dropbox folder linked in the README. MIT licence according to the README (there is no licence file); some files say "non-commercial use only" (monodepth2).
- Not in the repository: ground truth poses (needed to run and to evaluate), the authors' trajectories, training code, and the
  self-collected dataset that the abstract announces (the README explains only how to prepare one's own images).

### The released networks

All three load strictly (`docker/check_models.py`: `<All keys matched successfully>`).

| File | What it is |
|---|---|
| `depth/depth_model` | ResNet-18 depth network of monodepth2 type, 14.9 M values. The file also holds the optimiser and depth scores against ground truth (best absolute relative error 0.0745), step 165000. So it was trained with measured depth, as the abstract says |
| `optical_flow/network-default.pytorch` | LiteFlowNet. SHA-256 `801de3f3...`, the same as `LiteFlowNet/network-default.pytorch` of DF-VO |
| `keypoint/keypoint_resnet.ckpt` | keypoint network in the KP3D architecture. Whether it is the original KP3D file was not checked: that server answers 403 |

## Steps

1. **Paper.** It is closed access and no public copy was found (arXiv, OpenAlex, Semantic Scholar, web search). Only the abstract was read. The numbers come from
   `docs/Results.png` in the repository. They fit the abstract: average ATE 4.99 m against 5.87 m for KPDepth-VO (14.99 % less) and 6.87 m for DF-VO (27.37 % less), all without sequence 01.
2. **Alignment.** The table does not name it. The README command has `--align 6dof` (no scale fitted), so 6DoF is scored; 7DoF is also reported.
3. **Points from the DF-VO replication, checked here:**
   - `align_corners`: the authors already set it in the flow network (`lite_flow_net.py:28`). The forward-backward check (`deep_flow.py:189`) still has the
     PyTorch default, whose coordinates do not fit. The authors tested with PyTorch 1.13, so it was left as it is. Its effect is small (below).
   - JPG: the README gives the command (quality 92) and then asks for 640x192, without a command. `convert -resize 640x192!` was used.
   - Ground truth: taken from the DF-VO repository. The evaluator of the DF-VO replication was reused.
   - `max_depth` 50: right here, because this depth is in metres (fitted scale 1.005 to 1.009).
4. **Evaluator check.** Applied to the published DF-VO trajectories (7DoF), it gives the DF-VO row of the authors' table for 09 and 10 (for example 2.465 %, 0.305, 11.02 m; table 2.47, 0.30, 11.02).
5. **Criterion**, written before the first scored run and not changed. For each sequence, mean of three seeds: translation error at most 0.5 points above the table, rotation error at most
   0.1 above, ATE at most 1.3 times, both RPE at most 1.2 times the table (C1); ATE below DF-VO and KPDepth-VO in the table (C2); both evaluators within 1 %, for
   the RPE in degrees within 0.001 (C3).
6. **Image.** Python 3.8, PyTorch 1.13.1 with CUDA 11.6. Two builds failed: `colour-science 0.4.2` needs Python 3.9 (0.4.1 used), and `fastrlock` tried to compile (0.8 has a wheel).
7. **Speed.** The code builds the keypoint network and reads its file again for every frame. `docker/run_jfdvo.py` keeps the first one: 0.8 instead of 1.2 seconds per
   frame, and the trajectory of a 30-frame test is identical to the last digit.
8. **Scored runs**, then tests to find the cause of the rotation error.

## Result

Translation error in %, rotation error in degrees per 100 m, 6DoF alignment. All 1591 and 1201 frames were processed.

| Sequence | | Translation | Rotation | ATE (m) | RPE (m) | RPE (deg) |
|---|---|---|---|---|---|---|
| 09 | seed 4869 | 1.717 | 0.619 | 4.890 | 0.028 | 0.050 |
| | seed 1 | 1.668 | 0.600 | 4.899 | 0.027 | 0.050 |
| | seed 2 | 1.704 | 0.665 | 4.421 | 0.028 | 0.050 |
| | **mean** | 1.696 | **0.628** | 4.737 | 0.028 | 0.050 |
| | authors' table | 1.48 | 0.23 | 4.81 | 0.037 | 0.049 |
| | limit | 1.98 | 0.33 | 6.25 | 0.044 | 0.059 |
| 10 | seed 4869 | 2.537 | 1.053 | 4.397 | 0.022 | 0.052 |
| | seed 1 | 2.631 | 1.096 | 4.533 | 0.022 | 0.053 |
| | seed 2 | 2.634 | 1.109 | 4.516 | 0.022 | 0.053 |
| | **mean** | **2.601** | **1.086** | **4.482** | 0.022 | 0.053 |
| | authors' table | 1.23 | 0.27 | 2.28 | 0.036 | 0.048 |
| | limit | 1.73 | 0.37 | 2.96 | 0.043 | 0.058 |

- **C1 accuracy: fail.** Rotation error in both sequences; also translation error and ATE in sequence 10.
- **C2 ATE below DF-VO and KPDepth-VO: pass on 09** (4.74 m against 11.02 and 6.01), **fail on 10** (4.48 m against 3.37 and 2.34).
- **C3 evaluators: pass.**
- **7DoF alignment** changes little: 1.62 %, 0.628, 4.43 m on 09 and 2.48 %, 1.086, 4.28 m on 10. The scale is right without fitting.
- **RPE in metres** is clearly lower than in the table (0.028 against 0.037, and 0.022 against 0.036). So the table was probably made with other networks or settings than the released ones.
- **`[demo] RESULT: FAIL`**

### Where the rotation error comes from (after the scored runs, not scored)

The error per frame is small (0.05 degrees, as in the table), but its pitch part has a constant sign: on average 0.0065 to 0.0069 degrees per frame on 09 and
0.0083 to 0.0088 on 10. Over sequence 10 this adds up to 10 degrees. The published DF-VO trajectory (Mono-SC) has 0.002.

150 frame pairs of sequence 10 (every eighth frame), same pairs for every variant; standard error of the mean about 0.0025:

| Variant | Mean pitch error (deg per frame) | RPE (deg) |
|---|---|---|
| As scored | 0.0063 | 0.048 |
| Full-size JPG, resized by the loader | 0.0074 | 0.046 |
| Principal point scaled with the half-pixel rule | 0.0064 | 0.048 |
| Colour order BGR for the flow network | 0.0061 | 0.046 |
| Without the keypoints (dense matches only) | 0.0075 | 0.049 |
| Without the keypoints, images 1226x370 | **0.0008** | 0.039 |

Whole sequence 10, seed 4869:

| Variant | Translation | Rotation | ATE (m) | RPE (m) | RPE (deg) |
|---|---|---|---|---|---|
| As scored | 2.537 | 1.053 | 4.397 | 0.022 | 0.052 |
| `align_corners=True` also in the forward-backward check | 2.509 | 1.027 | 4.391 | 0.022 | 0.052 |
| Without the keypoints, images 1226x370 | 1.093 | 0.494 | 2.487 | 0.018 | 0.042 |

- Over the whole sequence 10 the mean pitch error at 1226x370 is 0.0028 degrees per frame, against 0.0087 as scored: much smaller, but not zero as on the 150 pairs.
- So most of the bias comes with the 640x192 images and this flow network, not with the image conversion, the calibration, the colour order or the keypoints.
- In full size, translation error and ATE of sequence 10 are close to the table (1.23 %, 2.28 m); the rotation error is halved but still above the table (0.27) and the limit (0.37).
- 1226x370 is not a setting of the authors: their keypoint code has fixed arrays for 640x192 (`keypoint_sampler.py`, 24x80 cells), so it was tested without keypoints.
- Open question: would the jointly trained flow network of the paper have less bias at 640x192? It is not released, so this cannot be tested.

## How to reproduce

```bash
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/huqingyuan-9952__JFD-VO.git
cd huqingyuan-9952__JFD-VO
docker build -t jfdvo:demo .
mkdir -p data out
# networks, ground truth and images (about 2.6 GB)
docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD/data:/data jfdvo:demo python3 docker/fetch_data.py
# what the networks are
docker run --rm --gpus all --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD/data:/data:ro jfdvo:demo python3 docker/check_models.py
# scored runs, about 100 minutes on an RTX 3090 with 2 CPU cores
docker run --rm --gpus all --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD/data:/data:ro -v $PWD/out:/out jfdvo:demo
# one sequence and one seed: add   -e SEQS=10 -e SEEDS=4869
# forward-backward check with the old default: add   -e RUN_ARGS=--old-grid-sample
```

## Limitations / notes

- **Result.** `partial`: the criterion failed, and the flow network of the paper is not public. This is a test of the released package, not of the paper's jointly trained system.
- **Sequences.** Only 09 and 10 of the 11 in the table.
- **Paper not read.** Only its abstract and the table in the repository. Alignment, training sequences and image size of the table are therefore not confirmed.
- **Versions.** Only PyTorch 1.13, CUDA 11.6 and Python 3.7 are given by the authors. Python 3.8 and all other versions are our choice.
- **Seeds.** The configuration has 4869; 1 and 2 were added. They change little.
- **Data.** The images were already available from our DF-VO replication; the download part of `docker/fetch_data.py` for them is the same code as there and was not run again.
  The parts for the networks, the ground truth and the JPG conversion were run.
- **Diagnostic script.** The tests on 150 pairs and at 1226x370 were made with a separate script that is not among the replication files.
- **Loading the depth file.** It contains NumPy arrays, so `weights_only=True` of PyTorch 1.13 refuses it. Its contents were inspected first; the other two files load with `weights_only=True`.
- **GPU.** An NVIDIA GPU is needed, also to import the code (correlation layer in CUDA). Memory in use was about 2.7 GB. A run took 14 to 20 minutes; the GPU was shared,
  so times are only indicative. Containers ran with `--cpus=2 --memory=24g`.

## Reviewer note (2026-12-28)

- The six scored trajectories and the two whole-sequence tests were evaluated again with separate code: all five measures and the mean pitch errors are equal to the tables above (09: 1.696 %, 0.628, 4.737 m; 10: 2.601 %, 1.086, 4.482 m).
- The table of the authors was read again from the image. The limits follow from it, and `CRITERION.txt` is older than the first run.
- The released flow file and the LiteFlowNet file of DF-VO have the same SHA-256. This says that the released file is the original one. It does not say which file the authors used for the table; that is a question for them.
- The run in full image size is one seed and one sequence, without keypoints.
- `partial` is correct: the criterion failed, only two of 11 sequences were run, and the flow network of the paper is not public.

## Test of this branch

2026-12-28, same type of computer (RTX 3090, 2 CPU cores, 24 GB memory limit).

- **Build** without the Docker cache, from a clean copy whose Dockerfile and scripts equal this branch: 10 minutes, 7.06 GB.
- **`docker/fetch_data.py`**: networks and ground truth of sequence 10 downloaded again, equal to those of the scored runs. The image part, which had not been run in this replication, was
  tested with the first three images of sequence 10: images and `calib.txt` are equal to the files used before. All images were not downloaded again.
- **`docker/check_models.py`**: all keys match, and the flow file is the one of DF-VO.
- **Demo, sequence 10, seed 4869**: 2.537 %, 1.053 degrees per 100 m, ATE 4.397 m, RPE 0.022 m and 0.052 degrees. The trajectory file is identical to the scored one. It ends
  with `[demo] RESULT: FAIL`, as before. Sequence 09 and the other seeds were not repeated.
- **Keypoint network kept in memory by a change in `libs/jfdvo.py`** (built only if it does not exist yet; not part of this branch): on the first 60 frames of sequence 10
  the trajectory file is identical to that of the unchanged code, 0.61 instead of 0.86 seconds per frame. The way of `docker/run_jfdvo.py` also gives the identical file.
- **Published numbers for the same flow file.** The "Reference Model" of DF-VO uses `LiteFlowNet/network-default.pytorch` and 640x192 images, as here, with another depth network and
  without keypoints. Its rotation error is 0.62 (09) and 1.14 (10) degrees per 100 m in Table II of the ICRA 2020 paper, and 0.68 and 1.00 in Table 3 of the 2021 report
  (arXiv 2103.00933). The scored runs here have 0.63 and 1.09. With full-size images DF-VO reports 0.29 and 0.37, and 0.37 and 0.40. So the rotation error found here is
  what this flow network is known to give at this image size.
