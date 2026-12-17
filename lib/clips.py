"""Cut shots out of a movie, and join clips into one video, using ffmpeg.

cut:  a movie, a shot's first and last frame times in seconds, one frame's length, and an output
      path -> one clip file.
join: a list of clip files cut by `cut`, and an output path -> one video playing them in order.
Every clip is encoded the same way (H.264 video, AAC stereo audio), so `join` can copy them
end to end without encoding them again.
"""
import subprocess
import tempfile
from pathlib import Path


# --- Settings -----------------------------------------------------------------

# Every clip gets the same encoding, so join() can copy them end to end
ENCODE = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
          "-c:a", "aac", "-ar", "48000", "-ac", "2"]


# --- Steps --------------------------------------------------------------------

def cut(movie: Path, start: float, end: float, frame: float, out: Path) -> None:
    """Save the frames from `start` through `end` (both kept) as their own clip, with its sound.

    `frame` is one frame's length in seconds. Counting whole frames, rather than cutting at a
    rounded time, keeps a rounding error from letting the next shot's first frame in.
    """
    frames = round((end - start) / frame) + 1   # +1: both the first and the last frame count
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-i", str(movie),
                    "-t", f"{frames * frame:.3f}", "-frames:v", str(frames),
                    "-map", "0:v:0", "-map", "0:a:0?", *ENCODE, str(out)], check=True)


def join(clips: list[Path], out: Path) -> None:
    """Play the clips one after another in a single video."""
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as listing:
        for clip in clips:  # ffmpeg's list format: a ' inside a path is written '\''
            listing.write("file '" + str(clip.resolve()).replace("'", "'\\''") + "'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", listing.name, "-c", "copy", str(out)], check=True)
    Path(listing.name).unlink()
