"""Everything under water: the colour of the sea at any depth, a small submarine, and who it meets on the way down."""
import math
import random
from functools import wraps

import cairo

from . import draw as d, faces, light, move, parts
from .beings import INK, face
from .cast import blob, d_mix, fill, limb, rgb

sin, cos, TAU = math.sin, math.cos, 2 * math.pi
WATER = ((0, "#5fd8f0", "#1f8fd8"), (60, "#2fb0ea", "#1668c0"), (200, "#1c78cf", "#0f3f94"), (500, "#134a9f", "#0a2566"), (1000, "#122a72", "#070f3c"),
         (3000, "#141a55", "#060726"), (6000, "#1a1650", "#070520"), (8500, "#22124c", "#07031a"), (10935, "#1d0f3d", "#050213"))


def _grows(draw):
    """Animals pop in from nothing: at size 0 there is nothing to draw (and cairo can't scale by 0)."""
    @wraps(draw)
    def sized(c, x, y, s, *args, **kwargs):
        if s > .005:
            draw(c, x, y, s, *args, **kwargs)
    return sized


def _lit(draw):
    """Gives an animal the light of the scene when it is large enough to see it."""
    @wraps(draw)
    def shown(c, x, y, s, *args, **kwargs):
        if s < .4 or kwargs.get("lights"):
            draw(c, x, y, s, *args, **kwargs)
        else:
            light.lit(c, lambda c: draw(c, x, y, s, *args, **kwargs), s)
    return shown


# what colours the water at each depth: (metres, light from above, light from the side, edge on the animals)
LIGHTS = ((0, "#a8fff0", "#5fd0ff", "#ffffff"), (200, "#3fe0e8", "#5f7fff", "#c8f8ff"), (900, "#2f7fe0", "#6a3fd8", "#8fdcff"), (3000, "#2f55c8", "#8a2fb0", "#a8b0ff"),
          (7000, "#4a3fc0", "#a02f8f", "#d9a0ff"), (10935, "#5a35b0", "#a83a6a", "#ffb8c8"))


def _alive(swim=0.0, lean=0.0, breath=.016, react=.05):
    """An animal is never still: it breathes, drifts when it swims, and reacts to the spoken words."""
    def wrap(draw):
        @wraps(draw)
        def living(c, x, y, s, t, *args, **kwargs):
            c.save()
            move.body(c, x, y, t, swim * min(s, 1.4), breath, react, lean)
            draw(c, x, y, s, t, *args, **kwargs)
            c.restore()
        return living
    return wrap


def lights(depth):
    """The three light colours at a depth in metres: from above, from the side, and the edge they leave on things."""
    for (a, *lo), (b, *hi) in zip(LIGHTS, LIGHTS[1:]):
        if depth <= b:
            return tuple(d_mix(p, q, d.clamp((depth - a) / (b - a))) for p, q in zip(lo, hi))
    return LIGHTS[-1][1:]


def water(depth):
    """The two colours of the sea (middle, edge) at a depth in metres."""
    for (a, i0, o0), (b, i1, o1) in zip(WATER, WATER[1:]):
        if depth <= b:
            k = d.clamp((depth - a) / (b - a))
            return d_mix(i0, i1, k), d_mix(o0, o1, k)
    return WATER[-1][1:]


def sea(c, t, depth, x=960, y=430, fall=60, snow=None, seed=3):
    """
    Fills the picture with water.

    Parameters:
    t (float): Seconds now.
    depth (float): Metres down; sets the colour, the sunbeams and the snow.
    x, y (float): The bright middle.
    fall (float): How fast we sink, in pixels a second: what floats in the water goes up at this speed.
    snow (float): 0-1, how much floats in the water; None takes it from the depth.
    """
    inner, outer = water(depth)
    g = cairo.RadialGradient(x, y, 0, x, y, 1250)
    g.add_color_stop_rgb(0, *rgb(inner))
    g.add_color_stop_rgb(1, *rgb(outer))
    c.set_source(g)
    c.paint()
    above, side, rim = lights(depth)
    light.air(rim, outer, d.clamp(.75 - depth / 30000, .4, .75))
    light.wash(c, (300 + 90 * sin(t * .13), -160, 1150, above, .42), (1750 + 80 * sin(t * .11 + 2), 1080, 1050, side, .46), (120, 1120, 800, side, .20))
    beams = d.clamp(1 - depth / 420)
    if beams > 0:
        for i in range(7):
            x0 = 120 + i * 290 + 90 * sin(t * .55 + i * 2)
            wide = 60 + 40 * sin(i * 3.1)
            g = cairo.LinearGradient(0, 0, 0, 950)
            g.add_color_stop_rgba(0, 1, 1, .85, .26 * beams)
            g.add_color_stop_rgba(1, 1, 1, .85, 0)
            d.poly(c, [(x0, -20), (x0 + wide, -20), (x0 + wide * 2.4 - 220, 960), (x0 - 330, 960)])
            c.set_source(g)
            c.fill()
    rnd = random.Random(seed)
    for i in range(int(110 * (snow if snow is not None else d.clamp(.25 + depth / 5000, .25, .8)))):
        near = rnd.uniform(.3, 1)
        px = (rnd.uniform(0, d.W) + 26 * sin(t * .5 + i)) % d.W
        py = (rnd.uniform(0, d.H) - t * fall * near) % (d.H + 40) - 20
        d.circle(c, px, py, 4.6 * near)
        fill(c, "#dfeaff", .12 + .34 * near)
    _school(c, t, depth, inner, seed)
    for i in range(12):                                                       # close to the camera: large, faint and fast
        r = 9 + (i * 53 % 14)
        px, py = (i * 733 + 60 * sin(t * .6 + i) + move.shift(1.2)[0]) % (d.W + 60) - 30, (i * 457 - t * (fall * 2.4 + 60)) % (d.H + 80) - 40
        d.circle(c, px, py, r)
        fill(c, light.air()["rim"], .09)


