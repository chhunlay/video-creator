"""Small helpers for films in the linked-shot style, and things with faces: the Sun, the Earth, or anything else."""
import math

import cairo

from . import draw as d, faces, light, move, parts, things
from .cast import d_mix, fill, limb, rgb

INK = "#1b0b33"
MOODS = ("happy", "doubt", "surprised", "worried", "asleep")
TAU = 2 * math.pi


def ease(t, a, b):
    """0 before a, 1 after b, a soft S between."""
    return d.smooth(d.clamp((t - a) / (b - a)))


def pop(t, at, dur=0.5):
    """0 until `at`, then to 1 with a small overshoot."""
    x = d.clamp((t - at) / dur)
    return 0.0 if x <= 0 else 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


def lerp(a, b, k):
    return a + (b - a) * k


def path(t, *knots):
    """A value that moves softly through (time, value) knots, and rests before the first and after the last."""
    if t <= knots[0][0]:
        return knots[0][1]
    for (t0, v0), (t1, v1) in zip(knots, knots[1:]):
        if t <= t1:
            return lerp(v0, v1, ease(t, t0, t1))
    return knots[-1][1]


def ground(c, inner, outer, x=960, y=540, r=1150):
    """A plain background: a soft light in the middle and two neighbours of its colour in the corners."""
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgb(0, *rgb(inner))
    g.add_color_stop_rgb(1, *rgb(outer))
    c.set_source(g)
    c.paint()
    warm, cold = light.turned(inner, 48, .06), light.turned(inner, -38, .05)
    light.air(d_mix(light.turned(inner, -30, .3), "#ffffff", .45), outer, .6)
    t = move.now()
    light.wash(c, (d.W + 60 - 130 * math.sin(t * .31), d.H + 80, 1050, warm, .50), (-60 + 130 * math.sin(t * .27), -80, 1000, cold, .46))
    for i in range(34):                                                       # dust in the light
        near_ = .35 + (i * 37 % 65) / 100
        px, py = (i * 577 + t * 34 * near_ + 24 * math.sin(t * .7 + i)) % (d.W + 40) - 20, (i * 311 - t * 26 * near_) % (d.H + 40) - 20
        d.circle(c, px, py, 4.4 * near_)
        fill(c, light.air()["rim"], .05 + .15 * near_)


def tag(c, s, x, y, k, size=42, col="#8a1fb0", point="down"):
    """A small flat label; `point` (down, up or None) is the side of its little arrow, k its size from pop()."""
    if k <= .01:
        return
    w, h = d.text_width(s, size) / 2 + size * .55, size * .82
    dx, dy = move.keep_in(c, x, y, w, h)
    c.save()
    c.translate(x + dx, y + dy)
    c.scale(k, k)
    c.rectangle(-w, -h, 2 * w, 2 * h)
    fill(c, col)
    if point:
        q = 1 if point == "down" else -1
        d.poly(c, [(-15, q * (h - 1)), (15, q * (h - 1)), (0, q * (h + 17))])
        fill(c, col)
    d.text(c, s, 0, 0, size, col=d.WHITE)
    c.restore()


def face(c, s, look=(0, 0), closed=0.0, mood="happy", lid="#f2a02c", gap=50, ink=INK, cheeks=True):
    """Eyes, brows, cheeks and a mouth for a thing, centred on the origin and about 170 * s wide."""
    lo = 1 if mood == "asleep" else 0
    for q in (-1, 1):
        faces.eye(c, q * gap * s, 0, s, look, max(lo, closed), 0, lid, mood == "surprised")
        if cheeks:
            d.circle(c, q * (gap + 34) * s, 46 * s, 17 * s)
            fill(c, "#ff6f5a", .5)
    lift = {"doubt": (-24, 0), "surprised": (-14, -14), "worried": (-4, -4)}.get(mood)
    if lift:
        for q, up in zip((-1, 1), lift):
            tilt = 9 if mood == "worried" else 0
            limb(c, [(q * (gap - 24) * s, (-58 + up - tilt) * s), (q * (gap + 24) * s, (-58 + up + tilt) * s)], 10 * s, ink)
    if mood == "surprised":
        faces.squircle(c, 0, 70 * s, 15 * s, 19 * s)
        fill(c, ink)
        return
    bend = {"happy": 26, "doubt": 0, "worried": -16, "asleep": 12}[mood]
    c.move_to(-26 * s, 62 * s)
    c.curve_to(-12 * s, (62 + bend) * s, 12 * s, (62 + bend) * s, 26 * s, (62 - (12 if mood == "doubt" else 0)) * s)
    d.stroke(c, rgb(ink), 8 * s)


def sun(c, x, y, s, t, mood="happy", look=(0, 0), body=1.0, closed=None, arms=0.0):
    """The Sun as somebody, 200 * s in radius: `body` fades all but the face; `arms` (0-1) makes it shrug."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if body > 0:
        c.push_group()
        for r, a in ((430, .10), (350, .14), (285, .20)):
            d.circle(c, 0, 0, r + 8 * math.sin(t * 1.6 + r))
            fill(c, "#ff8a3d", a)
        for n, r0, amp, col, v in ((16, 236, 34, "#ff7a2f", .5), (13, 216, 26, "#ffa53a", -.7)):      # two crowns of flames
            c.new_path()
            for i in range(n * 8 + 1):
                a = i * TAU / (n * 8)
                r = r0 + amp * abs(math.sin(a * n / 2 + t * v)) ** .7 + 7 * math.sin(a * 5 - t * 3)
                c.line_to(r * math.cos(a), r * math.sin(a))
            fill(c, col)
        d.circle(c, 0, 0, 200)
        fill(c, "#ffc02e")
        c.save()
        d.circle(c, 0, 0, 200)
        c.clip()
        d.circle(c, 26, -34, 178)
        fill(c, "#ffd34d")
        d.circle(c, 62, -76, 110)
        fill(c, "#ffe27a")
        for i, (a, r) in enumerate(((2.2, 150), (.9, 164), (3.6, 158), (5.5, 160))):
            d.circle(c, r * math.cos(a + t * .05), r * math.sin(a + t * .05), 17 + 4 * (i % 2))
            fill(c, "#f7a624", .7)
        c.restore()
        if arms > 0:
            for q in (-1, 1):
                up = 60 * arms
                limb(c, [(q * 190, 60), (q * 270, 100 - up * .2), (q * 320, 90 - up * 1.6)], 26, "#ff7a2f")
                for f in (-1, 0, 1):
                    limb(c, [(q * 320, 90 - up * 1.6), (q * (350 + 4 * f), 72 - up * 1.6 + f * 22)], 15, "#ff7a2f")
        c.pop_group_to_source()
        c.paint_with_alpha(body)
    face(c, 1.12, look, faces.blink(t, 0) if closed is None else closed, mood)
    c.restore()


def globe(c, x, y, r, t, dark=0.0, mood=None, look=(0, 0)):
    """The Earth, by day (dark 0) or without its Sun (dark 1); with a mood it has a face."""
    sea, land, lit = (d_mix(a, b, dark) for a, b in (("#2f8fe8", "#14306e"), ("#4fc56a", "#1f4f5a"), ("#8fd3ff", "#2f55a5")))
    parts.glow(c, x, y, r * 1.75, "#5fb0ff", .45 - .22 * dark)
    things._globe(c, x, y, r, t * .8, sea, land, lit)
    if mood:
        c.save()
        c.translate(x, y)
        face(c, r / 206, look, faces.blink(t, 0), mood, d_mix("#2f6fc0", "#1a3f86", dark))
        c.restore()
