"""Movement for films: a camera that never rests, whip moves between shots, and bodies that breathe and react to the spoken words."""
import inspect
import math
import re
from contextlib import contextmanager
from functools import lru_cache

import cairo

from . import draw as d

sin, exp = math.sin, math.exp
MIDDLE = (d.W / 2, d.H / 2)
SMEAR = 22                                                                    # copies in the blur of a whip
OUT, IN = .20, .30                                                            # seconds a whip takes to leave a shot and to arrive in the next
WAYS = {"down": (0, -1), "up": (0, 1), "right": (-1, 0), "left": (1, 0)}      # where the picture goes when the camera goes there
_calm = {"t": 0.0, "beats": (), "shift": (0.0, 0.0), "base": None}
_now = dict(_calm)                                                            # the shot being drawn; set again for every frame


def beats(draw, at, dur):
    """The moments that matter in a shot: when the words its script waits for are spoken."""
    times = sorted(at(p) for p in _phrases(draw))
    kept = []
    for t in times:
        if .8 < t < dur - .8 and (not kept or t - kept[-1] > 1.2):
            kept.append(t)
    return tuple(kept)


@lru_cache(maxsize=None)
def _phrases(draw):
    return tuple(dict.fromkeys(re.findall(r'\bat\("([^"]+)"\)', inspect.getsource(inspect.unwrap(draw)))))


