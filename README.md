# Introduction

This repository contains a Python implementation of the JFD-VO system (Joint Depth-Flow Visual Odometry). It is based on the system described in **"Monocular Visual Odometry via Diffusion-Based Joint Learning of Optical Flow and Depth"**.


This repo includes
1. visual odometry system JFD-VO;
2. evaluation scripts for JFD-VO; 
3. visualize JFD-VO results;
4. How to run JFD-VO on self-collected dataset


### Contents
1. [Requirements](#1-requirements)
2. [Download KITTI dataset](#2-download-kitti-dataset)
3. [Download models](#3-download-models)
4. [Run JFD-VO on kitti odometry dataset](#4-run-jfd-vo-on-kitti-odometry-dataset)
5. [Result evaluation](#5-result-evaluation)
6. [Run JFD-VO on self-collected dataset](#6-run-jfd-vo-on-self-collected-dataset)


### 1. Requirements

This code was tested with Python 3.7, CUDA 11.6, Ubuntu 20.04, and [PyTorch-1.13](https://pytorch.org/).


```
conda create -n jfd_vo python=3.7
conda activate jfd_vo
```

### 2. Download KITTI dataset

We use the [KITTI Odometry Dataset](http://www.cvlibs.net/datasets/kitti/eval_odometry.php) for testing. After downloading the dataset, please convert the PNG images to JPEG using the command below. Note that this will also delete the original PNG files.
```
find kitti_data/ -name '*.png' | parallel 'convert -quality 92 -sampling-factor 2x2,1x1,1x1 {.}.png {.}.jpg && rm {}'
```

and then resize to 640×192.

### 3. Download models

You can download the depth, optical flow, and keypoint networks from [here](https://www.dropbox.com/scl/fo/8xo2xsb3gv6o5ysm6c3gn/AMfeHtUQB6FeVjTvZozmdNQ?rlkey=mb8s9jxe64vphmr4tztdkjkp5&st=4jwuh3lp&dl=0), and save them in the models/ folder.



### 4. Run JFD-VO on KITTI odometry dataset

```
python apis/run.py -d options/examples/default_configuration.yml  
```

Results are stored in the directory defined by configuration file.
See `options/examples/default_configuration.yml`  for a reference configuration.


### 5. Result evaluation

The evaluation can be performed by executing the command shown below:

```
python tools/evaluation/odometry/eval_odom.py --result result/tmp/0 --align 6dof
```
Alternatively, trajectory evaluation can also be performed using [evo](https://github.com/MichaelGrupp/evo).


<div align="center">
  <img src='docs/Results.png' width="80%">
  <p><b>Comparison results</b></p>

  <img src='docs/00.png' width="80%">
  <p><b>Sequence 00</b></p>

  <img src='docs/02.png' width="80%">
  <p><b>Sequence 02</b></p>

  <img src='docs/05.png' width="80%">
  <p><b>Sequence 05</b></p>

  <img src='docs/07.png' width="80%">
  <p><b>Sequence 07</b></p>

  <img src='docs/09.png' width="80%">
  <p><b>Sequence 09</b></p>

  <img src='docs/10.png' width="80%">
  <p><b>Sequence 10</b></p>

</div>






### 6. Run JFD-VO on self-collected dataset

To prepare your own dataset, the following steps are required:

1. Convert the images from PNG to JPEG format, and resize them to the target resolution.
2. Modify the camera intrinsic matrix accordingly to match the resized images. For convenience, you can directly replace the `calib.txt` files in the KITTI dataset with your updated calibration parameters.
3. Update the configuration `.yml` file to reflect the paths and parameters of the new dataset.
4. After completing the above steps, you can run the system with your own data.





### For Blind Review: Note on Third-Party Code
To ensure the reproducibility of our results and for the convenience of the reviewers, this submission includes the source code of several open-source libraries that our work depends on. 

#### Important:

All copyright and license information within these third-party directories remains intact and unmodified. The inclusion of this code does not imply that we are the authors.

These libraries are used under their respective original open-source licenses (e.g., MIT, Apache 2.0). 

The purpose of including this code is solely to facilitate the blind review process by providing a complete and immediately executable environment.


### Note on Self-collected Dataset (For Blind Review)
As stated in the abstract, we have collected a custom dataset to evaluate the proposed method in diverse real-world scenarios. In strict adherence to double-blind review policies, which prohibit any information that may reveal author identity, the custom dataset is not included in this submission.

The dataset will be made publicly available upon acceptance of the paper. The complete dataset, along with detailed documentation and download links, will be hosted on our GitHub repository.

We appreciate your understanding and can provide the dataset to reviewers upon request through the AC/SPC for verification purposes.
