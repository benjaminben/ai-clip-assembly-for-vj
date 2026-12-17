"""Ask a model whether one image meets a condition, and print its answer.

In: a model (jev or laya), a prompt file holding the condition (prompts/*.json), and a JPEG image.
Out: the model's answers, printed as JSON.

Usage:  python demo_ask.py --model laya --condition prompts/hands.json movies/film.mp4-shots/thumbs/0001.jpg
"""
import argparse
import json
from pathlib import Path

from lib.ask import MODELS, ask, read_prompt


# --- Run ----------------------------------------------------------------------

def main() -> None:
    # 1. Read the arguments
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument("--model", required=True, choices=MODELS, help="which model to ask")
    args.add_argument("--condition", required=True, type=Path, help="a prompt file, e.g. prompts/hands.json")
    args.add_argument("image", type=Path, help="a JPEG image, e.g. a shot thumbnail")
    args = args.parse_args()

    # 2. Ask the model and print its answers
    answers = ask(read_prompt(args.condition), args.image.read_bytes(), args.model)
    print(json.dumps(answers, indent=1))


if __name__ == "__main__":
    main()