def _school(c, t, depth, inner, seed):
    """Many small shapes crossing far away: a school of fish where there is light, sparks that go on and off where there is none."""
    if depth < 1100:
        a = d.clamp((1100 - depth) / 300) * .55
        way = 1 if seed % 2 else -1
        lead = (t * 95 + seed * 400) % 3400 - 600
        for i in range(34):
            q = i * 2.399
            x = lead + 210 * math.sqrt(i / 34) * cos(q) * 1.7 + 14 * sin(t * 2 + i)
            y = 300 + 60 * sin(lead / 300) + 210 * math.sqrt(i / 34) * sin(q) * .62 + 10 * sin(t * 3 + i * 1.7)
            x = x if way > 0 else d.W - x
            w = 5 * sin(t * 13 + i)
            d.poly(c, [(x + way * 17, y), (x, y - 7), (x - way * 14, y), (x - way * 24, y - 7 + w), (x - way * 24, y + 7 + w), (x - way * 14, y), (x, y + 7)])
            fill(c, d_mix(inner, "#07123f", .55), a)
    else:
        for i in range(16):
            on = max(0.0, sin(t * (.9 + .1 * (i % 5)) + i * 2.1)) ** 6
            if on > .02:
                x, y = (i * 619 + t * (14 + i)) % d.W, (i * 353 - t * 20) % d.H
                parts.glow(c, x, y, 26, "#7fe8ff", .5 * on)
                d.circle(c, x, y, 2.6)
                fill(c, "#e8fdff", on)


def bubbles(c, x, y, t, n=9, high=420, size=1.0, a=.7, seed=1):
    """A thread of bubbles going up from (x, y)."""
    for i in range(n):
        k = (t * .38 + i / n) % 1
        r = (5 + 9 * ((i * 37 + seed) % 10) / 10) * size * (.6 + .6 * k)
        bx, by = x + 26 * size * sin(t * 2 + i * 2.1) * k + 18 * size * sin(i * 5.3), y - high * k
        d.circle(c, bx, by, r)
        fill(c, "#cfeaff", .28 * a * (1 - k))
        d.circle(c, bx, by, r)
        d.stroke(c, rgb("#e8f6ff"), 2.4 * size, a * (1 - k))
        d.circle(c, bx - r * .35, by - r * .35, r * .22)
        fill(c, "#ffffff", a * (1 - k))


def beam(c, x, y, ln, wide, a=.35, down=True):
    """A lamp's cone of light, from (x, y) downwards (or to the right)."""
    c.save()
    c.translate(x, y)
    if not down:
        c.rotate(-math.pi / 2)
    g = cairo.LinearGradient(0, 0, 0, ln)
    g.add_color_stop_rgba(0, 1, .95, .7, a)
    g.add_color_stop_rgba(1, 1, .95, .7, 0)
    d.poly(c, [(-16, 0), (16, 0), (wide, ln), (-wide, ln)])
    c.set_source(g)
    c.fill()
    c.restore()


@_grows
def sub(c, x, y, s, t, mood="happy", look=(0, 0), lamp=0.0, holds=None, tilt=0.0, closed=None, wave=0.0, squeeze=0.0):
    """
    Our submarine from the front: a small yellow ball with a face, two arms and a lamp. About 330 * s wide.

    Parameters:
    lamp (float): 0-1, how bright its lamp shines down.
    holds (callable): Draws what it carries in its right hand, called with (c) at the hand.
    wave (float): 0-1, lifts its left arm.
    squeeze (float): 0-1, how much the water squashes it.
    """
    c.save()
    k, roll = move.kick(t), .055 * sin(t * 1.15) + .02 * sin(t * 2.6)
    c.translate(x + 16 * sin(t * .8) * s, y + (15 * sin(t * 1.7) - 24 * max(0.0, k)) * s)     # it treads water, and hops on the words
    c.rotate(tilt + roll + .05 * k)
    puff = .012 * sin(t * 3.4) + .07 * k
    c.scale(s * (1 - .10 * squeeze) * (1 - puff), s * (1 - .05 * squeeze) * (1 + puff))
    if lamp > 0:
        beam(c, 0, 150, 760, 330, .5 * lamp)
    if s < .3:
        _hull(c, t, mood, look, lamp, holds, closed, wave)
    else:
        light.lit(c, lambda c: _hull(c, t, mood, look, lamp, holds, closed, wave), 1.5)
    if lamp > 0:
        parts.glow(c, 0, 160, 90, "#fff3b8", .8 * lamp)
    c.restore()


