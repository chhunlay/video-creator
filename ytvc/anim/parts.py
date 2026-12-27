"""The bold style's versions of the pieces charts and titles are made of: icons, discs, cards, bars, slices, headings."""
import math

import cairo

from . import draw as d
from .cast import d_mix, fill, rgb
from .icons import icon as flat_icon

INK = "#241046"
CREAM = "#fff3df"
# blue, red, green, yellow, purple, orange, navy, grey, as (base, shadow, light)
TONES = {"blue": ("#3f8bff", "#2a5fd0", "#86bcff"), "red": ("#ff5a5f", "#c8365a", "#ff9a86"),
         "green": ("#2fc18c", "#1b8f7a", "#86ecb4"), "yellow": ("#ffc63d", "#ee8f2e", "#ffe794"),
         "purple": ("#a468f0", "#7340c4", "#d0a2ff"), "orange": ("#ff8a3d", "#d95a3a", "#ffbd76"),
         "navy": ("#4657b8", "#2f3a8a", "#7f90ea"), "grey": ("#a9a6d0", "#7f7bb0", "#d6d4f0")}
ORDER = ("blue", "red", "green", "yellow", "purple", "orange")


def tones(item, i):
    """The colours of item number i: its own "color", or the next one in turn."""
    return TONES[item.get("color") or ORDER[i % len(ORDER)]]


def glow(c, x, y, r, col, alpha):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for at, k in ((0, 1), (.45, .4), (1, 0)):
        g.add_color_stop_rgba(at, *rgb(col), alpha * k)
    c.set_source(g)
    d.circle(c, x, y, r)
    c.fill()


def icon(c, name, x, y, size, k=1.0, rot=0.0):
    """
    An icon with a shadow side and a lit edge; same arguments as icons.icon.

    The light is painted only where the flat icon already is, so every icon gets it without being redrawn.
    """
    if k <= 0:
        return
    r = size * k * .85
    c.new_path()
    c.save()
    c.rectangle(x - r, y - r, 2 * r, 2 * r)
    c.clip()
    c.push_group()
    flat_icon(c, name, x, y, size, k, rot)
    c.set_operator(cairo.OPERATOR_ATOP)
    d.poly(c, [(x - r, y - r), (x - r * .22, y - r), (x + r * .12, y + r), (x - r, y + r)])
    fill(c, "#3a0f6b", .24)
    d.poly(c, [(x + r * .34, y - r), (x + r, y - r), (x + r, y + r), (x + r * .60, y + r)])
    fill(c, "#fff0c8", .22)
    g = cairo.LinearGradient(0, y - r * .6, 0, y + r * .7)
    g.add_color_stop_rgba(0, 1, .95, .8, .12)
    g.add_color_stop_rgba(.5, 1, .95, .8, 0)
    g.add_color_stop_rgba(1, .2, .03, .4, .20)
    c.set_source(g)
    c.paint()
    c.pop_group_to_source()
    c.paint()
    c.restore()


def badge(c, x, y, r, tone, k=1.0):
    """A pale disc in light with a coloured rim and a halo, scaled by k (pop-in)."""
    base, dark, lit = tone
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    glow(c, 0, 0, r * 1.75, base, .42)
    d.circle(c, 0, 12, r + 3)
    fill(c, "#12062b", .35)
    d.circle(c, 0, 0, r + 3)
    fill(c, dark)
    c.arc(0, 0, r + 3, -math.pi * .5, math.pi * .28)
    d.stroke(c, rgb(lit), 7)
    d.circle(c, 0, 0, r - 7)
    fill(c, CREAM)
    c.save()
    d.circle(c, 0, 0, r - 7)
    c.clip()
    d.circle(c, r * .22, -r * .18, r * 1.02)
    c.rectangle(-2 * r, -2 * r, 4 * r, 4 * r)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    fill(c, "#f0c9a8", .75)
    c.restore()
    c.restore()


def heading(c, t, s, y=120, start=0.0):
    """A coral ribbon with a dark lower edge that pops in at `start`."""
    if not s:
        return
    k = d.pop(d.win(t, start, .45))
    size = d.fit_size(s, 56, d.W - 400)
    w = d.text_width(s, size) + 120
    c.save()
    c.translate(d.W / 2, y)
    c.scale(k, k)
    for dy, col, a in ((20, "#12062b", .35), (9, "#a82a55", 1), (0, "#ff5f5f", 1)):
        d.rrect(c, -w / 2, -50 + dy, w, 100, 50)
        fill(c, col, a)
    d.rrect(c, -w / 2 + 34, -42, w - 68, 9, 4)
    fill(c, "#ffb39a", .9)
    d.text(c, s, 0, 0, size, col=d.WHITE)
    c.restore()


def big_text(c, s, x, y, size, max_w=None, scale=1.0, face="#ffffff", side="#3a1470", alpha=1.0):
    """Heavy letters with a thick side below them, readable on any backdrop."""
    if max_w:
        size = d.fit_size(s, size, max_w, "ExtraBold")
    depth = max(3, int(size * .075))
    for dx, dy in ((-4, 0), (4, 0), (0, -4), (-3, -3), (3, -3)):
        d.text(c, s, x + dx, y + dy, size, "ExtraBold", rgb(side), alpha, scale=scale)
    for i in range(depth, 0, -2):
        for dx in (-4, 0, 4):
            d.text(c, s, x + dx, y + i, size, "ExtraBold", rgb(side), alpha, scale=scale)
    d.text(c, s, x, y, size, "ExtraBold", rgb(face), alpha, scale=scale)


