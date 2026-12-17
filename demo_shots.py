"""Split a movie into shots and save a thumbnail of each, beside the movie.

In: a movie file.
Out: <movie file name>-shots/ beside the movie, holding shots.json and thumbs/0001.jpg ...
That folder is emptied at the start of each run, so it only ever holds the latest split.

Usage:  python demo_shots.py movies/film.mp4     (writes movies/film.mp4-shots/)
"""
import shutil
import sys
from pathlib import Path

from lib.shots import split


# --- Run ----------------------------------------------------------------------

def main() -> None:
    # 1. Read the argument and pick the folder beside the movie
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python demo_shots.py MOVIE")
    movie = Path(sys.argv[1])
    if not movie.is_file():
        raise SystemExit(f"No such file: {movie}")
    folder = movie.parent / f"{movie.name}-shots"
    shutil.rmtree(folder, ignore_errors=True)

    # 2. Find the shots and save their thumbnails and shots.json
    found = split(movie, folder)
    print(f"{len(found['shots'])} shots saved to {folder}")


if __name__ == "__main__":
    main()
