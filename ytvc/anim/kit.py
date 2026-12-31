"""What films share: speech bubbles, reactions, furniture, skies, papers and small helpers. In a film script: from ytvc.anim.kit import *"""
import math
import random
from functools import wraps

import cairo

from . import actor, beings as b, bold, draw as d, faces, light, move, parts, things
from .beings import INK, ease, ground, lerp, path, pop, tag  # noqa: F401 - films take these from here
from .cast import blob, d_mix, fill, limb, rgb

sin, cos, pi, TAU = math.sin, math.cos, math.pi, 2 * math.pi
W, H = d.W, d.H
YELLOW, PINK, PLUM, TEAL, BLUE, ORANGE, GREEN = "#ffd45c", "#c42f6b", "#8a1fb0", "#1f9a8a", "#2f7fd8", "#d9732a", "#2f9a5f"
FLOOR = 850                                                                   # where the ground is
NIGHT, LEAF = "#07031c", "#0f2a3f"
folk, thing = actor.person, things.thing
for _name, _of, _coat in (("old1", "ravi", ("#8f5a34", "#6b4026", "#c98a52")), ("old2", "ines", ("#b5763f", "#8a5530", "#e0a568")), ("old3", "omar", ("#7a5040", "#583628", "#b07a5c")),
                          ("old4", "ada", ("#a8683a", "#7d4a2a", "#d9995c")), ("old5", "tom", ("#9a7a4a", "#735834", "#ccab74"))):          # our ancestors wear leather
    actor.LOOKS[_name] = {**actor.LOOKS[_of], "coat": _coat, "leg": ("#4a2c22", "#6b4230", "#94644a"), "shirt": None, "belt": "#4a2c22", "shoe": "#4a2c22", "sole": "#c9a27a"}


def rng(seed):
    return random.Random(seed)


def wash(c, *spots):
    light.wash(c, *spots)


def fade(c, k, col="#08031a"):
    if k > 0:
        c.rectangle(0, 0, W, H)
        fill(c, col, min(1, k))


def box(c, x, y, w, h, col, r=0, a=1.0):
    if r:
        d.rrect(c, x, y, w, h, r)
    else:
        c.rectangle(x, y, w, h)
    fill(c, col, a)


def scaled(c, x, y, k, draw, turn=0.0):
    """Draws something around (0, 0) at (x, y), k times as large."""
    if k > .01:
        c.save()
        c.translate(x, y)
        c.rotate(turn)
        c.scale(k, k)
        draw(c)
        c.restore()


def ghost(c, a, draw):
    """Draws something see-through."""
    if a > .01:
        c.push_group()
        draw(c)
        c.pop_group_to_source()
        c.paint_with_alpha(min(1, a))


def say(c, s, x, y, k, size=46, tail=(-40, 90), col="#ffffff", ink="#2a1650"):
    """A speech bubble; `tail` is where it points, from its middle."""
    if k <= .01:
        return
    w, h = d.text_width(s, size) / 2 + size * .8, size * 1.05
    dx, dy = move.keep_in(c, x, y, w, h)

    def draw(c):
        px = max(-w + 40, min(w - 40, tail[0] * .5))
        q = 1 if tail[1] > 0 else -1
        d.poly(c, [(px - 20, q * (h - 4)), (px + 22, q * (h - 4)), (tail[0], tail[1])])
        fill(c, col)
        box(c, -w, -h, 2 * w, 2 * h, col, h * .7)
        d.text(c, s, 0, 0, size, col=rgb(ink))
    scaled(c, x + dx, y + dy, k, draw)


def think(c, x, y, k, rx, ry, draw=None, col="#ffffff", to=None):
    """A thought cloud with something in it."""
    if k <= .01:
        return

    def cloud(c):
        for i in range(11):
            a = i * TAU / 11
            d.circle(c, rx * .8 * cos(a), ry * .74 * sin(a), ry * .42)
            fill(c, col)
        faces.squircle(c, 0, 0, rx * .92, ry * .9)
        fill(c, col)
        if draw:
            draw(c)
    if to:
        for i in range(3):
            q = .30 + i * .24
            d.circle(c, lerp(to[0], x, q), lerp(to[1], y + ry * .6, q), (9 + 9 * i) * k)
            fill(c, col)
    scaled(c, x, y, k, cloud)