def _hull(c, t, mood, look, lamp, holds, closed, wave):
    """The submarine itself, around (0, 0)."""
    for q in (-1, 1):                                               # propellers
        c.save()
        c.translate(q * 172, 6)
        spin = abs(cos(t * 9 + q))
        limb(c, [(-q * 40, 0), (0, 0)], 26, "#c9702a")
        for k in (-1, 1):
            blob(c, [(0, 0), (10, k * 26 * spin - 2), (4, k * 58 * spin), (-10, k * 50 * spin), (-8, k * 18 * spin)])
            fill(c, "#ffdf9a")
        d.circle(c, 0, 0, 13)
        fill(c, "#e4572e")
        c.restore()
    for q in (-1, 1):                                               # the frame it lands on
        limb(c, [(q * 62, 112), (q * 84, 158)], 14, "#8f3b52")
        limb(c, [(q * 46, 160), (q * 122, 160)], 17, "#c2476a")
    d.rrect(c, -48, -182, 96, 78, 24)                               # hatch
    fill(c, "#d9822a")
    d.rrect(c, -48, -182, 58, 78, 24)
    fill(c, "#f29f3a")
    d.rrect(c, -62, -194, 124, 24, 12)
    fill(c, "#e4572e")
    limb(c, [(26, -190), (26, -232), (52, -232)], 11, "#8f3b52")
    d.circle(c, 56, -232, 10)
    fill(c, "#bfeaff")
    d.circle(c, 0, 0, 142)                                          # the ball
    fill(c, "#e08a1e")
    c.save()
    d.circle(c, 0, 0, 142)
    c.clip()
    d.circle(c, 12, -14, 136)
    fill(c, "#ffc02e")
    d.circle(c, 40, -46, 92)
    fill(c, "#ffd96b")
    c.rectangle(-150, 78, 300, 26)
    fill(c, "#e4572e")
    c.rectangle(-150, 78, 128, 26)
    fill(c, "#c2412a")
    c.restore()
    for q in range(-2, 3):
        d.circle(c, q * 48, 91, 5)
        fill(c, "#ffd9b0")
    d.circle(c, 0, -6, 104)                                         # its big window, with its face behind it
    fill(c, "#c2476a")
    d.circle(c, 0, -6, 90)
    fill(c, "#ffe9b8")
    c.save()
    c.translate(0, -22)
    face(c, .86, look, faces.blink(t, 0) if closed is None else closed, mood, "#e9b64a", 38)
    c.restore()
    c.save()
    d.circle(c, 0, -6, 90)
    c.clip()
    d.poly(c, [(-90, -30), (-30, -100), (0, -100), (-90, 10)])
    fill(c, "#ffffff", .32)
    c.restore()
    d.rrect(c, -30, 128, 60, 30, 10)                                # lamp
    fill(c, "#8f3b52")
    d.circle(c, 0, 158, 17)
    fill(c, d_mix("#d9c48a", "#fffbe0", lamp))
    lift = 88 * wave + (18 * sin(t * 9) * wave) + 13 * sin(t * 1.9)              # its arms paddle a little
    limb(c, [(-126, 62), (-176, 92 - lift * .3), (-204, 66 - lift)], 17, "#c9702a")
    d.circle(c, -206, 64 - lift, 16)
    fill(c, "#e4572e")
    up = (34 if holds else 0) + 13 * sin(t * 1.9 + 2.2)
    limb(c, [(126, 62), (178, 92 - up * .3), (206, 66 - up)], 17, "#c9702a")
    if holds:
        c.save()
        c.translate(212, 30 - up)
        holds(c)
        c.restore()
    d.circle(c, 208, 64 - up, 16)
    fill(c, "#e4572e")


FISH = {"orange": ("#ff8a2f", "#d95a1e", "#ffc14d"), "pink": ("#ff6f9a", "#c93a6b", "#ffb0c8"), "yellow": ("#ffd23f", "#e09a1e", "#fff0a0"),
        "teal": ("#2fd0b8", "#168f86", "#9ff5e0"), "purple": ("#a45fe0", "#6b2fa8", "#d9a8ff"), "blue": ("#4fa8ff", "#2560c0", "#bfe0ff"),
        "red": ("#f0453f", "#a8242f", "#ff9a7a"), "grey": ("#5f7fb0", "#3a5486", "#8fabd6"), "dark": ("#26316e", "#161c48", "#3a4a94")}


@_grows
@_alive(20, .06)
@_lit
def fish(c, x, y, s, t, color="orange", left=False, stripes=0, lights=0.0, mood="happy"):
    """A fish about 200 * s long. `lights` (0-1) lets a row of small lamps glow on its belly."""
    base, dark, lit = FISH[color]
    c.save()
    c.translate(x, y + 5 * sin(t * 2 + x * .01) * s)
    c.scale(-s if left else s, s)
    w = 14 * sin(t * 8 + x)
    blob(c, [(-66, 0), (-118, -46 + w), (-104, w * .5), (-118, 46 + w), (-66, 8)])
    fill(c, dark)
    blob(c, [(-30, -42), (4, -86), (44, -44), (10, -36)])
    fill(c, dark)
    c.push_group()
    blob(c, [(-84, 0), (-34, -48), (38, -50), (92, -6), (86, 14), (34, 50), (-36, 46)])
    fill(c, base)
    blob(c, [(-84, 0), (-34, -48), (38, -50), (92, -6), (30, -10), (-30, -12)])
    c.save()
    c.clip()
    c.set_source_rgb(*rgb(lit))
    c.paint()
    c.restore()
    c.save()
    blob(c, [(-84, 0), (-34, -48), (38, -50), (92, -6), (86, 14), (34, 50), (-36, 46)])
    c.clip()
    for i in range(stripes):
        c.rectangle(-46 + i * 38, -60, 17, 120)
        fill(c, "#ffffff")
    c.restore()
    c.pop_group_to_source()
    c.paint()
    blob(c, [(-6, 10), (-34, 34 + w), (-6, 38 + w), (18, 16)])
    fill(c, dark)
    faces.eye(c, 52, -12, .42, (.4, 0), faces.blink(t + x, 0), 0, base, mood == "surprised")
    c.move_to(66, 18)
    c.curve_to(72, 22 if mood == "happy" else 14, 80, 20 if mood == "happy" else 12, 86, 12 if mood == "happy" else 20)
    d.stroke(c, rgb(INK), 5)
    if lights > 0:
        for i in range(7):
            lx, ly = -52 + i * 18, 38 + 9 * sin(math.pi * (i + 1) / 8)
            parts.glow(c, lx, ly, 26, "#7fe8ff", .8 * lights)
            d.circle(c, lx, ly, 5)
            fill(c, "#e8fdff", lights)
    c.restore()


@_grows
@_alive(20, .06)
@_lit
def coin_fish(c, x, y, s, t, turn=0.0, lights=0.0):
    """A hatchetfish, silver and thin as a coin: turn 0 is its side, 1 its front."""
    c.save()
    c.translate(x, y)
    c.scale(s * max(.07, cos(turn * math.pi / 2)), s)
    blob(c, [(-60, -4), (-112, -40), (-104, 0), (-116, 30), (-60, 12)])
    fill(c, "#7f9ac8")
    blob(c, [(-74, -6), (-30, -56), (44, -66), (92, -22), (84, 20), (44, 84), (-14, 72), (-52, 24)])
    fill(c, "#9fb8e0")
    blob(c, [(-64, -10), (-26, -50), (42, -60), (84, -20), (30, -4), (-20, 0)])
    fill(c, "#dbe8ff")
    for i in range(5):
        limb(c, [(-34 + i * 20, 6), (-26 + i * 20, 46)], 5, "#7f9ac8")
    faces.eye(c, 52, -22, .55, (.2, -.7), 0, 0, "#9fb8e0")
    c.move_to(66, 26)
    c.curve_to(72, 20, 78, 16, 84, 14)
    d.stroke(c, rgb(INK), 5)
    if lights > 0:
        for i in range(6):
            lx, ly = -20 + i * 17, 74 + 8 * sin(i * .9)
            parts.glow(c, lx, ly, 34, "#6fd0ff", .9 * lights)
            d.rrect(c, lx - 5, ly - 8, 10, 16, 5)
            fill(c, "#d8f6ff", lights)
    c.restore()


