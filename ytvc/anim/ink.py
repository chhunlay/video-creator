"""The ink look: black outlines, one curved shadow, handwriting, dull colours and one light that glows. In a film script: from ytvc.anim.ink import *"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .kit import *  # noqa: F401, F403 - a film needs only this import
from .kit import H, TAU, W, blob, box, cairo, d, ease, faces, fill, lerp, limb, math, move, pi, rgb, rng, sin, sky  # noqa: F401

HERE = Path(__file__).resolve().parent
FONT = str(HERE / "PatrickHand-Regular.ttf")
LINE = "#0d0b10"
SKIN, WHITE, WOOD, STEEL, GLOW = "#e8c0a0", "#ece9e2", "#6b4a35", "#6a7078", "#ffe27a"


@lru_cache(maxsize=600)
def _word(s, size, col):
    f = ImageFont.truetype(FONT, size)
    ink = tuple(int(v * 255) for v in rgb(col))
    im = Image.new("RGBA", (int(f.getlength(s)) + 24, int(size * 1.6)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, size * .15), s, font=f, fill=ink, stroke_width=max(1, size // 40), stroke_fill=ink)
    data = bytearray(im.tobytes("raw", "BGRa"))
    return cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), im.width, im.height, data


def wide(s, size):
    return ImageFont.truetype(FONT, size).getlength(s)


def hand(c, s, x, y, size=60, col="#ffffff", anchor="c", a=1.0):
    """One line of handwriting centred on y."""
    if s and a > 0:
        surf, w, h, _ = _word(s, int(size), col)
        c.set_source_surface(surf, x - {"c": w / 2, "l": 12, "r": w - 12}[anchor], y - h / 2)
        c.paint_with_alpha(min(1, a))


def writes(c, s, t, start=0.0, speed=22, size=84, col="#ffffff", y=540):
    """A line that is written letter by letter in the middle."""
    hand(c, s[:max(0, int((t - start) * speed))], 960 - wide(s, size) / 2, y, size, col, "l")


def shape(c, path_, col, w=7, dark=.24, off=(-26, -16)):
    """Fills a path, puts one curved shadow on its right side, and draws its black outline."""
    c.save()
    c.new_path()
    path_(c)
    c.clip()
    c.set_source_rgb(*rgb(col))
    c.paint()
    if dark:
        c.new_path()
        c.rectangle(-4000, -4000, 8000, 8000)
        c.translate(*off)
        path_(c)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.set_source_rgba(.05, .03, .10, dark)
        c.fill()
    c.restore()
    if w:
        c.new_path()
        path_(c)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        d.stroke(c, rgb(LINE), w)


def block(c, x, y, w, h, col, r=8, line_=7, dark=.24, off=(-26, -16)):
    shape(c, lambda c: d.rrect(c, x, y, w, h, max(r, .1)), col, line_, dark, off)


def ball(c, x, y, r, col, line_=7, dark=.24):
    def p(c):
        c.new_sub_path()
        c.arc(x, y, r, 0, TAU)
    shape(c, p, col, line_, dark, (-r * .3, -r * .14))


def poly(c, pts, col, line_=7, dark=.24, off=(-26, -16)):
    def p(c):
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.close_path()
    shape(c, p, col, line_, dark, off)


def soft(c, pts, col, line_=7, dark=.24, off=(-22, -10)):
    shape(c, lambda c: blob(c, pts), col, line_, dark, off)


def noodle(c, a, z, bend=40, w=11, col=LINE):
    """A thin arm or leg from a to z that bends sideways."""
    mx, my = (a[0] + z[0]) / 2, (a[1] + z[1]) / 2
    n = math.hypot(z[0] - a[0], z[1] - a[1]) or 1
    qx, qy = mx - (z[1] - a[1]) / n * bend, my + (z[0] - a[0]) / n * bend
    c.move_to(*a)
    c.curve_to(lerp(a[0], qx, .67), lerp(a[1], qy, .67), lerp(z[0], qx, .67), lerp(z[1], qy, .67), *z)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    d.stroke(c, rgb(col), w)


def face_(c, r, t, mood="calm", look=(0, 0), talk=False):
    """Two ink eyes, brows and a mouth around (0, 0) in a head of radius r."""
    k = r / 100
    shut = mood == "sleepy" and t % 3.1 > 1.2 or mood == "asleep" or faces.blink(t, 0) > .5
    for q in (-1, 1):
        x, y = q * 33 * k + 12 * look[0] * k, -6 * k + 8 * look[1] * k
        if shut:
            noodle(c, (x - 13 * k, y), (x + 13 * k, y), -7 * k, 6 * k)
        else:
            faces.squircle(c, x, y, 9 * k, 14 * k)
            fill(c, LINE)
            if mood == "sleepy":
                noodle(c, (x - 16 * k, y - 11 * k), (x + 16 * k, y - 11 * k), 0, 6 * k)
        tilt = {"angry": 11, "worried": -11, "suspicious": 9 * q}.get(mood, 0) * k
        up = {"wow": -14, "suspicious": -8 * (q > 0)}.get(mood, 0) * k
        noodle(c, (x - 17 * k, y - 34 * k + up + q * tilt), (x + 17 * k, y - 34 * k + up - q * tilt), -5 * k, 6 * k)
    mx, my = 12 * look[0] * k, 42 * k
    if talk and sin(t * 17) > -.2 or mood == "wow":
        faces.squircle(c, mx, my, 13 * k, 15 * k)
        fill(c, "#5a1a22")
        faces.squircle(c, mx, my, 13 * k, 15 * k)
        d.stroke(c, rgb(LINE), 5 * k)
    else:
        noodle(c, (mx - 20 * k, my), (mx + 20 * k, my), {"happy": 16, "worried": -14, "angry": -12, "suspicious": -5}.get(mood, 0) * k, 6 * k)


def someone(c, x, y, s, t, coat="#4a5a78", skin=SKIN, hair="#3a2a24", mood="calm", look=(0, 0), near=(70, -150), far=(-70, -150), talk=False, walk=False, tie=None):
    """A person who stands on (x, y): a round-square head, a bean body, thin black arms and legs. near, far: where the hands are."""
    c.save()
    c.translate(x, y - 5 * abs(sin(t * 6)) * walk)
    c.scale(s, s)
    for q in (-1, 1):
        noodle(c, (q * 26, -120), (q * 30 + 34 * sin(t * 6 + q) * walk, 0), 0, 11)
        noodle(c, (q * 30 + 34 * sin(t * 6 + q) * walk, 0), (q * 30 + 26 + 34 * sin(t * 6 + q) * walk, 0), 0, 13)
    noodle(c, (-52, -270), far, 34, 11)
    soft(c, [(-78, -330), (78, -330), (104, -120), (0, -78), (-104, -120)], coat)
    if tie:
        poly(c, [(-14, -312), (14, -312), (20, -200), (0, -180), (-20, -200)], tie, 5, 0)
    c.save()
    c.translate(0, -415 + 3 * sin(t * 2))
    c.rotate(.02 * sin(t * 1.3))
    shape(c, lambda c: faces.squircle(c, 0, 0, 104, 98), skin, 7, .2, (-30, -10))
    face_(c, 104, t, mood, look, talk)
    soft(c, [(-118, -8), (-112, -92), (-20, -132), (94, -112), (118, -12), (84, -44), (10, -58), (-70, -46)], hair, 7, .2)
    c.restore()
    noodle(c, (52, -270), near, -34, 11)
    ball(c, near[0], near[1], 13, skin, 5, 0)
    c.restore()


def penny(c, x, y, s, t, mood="happy", look=(0, 0), talk=False, near=(120, -60), far=(-120, -60), run=False):
    """Our guide: a small copper coin with sneakers."""
    c.save()
    c.translate(x, y + 5 * sin(t * 5))
    c.scale(s, s)
    for q in (-1, 1):
        fx = q * 36 + 40 * sin(t * 13 + q * 1.6) * run
        noodle(c, (q * 34, 80), (fx, 150), q * 8, 10)
        soft(c, [(fx - 22, 138), (fx + 24, 138), (fx + 48, 168), (fx - 24, 168)], "#e9e5da", 6, .2)
    noodle(c, (-88, 20), far, -26, 10)
    ball(c, 0, 0, 104, "#b8693a")
    d.circle(c, 0, 0, 84)
    d.stroke(c, rgb("#8a4526"), 6)
    face_(c, 92, t, mood, look, talk)
    noodle(c, (88, 20), near, 26, 10)
    c.restore()


def talks(c, t, s, x, y, start=0.0, hold=9.0, size=54, tail=(-40, 90), typed_=True):
    """A white bubble with an ink outline, its words are written."""
    if not start <= t < start + hold:
        return
    w, h = wide(s, size) / 2 + 36, size * .85
    dx, dy = move.keep_in(c, x, y, w, h)
    c.save()
    c.translate(x + dx, y + dy)

    def p(c):
        q = 1 if tail[1] > 0 else -1
        px = max(-w + 40, min(w - 40, tail[0] * .5))
        c.move_to(-w + 22, -h)
        if q < 0:
            c.line_to(px - 16, -h)
            c.line_to(*tail)
            c.line_to(px + 18, -h)
        c.line_to(w - 22, -h)
        c.curve_to(w, -h, w, -h, w, -h + 22)
        c.line_to(w, h - 22)
        c.curve_to(w, h, w, h, w - 22, h)
        if q > 0:
            c.line_to(px + 18, h)
            c.line_to(*tail)
            c.line_to(px - 16, h)
        c.line_to(-w + 22, h)
        c.curve_to(-w, h, -w, h, -w, h - 22)
        c.line_to(-w, -h + 22)
        c.curve_to(-w, -h, -w, -h, -w + 22, -h)
        c.close_path()
    shape(c, p, "#ffffff", 6, 0)
    hand(c, s[:int((t - start) * 30) + 1] if typed_ else s, -wide(s, size) / 2, 0, size, LINE, "l")
    c.restore()


def dark(c, lights=(), k=.62, col="#0b1030"):
    """Night over everything drawn so far; lights: (x, y, radius, strength 0-1, colour) stay visible and glow."""
    c.push_group()
    c.rectangle(-400, -400, W + 800, H + 800)
    fill(c, col, k)
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    for x, y, r, a, _ in lights:
        g = cairo.RadialGradient(x, y, r * .12, x, y, r)
        g.add_color_stop_rgba(0, 0, 0, 0, a)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g)
        c.paint()
    c.pop_group_to_source()
    c.paint()
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    for x, y, r, a, colour in lights:
        g = cairo.RadialGradient(x, y, 0, x, y, r * .8)
        g.add_color_stop_rgba(0, *rgb(colour), .34 * a)
        g.add_color_stop_rgba(1, *rgb(colour), 0)
        c.set_source(g)
        c.paint()
    c.restore()


def corners(c, a=.55):
    """The dark corners every picture has."""
    g = cairo.RadialGradient(960, 520, 520, 960, 540, 1240)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, .02, .01, .05, a)
    c.set_source(g)
    c.paint()


def bolt(c, x, y, s, t, turn=0.0):
    """The beep: a ball of light with a burning tail to its left."""
    c.save()
    c.translate(x, y)
    c.rotate(turn)
    c.scale(s, s)
    for r0, col, a in ((1.0, "#e8b93a", .55), (.72, "#ffe27a", .85), (.42, "#fffbe0", 1)):
        pts = [(80 * r0, 0), (30 * r0, -84 * r0)]
        pts += [(-90 * i * r0 - 46, (-66 + 44 * (i % 2) - 10 * i + 16 * sin(t * 23 + i * 2)) * r0) for i in range(1, 5)]
        pts += [(-520 * r0 + 40 * sin(t * 19), 0)]
        pts += [(-90 * i * r0 - 46, (66 - 44 * (i % 2) + 10 * i + 16 * sin(t * 21 + i * 3)) * r0) for i in range(4, 0, -1)]
        pts += [(30 * r0, 84 * r0)]
        blob(c, pts)
        fill(c, col, a)
    c.restore()


def wall(c, col, floor_="#3a2f36", y=820):
    box(c, -300, -300, W + 600, H + 600, col)
    c.save()                                              # the large soft shadow on the wall that every room has
    c.rectangle(-300, -300, W + 600, y + 300)
    c.clip()
    c.move_to(-300, y - 90)
    c.curve_to(500, y - 330, 1400, y - 330, 2300, y - 90)
    c.line_to(2300, y + 10)
    c.line_to(-300, y + 10)
    c.close_path()
    fill(c, "#000000", .16)
    c.restore()
    box(c, -300, y, W + 600, 700, floor_)
    limb(c, [(-300, y), (W + 300, y)], 7, LINE)
