"""Load Laya's 4B image reader: one half-precision copy, about 9 GB of memory.

Laya answers questions about pictures with an image reader from its companion library, vegaml.
Going through laya.Agent(vegaml="4b") would first load a full-precision text copy of the model that
pictures never use (31 s and about 16 GB), then a second, image copy. This builds only the image copy,
in bfloat16. It reaches into vegaml's internals, which is why requirements.txt pins both versions.

Once downloaded, it loads with no internet: it looks on this computer first and goes online only when
something is missing.
"""
import json
import logging
import os
import warnings

import torch
from huggingface_hub import constants as hub
from transformers.utils import logging as transformers_logging
from vegaml._common import resolve_device
from vegaml._vision import VegaVision
from vegaml.hub import backbone_hub_id, fetch


# --- Settings -----------------------------------------------------------------

READER = "4b"   # the larger of Laya's two image readers (the default is 0.8b)


# --- Steps --------------------------------------------------------------------

def quiet() -> None:
    """Hide the libraries' notices about optional speed-ups, so the tutorial's output stays readable."""
    transformers_logging.set_verbosity_error()
    logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
    warnings.filterwarnings("ignore")


def build() -> VegaVision:
    """Load the reader from Hugging Face's cache, downloading what is missing unless offline."""
    folder = fetch(READER)  # Laya's trained layers for this reader, from Hugging Face's cache
    with open(os.path.join(folder, "vega_config.json"), encoding="utf-8") as config:
        backbone = backbone_hub_id(json.load(config)["backbone_name"])  # the model they sit on
    return VegaVision(folder, backbone=backbone, device=str(resolve_device()),
                      dtype=torch.bfloat16)


# --- Run ----------------------------------------------------------------------

def load_reader() -> VegaVision:
    """Laya's 4B image reader, ready to answer; downloads it the first time (about 17 GB)."""
    quiet()
    print("Loading Laya 4B")
    if not hub.HF_HUB_OFFLINE:   # unless offline mode is already on, try it first
        hub.HF_HUB_OFFLINE = True    # look only on this computer: no waiting on the internet
        try:
            return build()
        except OSError:              # some of it is not downloaded yet
            hub.HF_HUB_OFFLINE = False
            print("Downloading Laya 4B (about 17 GB, only the first time)...")
    return build()