@_grows
@_alive(22, .05)
def glass(c, x, y, s, t, a=1.0):
    """A small octopus as clear as glass: only its edge, its eyes and a little inside can be seen."""
    c.save()
    c.translate(x, y + 9 * sin(t * 1.3))
    c.scale(s, s)
    for i in range(6):
        q = (i - 2.5) * 27
        w = 16 * sin(t * 2 + i)
        c.move_to(q, 40)
        c.curve_to(q + w, 90, q - w, 130, q + w * 1.5, 170 - 12 * abs(i - 2.5))
        d.stroke(c, rgb("#cfeaff"), 15, .20 * a)
        c.move_to(q, 40)
        c.curve_to(q + w, 90, q - w, 130, q + w * 1.5, 170 - 12 * abs(i - 2.5))
        d.stroke(c, rgb("#e8f8ff"), 3, .65 * a)
    blob(c, [(-88, 20), (-78, -70), (0, -118), (78, -70), (88, 20), (0, 62)])
    fill(c, "#cfeaff", .16 * a)
    blob(c, [(-88, 20), (-78, -70), (0, -118), (78, -70), (88, 20), (0, 62)])
    d.stroke(c, rgb("#e8f8ff"), 4, .8 * a)
    blob(c, [(-14, -60), (10, -74), (20, -40), (0, -26)])
    fill(c, "#ffb35c", .75 * a)
    limb(c, [(-58, -40), (-40, -78)], 7, "#ffffff")
    c.push_group()
    face(c, .62, (0, .2), faces.blink(t, 0), "happy", "#7fb0d8", 46, cheeks=False)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


@_grows
@_alive(18, .05)
def angler(c, x, y, s, t, lure=1.0, left=False, open_=0.4):
    """An anglerfish with its own lamp."""
    c.save()
    c.translate(x, y + 7 * sin(t * 1.4))
    c.scale(-s if left else s, s)
    w = 10 * sin(t * 5)
    blob(c, [(-100, 4), (-170, -44 + w), (-150, 4), (-168, 50 + w), (-100, 20)])
    fill(c, "#3a1f4f")
    blob(c, [(-118, 6), (-70, -84), (30, -98), (104, -44), (112, 10), (70, 84), (-40, 92), (-104, 50)])
    fill(c, "#4a2a63")
    blob(c, [(-108, -4), (-66, -76), (30, -90), (98, -42), (40, -22), (-40, -18)])
    fill(c, "#6b3f86")
    jaw = 34 * open_
    blob(c, [(18, 4 - jaw * .4), (116, -8 - jaw), (120, 18 + jaw), (70, 52 + jaw), (22, 30)])
    fill(c, "#1b0820")
    for i in range(6):
        px = 40 + i * 14
        d.poly(c, [(px - 5, -2 - jaw * (.4 + i * .1)), (px + 6, -2 - jaw * (.4 + i * .1)), (px + 1, 20 - jaw * .5)])
        fill(c, "#f5efff")
        d.poly(c, [(px - 5, 38 + jaw * .8 - i * 3), (px + 6, 38 + jaw * .8 - i * 3), (px + 1, 16 + jaw * .5)])
        fill(c, "#f5efff")
    faces.eye(c, 34, -46, .46, (.6, 0), faces.blink(t, 0), 0, "#4a2a63")
    lx, ly = 150 + 9 * sin(t * 1.9), -98 + 11 * sin(t * 2.3)
    c.move_to(16, -92)
    c.curve_to(30, -190, 130, -180, lx, ly)
    d.stroke(c, rgb("#6b3f86"), 8)
    if lure > 0:
        parts.glow(c, lx, ly, 130, "#6fffe0", .75 * lure)
    d.circle(c, lx, ly, 15)
    fill(c, d_mix("#3a5a70", "#e0fff8", lure))
    c.restore()


def chain(c, x, y, t, lit=1.0, n=46, s=1.0, col="#4fc8ff"):
    """A siphonophore: a long glowing chain that turns slowly in the dark. `lit` is how much of it glows, from its head."""
    pts = []
    for i in range(n):
        a = i * .17 + t * .22
        r = (70 + i * 7.6) * s
        pts.append((x + r * cos(a) * 1.55, y + r * sin(a) * .72))
    shown = max(2, int(n * lit))
    limb(c, pts[:shown], 5 * s, "#2a62b8")
    for i, (px, py) in enumerate(pts[:shown]):
        beat = .55 + .45 * sin(t * 3 - i * .35)
        if i % 2 == 0:
            parts.glow(c, px, py, 44 * s, col, .8 * beat)
        limb(c, [(px, py), (px + 9 * sin(t + i), py + (26 + 9 * sin(i)) * s)], 3 * s, "#3f86d8")
        d.circle(c, px, py, (9 if i else 20) * s)
        fill(c, d_mix(col, "#f2fdff", .45 + .4 * beat))


@_grows
@_alive(22, .05)
def jelly(c, x, y, s, t, glow=0.0, col="#ff7fc8"):
    c.save()
    c.translate(x, y + 12 * sin(t * 1.6))
    k = 1 + .08 * sin(t * 3.2)
    c.scale(s * k, s / k)
    if glow > 0:
        parts.glow(c, 0, 0, 210, col, .7 * glow)
    for i in range(6):
        q = (i - 2.5) * 25
        c.move_to(q, 14)
        for j in range(1, 7):
            c.line_to(q + 12 * sin(t * 3 + i + j * .9), 14 + j * 28)
        d.stroke(c, rgb(d_mix(col, "#ffffff", .3)), 7, .75)
    blob(c, [(-86, 14), (-76, -48), (0, -88), (76, -48), (86, 14), (0, 26)])
    fill(c, d_mix(col, "#40106b", .25))
    blob(c, [(-62, -12), (-50, -52), (4, -76), (56, -48), (30, -24)])
    fill(c, d_mix(col, "#ffffff", .35))
    c.restore()


