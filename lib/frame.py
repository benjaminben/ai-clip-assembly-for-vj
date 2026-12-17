"""Grab one frame from a video as JPEG bytes, using ffmpeg.

In: a video file and a time in seconds (default: the middle of the video).
Out: the frame's JPEG bytes, at most 280 pixels tall: Jev's minimum, the size both models were
tested at, and more than twice as fast for Laya as 540.

On its own:  python -m lib.frame clip.mp4 frame.jpg
"""
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Optional


# --- Settings -----------------------------------------------------------------

MAX_HEIGHT = 280   # pixels


# --- Steps --------------------------------------------------------------------

def duration(video: Path) -> float:
    """The video's length in seconds."""
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def frame_seconds(video: Path) -> float:
    """How long one frame of the video lasts, in seconds."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                          "-show_entries", "stream=r_frame_rate",
                          "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
                         capture_output=True, text=True, check=True)
    return float(1 / Fraction(out.stdout.strip()))   # "30000/1001" -> 0.0334 s


def frame_at(video: Path, seconds: Optional[float] = None) -> bytes:
    """The frame at `seconds` (the middle when not given), as JPEG bytes."""
    if seconds is None:
        seconds = duration(video) / 2
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{seconds:.3f}", "-i", str(video),
                          "-frames:v", "1", "-vf", f"scale=-2:'min({MAX_HEIGHT},ih)'",
                          "-q:v", "3", "-f", "image2pipe", "-vcodec", "mjpeg", "-"],
                         capture_output=True, check=True)
    return out.stdout


# --- Run ----------------------------------------------------------------------

def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python -m lib.frame VIDEO OUT.jpg")
    Path(sys.argv[2]).write_bytes(frame_at(Path(sys.argv[1])))
    print(f"Saved the middle frame to {sys.argv[2]}")


if __name__ == "__main__":
    main()
