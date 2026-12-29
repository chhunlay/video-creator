"""Thin wrappers around ffprobe / ffmpeg."""
import json
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

from .errors import PackError

FPS = 30
SILENT_LUFS = -70.0             # what ebur128 reports when nothing is loud enough to measure
STILL_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def need(tool):
    if not shutil.which(tool):
        raise PackError(f"{tool} is not installed (brew install {'whisper-cpp' if tool == 'whisper-cli' else tool}).")


def run(cmd):
    """Run a command quietly; raise PackError with ffmpeg's last line on failure."""
    need(cmd[0])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        last = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["unknown error"]
        raise PackError(f"{Path(cmd[0]).name} failed: {last[0]}")
    return r.stdout


@lru_cache(maxsize=None)
def probe(path):
    """
    Reads the facts the XML must state exactly about one media file.

    Stills get frames=None (Premiere stretches them to any length).

    Parameters:
    path (str | Path): The media file.

    Returns:
    dict: frames, width, height, samplerate, channels, has_audio, has_video.
    """
    path = Path(path)
    if not path.exists():
        raise PackError(f"Missing file: {path.name}")
    if path.suffix.lower() in STILL_EXT:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
        return dict(frames=None, width=w, height=h, samplerate=None, channels=None,
                    has_audio=False, has_video=True)
    out = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))
    v = next((s for s in out["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in out["streams"] if s["codec_type"] == "audio"), None)
    dur = float(out["format"].get("duration", 0))
    return dict(
        frames=int(round(dur * FPS)),
        width=int(v["width"]) if v else None,
        height=int(v["height"]) if v else None,
        samplerate=int(a["sample_rate"]) if a else None,
        channels=int(a["channels"]) if a else None,
        has_audio=a is not None,
        has_video=v is not None,
    )


def loudness(path, seconds=None):
    """
    How loud an audio file is (EBU R128).

    Parameters:
    path (str | Path): The audio file.
    seconds (float): Only listen to the first part.

    Returns:
    tuple[float, float] | None: Loudness in LUFS and true peak in dB, or None when the file is silent.
    """
    need("ffmpeg")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *(["-t", f"{seconds:.3f}"] if seconds else []), "-i", str(path), "-map", "0:a:0", "-af",
                        "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True)
    level = re.search(r"\bI:\s+(-?[\d.]+|-inf) LUFS", r.stderr)
    peak = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r.stderr)
    if r.returncode or not level or not peak:
        raise PackError(f"Could not measure the loudness of {Path(path).name}.")
    lufs, top = float(level.group(1)), float(peak.group(1))
    return None if lufs <= SILENT_LUFS or top == float("-inf") else (lufs, top)


def tag(path, key):
    """A metadata tag (e.g. "artist") from an audio file, or None."""
    out = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "json", str(path)]))
    tags = {k.lower(): v for k, v in out.get("format", {}).get("tags", {}).items()}
    return tags.get(key) or None