@_grows
@_alive(16, .025, .008, .02)
@_lit
def whale(c, x, y, s, t, left=False, closed=None):
    """A beaked whale, about 1000 * s long."""
    c.save()
    c.translate(x, y + 10 * sin(t * .9))
    c.scale(-s if left else s, s)
    w = 34 * sin(t * 1.5)
    blob(c, [(-410, 0), (-505, -66 + w), (-545, -58 + w), (-480, 4 + w * .7), (-540, 66 + w), (-500, 76 + w), (-410, 24)])
    fill(c, "#4a5578")
    blob(c, [(-190, -98), (-236, -152), (-250, -146), (-246, -84)])
    fill(c, "#4a5578")
    body = [(-450, 8), (-300, -78), (-60, -122), (190, -124), (330, -92), (398, -36), (500, -12), (506, 14), (400, 42), (280, 100), (40, 124), (-210, 86), (-380, 34)]
    blob(c, body)
    fill(c, "#66749c")
    c.save()
    blob(c, body)
    c.clip()
    blob(c, [(-460, -30), (-300, -110), (-40, -170), (330, -150), (420, -30), (220, -44), (-60, -50), (-320, -14)])
    fill(c, "#8796c0")
    blob(c, [(-300, 90), (-60, 78), (240, 66), (420, 26), (520, 10), (420, 90), (200, 170), (-200, 150)])
    fill(c, "#c5cfe8")
    for sx, sy, r in ((-160, -30, .3), (-40, 10, -.2), (90, -60, .4), (-260, 0, .1), (170, 0, -.3)):         # old scars
        limb(c, [(sx, sy), (sx + 74, sy + 74 * r)], 5, "#dfe6f7")
    c.restore()
    blob(c, [(150, 74), (90, 150), (112, 168), (206, 92)])
    fill(c, "#4a5578")
    c.move_to(502, 8)
    c.curve_to(440, 22, 390, 16, 344, -2)
    d.stroke(c, rgb("#38415f"), 7)
    faces.eye(c, 292, -16, .62, (.3, .2), faces.blink(t, 0) if closed is None else closed, 0, "#66749c")
    c.restore()


@_grows
@_lit
def titanic(c, x, y, s, t):
    """The broken bow of a great ship, covered in rust, resting on the mud. About 1100 * s wide."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(-.045)
    hull = [(-520, -30), (420, -70), (600, -210), (548, -60), (470, 130), (-470, 130)]
    d.poly(c, hull)
    fill(c, "#5a3036")
    c.save()
    d.poly(c, hull)
    c.clip()
    d.poly(c, [(-520, -30), (420, -70), (600, -210), (570, -110), (430, -22), (-520, 22)])
    fill(c, "#8a4a3f")
    for i in range(24):
        px = -480 + i * 42
        ln = 60 + 50 * abs(sin(i * 2.3))
        blob(c, [(px, -14), (px + 16, -14), (px + 11, ln * .7), (px + 6, ln)])
        fill(c, "#b5613a" if i % 3 else "#d9823f", .8)
    for i in range(15):
        d.circle(c, -430 + i * 58, 42 - i * 1.6, 12)
        fill(c, "#2a1526")
    c.restore()
    limb(c, [(-500, -42), (416, -82), (590, -222)], 9, "#a85a3c")
    for i in range(12):
        px = -470 + i * 78
        limb(c, [(px, -44 - i * 3), (px, -76 - i * 3)], 5, "#a85a3c")
    limb(c, [(-470, -76), (400, -112), (572, -246)], 5, "#a85a3c")
    d.poly(c, [(-420, -40), (-420, -150), (-130, -162), (-130, -52)])
    fill(c, "#6b3a3f")
    d.poly(c, [(-380, -148), (-380, -220), (-190, -228), (-190, -160)])
    fill(c, "#7f463f")
    for i in range(6):
        d.rrect(c, -404 + i * 46, -128, 26, 34, 5)
        fill(c, "#2a1526")
    limb(c, [(150, -66), (60, -330)], 15, "#7f463f")
    limb(c, [(98, -220), (560, -214)], 3, "#7f463f")
    d.poly(c, [(-520, -30), (-560, 14), (-500, 40), (-548, 86), (-470, 130), (-430, 40)])                    # where it broke
    fill(c, "#2a1526")
    c.restore()


@_grows
@_alive(22, .05)
@_lit
def snailfish(c, x, y, s, t, left=False, look=(.3, 0), bones=0.0, mood="happy", squeeze=0.0):
    """The deepest fish: soft, pink, and a little like a sock. About 420 * s long; `bones` (0-1) lets us see inside."""
    c.save()
    c.translate(x, y + 9 * sin(t * 1.5) * s)
    c.scale((-s if left else s) * (1 + .10 * squeeze), s * (1 - .22 * squeeze))

    def tail(k, up):
        w = 24 * sin(t * 3.4 - k * 2.6) * k
        return (120 - 330 * k, w + up * (74 * (1 - k) ** .8 + 7))
    ks = [i / 9 for i in range(10)]
    body = [(196, 6), (178, -48), (138, -76)] + [tail(k, -1) for k in ks] + [tail(k, 1) for k in reversed(ks)] + [(150, 74), (184, 48)]
    blob(c, [(p[0], p[1] - 20 if i < 13 else p[1] + 18) for i, p in enumerate(body) if 3 <= i <= 22])       # a thin fin all around
    fill(c, "#ffd6e0", .45)
    blob(c, body)
    fill(c, "#f5a3b8")
    c.save()
    blob(c, body)
    c.clip()
    blob(c, [(200, -20), (170, -86), (100, -96), (-60, -70), (-230, -30), (-60, -26), (90, -22)])
    fill(c, "#ffc9d6")
    d.circle(c, 74, 34, 44)
    fill(c, "#e2788f", .55)
    c.restore()
    if bones > 0:
        for i in range(12):
            px, py = tail(i / 12, 0)
            limb(c, [(px, py - 16 * (1 - i / 13)), (px, py + 16 * (1 - i / 13))], 4, "#fff3f6")
        d.circle(c, 138, -4, 52)
        c.set_dash([9, 12])
        d.stroke(c, rgb("#fff3f6"), 5, bones)
        c.set_dash([])
    w = 16 * sin(t * 4)
    blob(c, [(70, 20), (30, 62 + w), (50, 92 + w), (92, 74 + w), (106, 34)])
    fill(c, "#ffdbe4", .95)
    faces.eye(c, 142, -22, .40, look, faces.blink(t, 0), 0, "#f5a3b8", mood == "surprised")
    c.move_to(150, 28)
    c.curve_to(162, 36, 178, 34, 190, 20)
    d.stroke(c, rgb("#8f3b52"), 6)
    d.circle(c, 122, 16, 11)
    fill(c, "#ff6f8a", .5)
    c.restore()


@_grows
@_alive(0, .02, .03, .07)
@_lit
def cucumber(c, x, y, s, t):
    """A sea cucumber out for a walk."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for i in range(7):
        st = 7 * sin(t * 2.4 - i * .9)
        limb(c, [(-78 + i * 26, -14), (-78 + i * 26 + st, 10)], 11, "#c98fc0")
    hump = 5 * sin(t * 2.4)
    blob(c, [(-112, -14), (-92, -56), (-20, -72 + hump), (60, -64 - hump), (112, -30), (96, -6), (0, -2)])
    fill(c, "#d9a3d0")
    blob(c, [(-98, -34), (-70, -58), (-10, -68 + hump), (62, -60 - hump), (90, -40), (0, -44)])
    fill(c, "#f2cbea")
    for i in range(4):
        limb(c, [(-60 + i * 34, -62), (-66 + i * 34, -92 + 5 * sin(t * 2 + i))], 9, "#d9a3d0")
    faces.eye(c, 82, -36, .26, (.4, 0), faces.blink(t + x, 0), 0, "#d9a3d0")
    c.restore()


