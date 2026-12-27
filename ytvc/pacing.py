"""Pacing check: scenes held too long, a slow opening, the same picture movement over and over."""
from .media import FPS

MAX_SCENE = 10.0                 # seconds one picture can hold attention
OPENING, OPENING_SCENES = 15.0, 3
SAME_MOTION = 3


def check(layout, stills):
    """
    Plain-language pacing warnings for a placed timeline.

    The quiet hold after the last word is not counted as part of the last scene.

    Parameters:
    layout (Layout): Placed timeline.
    stills (set[int]): Indexes from 1 (order on the timeline) of the scenes that are pictures; only they get a movement.

    Returns:
    list[str]: Warnings, empty when the pacing is fine.
    """
    out = []
    held = [(p, (min(p.end, layout.voice_end) - p.start) / FPS) for p in layout.scenes]
    long = [f"scene {p.item.scene} at {p.start // FPS // 60}:{p.start // FPS % 60:02d} ({sec:.1f} s)"
            for p, sec in held if sec > MAX_SCENE]
    if long:
        out.append(f"Pacing: held longer than {MAX_SCENE:g} s: {', '.join(long)}. Split it or add a picture.")

    opening = sum(p.start < OPENING * FPS for p in layout.scenes)
    if layout.voice_end >= OPENING * FPS and opening < OPENING_SCENES:
        out.append(f"Pacing: only {opening} scene(s) in the first {OPENING:g} s, when most viewers decide to stay. "
                   f"Aim for {OPENING_SCENES} or more.")

    run = []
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