def title(c, t, lines, size, y):
    """The words of a title card, line by line; returns the y below them."""
    step = size * 1.16
    top = y - (len(lines) - 1) * step / 2
    for i, line in enumerate(lines):
        k = d.pop(d.win(t, .12 + i * .14, .5))
        if t >= .12 + i * .14:
            big_text(c, line, d.W / 2, top + i * step, size, scale=k, face="#ffd45c" if i == len(lines) - 1 and i else "#ffffff")
    return top + (len(lines) - 1) * step + size * .62


def arrow(c, x0, x1, y, k, t):
    """A line of light from x0 to x1, grown to share k, with dashes running along it."""
    if k <= 0:
        return
    x = x0 + (x1 - x0) * k
    for w, a in ((30, .10), (18, .18)):
        c.move_to(x0, y)
        c.line_to(x, y)
        d.stroke(c, rgb("#ffd45c"), w, a)
    c.set_dash([20, 16], -t * 70)
    c.move_to(x0, y)
    c.line_to(x - 12, y)
    d.stroke(c, rgb("#ffe9b0"), 9)
    c.set_dash([])
    d.poly(c, [(x + 12, y), (x - 20, y - 24), (x - 12, y), (x - 20, y + 24)])
    fill(c, "#ffd45c")


def card(c, x, top, w, h, tone, draw_icon, t):
    """One side of a comparison: a coloured scene for the icon on top, a pale panel for the words below."""
    base, dark, lit = tone
    split = h * .54
    d.rrect(c, x - w / 2, top + 20, w, h, 44)
    fill(c, "#12062b", .38)
    d.rrect(c, x - w / 2, top, w, h, 44)
    fill(c, CREAM)
    c.save()
    d.rrect(c, x - w / 2, top, w, h, 44)
    c.clip()
    c.save()
    c.rectangle(x - w / 2, top, w, split)
    c.clip()
    c.rectangle(x - w / 2, top, w, split)
    fill(c, base)
    for r, a in ((330, .35), (240, .35), (150, .5)):
        d.circle(c, x, top + split * .52, r + 6 * math.sin(t * 1.6 + r))
        fill(c, lit, a)
    c.restore()
    c.rectangle(x - w / 2, top + split - 12, w, 12)
    fill(c, dark)
    c.rectangle(x - w / 2, top + h - 16, w, 16)
    fill(c, "#f0c9a8")
    c.restore()
    draw_icon()


def bar(c, x, base_y, w, h, full, tone):
    """A solid column with a lit top and side, standing in a pale track `full` pixels tall."""
    base, dark, lit = tone
    d.rrect(c, x - w / 2, base_y - full, w, full, 18)
    fill(c, "#ffffff", .07)
    if h < 1:
        return
    glow(c, x, base_y - h, w * 1.1, base, .35)
    c.save()
    d.rrect(c, x - w / 2, base_y - h, w, h + 30, min(18, h / 2 + 1))
    c.clip()
    c.rectangle(x - w / 2, base_y - h, w, h)
    fill(c, base)
    c.rectangle(x - w / 2, base_y - h, w * .24, h)
    fill(c, dark)
    c.rectangle(x + w * .34, base_y - h, w * .16 + 1, h)
    fill(c, lit)
    c.rectangle(x - w / 2, base_y - h, w, 14)
    fill(c, d_mix(lit, "#ffffff", .45))
    c.restore()


def slices(c, cx, cy, r, parts, t):
    """A thick ring of slices; parts = [(start angle, end angle, tones)]."""
    glow(c, cx, cy, r * 1.6, "#a468f0", .35)

    def ring(a, b, r1, r0, y):
        c.new_sub_path()
        c.arc(cx, y, r1, a, b)
        c.arc_negative(cx, y, r0, b, a)
        c.close_path()
    for a, b, (base, dark, lit) in parts:
        ring(a, b, r, r * .52, cy + 26)
        fill(c, dark)
    for a, b, (base, dark, lit) in parts:
        ring(a, b, r, r * .52, cy)
        fill(c, base)
        ring(a, b, r, r * .91, cy)
        fill(c, lit)
        ring(a, b, r * .60, r * .52, cy)
        fill(c, dark, .55)
    if len(parts) > 1:
        for a, _, _ in parts:
            c.move_to(cx + r * .52 * math.cos(a), cy + r * .52 * math.sin(a))
            c.line_to(cx + r * math.cos(a), cy + r * math.sin(a))
            d.stroke(c, rgb("#2a1666"), 7)


def versus(c, x, y, k, t):
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    c.rotate(.05 * math.sin(t * 2.2))
    for grow, col in ((14, "#b8452e"), (0, "#ffc63d")):
        d.poly(c, [((92 + grow if i % 2 else 72 + grow) * math.cos(i * math.pi / 12),
                    (92 + grow if i % 2 else 72 + grow) * math.sin(i * math.pi / 12)) for i in range(24)])
        fill(c, col)
    d.text(c, "VS", 0, 2, 60, "ExtraBold", rgb(INK))
    c.restore()
