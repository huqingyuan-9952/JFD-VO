# JFD-VO (ICRA 2026, "Monocular Visual Odometry via Diffusion-Based Joint Learning of Optical Flow and Depth"):
# inference on KITTI odometry 09 and 10 with the networks linked in the README.
#
# Build (from the repository root):
#   docker build -t jfdvo:demo .
#
# Fetch once, about 2.6 GB: the networks (Dropbox), ground truth, and the left colour images of KITTI raw
# drives 0033 and 0034, which are odometry sequences 09 and 10 (public server, CC BY-NC-SA 3.0):
#   mkdir -p data out
#   docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD/data:/data jfdvo:demo python3 docker/fetch_data.py
#
# Demo (NVIDIA GPU needed): both sequences, three seeds, compared with docs/Results.png:
#   docker run --rm --gpus all --user $(id -u):$(id -g) -e HOME=/tmp -v $PWD/data:/data:ro -v $PWD/out:/out jfdvo:demo
#   options: -e SEQS="10" -e SEEDS="4869" -e EVAL_ONLY=1 -e RUN_ARGS=--old-grid-sample   (see docker/run_jfdvo.py)
FROM nvidia/cuda:11.6.2-runtime-ubuntu20.04

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 PYTHONUNBUFFERED=1 MPLBACKEND=Agg PYTHONWARNINGS=ignore TORCH_HOME=/opt/torch
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3 python3-pip python3-setuptools ca-certificates imagemagick curl \
        libglib2.0-0 libsm6 libxext6 libxrender1 libgl1 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --no-cache-dir pip==23.3.1 \
    && python3 -m pip install --no-cache-dir torch==1.13.1+cu116 torchvision==0.14.1+cu116 \
        --extra-index-url https://download.pytorch.org/whl/cu116
# The repository gives no versions besides PyTorch 1.13; these are of the same time (np.int needs NumPy < 1.24).
RUN python3 -m pip install --no-cache-dir \
        cupy-cuda11x==11.6.0 fastrlock==0.8 numpy==1.21.6 scipy==1.7.3 scikit-learn==1.0.2 opencv-python==4.6.0.66 \
        matplotlib==3.5.3 pillow==9.5.0 PyYAML==6.0.1 easydict==1.10 tqdm==4.66.1 termcolor==2.3.0 \
        colour-demosaicing==0.2.1 colour-science==0.4.1

# KeypointResnet() starts from the ImageNet weights of torchvision before it loads its own.
RUN mkdir -p /opt/torch/hub/checkpoints \
    && curl -sSL --fail --retry 5 -o /opt/torch/hub/checkpoints/resnet18-f37072fd.pth \
        https://download.pytorch.org/models/resnet18-f37072fd.pth

WORKDIR /opt/jfdvo
COPY apis apis
COPY libs libs
COPY options options
COPY tools tools
COPY docker docker

RUN useradd -m -u 1000 jfdvo && mkdir -p /data /out && chown jfdvo /data /out
USER jfdvo
CMD ["python3", "docker/run_demo.py"]