@_grows
@_alive(0, .02, .03, .07)
@_lit
def amphipod(c, x, y, s, t, left=False, armour=0.0, holds=None, busy=1.0, inside=0.0):
    """
    A pale little animal like a shrimp, always busy. About 210 * s long.

    Parameters:
    armour (float): 0-1, a knight's shine.
    holds (callable): Draws what it carries, called with (c) at its front legs.
    inside (float): 0-1, shows the plastic threads in its belly.
    """
    c.save()
    c.translate(x, y - 4 * abs(sin(t * 7 * busy + x)) * s)
    c.scale(-s if left else s, s)
    base, dark, lit = (d_mix(a, b, armour) for a, b in (("#ffd9c2", "#aab8d0"), ("#e0a58f", "#6f7fa0"), ("#fff2e6", "#eef5ff")))
    for i in range(6):
        w = 10 * sin(t * 11 * busy + i * 1.2)
        limb(c, [(-46 + i * 20, 20), (-50 + i * 21 + w * .5, 42), (-40 + i * 21 + w, 60)], 7, dark)
    limb(c, [(-84, 22), (-112, 44), (-122, 38 + 6 * sin(t * 8))], 9, dark)
    c.push_group()
    for i in range(7):                                              # its plates, from tail to head
        a = math.pi * (1.06 - i * .135)
        px, py = 78 * cos(a) - 6, 26 - 58 * sin(a)
        r = 27 + 9 * sin(math.pi * (i + .6) / 7)
        d.circle(c, px, py + 6, r)
        fill(c, base if i % 2 else d_mix(base, dark, .35))
        d.circle(c, px + 3, py - 4, r * .62)
        fill(c, lit, .85)
    d.circle(c, 74, 6, 33)
    fill(c, base)
    c.pop_group_to_source()
    c.paint()
    if inside > 0:
        for i, col in enumerate(("#3f8fff", "#ff4f6f", "#2fd0b8", "#3f8fff")):
            c.move_to(-34 + i * 20, 8)
            c.curve_to(-30 + i * 20, -24, -8 + i * 18, 20, -8 + i * 20, -16)
            d.stroke(c, rgb(col), 5, inside)
    for q in (0, 1):
        c.move_to(92, -14 + q * 8)
        c.curve_to(124, -56 + q * 22, 148, -50 + q * 26 + 6 * sin(t * 5 + q), 172, -28 + q * 30 + 9 * sin(t * 4 + q))
        d.stroke(c, rgb(dark), 6)
    faces.eye(c, 80, 0, .34, (.5, .1), faces.blink(t + x, 0), 0, base)
    if armour > .5:                                                 # a small helmet with a feather
        blob(c, [(48, -10), (56, -44), (88, -46), (106, -14), (76, -20)])
        fill(c, "#8f9fc0", armour)
        blob(c, [(72, -44), (52, -84), (30, -78), (54, -58)])
        fill(c, "#e4304f", armour)
    if holds:
        c.save()
        c.translate(116, 30)
        holds(c)
        c.restore()
    c.restore()


def tubeworm(c, x, y, ln, t, i=0, s=1.0, awake=True):
    """A tube worm, `ln` tall, with red plumes and a small face."""
    sway = 16 * sin(t * 1.3 + i) * s
    top = (x + sway, y - ln)
    for off, col, w in ((0, "#cdbff0", 62), (11, "#f2ecff", 32)):
        c.move_to(x + off * s, y)
        c.curve_to(x + off * s, y - ln * .4, x + sway * .2 + off * s, y - ln * .7, top[0] + off * s, top[1])
        d.stroke(c, rgb(col), w * s)
    for j in range(5):
        a = -.9 + j * .45 + .09 * sin(t * 2.4 + j + i)
        limb(c, [(top[0], top[1] - 14 * s), (top[0] + 92 * s * sin(a), top[1] - (30 + 86 * cos(a)) * s)], 27 * s, "#e2304f" if j % 2 else "#ff5a6b")
    c.save()
    c.translate(top[0], top[1] + 44 * s)
    face(c, .40 * s, (.4 * sin(t * .8 + i), 0), faces.blink(t + i, 0), "happy" if awake else "asleep", "#b9a4d9", 34)
    c.restore()


