"""Ask Laya, the open-source model, about one JPEG image, on this computer.

In: a prompt (the questions, as in prompts/*.json) and the image's JPEG bytes.
Out: answers in Jev's shape, e.g. {"emotion": {"type": "choice", "choice": "joy", "confidence": 0.8,
"probabilities": {...}}} or {"hands": {"type": "noul", "noul": 0.93}}, so the rest of the tutorial
treats both models the same way.

The model loads once per run (about 50 s, plus the download the first time).
"""
import io

from laya.confidence import jev_confidence
from PIL import Image

from lib.laya.load import load_reader

_reader = None   # loaded on the first question, then kept


# --- Steps --------------------------------------------------------------------

def reader():
    """The loaded model, kept for the rest of the run."""
    global _reader
    if _reader is None:
        _reader = load_reader()
    return _reader


def to_laya(prompt: dict) -> dict:
    """The prompt with Jev's yes/no type, "noul", renamed to the reader's name for it, "boolean"."""
    return {name: {**q, "type": "boolean" if q["type"] == "noul" else q["type"]}
            for name, q in prompt.items()}


def to_jev(kind: str, answer: dict) -> dict:
    """One of Laya's answers in Jev's shape.

    A yes/no answer becomes Jev's {"type": "noul", "noul": how likely yes is}, which has no confidence.
    For a choice, Laya's own `confidence` uses a different formula from Jev's; jev_confidence is
    Jev's formula applied to Laya's probabilities, so a confidence means the same thing from either
    model.
    """
    if kind == "noul":
        return {"type": "noul", "noul": round(answer["boolean"], 4)}
    jev = {"type": kind, "choice": answer["choice"], "probabilities": answer["probs"]}
    return {**jev, "confidence": jev_confidence(jev)}


def ask(prompt: dict, jpeg: bytes) -> dict:
    """Ask Laya the prompt's questions about one image; answers in Jev's shape."""
    image = Image.open(io.BytesIO(jpeg)).convert("RGB")
    out = reader().decide_image(image, to_laya(prompt))
    return {name: to_jev(prompt[name]["type"], answer) for name, answer in out["answers"].items()}
