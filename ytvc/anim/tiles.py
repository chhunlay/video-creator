"""Isometric tiles: a small slab with one idea standing on it."""
import math

from . import draw as d
from .cast import d_mix, fill, limb
from .beings import pop

SLABS = {"purple": ("#b04fd0", "#5a1f8a", "#7f33ad"), "orange": ("#ffb35c", "#a34a2a", "#d9703a"), "sand": ("#ffe0a0", "#c98a4a", "#f2b86a"),
         "blue": ("#4fb4f0", "#1f4fa0", "#2f7fd0"), "green": ("#5fcf72", "#2a7a4a", "#3fa85c"), "night": ("#3a3f8f", "#171a4a", "#262a6a"),
         "pink": ("#ff8fb0", "#a33a6b", "#d95a88"), "snow": ("#f2f7ff", "#9fb4e0", "#c9d8f5")}


def at(u, v, w):
    """A point on a tile of half-width w: u and v run from -1 to 1 along its two sides."""
    return (u - v) * w / 2, (u + v) * w / 4


def slab(c, u0, v0, u1, v1, w, z, h, top, left, right):
    """A box on a tile: its floor at height z, h tall, with a colour for each side you can see."""
    p = [at(u, v, w) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    up = [(x, y - z - h) for x, y in p]
    lo = [(x, y - z) for x, y in p]
    d.poly(c, [up[3], up[2], lo[2], lo[3]])
    fill(c, left)
    d.poly(c, [up[2], up[1], lo[1], lo[2]])
    fill(c, right)
    d.poly(c, up)
    fill(c, top)


def tile(c, x, y, w, t, since=0.0, color="purple", draw=None, depth=34, bob=7):
    """
    A tile that drops in at `since` seconds with a bounce and then floats.

    Parameters:
    x, y (float): Its middle on the screen.
    w (float): Half its width; 130-260 suits rows, 400 or more a whole scene.
    t (float): Seconds now.
    color (str): A name from SLABS.
    draw (callable): Draws what stands on it, called with (c, w), the origin in the tile's middle.
    """
    k = pop(t, since)
    if k <= .01:
        return
    c.save()
    c.translate(x, y + bob * math.sin(t * 1.5 + x) + 260 * (1 - min(1, k)))
    c.scale(k, k)
    top, left, right = SLABS[color]
    d.poly(c, [at(-1, 1, w), (0, w * .5), at(1, -1, w), (0, w * .5 + 130)])
    fill(c, "#0a0420", .25)
    slab(c, -1, -1, 1, 1, w, -depth, depth, top, left, right)
    if draw:
        draw(c, w)
    c.restore()


def house(c, u, v, w, s=1.0, wall=("#fff0d8", "#d9b48a"), roof="#e4572e", frost=0.0, lit=True):
    """A small house at (u, v) on a tile; `frost` (0-1) puts snow on it."""
    q, h = .13 * s, w * .11 * s
    slab(c, u - q, v - q, u + q, v + q, w, 0, h, wall[0], wall[1], wall[0])
    a, b, e, g = [(x, y - h) for x, y in (at(u - q * 1.15, v + q * 1.15, w), at(u + q * 1.15, v + q * 1.15, w), at(u + q * 1.15, v - q * 1.15, w),
                                          at(u - q * 1.15, v - q * 1.15, w))]
    r0, r1 = ((a[0] + g[0]) / 2, (a[1] + g[1]) / 2 - h * .85), ((b[0] + e[0]) / 2, (b[1] + e[1]) / 2 - h * .85)
    d.poly(c, [b, e, r1])
    fill(c, wall[0])
    d.poly(c, [g, e, r1, r0])
    fill(c, d_mix(roof, "#000000", .2))
    d.poly(c, [a, b, r1, r0])
    fill(c, d_mix(roof, "#ffffff", .92 * frost))
    x0, y0 = at(u - q * .1, v + q, w)
    for i in (-1, 1):
        d.poly(c, [(x0 + i * h * .32 - h * .13, y0 - h * .68 + i * h * .16), (x0 + i * h * .32 + h * .13, y0 - h * .55 + i * h * .16),
                   (x0 + i * h * .32 + h * .13, y0 - h * .22 + i * h * .16), (x0 + i * h * .32 - h * .13, y0 - h * .35 + i * h * .16)])
        fill(c, "#ffd45c" if lit else "#3a3f7a")


def tree(c, u, v, w, s=1.0, frost=0.0, t=0.0):
    x, y = at(u, v, w)
    k = w * .10 * s
    limb(c, [(x, y), (x, y - k * .7)], k * .22, "#6b3a35")
    for i in range(3):
        b, hw = y - k * (.4 + i * .52), k * (.72 - i * .17)
        sway = k * .02 * math.sin(t * 1.6 + u * 9) * i
        d.poly(c, [(x - hw + sway, b), (x + hw + sway, b), (x + sway * 2, b - k * .95)])
        fill(c, d_mix("#1f8a5b", "#dcecff", frost * .85))
        d.poly(c, [(x + sway, b), (x + hw + sway, b), (x + sway * 2, b - k * .95)])
        fill(c, d_mix("#35b56f", "#ffffff", frost * .85))