def dim(c, k, x=960, y=520, r=420, col="#07031c"):
    """Darkness over everything but a soft hole around (x, y)."""
    if k <= .005:
        return
    g = cairo.RadialGradient(x, y, r * .25, x, y, r * 2.2)
    g.add_color_stop_rgba(0, *rgb(col), k * .12)
    g.add_color_stop_rgba(.45, *rgb(col), k * .75)
    g.add_color_stop_rgba(1, *rgb(col), k)
    c.set_source(g)
    c.paint()


def drain(c, k):
    """Takes the colours out of what is drawn so far."""
    if k > 0:
        c.save()
        c.set_operator(cairo.OPERATOR_HSL_SATURATION)
        c.set_source_rgba(.5, .5, .5, min(1, k))
        c.paint()
        c.restore()


def table(c, x, y, w, col="#c9855a", h=190):
    def paint(c):
        for q in (-1, 1):
            box(c, x + q * (w / 2 - 34) - 11, y - h, 22, h, d_mix(col, "#2a1048", .35), 4)
        box(c, x - w / 2, y - h - 24, w, 30, col, 8)
        box(c, x - w / 2, y - h - 24, w, 11, d_mix(col, "#ffffff", .28), 6)
    light.lit(c, paint, .8)


def stool(c, x, y, h=104, w=120, col="#8f4a5a"):
    for q in (-1, 1):
        limb(c, [(x + q * w * .32, y - h + 8), (x + q * w * .42, y)], 13, d_mix(col, "#1a0a38", .4))
    box(c, x - w / 2, y - h, w, 22, col, 9)


def door(c, x, y, h=430, col="#1f8f86", open_=0.0, frame="#fff0e0", lock=False, light_=None):
    """A door seen from the front; `open_` (0-1) swings it to the left."""
    w = h * .47
    box(c, x - w / 2 - 20, y - h - 20, w + 40, h + 20, frame, 6)
    box(c, x - w / 2, y - h, w, h, light_ or "#140d3a")
    k = 1 - .82 * open_
    c.save()
    c.translate(x - w / 2, 0)
    c.scale(k, 1)
    box(c, 0, y - h, w, h, d_mix(col, "#0a0628", .25 * open_), 3)
    for yy, hh in ((.08, .34), (.50, .40)):
        box(c, w * .16, y - h + h * yy, w * .68, h * hh, d_mix(col, "#0a0628", .16), 8)
    d.circle(c, w * .86, y - h * .46, 12)
    fill(c, YELLOW)
    if lock:
        box(c, w * .86 - 15, y - h * .36, 30, 34, "#d6deee", 5)
        box(c, w * .86 - 4, y - h * .345, 8, 16, INK, 3)
    c.restore()


def telly(c, x, y, w, t, i=0, on=1.0, frame="#3a2f6b"):
    """A television with its own programme: i chooses it. (x, y) is its middle."""
    h = w * .68
    box(c, x - w / 2 - 12, y - h / 2 - 12, w + 24, h + 24, frame, 16)
    c.save()
    d.rrect(c, x - w / 2, y - h / 2, w, h, 9)
    c.clip()
    cols = ("#ff7a5a", "#3fb0e8", "#ffc14d", "#5fcf8a", "#c96fe0", "#ff8fb8", "#4f6fe0", "#f0506f", "#2fb0a0", "#ffa53a", "#8f7fff")
    col = cols[i % 11]
    box(c, x - w / 2, y - h / 2, w, h, d_mix("#120c38", col, on))
    c.translate(x, y)
    q = t * (1.1 + .13 * i) + i
    if on > .3:
        k = i % 6
        if k == 0:
            for j in range(5):
                bh = h * (.25 + .28 * abs(sin(q * 2 + j)))
                box(c, -w * .36 + j * w * .16, h * .4 - bh, w * .11, bh, "#ffffff", 3, .85)
        elif k == 1:
            things.thing(c, ("redcar", "bluecar", "rooster")[i % 3], w * .8 * ((q * .35) % 1.4 - .7), h * .14, w * .20, t)
        elif k == 2:
            d.circle(c, w * .28 * cos(q * 2), h * .22 * sin(q * 3), w * .10)
            fill(c, "#ffffff")
        elif k == 3:
            for j in range(4):
                d.circle(c, 0, 0, (q * 30 + j * w * .16) % (w * .6))
                d.stroke(c, (1, 1, 1), 7, .7)
        elif k == 4:
            c.rotate(.2 * sin(q * 3))
            b.face(c, w / 260, (sin(q), 0), faces.blink(t + i, 0), "happy", col, 50)
        else:
            things.thing(c, ("star", "penguin", "gift")[i % 3], 0, h * .04 * sin(q * 5), w * .22, t)
    c.restore()


