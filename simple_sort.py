"""Sort clips into folders by what a model sees in them.

In: a prompt with one question (prompts/*.json), a model (jev or laya), and a clip or a folder of clips.
Out: each clip copied to sorted/<prompt>/<model>/<answer>/ beside the clips, plus answers.json there.
Clips answered "neither", or "no" to a yes/no (noul) question, are left out; a "yes" goes in a
folder named after the question. The originals stay where they are; that one results
folder is emptied at the start of each run, so it only ever holds the latest run.

Usage:  python simple_sort.py prompts/landscape.json jev my_clips/
"""
import json
import shutil
import sys
import time
from pathlib import Path

from lib.answer import describe, folder_for
from lib.ask import ask, read_prompt
from lib.frame import frame_at


# --- Settings -----------------------------------------------------------------

VIDEO = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm"}   # file types counted as clips


# --- Steps --------------------------------------------------------------------

def find_clips(path: Path) -> list[Path]:
    """The clip itself, or every video directly inside the folder."""
    if path.is_file():
        return [path]
    return sorted(p for p in path.iterdir() if p.suffix.lower() in VIDEO)


def judge(clip: Path, prompt: dict, question: str, model: str) -> dict:
    """Ask the model about the clip's middle frame; print and return its answer."""
    started = time.time()
    answer = ask(prompt, frame_at(clip), model)[question]
    print(f"{clip.name}: {describe(answer)}, {time.time() - started:.1f} s")
    return answer


def file_clip(clip: Path, folder: str | None, out: Path) -> None:
    """Copy the clip into its answer's folder; None leaves it out."""
    if folder is None:
        return
    (out / folder).mkdir(parents=True, exist_ok=True)
    shutil.copy2(clip, out / folder / clip.name)


# --- Run ----------------------------------------------------------------------

def main() -> None:
    # 1. Read the arguments
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python simple_sort.py PROMPT.json jev|laya CLIP_OR_FOLDER")
    prompt, model, path = read_prompt(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    if len(prompt) != 1:
        raise SystemExit("The prompt must hold exactly one question: its answer names the folder")
    question = next(iter(prompt))
    out = (path.parent if path.is_file() else path) / "sorted" / Path(sys.argv[1]).stem / model
    shutil.rmtree(out, ignore_errors=True)   # start clean: no copies left over from the last run

    # 2. Ask the model about each clip and copy it into its answer's folder
    clips = find_clips(path)
    answers = {}
    for clip in clips:
        answers[clip.name] = judge(clip, prompt, question, model)
        file_clip(clip, folder_for(question, answers[clip.name]), out)

    # 3. Save every answer, to compare models later
    out.mkdir(parents=True, exist_ok=True)
    (out / "answers.json").write_text(json.dumps(answers, indent=1))
    print(f"Sorted {len(clips)} clips into {out}")


if __name__ == "__main__":
    main()