def _stops(marks, dur, seed):
    """Where the camera wants to be, and when: a new place at every beat, and one in between when nothing is said for long."""
    times = [0.0]
    for m in (*marks, dur + .5):
        parts = max(1, round((m - times[-1]) / 4.2))
        times += [times[-1] + (m - times[-1]) * (i + 1) / parts for i in range(parts)]
    out = []
    for i, t in enumerate(times):
        side, z = 1 if (i + seed) % 2 else -1, 1.045 + .055 * ((i + seed // 2) % 2) + .012 * sin(seed + i * 2.4)
        room = (z - 1) / z
        out.append((t, z, MIDDLE[0] + side * .72 * room * MIDDLE[0], MIDDLE[1] + .7 * sin(seed * 1.7 + i * 2.1) * room * MIDDLE[1]))
    return out


def glide(t, stops):
    """A place on the smooth line through the stops [(time, zoom, x, y)]; it passes through each one without stopping there."""
    if len(stops) == 1 or t <= stops[0][0]:
        return stops[0][1:]
    if t >= stops[-1][0]:
        return stops[-1][1:]
    i = next(k for k in range(len(stops) - 1) if t <= stops[k + 1][0])
    a, b = stops[i], stops[i + 1]
    gap = b[0] - a[0]
    k = (t - a[0]) / gap

    def slope(j, n):
        if not 0 < j < len(stops) - 1:
            return 0.0
        (t0, *p), (t1, *q), (t2, *r) = stops[j - 1], stops[j], stops[j + 1]
        before, after = (q[n] - p[n]) / (t1 - t0), (r[n] - q[n]) / (t2 - t1)
        return 0.0 if before * after <= 0 else 2 * before * after / (before + after)   # never past a stop: the frame would show its edge
    return tuple((2 * k ** 3 - 3 * k ** 2 + 1) * a[n + 1] + (k ** 3 - 2 * k ** 2 + k) * gap * slope(i, n)
                 + (3 * k ** 2 - 2 * k ** 3) * b[n + 1] + (k ** 3 - k ** 2) * gap * slope(i + 1, n) for n in range(3))


def camera(at, dur, marks, plan=None, seed=0):
    """
    The camera's stops for a shot.

    Parameters:
    at (callable): When words are spoken.
    marks (tuple): The beats of the shot.
    plan (list): Own stops from the script: (words, zoom, x, y), looking at (x, y); None for the words is the start of the shot.
    """
    if not plan:
        return _stops(marks, dur, seed)
    stops = []
    for words, z, x, y in plan:
        t = 0.0 if words is None else at(words)
        stops.append((max(t, stops[-1][0] + .3) if stops else max(0.0, t), z, x, y))
    if dur - stops[-1][0] > 1:                                                # go on slowly after the last stop
        _, z, x, y = stops[-1]
        stops.append((dur + .5, z * 1.05, x, y))
    return stops


def look(c, z, x, y):
    """Points the camera at (x, y), enlarged z times, without ever showing the edge of the picture."""
    x = min(max(x, MIDDLE[0] / z), d.W - MIDDLE[0] / z)
    y = min(max(y, MIDDLE[1] / z), d.H - MIDDLE[1] / z)
    _now["shift"] = (MIDDLE[0] - x) * z, (MIDDLE[1] - y) * z
    c.translate(*MIDDLE)
    c.scale(z, z)
    c.translate(-x, -y)


def angle(spec, t):
    """The cut (seconds, zoom, x, y) whose angle is on the screen at t, or None before the first."""
    return next((cut for cut in reversed(spec.get("_cuts", ())) if t >= cut[0]), None)


def play(c, t, dur, at, draw, plan=None, enter=None, leave=None, seed=0):
    """
    Draws a shot through the moving camera.

    Parameters:
    draw (callable): The shot, called with (c, t, dur, at).
    plan (list): Own camera stops, see camera(); None lets the camera follow the words by itself.
    enter, leave (str): Whip in or out: the way the camera flies, a key of WAYS.
    """
    marks = beats(draw, at, dur)
    _now.update(t=t, beats=marks, base=c.get_matrix())
    way, k = None, 0.0
    if enter and t < IN:
        way, k = WAYS[enter], -(1 - t / IN) ** 3
    elif leave and t > dur - OUT:
        way, k = WAYS[leave], min(1.0, (t - dur + OUT) / OUT) ** 2.4
    if way:
        c.push_group()
    c.save()
    try:
        look(c, *glide(t, camera(at, dur, marks, plan, seed)))
        draw(c, t, dur, at)
    finally:
        c.restore()
        _now.update(_calm)
    if way:
        _whip(c, c.pop_group(), way, k * .42)


def _whip(c, picture, way, k):
    """The picture flying past: moved by k of its size and smeared along the way. Its mirror image fills the gap."""
    picture.set_extend(cairo.EXTEND_REFLECT)
    c.save()
    c.rectangle(0, 0, d.W, d.H)
    c.clip()
    before = picture.get_matrix()
    for i in range(SMEAR):
        q = k * (1 - .5 * i / SMEAR)
        picture.set_matrix(cairo.Matrix(x0=-way[0] * d.W * q, y0=-way[1] * d.H * q) * before)
        c.set_source(picture)
        c.paint_with_alpha(1 / (i + 1))
    c.restore()


@contextmanager
def still(c):
    """What is drawn inside stays where it is on the screen, whatever the camera does: gauges, counters."""
    c.save()
    if _now["base"] is not None:
        c.set_matrix(_now["base"])
    try:
        yield
    finally:
        c.restore()


def keep_in(c, x, y, w, h, edge=36):
    """How far to move a label of half size (w, h) at (x, y) so that the camera doesn't cut it. Labels that leave the picture on purpose may."""
    if _now["base"] is None or not (w <= x <= d.W - w and h <= y <= d.H - h):
        return 0.0, 0.0
    undo = cairo.Matrix(*_now["base"])
    undo.invert()
    m = c.get_matrix() * undo
    if m.xy or m.yx or m.xx < 1:
        return 0.0, 0.0
    px, py = m.transform_point(x, y)
    w, h = w * m.xx + edge, h * m.yy + edge
    return (min(max(px, w), d.W - w) - px) / m.xx, (min(max(py, h), d.H - h) - py) / m.yy


def shift(depth=1.0):
    """How far the camera has moved things on the screen, times `depth`: more than 1 is closer to us."""
    return _now["shift"][0] * depth, _now["shift"][1] * depth


def now():
    """Seconds into the shot being drawn."""
    return _now["t"]


def kick(t, speed=13.0, fall=4.6):
    """A small shake after each beat, -1 to 1: bodies react to the words."""
    return sum(exp(-fall * (t - b)) * sin(speed * (t - b)) for b in _now["beats"] if 0 <= t - b < 1.4)


def body(c, x, y, t, swim=0.0, breath=.016, react=.05, lean=0.0):
    """
    Lets what is drawn next around (x, y) live: it breathes, reacts to the words, and floats if it swims.

    Parameters:
    swim (float): How far it drifts about, in pixels; 0 for whatever stands on the ground at (x, y).
    breath, react (float): How much it swells with each breath, and squashes on a beat.
    lean (float): How far it rocks, in radians.
    """
    phase = x * .004
    k = kick(t)
    puff = breath * sin(t * 2.3 + phase) + react * k
    c.translate(x + swim * sin(t * .83 + phase), y + swim * .75 * sin(t * 1.27 + phase * 2) - (swim * .9 * max(0.0, k)))
    c.rotate(lean * sin(t * 1.05 + phase))
    c.scale(1 - puff, 1 + puff)
    c.translate(-x, -y)
