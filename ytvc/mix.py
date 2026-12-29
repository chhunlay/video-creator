"""Listens to the finished timeline before Premiere does: no distortion, and music that can be heard but stays under the voice."""
import subprocess
from functools import lru_cache

from .errors import PackError
from .media import FPS

RATE = 24000                     # samples a second: plenty for judging levels
CEILING = -1.0                   # dB: the loudest the whole mix may get
UNDER = (8.0, 22.0)              # dB the music should be under the voice


def _decode(path, np):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vn", "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode:
        raise PackError(f"Could not read the sound of {path.name}.")
    return np.frombuffer(r.stdout, dtype="<f4").reshape(-1, 2)


def render(clips, total):
    """
    The clips as Premiere will play them together.

    Parameters:
    clips (list[Clip]): Audio clips with their levels.
    total (int): Length of the timeline in frames.

    Returns:
    numpy.ndarray: Stereo samples at RATE.
    """
    import numpy as np
    out = np.zeros((total * RATE // FPS, 2), dtype="float32")
    sound = lru_cache(maxsize=None)(lambda path: _decode(path, np))
    for c in clips:
        a = c.start * RATE // FPS
        s = sound(c.path)[c.in_ * RATE // FPS:][:(c.end - c.start) * RATE // FPS][:max(0, len(out) - a)]
        gain = 1.0 if c.level is None else c.level
        if c.level_keys:
            gain = np.interp(np.arange(len(s)) * FPS / RATE, *zip(*c.level_keys)).astype("float32")[:, None]
        out[a:a + len(s)] += s * gain
    return out


def _db(x):
    import math
    return 20 * math.log10(max(x, 1e-9))


def balance(voice, music, sfx, layout, talk):
    """
    Turns every level down together when the mix would distort, and says where the music is too loud or can't be heard.

    Parameters:
    voice, music, sfx (list[Clip]): Changed in place.
    layout (Layout): Placed timeline.
    talk (list[tuple[int, int]]): Frames where the voice talks.

    Returns:
    list[str]: Warnings.
    """
    try:
        import numpy as np
    except ImportError:
        return ["Sound levels were not checked (that needs numpy: .venv/bin/pip install -e '.[voice]')."]
    v, m = render(voice, layout.total), render(music, layout.total)
    peak = float(np.abs(v + m + render(sfx, layout.total)).max(initial=0))
    if _db(peak) > CEILING:
        k = 10 ** (CEILING / 20) / peak
        for c in (*voice, *music, *sfx):
            c.level = (1.0 if c.level is None else c.level) * k
            c.level_keys = [(t, x * k) for t, x in c.level_keys]
    warnings = []
    for n in sorted(layout.chapter_start) if music else []:
        # second by second, and the middle one: a hush or a quiet bar says nothing about the whole chapter
        under = []
        for a, b in talk:
            for f in range(max(a, layout.chapter_start[n]), min(b, layout.chapter_end[n]) - FPS + 1, FPS):
                i, j = f * RATE // FPS, (f + FPS) * RATE // FPS
                under.append(_db(float(np.sqrt((v[i:j] ** 2).mean()))) - _db(float(np.sqrt((m[i:j] ** 2).mean()))))
        gap = float(np.median(under)) if under else None
        if gap is not None and gap < 90 and not UNDER[0] <= gap <= UNDER[1]:
            warnings.append(f"Chapter {n}: the music is {gap:.0f} dB under the voice, so it "
                            + ("is hard to hear" if gap > UNDER[1] else "fights with the voice") + "; try \"level\": \"auto\".")
    return warnings
