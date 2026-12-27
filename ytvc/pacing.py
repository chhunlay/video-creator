"""Pacing check: scenes held too long, a slow opening, the same picture movement over and over."""
from .media import FPS

MAX_SCENE = 10.0                 # seconds one picture can hold attention
OPENING, OPENING_SCENES = 15.0, 3
SAME_MOTION = 3


def long_scenes(layout):
    """(scene, seconds) for scenes held over MAX_SCENE; the quiet hold after the last word doesn't count."""
    held = [(p, (min(p.end, layout.voice_end) - p.start) / FPS) for p in layout.scenes]
    return [(p, sec) for p, sec in held if sec > MAX_SCENE]


def opening(layout):
    """A warning when the first seconds have too few scenes; a very short video is not judged."""
    n = sum(p.start < OPENING * FPS for p in layout.scenes)
    if layout.voice_end < OPENING * FPS or n >= OPENING_SCENES:
        return []
    return [f"Pacing: only {n} scene(s) in the first {OPENING:g} s, when most viewers decide to stay. "
            f"Aim for {OPENING_SCENES} or more."]


def repeats(layout, stills):
    """A warning per run of SAME_MOTION or more pictures in a row with the same movement."""
    out, run = [], []
    for i, p in enumerate(layout.scenes + [None], 1):
        moving = p is not None and i in stills and p.motion != "still"
        if run and (not moving or p.motion != run[0].motion):
            if len(run) >= SAME_MOTION:
                out.append(f"Pacing: scenes {run[0].item.scene}-{run[-1].item.scene} all use {run[0].motion}. "
                           "Change one \"motion\".")
            run = []
        if moving:
            run.append(p)
    return out


def check(layout, stills):
    """
    Plain-language pacing warnings for a placed timeline.

    Parameters:
    layout (Layout): Placed timeline.
    stills (set[int]): Indexes from 1 (order on the timeline) of the scenes that are pictures; only they get a movement.

    Returns:
    list[str]: Warnings, empty when the pacing is fine.
    """
    held = [f"scene {p.item.scene} at {p.start // FPS // 60}:{p.start // FPS % 60:02d} ({sec:.1f} s)"
            for p, sec in long_scenes(layout)]
    long = [f"Pacing: held longer than {MAX_SCENE:g} s: {', '.join(held)}. Split it or add a picture."] if held else []
    return long + opening(layout) + repeats(layout, stills)
