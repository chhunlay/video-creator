"""Light and depth for films: coloured lights on the ground, a bright edge and a shadow side on things, and blurred shapes near the camera."""
import colorsys
import math
import random
from functools import lru_cache

import cairo
from PIL import Image, ImageFilter

from . import draw as d, move
from .cast import blob, d_mix, fill, limb, rgb

sin, cos, TAU = math.sin, math.cos, 2 * math.pi
SOFT = 4                                                                      # blurred layers are drawn this much smaller
PLAIN = {"rim": "#ffffff", "shade": "#1a0f4a", "power": .6}
_air = dict(PLAIN)                                                            # the light of the scene being drawn


def air(rim=None, shade=None, power=None):
    """
    Sets the light that lit() uses, or reads it when called without arguments.

    Every background sets it as it is painted, so whatever stands in front of it catches the right light.
    """
    for key, value in (("rim", rim), ("shade", shade), ("power", power)):
        if value is not None:
            _air[key] = value
    return dict(_air)


def reset():
    """Plain light again. Called for every frame: a worker draws frames of different scenes one after another."""
    _air.update(PLAIN)


def turned(col, degrees, lighter=0.0):
    """The same colour a few steps around the colour wheel."""
    h, l, s = colorsys.rgb_to_hls(*rgb(col))
    return "#%02x%02x%02x" % tuple(round(255 * v) for v in colorsys.hls_to_rgb((h + degrees / 360) % 1, min(1, l + lighter), min(1, s * 1.1)))


def wash(c, *spots):
    """Large soft coloured lights over the background. Each spot is (x, y, radius, colour, strength)."""
    for x, y, r, col, a in spots:
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        for at, k in ((0, 1), (.35, .62), (.7, .2), (1, 0)):
            g.add_color_stop_rgba(at, *rgb(col), a * k)
        c.set_source(g)
        c.paint()


def _moved(pattern, dx, dy):
    """The same painted group, shifted: its silhouette is cut away to leave only an edge."""
    m = pattern.get_matrix()
    pattern.set_matrix(cairo.Matrix(1, 0, 0, 1, -dx, -dy) * m)
    return pattern, m


def lit(c, paint, size=1.0, side=(1, -1), rim=None, shade=None, power=None):
    """
    Draws something with a bright edge towards the light and a shadow on its other side.

    Parameters:
    paint (callable): Draws it, called with (c). Soft glows belong outside, or they get an edge too.
    size (float): How large it is; the edges get wider with it.
    side (tuple): Where the light comes from: (1, -1) is the top right.
    """
    now = _air
    rim, shade, power = rim or now["rim"], shade or now["shade"], now["power"] if power is None else power
    c.push_group()
    paint(c)
    g = c.pop_group()
    c.set_source(g)
    c.paint()
    for col, reach, sign, a in ((shade, 13 * size ** .6, 1, .42 * power), (rim, 5.5 * size ** .6, -1, power)):
        c.push_group()
        c.set_source_rgb(*rgb(col))
        c.mask(g)
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        shifted, before = _moved(g, sign * side[0] * reach, sign * side[1] * reach)
        c.set_source(shifted)
        c.paint()
        g.set_matrix(before)
        c.pop_group_to_source()
        c.paint_with_alpha(min(1, a))


