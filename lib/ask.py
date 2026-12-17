"""Ask a model (jev or laya) a prompt's questions about one image.

In: a prompt (prompts/*.json), the image's JPEG bytes, and a model name.
Out: the answers, in the same shape for both models.

On its own:  python -m lib.ask prompts/emotion.json frame.jpg laya
"""
import json
import sys
import time
from pathlib import Path


# --- Settings -----------------------------------------------------------------

MODELS = ("jev", "laya")


# --- Steps --------------------------------------------------------------------

def ask(prompt: dict, jpeg: bytes, model: str) -> dict:
    """The model's answers to the prompt's questions about the image."""
    if model == "jev":
        from lib import jev
        return jev.ask(prompt, jpeg)
    if model == "laya":
        from lib.laya import agent  # imported only when asked: loading Laya takes a while
        return agent.ask(prompt, jpeg)
    raise SystemExit(f"Model must be one of {', '.join(MODELS)}, not {model!r}")


def read_prompt(path: Path) -> dict:
    """A prompt file: one or more questions, in the format both models read."""
    return json.loads(Path(path).read_text())


# --- Run ----------------------------------------------------------------------

def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python -m lib.ask PROMPT.json IMAGE.jpg jev|laya")
    prompt, image, model = read_prompt(sys.argv[1]), Path(sys.argv[2]).read_bytes(), sys.argv[3]
    if model == "laya":
        ask(prompt, image, model)  # the first answer includes loading the model; don't time it
    started = time.time()
    answers = ask(prompt, image, model)
    print(json.dumps(answers, indent=1))
    print(f"{model}: {time.time() - started:.2f} s")


if __name__ == "__main__":
    main()
