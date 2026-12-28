"""Load the three released networks strictly and say what they are."""
import argparse
import hashlib
import os
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from libs.deep_models.depth.monodepth2.depth_decoder import DepthDecoder  # noqa: E402
from libs.deep_models.depth.monodepth2.resnet_encoder import ResnetEncoder  # noqa: E402
from libs.deep_models.flow.lite_flow_net.lite_flow_net import LiteFlowNet  # noqa: E402
from libs.deep_models.keypoint_resnet import KeypointResnet  # noqa: E402

DFVO_FLOW = "801de3f3f7df8dc0c5935e91f84852ebd3481ab60d89f175027a5321eebd95dc"


def main():
    """Command line entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="?", default="/data/models")
    folder = parser.parse_args().models

    path = os.path.join(folder, "depth/depth_model")
    # weights_only=True of PyTorch 1.13 cannot read the plain floats stored beside the weights. The file was
    # inspected with pickletools: it names only OrderedDict, NumPy arrays and the tensor functions of PyTorch.
    checkpoint = torch.load(path, map_location="cpu")
    print("depth: entries", {k: v if isinstance(v, (int, float, str)) else type(v).__name__
                             for k, v in checkpoint.items()})
    encoder = ResnetEncoder(18, False)
    decoder = DepthDecoder(num_ch_enc=encoder.num_ch_enc, scales=range(4))
    model = torch.nn.DataParallel(torch.nn.Sequential(encoder, decoder))
    print("depth:", model.load_state_dict(checkpoint["model"], strict=True))

    path = os.path.join(folder, "optical_flow/network-default.pytorch")
    print("flow:", LiteFlowNet().load_state_dict(torch.load(path, map_location="cpu", weights_only=True), strict=True))
    with open(path, "rb") as source:
        same = hashlib.sha256(source.read()).hexdigest() == DFVO_FLOW
    print("flow: same file as LiteFlowNet/network-default.pytorch of DF-VO (ICRA 2020):", same)

    path = os.path.join(folder, "keypoint/keypoint_resnet.ckpt")
    state = torch.load(path, map_location="cpu", weights_only=True)
    print("keypoint:", KeypointResnet().load_state_dict(state, strict=True))


if __name__ == "__main__":
    main()