def dress(shots, looks):
    """
    Puts blurred shapes near the camera and large soft lights in front of some shots.

    Parameters:
    shots (dict): globals() of the script.
    looks (dict): shot name -> (kind of near shapes or None, their colour, colours of the soft lights).
    """
    def dressed(shot, kind, col, cols, seed):
        @wraps(shot)
        def played(c, t, dur, at):
            shot(c, t, dur, at)
            if cols:
                light.bokeh(c, t, cols, a=.13, seed=seed, n=7)
            if kind:
                light.near(c, t, kind, col, .9, seed=seed % 5)
        return played
    for i, (name, look) in enumerate(looks.items()):
        shots[name] = dressed(shots[name], *look, i + 1)


# ---- places
def place(c, t, name, time="sunset", cam=0.0):
    """A ready-made landscape of the tool."""
    bold.PLACES[name](c, t, bold.TIMES[time], 4000 + cam)
    light.air("#ffd9b0" if time != "night" else "#a8b8ff", "#1a1048", .5)


def stars(c, t, n=120, seed=3, a=1.0, y1=H, drift=6):
    r = rng(seed)
    for i in range(n):
        x, y, q = (r.uniform(0, W + 80) - t * drift * r.uniform(.3, 1)) % (W + 80) - 40, r.uniform(0, y1), r.uniform(1.2, 3.8)
        d.circle(c, x, y, q)
        fill(c, r.choice(("#ffffff", "#ffe9b8", "#a8d0ff")), a * (.5 + .45 * sin(t * r.uniform(1, 3) + i)))


def galaxy(c, x, y, r, t, col="#c98aff", turn=0.0, flat=.45, arms=2):
    """A small spiral of stars."""
    parts.glow(c, x, y, r * 1.5, col, .5)
    c.save()
    c.translate(x, y)
    c.rotate(turn)
    c.scale(1, flat)
    for a in range(arms):
        for i in range(26):
            q = i / 26
            an = a * TAU / arms + q * 4.6 - t * .35
            d.circle(c, r * (.14 + .86 * q) * cos(an), r * (.14 + .86 * q) * sin(an), r * (.10 - .06 * q))
            fill(c, d_mix("#fff6e0", col, min(1, q * 1.3)), .95 - .45 * q)
    d.circle(c, 0, 0, r * .2)
    fill(c, "#fff6e0")
    c.restore()


def star(c, x, y, r, t, col="#ffd45c", mood=None, look=(0, 0), a=1.0):
    parts.glow(c, x, y, r * 2.6, col, .7 * a)
    d.circle(c, x, y, r * (1 + .025 * sin(t * 3 + x)))
    fill(c, col, a)
    d.circle(c, x + r * .14, y - r * .16, r * .78)
    fill(c, d_mix(col, "#ffffff", .4), a)
    if mood:
        c.save()
        c.translate(x, y)
        b.face(c, r / 190, look, faces.blink(t + x, 0), mood, col, 56)
        c.restore()


# ---- the people
RED, SKYBLUE = "#ff5a6e", "#5fc9e0"


def sky(c, top="#4a3f9f", low="#ff9a7a", y1=H):
    g = cairo.LinearGradient(0, 0, 0, y1)
    g.add_color_stop_rgb(0, *rgb(top))
    g.add_color_stop_rgb(1, *rgb(low))
    c.set_source(g)
    c.paint()
    light.air(d_mix(low, "#ffffff", .5), "#1a1048", .5)


