"""Split a movie into shots, sort the shots with a model, and cut an edit for each answer.

In: a prompt with one question (prompts/*.json), a model (jev or laya), a movie file, and an output folder.
Out, in the output folder:
  shots.json and thumbs/        the shots (made once, then reused by the next run)
  sorted/<prompt>/<model>/answers.json   the model's answer for every shot
  sorted/<prompt>/<model>/<answer>/      each shot as its own clip, plus edit.mp4 joining them in order
Shots answered "neither", or "no" to a yes/no (noul) question, are left out; a "yes" goes in a
folder named after the question. sorted/<prompt>/<model>/ is emptied at the start of each run.

Usage:  python extract_sort.py prompts/emotion.json laya movie.mp4 out/movie
"""
import json
import shutil
import sys
import time
from pathlib import Path

from lib.answer import folder_for
from lib.ask import ask, read_prompt
from lib.clips import cut, join
from lib.frame import frame_seconds
from lib.shots import split


# --- Steps --------------------------------------------------------------------

def shot_list(movie: Path, folder: Path) -> list[dict]:
    """The saved shots if this movie was split before, else split it now."""
    saved = folder / "shots.json"
    if saved.exists():
        print(f"Reusing {saved}")
        return json.loads(saved.read_text())["shots"]
    return split(movie, folder)["shots"]


def ask_all(shots: list[dict], folder: Path, prompt: dict, question: str, model: str) -> dict:
    """The model's answer for every shot, from its thumbnail, by shot id."""
    started, answers = time.time(), {}
    for n, shot in enumerate(shots, 1):
        answers[shot["id"]] = ask(prompt, (folder / shot["thumb"]).read_bytes(), model)[question]
        print(f"\rAsked {model} about {n} of {len(shots)} shots", end="", flush=True)
    print(f" ({time.time() - started:.0f} s)")
    return answers


def group(shots: list[dict], answers: dict, question: str) -> dict:
    """The shots under each answer's folder, in movie order, leaving out the skipped ones."""
    groups = {}
    for shot in shots:
        folder = folder_for(question, answers[shot["id"]])
        if folder is not None:
            groups.setdefault(folder, []).append(shot)
    return groups


def cut_edit(movie: Path, shots: list[dict], folder: Path) -> None:
    """Cut each shot into its own clip in `folder`, then join them all into edit.mp4."""
    frame, clips = frame_seconds(movie), []
    for shot in shots:
        clip = folder / f"{shot['id']}.mp4"
        cut(movie, shot["start"], shot["end"], frame, clip)
        clips.append(clip)
    join(clips, folder / "edit.mp4")
    print(f"{folder.name}: {len(clips)} clips and edit.mp4")


# --- Run ----------------------------------------------------------------------

def main() -> None:
    # 1. Read the arguments
    if len(sys.argv) != 5:
        raise SystemExit("Usage: python extract_sort.py PROMPT.json jev|laya MOVIE OUT_FOLDER")
    prompt, model = read_prompt(sys.argv[1]), sys.argv[2]
    movie, folder = Path(sys.argv[3]), Path(sys.argv[4])
    if len(prompt) != 1:
        raise SystemExit("The prompt must hold exactly one question: its answer names the folder")
    question = next(iter(prompt))
    out = folder / "sorted" / Path(sys.argv[1]).stem / model
    shutil.rmtree(out, ignore_errors=True)   # start clean: no clips left over from the last run
    out.mkdir(parents=True)

    # 2. Split the movie into shots (or reuse the last split)
    shots = shot_list(movie, folder)

    # 3. Ask the model about every shot, and save the answers
    answers = ask_all(shots, folder, prompt, question, model)
    (out / "answers.json").write_text(json.dumps(answers, indent=1))

    # 4. Cut one folder of clips and one edit per answer
    for folder_name, members in group(shots, answers, question).items():
        cut_edit(movie, members, out / folder_name)


if __name__ == "__main__":
    main()