@_grows
@_alive(0, .02, .03, .07)
@_lit
def clam(c, x, y, s, t):
    up = 9 + 7 * sin(t * 1.4 + x)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    blob(c, [(-70, 0), (-52, 30), (0, 40), (52, 30), (70, 0), (0, -8)])
    fill(c, "#d9c0b0")
    d.rrect(c, -52, -up - 6, 104, up + 14, 8)
    fill(c, "#7a2f4a")
    for q in (-1, 1):
        d.circle(c, q * 18, -up * .4, 6)
        fill(c, "#ffffff")
    blob(c, [(-70, -up), (-54, -up - 34), (0, -up - 52), (54, -up - 34), (70, -up), (0, -up + 6)])
    fill(c, "#f5e6da")
    for q in (-2, -1, 0, 1, 2):
        limb(c, [(q * 6, -up - 44), (q * 24, -up - 6)], 4, "#d9c0b0")
    c.restore()


@_grows
@_alive(22, .05)
@_lit
def turtle(c, x, y, s, t, left=False):
    """A turtle who has decided that we are not interesting."""
    c.save()
    c.translate(x, y + 12 * sin(t * 1.1))
    c.scale(-s if left else s, s)
    w = 38 * sin(t * 1.8)
    blob(c, [(-90, 20), (-160, 62 - w * .5), (-150, 78 - w * .5), (-70, 50)])
    fill(c, "#3f8f5f")
    blob(c, [(92, -20), (150, -62), (206, -58), (214, -22), (176, 6), (96, 24)])
    fill(c, "#6fc47f")
    faces.eye(c, 170, -34, .42, (-.2, 0), .52, 0, "#4fa868")
    limb(c, [(186, -8), (204, -14)], 5, INK)
    blob(c, [(-132, 26), (-104, -52), (0, -96), (98, -44), (118, 22), (0, 52)])
    fill(c, "#2f7a5a")
    blob(c, [(-112, 6), (-86, -52), (2, -86), (86, -42), (100, 4), (0, 18)])
    fill(c, "#4aa870")
    for px, py, r in ((-52, -30, 24), (6, -46, 28), (58, -22, 20), (-6, 0, 16)):
        faces.squircle(c, px, py, r, r * .72)
        fill(c, "#8fd98f")
    blob(c, [(70, 24), (24, 120 + w), (4, 128 + w), (14, 60), (26, 28)])
    fill(c, "#6fc47f")
    c.restore()


@_grows
@_alive(14, .05)
@_lit
def diver(c, x, y, s, t, tanks=5, head_up=False, wave=0.0):
    """A diver hanging in the water with a lot of tanks."""
    c.save()
    c.translate(x, y + 8 * sin(t * 1.2))
    c.scale(s, s)
    for i in range(tanks):
        q = (i - (tanks - 1) / 2) * 30
        d.rrect(c, q - 15, -62, 30, 120, 14)
        fill(c, ("#ffb03a", "#e4572e", "#2fb8c8")[i % 3])
        d.rrect(c, q - 6, -76, 12, 16, 4)
        fill(c, "#8f9fc0")
    k = 13 * sin(t * 2.6)
    for q in (-1, 1):
        limb(c, [(q * 18, 58), (q * 24, 120), (q * 22 + q * k, 172)], 30, "#26305c")
        blob(c, [(q * 22 + q * k - 17, 170), (q * 22 + q * k + 17, 170), (q * 26 + q * k + 24, 246), (q * 26 + q * k - 24, 246)])
        fill(c, "#ff7a3d")
    d.rrect(c, -40, -58, 80, 128, 34)
    fill(c, "#34407a")
    d.rrect(c, -40, -58, 40, 128, 34)
    fill(c, "#26305c")
    limb(c, [(-34, -34), (-78, 4), (-60, 46)], 24, "#26305c")
    limb(c, [(34, -34), (80, -8 - 40 * wave), (92 + 10 * sin(t * 8) * wave, 40 - 130 * wave)], 24, "#34407a")
    d.circle(c, 92 + 10 * sin(t * 8) * wave, 40 - 130 * wave, 14)
    fill(c, "#ffb03a")
    d.circle(c, 0, -96, 46)
    fill(c, "#34407a")
    d.rrect(c, -36, -124, 72, 44, 18)
    fill(c, "#ffb03a")
    d.rrect(c, -29, -118, 58, 32, 13)
    fill(c, "#d8f3ff")
    for q in (-1, 1):
        d.circle(c, q * 13, -102 - (4 if head_up else 0), 6)
        fill(c, INK)
    d.rrect(c, -16, -76, 32, 18, 8)
    fill(c, "#1b2348")
    bubbles(c, 22, -84, t, 6, 330, .9)
    c.restore()


