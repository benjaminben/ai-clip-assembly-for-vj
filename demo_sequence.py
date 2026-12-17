"""Lay a folder of clips end to end in a sequence that Premiere Pro or FilmCraft can import.

In: a folder of clips; --shuffle puts them in a random order instead of by name.
Out: <folder>/<folder name>.xml, a Final Cut Pro 7 XML sequence (File > Import in either editor).
The sequence points at the clips where they are, so keep the XML and the clips together.

Usage:  python demo_sequence.py movies/film.mp4-clips/hands/laya/clips
        python demo_sequence.py --shuffle movies/film.mp4-clips/hands/laya/clips
"""
import argparse
import json
import random
import subprocess
from pathlib import Path

from lib.xmeml import to_xml


# --- Settings -----------------------------------------------------------------

VIDEO = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm"}   # file types counted as clips


# --- Steps --------------------------------------------------------------------

def find_clips(folder: Path) -> list[Path]:
    """Every video directly inside the folder, by name."""
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in VIDEO)


def describe(clip: Path) -> dict:
    """What the sequence needs to know about a clip: its length, frame rate, size and sound."""
    found = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                            str(clip)], capture_output=True, text=True, check=True)
    info = json.loads(found.stdout)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    sound = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    top, bottom = (int(n) for n in video["r_frame_rate"].split("/"))
    ntsc = bottom == 1001   # 24000/1001 is 23.976, which editors call 24 with ntsc on
    fps = top / bottom
    frames = int(video.get("nb_frames") or round(float(info["format"]["duration"]) * fps))
    return {"path": clip, "frames": frames, "timebase": round(fps), "ntsc": ntsc,
            "width": video["width"], "height": video["height"],
            "channels": min(sound["channels"], 2) if sound else 0,
            "sample_rate": int(sound["sample_rate"]) if sound else 48000}


# --- Run ----------------------------------------------------------------------

def main() -> None:
    # 1. Read the arguments
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument("folder", type=Path, help="a folder of clips")
    args.add_argument("--shuffle", action="store_true", help="random order instead of by name")
    args = args.parse_args()

    # 2. Find the clips and put them in order
    clips = find_clips(args.folder)
    if not clips:
        raise SystemExit(f"No clips in {args.folder}")
    if args.shuffle:
        random.shuffle(clips)

    # 3. Read each clip's details; the sequence needs one frame rate
    described = [describe(clip) for clip in clips]
    if len({(c["timebase"], c["ntsc"]) for c in described}) > 1:
        raise SystemExit("The clips have different frame rates: a sequence needs one")

    # 4. Write the sequence
    name = args.folder.resolve().name
    out = args.folder / f"{name}.xml"
    out.write_text(to_xml(name, described), encoding="utf-8")
    print(f"{len(clips)} clips, in {'random' if args.shuffle else 'name'} order: {out}")


if __name__ == "__main__":
    main()