def _soften(paint, blur, w, h):
    """A picture of w x h painted small and blurred, as a pattern in full-size coordinates."""
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, w // SOFT, h // SOFT)
    b = cairo.Context(small)
    b.scale(1 / SOFT, 1 / SOFT)
    paint(b)
    small.flush()
    im = Image.frombuffer("RGBA", (w // SOFT, h // SOFT), bytes(small.get_data()), "raw", "RGBA", small.get_stride(), 1)
    data = bytearray(im.filter(ImageFilter.GaussianBlur(blur / SOFT)).tobytes())
    return cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, w // SOFT, h // SOFT)


PAD = 160


def _rocks(c, rnd, col):
    for x0, y0, n in ((-60, 1120, 5), (d.W + 60, 1140, 5), (d.W + 40, -60, 3), (-70, -50, 3)):
        for i in range(n):
            r = rnd.uniform(110, 250) * (1 if y0 > 0 else .7)
            x = x0 + (1 if x0 < 500 else -1) * i * rnd.uniform(60, 105)
            y = y0 + rnd.uniform(-30, 40) + i * 26 * (1 if y0 > 0 else -1)
            blob(c, [(x + r * (1 + .25 * sin(k * 2.3 + i)) * cos(k * TAU / 8), y + r * (1 + .2 * cos(k * 1.9 + i)) * sin(k * TAU / 8)) for k in range(8)])
            fill(c, col)


def _kelp(c, rnd, col):
    for base, way in ((-40, 1), (d.W + 40, -1)):
        for i in range(5):
            x, h = base + way * i * rnd.uniform(38, 70), rnd.uniform(360, 760) * (1 - i * .13)
            pts = [(x + way * 60 * sin(k * 1.1 + i), 1160 - h * k / 6) for k in range(7)]
            limb(c, pts, 26, col)
            for k in range(1, 7):
                px, py = pts[k]
                for q in (-1, 1):
                    blob(c, [(px, py), (px + q * 60, py - 44), (px + q * 118, py - 26), (px + q * 62, py + 14)])
                    fill(c, col)


def _leaves(c, rnd, col):
    for x0, y0, way in ((-60, -40, 1), (d.W + 60, -40, -1), (-70, 1130, 1), (d.W + 70, 1140, -1)):
        for i in range(12 if y0 < 0 else 9):
            x, y = x0 + way * rnd.uniform(0, 330), y0 + (1 if y0 < 0 else -1) * rnd.uniform(0, 150)
            a, s = rnd.uniform(0, TAU), rnd.uniform(70, 130)
            c.save()
            c.translate(x, y)
            c.rotate(a)
            blob(c, [(-s, 0), (-s * .3, -s * .42), (s, 0), (-s * .3, s * .42)])
            fill(c, col)
            c.restore()


def _branches(c, rnd, col):
    c.save()
    c.rectangle(-PAD, -PAD, d.W + 2 * PAD, PAD + d.H / 2)
    c.clip()
    _leaves(c, rnd, col)
    c.restore()


NEAR = {"rocks": _rocks, "kelp": _kelp, "leaves": _leaves, "branches": _branches}


@lru_cache(maxsize=12)
def _near(kind, col, seed, blur):
    def paint(b):
        b.translate(PAD, PAD)
        NEAR[kind](b, random.Random(seed), col)
    return _soften(paint, blur, d.W + 2 * PAD, d.H + 2 * PAD)


def _place(c, surf, x, y, a, scale=1.0):
    c.save()
    c.translate(x, y)
    c.scale(SOFT * scale, SOFT * scale)
    c.set_source_surface(surf, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint_with_alpha(a)
    c.restore()


def near(c, t, kind="rocks", col="#05020f", a=.94, seed=1, blur=26, sway=1.0):
    """Dark blurred shapes at the corners, close to the camera: we look past them into the scene. `kind`: rocks, kelp, leaves or branches."""
    dx, dy = move.shift(.9)                                                   # closer than the scene, so the camera moves it more
    _place(c, _near(kind, col, seed, blur), -PAD + 44 * sway * sin(t * .5 + seed) + max(-90, min(90, dx)), -PAD + 26 * sway * cos(t * .41 + seed) + max(-90, min(90, dy)), a)


@lru_cache(maxsize=24)
def _disc(col):
    def paint(b):
        d.circle(b, 100, 100, 58)
        fill(b, col)
    return _soften(paint, 14, 200, 200)


def bokeh(c, t, cols=("#7fe8ff", "#c98aff"), n=9, seed=4, a=.22, rise=46):
    """A few large soft lights floating between us and the scene."""
    rnd = random.Random(seed)
    for i in range(n):
        s, x0, y0 = rnd.uniform(.35, 1.25), rnd.uniform(-100, d.W), rnd.uniform(0, d.H + 300)
        x = x0 + 80 * sin(t * .4 + i) + move.shift(1.4 * s)[0]
        y = (y0 - t * rise * s) % (d.H + 300) - 200
        _place(c, _disc(cols[i % len(cols)]), x, y, a * (.6 + .4 * sin(t * .8 + i * 2)), s)


def tint(col, k=.5):
    """A colour halfway into the shadow of the scene, for shapes further away."""
    return d_mix(col, _air["shade"], k)