@_grows
@_alive(9, .018, 0, .008)
@_lit
def trieste(c, x, y, s, t, mud=0.0):
    """The bathyscaphe of 1960: a long float full of gasoline with a small steel ball under it. About 760 * s wide."""
    c.save()
    c.translate(x, y + 5 * sin(t * 1.1))
    c.scale(s, s)
    d.rrect(c, -56, -232, 112, 100, 10)
    fill(c, "#d9dfec")
    d.rrect(c, -56, -232, 40, 100, 10)
    fill(c, "#b5bfd6")
    limb(c, [(-40, -232), (-40, -282), (40, -282), (40, -232)], 7, "#b5bfd6")
    limb(c, [(0, -282), (0, -330)], 5, "#b5bfd6")
    d.poly(c, [(0, -330), (58, -316), (0, -300)])
    fill(c, "#e4304f")
    d.rrect(c, -380, -142, 760, 168, 74)
    fill(c, "#c9d2e6")
    c.save()
    d.rrect(c, -380, -142, 760, 168, 74)
    c.clip()
    c.rectangle(-390, -150, 780, 62)
    fill(c, "#f5f8ff")
    c.rectangle(-390, -26, 780, 60)
    fill(c, "#e2553f")
    for i in range(1, 8):
        c.rectangle(-380 + i * 95, -150, 4, 190)
        fill(c, "#9fadc9", .8)
    c.restore()
    d.text(c, "TRIESTE", -190, -58, 44, col=rgb("#3a4a78"))
    for q in (-1, 1):
        d.rrect(c, q * 210 - 34, 18, 68, 62, 8)
        fill(c, "#8f9fc0")
        d.poly(c, [(q * 210 - 34, 78), (q * 210 + 34, 78), (q * 210 + 12, 108), (q * 210 - 12, 108)])
        fill(c, "#6f7fa0")
    for q in (-1, 1):
        limb(c, [(q * 40, 20), (q * 34, 60)], 11, "#6f7fa0")
    d.circle(c, 0, 96, 66)
    fill(c, "#8f9fc0")
    d.circle(c, 10, 86, 52)
    fill(c, "#b5c2dd")
    d.circle(c, 14, 98, 25)
    fill(c, "#5f6f96")
    d.circle(c, 14, 98, 17)
    fill(c, "#ffe9a0")
    if mud > 0:
        cloud(c, 0, 190, t, mud)
    c.restore()


def cloud(c, x, y, t, k, wide=620, col="#c9a98a"):
    """Fine mud that rises when something lands."""
    rnd = random.Random(5)
    for i in range(46):
        a, r = rnd.uniform(0, math.pi), rnd.uniform(.2, 1)
        px, py = x + wide * k * r * cos(a) + 12 * sin(t + i), y - wide * .5 * k * r * sin(a) * rnd.uniform(.5, 1)
        d.circle(c, px, py, (40 + 80 * r) * (.4 + .6 * k))
        fill(c, d_mix(col, "#7a5a55", rnd.random() * .7), .32 * min(1, 3 * k))


@_grows
@_alive(16, .10)
def bag(c, x, y, s, t, a=1.0):
    """A thin plastic bag that somebody let go of."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    w = 9 * sin(t * 1.3)
    for q in (-1, 1):
        c.move_to(q * 46, -54)
        c.curve_to(q * 50 + w, -130, q * 12 + w, -128, q * 14, -56)
        d.stroke(c, rgb("#dfeaf5"), 11)
    blob(c, [(-72, -52), (-20, -62 + w * .5), (26, -52), (74, -60), (84 + w, 30), (66, 92), (0, 78 + w), (-62, 96), (-84 - w * .5, 26)])
    fill(c, "#eef5fb")
    blob(c, [(-60, -40), (-30, -44), (-42, 30), (-54, 80), (-72, 30)])
    fill(c, "#c3d3e4")
    blob(c, [(18, -40), (40, -44), (30, 20), (44, 74), (18, 66)])
    fill(c, "#d3e0ee")
    c.pop_group_to_source()
    c.paint_with_alpha(.86 * a)
    c.restore()


def seabed(c, t, y=880, col=("#8f6b78", "#75566a", "#a88486"), seed=2, stones=True):
    """The flat, soft floor of the deep, filling the picture below y, with hills fading into the water behind it."""
    haze = light.air()["shade"]
    if y < d.H - 20:
        for k, (up, amp, fade_) in enumerate(((150, 74, .80), (74, 46, .62))):
            c.move_to(-20, d.H + 20)
            for px in range(-20, d.W + 41, 20):
                c.line_to(px, y - up + amp * sin(px / (330 - 90 * k) + seed + k * 2.2) + 14 * sin(px / 83 + k))
            c.line_to(d.W + 40, d.H + 20)
            c.close_path()
            fill(c, d_mix(d_mix(col[0], light.air()["rim"], .12), haze, fade_))
        rnd = random.Random(seed + 7)
        for i in range(9 if stones else 0):                                   # sponges and sea pens, small and far away
            px, h, q = rnd.uniform(40, d.W - 40), rnd.uniform(34, 80), rnd.choice((0, 1))
            col_, sway = d_mix(rnd.choice(("#ff8fb0", "#ffb35c", "#b08fff")), haze, .5), 5 * sin(t * .8 + i)
            if q:
                limb(c, [(px, y + 24), (px + sway * .5, y - h * .4), (px + sway, y - h)], 5, col_)
                for j in range(4):
                    for w in (-1, 1):
                        limb(c, [(px + sway * .7, y - h * (.3 + j * .17)), (px + sway + w * (17 - j * 3), y - h * (.44 + j * .17))], 4, col_)
            else:
                for w in (-1, 0, 1):
                    limb(c, [(px + w * 9, y + 24), (px + w * 13 + sway * .4, y - h * (.55 + .2 * (w == 0)))], 13, col_)
                    d.circle(c, px + w * 13 + sway * .4, y - h * (.55 + .2 * (w == 0)), 4)
                    fill(c, haze)
    for k, (off, amp) in enumerate(((0, 16), (56, 12))):
        c.move_to(-20, d.H + 20)
        for px in range(-20, d.W + 41, 20):
            c.line_to(px, y + off + amp * sin(px / 260 + k * 2) + 6 * sin(px / 70 + k))
        c.line_to(d.W + 40, d.H + 20)
        c.close_path()
        fill(c, col[k])
        for wide, a in ((30, .22), (9, .6)) if k == 0 else ((14, .16),):     # light along its edge
            for i, px in enumerate(range(-20, d.W + 41, 20)):
                (c.line_to if i else c.move_to)(px, y + off + wide / 2 + amp * sin(px / 260 + k * 2) + 6 * sin(px / 70 + k))
            d.stroke(c, rgb(d_mix(col[2], light.air()["rim"], .35)), wide, a)
    rnd = random.Random(seed)
    for i in range(26 if stones else 0):
        px, py, r = rnd.uniform(0, d.W), rnd.uniform(y + 40, d.H), rnd.uniform(6, 22)
        faces.squircle(c, px, py, r * 1.5, r * .6)
        fill(c, col[2], .6)
