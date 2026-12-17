"""Split a movie into shots with ffmpeg's scene detection, and save a thumbnail of each.

In: a movie file and an output folder.
Out: <folder>/shots.json, {"movie": path, "shots": [{"id", "start", "end", "thumb"}]} with times in
seconds (start is the shot's first frame, end its last), and <folder>/thumbs/0001.jpg ..., the
middle frame of each shot.

On its own:  python -m lib.shots movie.mp4 out/movie
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from lib.frame import duration, frame_at, frame_seconds


# --- Settings -----------------------------------------------------------------

SCENE_CHANGE = 0.2   # 0 to 1: how different two frames must be to count as a cut (0.3 missed real cuts)
MIN_SECONDS = 1.0    # shorter shots are dropped: too short to use in an edit


# --- Steps --------------------------------------------------------------------

def find_cuts(movie: Path) -> list[float]:
    """The times, in seconds, where ffmpeg sees a cut. Reads the whole movie (a few minutes)."""
    # Small frames compare faster and find the same cuts. showinfo prints each chosen frame's time.
    detect = f"scale=320:-2,select='gt(scene,{SCENE_CHANGE})',showinfo"
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(movie), "-an", "-vf", detect,
                          "-f", "null", "-"], capture_output=True, text=True, check=True)
    return [float(t) for t in re.findall(r"pts_time:([\d.]+)", out.stderr)]


def to_shots(cuts: list[float], length: float, frame: float) -> list[dict]:
    """Shots between consecutive cuts, numbered, without the ones under MIN_SECONDS.

    A cut's time is the first frame of the next shot, so a shot ends one frame earlier.
    `frame` is one frame's length in seconds.
    """
    edges = [0.0] + cuts + [length]
    shots = []
    for start, next_start in zip(edges, edges[1:]):
        if next_start - start >= MIN_SECONDS:
            shot_id = f"{len(shots) + 1:04d}"
            shots.append({"id": shot_id, "start": round(start, 3),
                          "end": round(next_start - frame, 3),
                          "thumb": f"thumbs/{shot_id}.jpg"})
    return shots


def save_thumbs(movie: Path, shots: list[dict], folder: Path) -> None:
    """Save the middle frame of each shot to its thumb path inside `folder`."""
    (folder / "thumbs").mkdir(parents=True, exist_ok=True)
    for n, shot in enumerate(shots, 1):
        middle = (shot["start"] + shot["end"]) / 2
        (folder / shot["thumb"]).write_bytes(frame_at(movie, middle))
        print(f"\rThumbnails: {n} of {len(shots)}", end="", flush=True)
    print()


# --- Run ----------------------------------------------------------------------

def split(movie: Path, folder: Path) -> dict:
    """Find the shots, save their thumbnails and shots.json; return the shot list."""
    # 1. Find the cuts and turn them into shots
    print(f"Finding shots in {movie.name}...")
    shots = to_shots(find_cuts(movie), duration(movie), frame_seconds(movie))

    # 2. Save a thumbnail of each shot
    save_thumbs(movie, shots, folder)

    # 3. Save the shot list
    found = {"movie": str(movie.resolve()), "shots": shots}
    (folder / "shots.json").write_text(json.dumps(found, indent=1))
    return found


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python -m lib.shots MOVIE OUT_FOLDER")
    found = split(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"{len(found['shots'])} shots saved to {sys.argv[2]}/shots.json")


if __name__ == "__main__":
    main()
