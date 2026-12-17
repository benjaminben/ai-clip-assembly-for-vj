"""Ask a model about every shot in a shots folder, and cut a clip of each shot that meets the condition.

In: a model (jev or laya), a yes/no condition (a noul prompt such as prompts/hands.json), and a shots
folder made by demo_shots.py (shots.json names the movie the shots came from).
Out: <movie file name>-clips/<condition>/<model>/clips/0002.mp4 ... beside the movie, one clip per
shot that meets the condition, named by shot number so they stay in movie order.
<condition>/<model>/ is emptied at the start of each run; other conditions and models are kept.

Usage:  python demo_clips.py --model laya --condition prompts/hands.json movies/film.mp4-shots
"""
import argparse
import json
import shutil
from pathlib import Path

from lib.answer import describe, folder_for
from lib.ask import MODELS, ask, read_prompt
from lib.clips import cut
from lib.frame import frame_seconds


# --- Run ----------------------------------------------------------------------

def main() -> None:
    # 1. Read the arguments and the shot list
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument("--model", required=True, choices=MODELS, help="which model to ask")
    args.add_argument("--condition", required=True, type=Path, help="a prompt file, e.g. prompts/hands.json")
    args.add_argument("shots", type=Path, help="a shots folder made by demo_shots.py")
    args = args.parse_args()
    found = json.loads((args.shots / "shots.json").read_text())
    movie, prompt = Path(found["movie"]), read_prompt(args.condition)
    if len(prompt) != 1:
        raise SystemExit("The condition must hold exactly one question")
    question = next(iter(prompt))

    # 2. Pick the clips folder beside the movie, and start it clean
    out = movie.parent / f"{movie.name}-clips" / args.condition.stem / args.model
    shutil.rmtree(out, ignore_errors=True)
    clips = out / "clips"
    clips.mkdir(parents=True)

    # 3. Ask about each shot's thumbnail; cut the shots that meet the condition
    kept, frame = 0, frame_seconds(movie)
    for shot in found["shots"]:
        answer = ask(prompt, (args.shots / shot["thumb"]).read_bytes(), args.model)[question]
        keep = folder_for(question, answer) is not None
        print(f"{shot['id']}: {describe(answer)}{'  -> clip' if keep else ''}")
        if keep:
            cut(movie, shot["start"], shot["end"], frame, clips / f"{shot['id']}.mp4")
            kept += 1
    print(f"{kept} of {len(found['shots'])} shots met the condition: {clips}")


if __name__ == "__main__":
    main()