def sheet(c, x, y, k, w, h, head, lines=(), col="#fff8ec", ink="#2a1650", bar=PLUM, turn=0.0, size=42):
    """A paper with a coloured head line and a few words."""
    def draw(c):
        box(c, -w / 2 + 9, -h / 2 + 12, w, h, "#120830", 16, .35)
        box(c, -w / 2, -h / 2, w, h, col, 16)
        box(c, -w / 2, -h / 2, w, 78, bar, 16)
        box(c, -w / 2, -h / 2 + 40, w, 38, bar)
        d.text(c, head, 0, -h / 2 + 41, 42, col=d.WHITE, max_w=w - 40)
        for i, s in enumerate(lines):
            d.text(c, s, 0, -h / 2 + 78 + (h - 78) * (i + .5) / len(lines), size, col=rgb(ink), max_w=w - 36)
    scaled(c, x, y, k, draw, turn)


def big(c, s, x, y, k, size=120, col=YELLOW):
    """A large number with a dark back."""
    if k > .01:
        def draw(c):
            d.text(c, s, 5, 8, size, col=rgb("#150830"), alpha=.6)
            d.text(c, s, 0, 0, size, col=rgb(col))
        w = d.text_width(s, size) / 2
        dx, dy = move.keep_in(c, x, y, w, size * .6)
        scaled(c, x + dx, y + dy, k, draw)


def crossed(c, s, x, y, k, k2, size=54, col=PLUM):
    """A label that is struck out."""
    if k > .01:
        tag(c, s, x, y, k, size, col, None)
        w = d.text_width(s, size) / 2 + 30
        if k2 > 0:
            limb(c, [(x - w, y + 6), (lerp(x - w, x + w, min(1, k2)), y - 6)], 13, RED)


# ---- reactions
def line(c, t, s, x, y, start, hold=1.6, **how):
    """A speech bubble that pops up at `start`, stays `hold` seconds and is gone; keep it under six words. `how` goes to say()."""
    k = pop(t, start, .28) if t < start + hold else 1 - ease(t, start + hold, start + hold + .16)
    if t > start:
        say(c, s, x, y, k, **how)


REACTIONS = ("shock", "sweat", "question", "idea", "angry", "love", "dots")


def react(c, kind, x, y, t, start, hold=1.4, size=1.0):
    """
    A comic sign beside a head: what somebody feels, readable in a blink.

    Parameters:
    kind (str): One of REACTIONS.
    x, y (float): Where it stands, usually just above the head.
    start, hold (float): When it pops up and how long it stays, in seconds.
    """
    if kind not in REACTIONS:
        raise ValueError(f"unknown reaction {kind!r} (use {', '.join(REACTIONS)})")
    since = t - start
    if not 0 < since < hold + .16:
        return
    k = size * (pop(since, 0, .25) if since < hold else 1 - ease(since, hold, hold + .16))

    def draw(c):
        if kind == "shock":
            for i in range(5):
                a = -pi / 2 + (i - 2) * .52
                r = 52 + 8 * sin(t * 22 + i)
                limb(c, [(r * cos(a), r * sin(a)), ((r + 58) * cos(a), (r + 58) * sin(a))], 15, YELLOW)
        elif kind == "sweat":
            for i in range(2):
                y0 = (since * 90 + i * 40) % 80
                d.poly(c, [(i * 46 - 13, y0), (i * 46 + 13, y0), (i * 46, y0 - 36)])
                fill(c, "#7fd0ff")
                d.circle(c, i * 46, y0 + 3, 14)
                fill(c, "#7fd0ff")
        elif kind == "love":
            c.scale(1 + .08 * sin(t * 9), 1 + .08 * sin(t * 9))
            for q in (-1, 1):
                d.circle(c, q * 20, -14, 24)
                fill(c, RED)
            d.poly(c, [(-42, -4), (42, -4), (0, 46)])
            fill(c, RED)
        elif kind == "angry":
            for i in range(4):
                a = pi / 4 + i * pi / 2
                limb(c, [(16 * cos(a) - 14 * sin(a), 16 * sin(a) + 14 * cos(a)), (16 * cos(a), 16 * sin(a)), (44 * cos(a), 44 * sin(a))], 11, RED)
        elif kind == "dots":
            for i in range(3):
                d.circle(c, (i - 1) * 40, -8 * max(0, sin(t * 6 - i)), 12)
                fill(c, "#ffffff")
        else:
            big(c, {"question": "?", "idea": "!"}[kind], 0, 0, 1, 150)
    scaled(c, x, y, k, draw, .08 * sin(t * 7))
