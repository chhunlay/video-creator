"""The things an "idea" or "split" shot can show, each drawn around (0, 0) within about 250 pixels, and moving."""
import math
import random

import cairo

from . import draw as d
from . import parts
from .cast import blob, d_mix, fill, limb, rgb, solid
from .faces import INK, squircle

PINK, YELLOW, WHITE = "#d65ad6", "#ffd45c", "#ffffff"


def _brain(c, col=PINK):
    out = [(-190, -10), (-166, -120), (-76, -172), (40, -180), (140, -144), (198, -60), (190, 28), (126, 76), (50, 84), (-26, 108),
           (-116, 96), (-178, 50)]
    parts.glow(c, 0, -30, 330, col, .5)
    blob(c, out)
    fill(c, d_mix(col, "#2a0f4d", .42))
    blob(c, out)
    d.stroke(c, rgb(col), 10)
    for q in ([(-150, -40), (-100, -90), (-50, -40), (-88, 4)], [(-50, -140), (0, -90), (-12, -40), (38, -14)],
              [(50, -150), (62, -90), (126, -88), (114, -40)], [(-76, 50), (-26, 14), (38, 50), (100, 26)],
              [(140, -26), (102, 0), (126, 38), (76, 52)]):
        c.move_to(*q[0])
        c.curve_to(*q[1], *q[2], *q[3])
        d.stroke(c, rgb(col), 9, .75)


def brain(c, t):
    _brain(c)
    for i, (x, y) in enumerate(((-110, -60), (-20, -110), (90, -100), (130, -10), (-60, 40), (30, 30))):
        k = max(0, math.sin(t * 2.2 + i * 1.7)) ** 2
        parts.glow(c, x, y, 60, YELLOW, k)
        d.circle(c, x, y, 9)
        fill(c, d_mix(PINK, "#fff3b8", k))


def alarm(c, t):
    """A brain with its alarm going off."""
    _brain(c)
    for i in range(3):
        k = (t * .7 + i / 3) % 1
        d.circle(c, 30, -10, 24 + 170 * k)
        d.stroke(c, rgb("#ff5a5f"), 8, .8 * (1 - k))
    beat = .5 + .5 * math.sin(t * 9)
    parts.glow(c, 30, -10, 110, "#ff3b4a", .5 + .5 * beat)
    d.circle(c, 30, -10, 20 + 4 * beat)
    fill(c, "#ff3b4a")
    d.circle(c, 30, -10, 9)
    fill(c, WHITE)


def cells(c, t):
    """Brain cells side by side; now here, now there, a group goes dark."""
    for row in range(5):
        for col in range(6):
            x, y = (col - 2.5) * 78 + (row % 2) * 34 - 17, (row - 2) * 78
            if x * x + y * y > 225 ** 2:
                continue
            off = math.sin(t * .9 + col * 1.1) + math.sin(t * .7 + row * 1.6) > .55
            if not off:
                parts.glow(c, x, y, 58, YELLOW, .55)
            d.circle(c, x, y, 31)
            fill(c, "#2c2160" if off else "#ff9d3c")
            d.circle(c, x, y, 31)
            d.stroke(c, rgb("#4a3f8a" if off else YELLOW), 6)
            d.circle(c, x, y, 10)
            fill(c, "#4a3f8a" if off else "#fff3b8")


def hourglass(c, t):
    k = min(1, .12 + t * .075)                                   # share of the sand that has fallen
    parts.glow(c, 0, 0, 320, YELLOW, .35)
    for y, h in ((-205, 34), (171, 34)):
        d.rrect(c, -130, y, 260, h, 12)
        fill(c, "#8a4b3a")
    for q in (-1, 1):
        limb(c, [(q * 112, -175), (q * 112, 175)], 12, "#b56a4a")

    def glass():
        c.move_to(-92, -170)
        c.curve_to(-92, -60, -14, -50, -14, 0)
        c.curve_to(-14, 50, -92, 60, -92, 170)
        c.line_to(92, 170)
        c.curve_to(92, 60, 14, 50, 14, 0)
        c.curve_to(14, -50, 92, -60, 92, -170)
        c.close_path()
    glass()
    fill(c, "#bfe9ff", .28)
    c.save()
    glass()
    c.clip()
    c.rectangle(-100, -140 + 130 * k, 200, 140 - 130 * k)
    fill(c, YELLOW)
    top = 170 - 130 * k
    c.move_to(-110, 176)
    c.line_to(-110, top + 26)
    c.curve_to(-40, top + 14, -20, top - 16, 0, top - 22)
    c.curve_to(20, top - 16, 40, top + 14, 110, top + 26)
    c.line_to(110, 176)
    c.close_path()
    fill(c, "#ffb93a")
    if k < 1:
        c.rectangle(-4, -10, 8, top)
        fill(c, YELLOW)
    c.restore()
    glass()
    d.stroke(c, rgb(WHITE), 7, .85)


def coffee(c, t):
    d.circle(c, 128, 30, 58)
    d.stroke(c, rgb(WHITE), 28)
    d.rrect(c, -130, -70, 250, 240, 46)
    fill(c, WHITE)
    c.save()
    d.rrect(c, -130, -70, 250, 240, 46)
    c.clip()
    c.rectangle(56, -70, 70, 240)
    fill(c, "#e2d6ee")
    c.restore()
    c.save()
    c.translate(-5, -62)
    c.scale(1, .24)
    d.circle(c, 0, 0, 122)
    c.restore()
    fill(c, "#5a2a1c")
    for i, x in enumerate((-60, 0, 60)):
        sway = 22 * math.sin(t * 2 + i)
        c.move_to(x, -110)
        c.curve_to(x - 26 + sway, -145, x + 26 - sway, -172, x + sway * .3, -205)
        d.stroke(c, rgb(WHITE), 13, .55 + .2 * math.sin(t * 3 + i))


def drink(c, t):
    """A glass of wine."""
    limb(c, [(0, 60), (0, 176)], 14, "#d8ecff")
    d.rrect(c, -72, 172, 144, 18, 9)
    fill(c, "#d8ecff")

    def bowl():
        c.move_to(-92, -190)
        c.curve_to(-120, -40, -90, 66, 0, 66)
        c.curve_to(90, 66, 120, -40, 92, -190)
        c.close_path()
    bowl()
    fill(c, "#d8ecff", .35)
    c.save()
    bowl()
    c.clip()
    tip = 14 * math.sin(t * 2.4)
    d.poly(c, [(-130, -74 + tip), (130, -74 - tip), (130, 90), (-130, 90)])
    fill(c, "#c8285a")
    c.restore()
    bowl()
    d.stroke(c, rgb(WHITE), 7, .9)


def keys(c, t):
    c.save()
    c.translate(0, -150)
    d.circle(c, 0, 0, 44)
    d.stroke(c, rgb("#c3cbe8"), 13)
    for a, col in ((-.32, "#ffc63d"), (.30, "#c3cbe8")):
        c.save()
        c.rotate(a + .08 * math.sin(t * 2.4 + a * 5))
        d.circle(c, 0, 108, 46)
        fill(c, col)
        d.circle(c, 0, 92, 14)
        fill(c, "#2a1a55")
        c.rectangle(-13, 140, 26, 170)
        fill(c, col)
        for y in (226, 262, 292):
            c.rectangle(10, y, 32, 17)
            fill(c, col)
        c.restore()
    c.restore()


def coat(c, t):
    """A coat on a hook that seems to look back."""
    limb(c, [(0, -205), (0, -150)], 12, "#b56a4a")
    d.circle(c, 0, -205, 14)
    fill(c, "#e0906a")
    sway = 7 * math.sin(t * 1.3)
    solid(c, [(-60, -168), (60, -168), (128, -110), (140 + sway, 120), (96 + sway, 205), (-96 + sway, 205), (-140 + sway, 120), (-128, -110)],
          ("#3b2f78", "#241a55", "#5a4fa8"), [(-70, -150), (-60, 200)], [(80, -150), (90, 200)])
    for q in (-1, 1):                                            # sleeves, then the collar
        limb(c, [(q * 116, -96), (q * 150 + sway * .5, 10), (q * 146 + sway, 118)], 54, "#2f2566" if q < 0 else "#4b409a")
        d.circle(c, q * 146 + sway, 142, 20)
        fill(c, "#1a1240")
        d.poly(c, [(0, -60), (q * 16, -168), (q * 62, -160), (q * 84, -120), (q * 44, -30)])
        fill(c, "#6a5fc0")
    c.move_to(0, -150)
    c.line_to(sway, 196)
    d.stroke(c, rgb("#1a1240"), 7)
    for y in (-60, 20, 100):
        d.circle(c, 22 + sway * (y + 160) / 360, y, 9)
        fill(c, YELLOW)
    k = d.win(t, 1.0, .5) * (0 if t % 3.4 < .14 else 1)
    for q in (-1, 1):
        parts.glow(c, q * 44, -96, 60, "#fff0a8", .6 * k)
        c.save()
        c.translate(q * 44, -96)
        c.scale(1, max(.01, k))
        d.circle(c, 0, 0, 21)
        fill(c, "#fff6c8", k)
        d.circle(c, 8 * math.sin(t * .9), 2, 9)
        fill(c, INK, k)
        c.restore()


def dolphin(c, t):
    c.save()
    c.rotate(.10 * math.sin(t * 1.4))
    c.translate(0, 8 * math.sin(t * 1.4 + 1))
    beat = 16 * math.sin(t * 2.8)
    blob(c, [(-150, 20), (-190, -26 + beat), (-232, -44 + beat), (-206, 14 + beat), (-226, 70 + beat), (-180, 48 + beat), (-140, 46)])
    fill(c, "#2f6fc0")
    blob(c, [(-34, -84), (-70, -172), (-10, -150), (40, -84)])
    fill(c, "#2f6fc0")
    solid(c, [(-170, 20), (-90, -76), (40, -112), (134, -70), (168, -22), (226, -4), (222, 22), (150, 40), (40, 80), (-90, 66)],
          ("#4f95e0", "#3a7bc8", "#86c0f7"), [(-170, 0)], [(180, -60)])
    blob(c, [(166, 14), (222, 18), (150, 42), (40, 82), (-80, 66), (20, 46)])
    fill(c, "#d8ecff")
    blob(c, [(30, 50), (64, 60), (24, 150), (-14, 146)])
    fill(c, "#2f6fc0")
    c.move_to(112, -26)                                          # the eye on this side is asleep
    c.curve_to(118, -14, 134, -14, 140, -26)
    d.stroke(c, rgb(INK), 6)
    c.move_to(160, 14)
    c.curve_to(184, 22, 204, 18, 218, 10)
    d.stroke(c, rgb("#2f6fc0"), 5)
    c.restore()


def bird(c, t):
    """A frigatebird gliding, eyes closed."""
    flap = 14 * math.sin(t * 1.5)
    c.save()
    c.rotate(.05 * math.sin(t * .8))
    for q in (-1, 1):
        d.poly(c, [(q * 18, -34), (q * 110, -104 - flap), (q * 232, -40 - flap * 1.6), (q * 120, -40 - flap), (q * 26, 30)])
        fill(c, "#4a5fc0" if q < 0 else "#6f8bea")
    d.poly(c, [(-14, 60), (-52, 180), (0, 120), (52, 180), (14, 60)])
    fill(c, "#4a5fc0")
    solid(c, [(-34, -70), (34, -70), (36, 40), (0, 110), (-36, 40)], ("#5a72d6", "#4a5fc0", "#93abff"), [(-14, 0)], [(20, 0)])
    blob(c, [(-26, -62), (26, -62), (30, 0), (0, 34), (-30, 0)])
    fill(c, "#ff4a55")
    d.circle(c, 0, -104, 42)
    fill(c, "#5a72d6")
    d.poly(c, [(-15, -98), (15, -98), (7, -30), (0, -20), (-7, -30)])
    fill(c, "#d9d3ea")
    for q in (-1, 1):
        c.move_to(q * 12, -114)
        c.curve_to(q * 16, -106, q * 26, -106, q * 30, -114)
        d.stroke(c, rgb(WHITE), 5)
    c.restore()


def penguin(c, t):
    from .bold import _penguin
    _penguin(c, 0, 190, 1.95, t)


def virus(c, t):
    c.save()
    c.rotate(t * .25)
    parts.glow(c, 0, 0, 290, "#5fe07a", .45)
    for i in range(12):
        a = i * math.pi / 6
        ln = 172 + 10 * math.sin(t * 4 + i)
        limb(c, [(110 * math.cos(a), 110 * math.sin(a)), (ln * math.cos(a), ln * math.sin(a))], 15, "#2f9a5a")
        d.circle(c, ln * math.cos(a), ln * math.sin(a), 22)
        fill(c, "#7ff09a")
    d.circle(c, 0, 0, 128)
    fill(c, "#3fbf6a")
    d.circle(c, 22, -20, 96)
    fill(c, "#5fe07a")
    for x, y, r in ((-40, 30, 22), (46, 40, 17), (30, -52, 20), (-46, -46, 14)):
        d.circle(c, x, y, r)
        fill(c, "#2f9a5a")
    c.restore()


def photos(c, t):
    """The day's memories, lying on the floor instead of in the album."""
    for i, (x, y, a, sky, hill) in enumerate(((-120, -96, -.35, "#7fc4ff", "#2f7a5f"), (92, -120, .28, "#ffb066", "#a5325f"),
                                              (-86, 88, .22, "#c79bff", "#4a2482"), (112, 74, -.18, "#8fd3a8", "#1f6b70"), (4, -6, .06, "#ff9fa8", "#7b2d6b"))):
        k = d.win(t, i * .22 - .5, .5)              # the first one is already there
        c.save()
        c.translate(x, y - 40 * (1 - k))
        c.rotate(a + .5 * (1 - k) + .02 * math.sin(t * 1.4 + i * 2))
        d.rrect(c, -72, -80, 144, 160, 7)
        fill(c, "#fff8ec", .3 + .7 * k)
        c.rectangle(-59, -67, 118, 100)
        fill(c, sky, .3 + .7 * k)
        d.circle(c, 30, -38, 14)
        fill(c, "#fff0a8", k)
        d.poly(c, [(-59, 33), (-16, -20), (14, 12), (34, -8), (59, 33)])
        fill(c, hill, k)
        c.restore()


def maze(c, t):
    """A rat finding its way."""
    d.rrect(c, -190, -190, 380, 380, 20)
    fill(c, "#3a2482")
    for a, b in (((-190, -80), (40, -80)), ((-90, 20), (190, 20)), ((-190, 110), (70, 110)), ((110, -190), (110, -90))):
        limb(c, [a, b], 18, "#a58be8")
    way = [(-140, -136), (72, -136), (76, -30), (-140, -28), (-140, 64), (130, 64), (130, 150), (-40, 150)]
    legs = [math.dist(p, q) for p, q in zip(way, way[1:])]
    go = (t * 150) % sum(legs)
    c.move_to(*way[0])
    for p, q, ln in zip(way, way[1:], legs):
        u = min(1, go / ln)
        x, y, turn = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, math.atan2(q[1] - p[1], q[0] - p[0])
        c.line_to(x, y)
        go -= ln
        if go <= 0:
            break
    d.stroke(c, rgb(YELLOW), 7, .8)
    c.save()
    c.translate(x, y)
    c.rotate(turn)
    c.move_to(-24, 0)
    c.curve_to(-44, 10 * math.sin(t * 9), -52, -8, -66, 4)
    d.stroke(c, rgb("#ff9fb8"), 5)
    blob(c, [(-32, -20), (10, -22), (40, 0), (10, 22), (-32, 20)])
    fill(c, "#d9d3ea")
    for q in (-1, 1):
        d.circle(c, 6, q * 17, 9)
        fill(c, "#ff9fb8")
    c.restore()


def wash(c, t):
    """Water moving through a brain."""
    _brain(c, "#5aa8ff")
    c.save()
    blob(c, [(-190, -10), (-166, -120), (-76, -172), (40, -180), (140, -144), (198, -60), (190, 28), (126, 76), (50, 84), (-26, 108),
             (-116, 96), (-178, 50)])
    c.clip()
    for i in range(6):
        y = -150 + i * 46
        c.move_to(-220, y)
        for x in range(-220, 230, 16):
            c.line_to(x, y + 13 * math.sin(x / 34 - t * 4 + i))
        d.stroke(c, rgb("#9fe0ff"), 9, .55)
    for i in range(16):
        r = random.Random(i)
        d.circle(c, (r.uniform(-200, 200) + t * 110) % 420 - 210, r.uniform(-150, 90), r.uniform(4, 9))
        fill(c, "#6b3f2f", .85)
    c.restore()


def trophy(c, t):
    parts.glow(c, 0, -30, 320, YELLOW, .45)
    for q in (-1, 1):
        d.circle(c, q * 104, -90, 46)
        d.stroke(c, rgb("#ee9f2e"), 18)
    solid(c, [(-110, -180), (110, -180), (104, -60), (40, 40), (-40, 40), (-104, -60)], ("#ffc63d", "#ee9f2e", "#ffe794"), [(-60, 0)], [(60, 0)])
    c.rectangle(-16, 30, 32, 80)
    fill(c, "#ee9f2e")
    d.rrect(c, -86, 104, 172, 72, 12)
    fill(c, "#8a4b3a")
    r = 40
    d.poly(c, [(r * (1, .45)[k % 2] * math.sin(k * math.pi / 5), -92 - r * (1, .45)[k % 2] * math.cos(k * math.pi / 5)) for k in range(10)])
    fill(c, WHITE, .75 + .25 * math.sin(t * 4))


def ball(c, t):
    """A basketball, bouncing."""
    up = abs(math.sin(t * 3.2))
    c.save()
    c.translate(0, 190)
    c.scale(1, .2)
    d.circle(c, 0, 0, 100 - 30 * up)
    c.restore()
    fill(c, "#12062b", .4)
    c.save()
    c.translate(0, 70 - 130 * up)
    c.rotate(t * 1.6)
    d.circle(c, 0, 0, 112)
    fill(c, "#ff8a3d")
    d.circle(c, 0, 0, 112)
    c.clip()
    for a, b in (((-112, 0), (112, 0)), ((0, -112), (0, 112))):
        limb(c, [a, b], 7, "#7a2f1c")
    for q in (-1, 1):
        d.circle(c, q * 128, 0, 82)
        d.stroke(c, rgb("#7a2f1c"), 7)
    c.restore()


# ------------------------------------------------------------------ the Sun, the Earth and what lives on it
def _rays(c, t, r0, r1, col, n=14):
    for i in range(n):
        a = i * 2 * math.pi / n + t * .15
        k = 1 + .08 * math.sin(t * 3 + i * 2)
        w = math.pi / n * .55
        d.poly(c, [(r0 * math.cos(a - w), r0 * math.sin(a - w)), (r1 * k * math.cos(a), r1 * k * math.sin(a)), (r0 * math.cos(a + w), r0 * math.sin(a + w))])
        fill(c, col)


def bigsun(c, t):
    parts.glow(c, 0, 0, 340, "#ffd45c", .8)
    _rays(c, t, 150, 226, "#ffb03a")
    for r, col in ((148, "#ffc63d"), (124, "#ffd96a"), (96, "#ffe99a")):
        d.circle(c, 0, 0, r + 2 * math.sin(t * 2))
        fill(c, col)


def blacksun(c, t):
    """The place where the Sun was."""
    parts.glow(c, 0, 0, 330, "#ff5a3d", .30 + .06 * math.sin(t * 1.5))
    for r, a in ((182, .16), (170, .3), (160, .8)):
        d.circle(c, 0, 0, r + 2 * math.sin(t * 1.7))
        fill(c, "#ff9d3c", a)
    d.circle(c, 0, 0, 153)
    fill(c, "#07030f")


def _globe(c, x, y, r, t, sea="#2f7fd8", land="#4fc06a", lit="#7fc0ff"):
    c.save()
    c.translate(x, y)
    d.circle(c, 0, 0, r)
    fill(c, sea)
    d.circle(c, 0, 0, r)
    c.clip()
    d.circle(c, r * .25, -r * .2, r * .86)
    fill(c, lit, .35)
    for i in range(2):
        q = ((t * .10 + i) % 2 - 1) * 2 * r
        for pts in ([(-.5, -.7), (.1, -.8), (.2, -.4), (-.1, -.1), (-.35, -.2), (-.6, -.4)], [(-.1, .0), (.25, .1), (.2, .5), (.0, .85), (-.15, .4)],
                    [(.65, -.5), (1.1, -.6), (1.3, -.1), (1.0, .3), (.8, .55), (.7, .1)]):
            blob(c, [(q + a * r, b * r) for a, b in pts])
            fill(c, land)
    c.restore()


def earth(c, t):
    """The Earth on its own in the dark, its cities still lit."""
    parts.glow(c, 0, 0, 330, "#3f8bff", .4)
    _globe(c, 0, 0, 186, t, "#12306e", "#1f4f5a", "#2f5fb0")
    for i in range(34):
        rnd = random.Random(i)
        a, r = rnd.uniform(0, 6.3), 165 * math.sqrt(rnd.random())
        d.circle(c, r * math.cos(a), r * math.sin(a), rnd.uniform(2, 4.5))
        fill(c, "#ffd98a", .6 + .4 * math.sin(t * 3 + i))
    d.circle(c, 0, 0, 186)
    d.stroke(c, rgb("#7fc0ff"), 5, .7)


def iceworld(c, t):
    parts.glow(c, 0, 0, 330, "#a9d6ff", .35)
    _globe(c, 0, 0, 186, t * .4, "#c3dbfa", "#eef6ff", "#ffffff")
    for pts in ([(-150, -60), (-90, -30), (-60, 30), (0, 44), (40, 110)], [(-60, 30), (-90, 90), (-80, 140)], [(0, 44), (70, 10), (150, 30)],
                [(70, 10), (80, -70), (40, -130)]):
        limb(c, pts, 5, "#7fa3da")


def orbit(c, t):
    """The Earth on a string around the Sun; then the Sun is gone, and it flies straight on."""
    cut, r = 2.6, 165
    a = min(t, cut) * 1.5 - 1.2
    x, y = r * math.cos(a), r * math.sin(a)
    if t < cut:
        d.circle(c, 0, 0, r)
        c.set_dash([10, 14])
        d.stroke(c, rgb("#ffffff"), 4, .35)
        c.set_dash([])
        limb(c, [(0, 0), (x, y)], 5, "#fff0d8")
        parts.glow(c, 0, 0, 170, "#ffd45c", .8)
        d.circle(c, 0, 0, 80)
        fill(c, "#ffd45c")
    else:
        go = min((t - cut) * 45, 110)
        d.circle(c, 0, 0, 80)
        c.set_dash([8, 12])
        d.stroke(c, rgb("#ffffff"), 4, .4)
        c.set_dash([])
        sx, sy = x, y
        x, y = x - math.sin(a) * go, y + math.cos(a) * go
        limb(c, [(sx, sy), (x, y)], 5, "#fff0d8")
    parts.glow(c, x, y, 90, "#3f8bff", .5)
    _globe(c, x, y, 52, t * 3)


def jupiter(c, t):
    parts.glow(c, 0, 0, 330, "#ffb066", .35)
    d.circle(c, 0, 0, 180)
    fill(c, "#e8b48a")
    c.save()
    d.circle(c, 0, 0, 180)
    c.clip()
    for i, (y, h, col) in enumerate(((-150, 34, "#c98a62"), (-92, 26, "#fff0d8"), (-52, 44, "#b86f4f"), (10, 30, "#ffe0b8"), (56, 40, "#c98a62"), (116, 26, "#fff0d8"))):
        c.move_to(-190, y)
        for x in range(-190, 200, 14):
            c.line_to(x, y + 5 * math.sin(x / 30 + t * (1 + i % 3 * .4) + i))
        for x in range(190, -200, -14):
            c.line_to(x, y + h + 5 * math.sin(x / 34 + t + i * 2))
        c.close_path()
        fill(c, col)
    c.save()
    c.translate(60 + 8 * math.sin(t * .5), 76)
    c.scale(1.7, 1)
    d.circle(c, 0, 0, 25)
    c.restore()
    fill(c, "#e4572e")
    d.circle(c, -80, 60, 260)
    c.restore()
    c.new_path()


def bee(c, t):
    c.save()
    c.translate(0, 12 * math.sin(t * 3))
    for q, a in ((-1, -.5), (1, .35)):
        c.save()
        c.translate(4 + q * 26, -66)
        c.rotate(a + .22 * math.sin(t * 38))
        blob(c, [(-34, 0), (-60, -96), (0, -140), (60, -96), (34, 0)])
        fill(c, "#d8f0ff", .8)
        c.restore()
    d.poly(c, [(-140, 6), (-196, 24), (-140, 40)])
    fill(c, "#2a1433")
    body = [(-160, 20), (-110, -76), (40, -84), (124, -40), (124, 60), (40, 100), (-110, 96)]
    blob(c, body)
    fill(c, "#ffc63d")
    c.save()
    blob(c, body)
    c.clip()
    for x in (-116, -46, 24):
        c.rectangle(x, -100, 34, 220)
        fill(c, "#2a1433")
    c.restore()
    d.circle(c, 126, 4, 62)
    fill(c, "#2a1433")
    d.circle(c, 146, -8, 19)
    fill(c, "#ffffff")
    d.circle(c, 151, -7, 9)
    fill(c, INK)
    for q in (0, 1):
        c.move_to(130 + q * 26, -50)
        c.curve_to(136 + q * 28, -90, 160 + q * 24, -100, 176 + q * 18, -96)
        d.stroke(c, rgb("#2a1433"), 8)
    c.restore()


def rooster(c, t):
    """A rooster that waits for the morning, and looks up now and then."""
    tail = 6 * math.sin(t * 1.4)
    for i, col in enumerate(("#14606a", "#1f8f86", "#2f5fb0")):
        c.move_to(-70, 30)
        c.curve_to(-150 - i * 16, -40 - i * 40 + tail, -210 + i * 14, -110 - i * 30 + tail, -160 + i * 38, -176 + i * 6 + tail)
        c.curve_to(-150 + i * 30, -90, -100 + i * 10, -40, -20, 40)
        c.close_path()
        fill(c, col)
    for x in (-10, 34):
        limb(c, [(x, 120), (x, 196), (x + 30, 196)], 11, "#ffb03a")
    solid(c, [(-110, 10), (-20, -10), (60, -70), (110, 0), (80, 110), (-20, 146), (-100, 100)], ("#c9553f", "#9c3a42", "#ff8a5c"), [(-60, 0)], [(70, 0)])
    c.save()
    c.translate(76, -56)
    c.rotate(-.22 * max(0, math.sin(t * .9)))
    blob(c, [(-44, 40), (-30, -60), (6, -112), (52, -90), (46, 40)])
    fill(c, "#ffb03a")
    for x, y, r in ((-6, -114, 20), (18, -128, 22), (42, -116, 18)):
        d.circle(c, x, y, r)
        fill(c, "#e23d52")
    d.poly(c, [(46, -92), (98, -76), (48, -62)])
    fill(c, "#ffd96a")
    blob(c, [(38, -62), (62, -60), (56, -22), (40, -26)])
    fill(c, "#e23d52")
    d.circle(c, 24, -84, 13)
    fill(c, "#ffffff")
    d.circle(c, 28, -85, 6.5)
    fill(c, INK)
    c.restore()


def sandwich(c, t):
    c.push_group()                                               # so the bite cuts only the sandwich
    c.save()
    c.rotate(.04 * math.sin(t * 1.6))
    for y, h, col, w in ((96, 50, "#e0a060", 190), (70, 30, "#ffd45c", 200), (44, 30, "#e23d52", 186), (18, 34, "#4fc06a", 206)):
        d.rrect(c, -w, y, 2 * w, h, 15)
        fill(c, col)
    blob(c, [(-206, 34), (-200, -90), (-60, -132), (60, -132), (200, -90), (206, 34)])
    fill(c, "#f0b873")
    for i in range(9):
        r = random.Random(i)
        c.save()
        c.translate(r.uniform(-130, 130), r.uniform(-86, -30))
        c.rotate(r.uniform(0, 3))
        c.scale(1, .5)
        d.circle(c, 0, 0, 9)
        c.restore()
        fill(c, "#fff0d8")
    d.circle(c, 196, 26, 50)                                     # one bite taken
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.restore()
    c.pop_group_to_source()
    c.paint()


def tomato(c, t):
    """A tomato plant under a small lamp."""
    limb(c, [(0, 190), (0, -60)], 14, "#3b9a5a")
    for x, y, q in ((0, 90, -1), (0, 30, 1), (0, -30, -1), (0, -56, 1)):
        c.save()
        c.translate(x, y)
        c.rotate(q * (1.0 + .05 * math.sin(t * 1.5 + y)))
        blob(c, [(-14, 0), (-34, -56), (0, -118), (34, -56), (14, 0)])
        fill(c, "#4fc06a" if q > 0 else "#2f8f5a")
        c.restore()
    for x, y, r in ((-62, 96, 36), (58, 70, 40), (-34, 20, 28)):
        d.circle(c, x, y, r)
        fill(c, "#e23d52")
        d.circle(c, x + r * .3, y - r * .3, r * .3)
        fill(c, "#ff9fa8")
    k = .75 + .25 * math.sin(t * 9) * math.sin(t * 2.3)
    limb(c, [(150, 190), (150, -150), (60, -186)], 12, "#b9a9f0")
    parts.glow(c, 40, -140, 210, "#ffe27a", .8 * k)
    d.poly(c, [(22, -204), (78, -190), (84, -138), (-20, -150)])
    fill(c, "#ffc63d")
    d.circle(c, 32, -142, 17)
    fill(c, "#fff6c8")


def soup(c, t):
    for i, x in enumerate((-60, 0, 60)):
        sway = 20 * math.sin(t * 1.8 + i)
        c.move_to(x, -70)
        c.curve_to(x - 26 + sway, -110, x + 26 - sway, -150, x + sway * .3, -196)
        d.stroke(c, rgb(WHITE), 13, .5)
    for q in (-1, 1):
        d.circle(c, q * 176, 40, 30)
        d.stroke(c, rgb("#8f3040"), 15)
    solid(c, [(-170, -30), (170, -30), (176, 100), (130, 170), (-130, 170), (-176, 100)], ("#e23d52", "#b23a48", "#ff8a8f"), [(-110, 0)], [(110, 0)])
    c.save()
    c.translate(0, -26)
    c.scale(1, .22)
    d.circle(c, 0, 0, 166)
    c.restore()
    fill(c, "#ffb03a")
    for x, col in ((-70, "#4fc06a"), (10, "#fff0d8"), (80, "#e4572e")):
        d.circle(c, x + 5 * math.sin(t + x), -28, 13)
        fill(c, col)


def snowflake(c, t):
    parts.glow(c, 0, 0, 300, "#a9d6ff", .4)
    c.save()
    c.rotate(t * .12)
    for i in range(6):
        c.save()
        c.rotate(i * math.pi / 3)
        limb(c, [(0, 0), (0, -205)], 16, "#e6f4ff")
        for y, ln in ((-80, 44), (-140, 34)):
            for q in (-1, 1):
                limb(c, [(0, y), (q * ln, y - ln * .8)], 12, "#bfe0ff")
        c.restore()
    c.restore()


def wheat(c, t, snow=False):
    for i, x in enumerate((-120, -60, 0, 60, 120)):
        c.save()
        c.translate(x, 190)
        c.rotate((x / 700) + .07 * math.sin(t * 1.1 + i) + .10)
        ln = 250 + 40 * (i % 2)
        limb(c, [(0, 0), (0, -ln)], 9, "#d49a3a")
        for j in range(6):
            for q in (-1, 1):
                c.save()
                c.translate(q * 11, -ln + j * 24)
                c.rotate(q * .5)
                c.scale(.5, 1)
                d.circle(c, 0, 0, 20)
                c.restore()
                fill(c, "#ffc63d" if q > 0 else "#e0a02e")
        d.circle(c, 0, -ln - 14, 17 if snow else 11)
        fill(c, "#f2f7ff" if snow else "#ffc63d")
        c.restore()
    blob(c, [(-220, 200), (-180, 146), (-60, 166), (60, 142), (180, 160), (220, 200)])
    fill(c, "#f2f7ff" if snow else "#8a4b3a")


def snowwheat(c, t):
    """The same wheat, dying under snow."""
    wheat(c, t, True)


def cablecar(c, t):
    """A cabin with people, on its way up to the light."""
    limb(c, [(-240, -100), (240, -200)], 9, "#fff0d8")
    k = 14 * math.sin(t * .8)
    c.save()
    c.translate(k * 2, -k * .4)
    d.circle(c, 0, -152, 17)
    fill(c, "#5a4fa8")
    limb(c, [(0, -150), (0, -60)], 13, "#8f86d8")
    c.rotate(.03 * math.sin(t * 1.6))
    d.rrect(c, -150, -66, 300, 220, 34)
    fill(c, "#e23d52")
    d.rrect(c, -150, 74, 300, 80, 30)
    fill(c, "#b23a48")
    for x in (-126, -36, 54):
        d.rrect(c, x, -40, 74, 100, 12)
        fill(c, "#bfe6ff")
    for x, skin, hat in ((-89, "#c9764f", "#3a241c"), (1, "#f0a584", "#8a3f22"), (91, "#ffcfb0", "#c8365a")):
        d.circle(c, x, 30, 24)
        fill(c, skin)
        c.arc(x, 24, 25, math.pi, 2 * math.pi)
        c.close_path()
        fill(c, hat)
        c.rectangle(x - 37, 54, 74, 8)
        fill(c, "#b23a48")
    c.restore()


def mirrors(c, t):
    """A mirror that follows the Sun and sends its light down."""
    turn = -.35 + .06 * math.sin(t * .7)
    parts.glow(c, -160, -170, 130, "#ffd45c", .9)
    d.circle(c, -160, -165, 34)
    fill(c, "#ffd45c")
    for a, b, k in (((-160, -165), (40, -40), .5), ((40, -40), (-150, 190), .65)):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        w0, w1 = (18, 80) if k < .6 else (80, 60)
        d.poly(c, [(a[0] - dy / n * w0, a[1] + dx / n * w0), (b[0] - dy / n * w1, b[1] + dx / n * w1),
                   (b[0] + dy / n * w1, b[1] - dx / n * w1), (a[0] + dy / n * w0, a[1] - dx / n * w0)])
        fill(c, "#fff3b0", k * (.75 + .1 * math.sin(t * 2)))
    limb(c, [(60, -30), (120, 190)], 20, "#5a4fa8")
    limb(c, [(70, 190), (170, 190)], 18, "#3a3278")
    c.save()
    c.translate(48, -44)
    c.rotate(turn + 1.15)
    d.rrect(c, -128, -17, 256, 34, 10)
    fill(c, "#3a3278")
    d.rrect(c, -120, 3, 240, 16, 7)
    fill(c, "#fffbe0")
    c.restore()


def volcano(c, t):
    for i in range(16):
        k = (t * .28 + i / 16) % 1
        r = random.Random(i)
        x, y, s = r.uniform(-1, 1) * (20 + 130 * k), -70 - 105 * k, 24 + 40 * k
        d.circle(c, x, y, s)
        fill(c, ("#6b5f7a", "#857a94", "#554a66")[i % 3], .9 * (1 - k * .6))
    parts.glow(c, 0, -60, 170, "#ff5a3d", .7 + .2 * math.sin(t * 7))
    for i in range(9):
        k = (t * .8 + i / 9) % 1
        a = (i - 4) * .2
        d.circle(c, 170 * k * math.sin(a) * 1.6, -70 - 190 * k + 170 * k * k, 9 * (1 - k * .5))
        fill(c, "#ffb03a")
    solid(c, [(-60, -66), (60, -66), (110, 40), (216, 190), (-216, 190), (-110, 40)], ("#5a3a6e", "#432a58", "#7d5596"), [(-60, 0)], [(50, 0)])
    for x, ln in ((-24, 120), (8, 190), (34, 90)):
        c.move_to(x, -52)
        c.curve_to(x - 8, -10, x + 22, 20, x + 8 + x * .3, -52 + ln)
        d.stroke(c, rgb("#ff6a3d"), 17)
        c.move_to(x, -52)
        c.curve_to(x - 8, -10, x + 22, 20, x + 8 + x * .3, -52 + ln)
        d.stroke(c, rgb("#ffc63d"), 6)


def worms(c, t):
    """Tube worms around a hot spring at the bottom of the sea."""
    for i in range(12):
        k = (t * .3 + i / 12) % 1
        r = random.Random(i)
        d.circle(c, 96 + r.uniform(-1, 1) * (12 + 46 * k), -30 - 150 * k, 14 + 22 * k)
        fill(c, "#2a2350", .75 * (1 - k))
    solid(c, [(60, -30), (130, -30), (150, 90), (186, 196), (10, 196), (44, 90)], ("#7a4a5c", "#5a3448", "#a56a76"), [(56, 0)], [(130, 0)])
    parts.glow(c, 96, -30, 90, "#ff8a3d", .7)
    for i, (x, ln) in enumerate(((-186, 170), (-146, 250), (-102, 200), (-62, 285), (-18, 190), (26, 130))):
        sway = 13 * math.sin(t * 1.2 + i * .9)
        c.move_to(x, 196)
        c.curve_to(x, 196 - ln * .4, x + sway * .4, 196 - ln * .7, x + sway, 196 - ln)
        d.stroke(c, rgb("#f2ecff" if i % 2 else "#d9cff2"), 25)
        out = .8 + .2 * math.sin(t * 1.7 + i * 2)
        blob(c, [(x + sway - 17, 200 - ln), (x + sway - 24, 170 - ln), (x + sway, 200 - ln - 74 * out), (x + sway + 24, 170 - ln), (x + sway + 17, 200 - ln)])
        fill(c, "#ff3f55")


def monster(c, t):
    """Mary's monster, closer to her book than to the films: long black hair, yellow skin, watery eyes, and a little lost."""
    c.save()
    c.rotate(.04 * math.sin(t))
    parts.glow(c, 0, 0, 310, "#b48aff", .3)
    sway = 6 * math.sin(t * 1.2)
    blob(c, [(-120, -190), (120, -190), (190, -40), (176 + sway, 196), (96 + sway, 170), (-96 + sway, 170), (-176 + sway, 196), (-190, -40)])
    fill(c, "#1c1430")
    face = [(-118, -150), (118, -150), (136, 20), (92, 140), (0, 186), (-92, 140), (-136, 20)]
    blob(c, face)
    fill(c, "#d9c98a")
    c.save()
    blob(c, face)
    c.clip()
    c.rectangle(52, -200, 120, 420)
    fill(c, "#ece0ab")
    blob(c, [(-170, -210), (170, -210), (150, -40), (96, -112), (10, -146), (-70, -96), (-128, 10)])
    fill(c, "#1c1430")
    c.restore()
    shut = 0 if t % 3.6 < .16 else 1
    for q, r in ((-1, 34), (1, 28)):
        squircle(c, q * 52, 0, r, max(3, r * shut), 2.2)
        fill(c, "#fffdf0")
        if shut:
            d.circle(c, q * 52 + 8 * math.sin(t * .8), 5, 12)
            fill(c, "#4a6f9c")
            d.circle(c, q * 52 + 8 * math.sin(t * .8), 5, 6)
            fill(c, INK)
    limb(c, [(-24, -52), (-84, -38)], 13, "#1c1430")
    limb(c, [(24, -50), (80, -34)], 13, "#1c1430")
    c.move_to(-32, 106)
    c.curve_to(-12, 96, 14, 96, 34, 108)
    d.stroke(c, rgb("#5a3a3a"), 9)
    x0, y0, x1, y1 = 66, 34, 112, 84                             # one seam down the cheek
    limb(c, [(x0, y0), (x1, y1)], 6, "#8a7a4a")
    for j in range(4):
        x, y = x0 + (x1 - x0) * (j + .5) / 4, y0 + (y1 - y0) * (j + .5) / 4
        limb(c, [(x + 10, y - 9), (x - 10, y + 9)], 5, "#8a7a4a")
    c.restore()


def breakfast(c, t):
    c.save()
    c.scale(1, .82)
    d.circle(c, 0, 20, 220)
    fill(c, "#ffffff")
    d.circle(c, 0, 20, 176)
    fill(c, "#e6e2f5")
    c.restore()
    blob(c, [(-150, 20), (-130, -70), (-40, -92), (30, -50), (20, 40), (-60, 84), (-130, 76)])
    fill(c, "#fffdf6")
    d.circle(c, -58, -6, 42)
    fill(c, "#ffb93a")
    d.circle(c, -48, -18, 12)
    fill(c, "#ffe99a")
    c.save()
    c.translate(94, 24)
    c.rotate(.25)
    d.rrect(c, -62, -76, 124, 150, 34)
    fill(c, "#c98a4a")
    d.rrect(c, -48, -62, 96, 122, 24)
    fill(c, "#f5cd8f")
    c.restore()
    parts.glow(c, -58, -6, 100, "#ffd45c", .25 + .15 * math.sin(t * 2))


# ------------------------------------------------------------------ the Ice Age and before
def campfire(c, t):
    parts.glow(c, 0, 20, 330, "#ff9d3c", .55 + .08 * math.sin(t * 8))
    for a, b in (((-150, 176), (110, 118)), ((150, 176), (-110, 118)), ((-60, 190), (60, 190))):
        limb(c, [a, b], 34, "#5a3328")
        limb(c, [(a[0], a[1] - 7), (b[0], b[1] - 7)], 9, "#8a5238")
    for w, h, col, sp in ((112, 300, "#ff5a2d", 6.1), (84, 226, "#ff9d2d", 7.3), (52, 146, "#ffd95c", 8.9), (26, 78, "#fff6c8", 10.3)):
        sway = w * .22 * math.sin(t * sp)
        top = 150 - h * (1 + .07 * math.sin(t * sp * 1.3 + w))
        c.move_to(0, 150)
        c.curve_to(-w * 1.5, 150, -w * 1.1, 60, -w * .4 + sway * .4, 150 - h * .55)
        c.curve_to(-w * .2 + sway * .5, 150 - h * .75, sway * .7, 150 - h * .8, sway, top)
        c.curve_to(w * .35 + sway * .5, 150 - h * .7, w * 1.2, 60, w * 1.1, 90)
        c.curve_to(w * 1.2, 150, w * .5, 150, 0, 150)
        c.close_path()
        fill(c, col)
    for i in range(8):                                           # sparks
        k = (t * .5 + i / 8) % 1
        d.circle(c, (i - 3.5) * 24 + 26 * math.sin(t * 2 + i), 60 - 260 * k, 5 * (1 - k) + 1)
        fill(c, "#ffd95c", 1 - k)


def _hand_shape(c, col):
    for a, x, y, ln, w in ((-1.0, -78, 40, 92, 42), (-.30, -50, -34, 126, 38), (-.06, -12, -52, 146, 40), (.14, 28, -46, 132, 38), (.36, 62, -22, 100, 34)):
        limb(c, [(x, y), (x + ln * math.sin(a), y - ln * math.cos(a))], w, col)
    blob(c, [(-84, -40), (70, -56), (92, 20), (70, 120), (40, 200), (-42, 200), (-70, 120), (-98, 40)])
    fill(c, col)


def hand_on_rock(c, rock):
    """The empty shape of a hand in blown red paint; rock is the colour of the wall that shows through."""
    for i in range(60):
        r = random.Random(i)
        a = r.uniform(0, 6.3)
        q = r.gauss(150, 26)
        d.circle(c, q * .84 * math.cos(a), 10 + q * math.sin(a), r.uniform(16, 44))
        fill(c, "#b23a2a", .30)
    for i in range(70):
        r = random.Random(i + 100)
        a, q = r.uniform(0, 6.3), min(r.gauss(200, 28), 262)
        d.circle(c, q * .84 * math.cos(a), 10 + q * .95 * math.sin(a), r.uniform(2, 7))
        fill(c, "#d1502f", .7)
    _hand_shape(c, rock)


def handprint(c, t):
    blob(c, [(-250, 40), (-226, -190), (-60, -256), (170, -236), (252, -60), (232, 176), (60, 252), (-170, 226)])
    fill(c, "#7d5646")
    blob(c, [(-236, 30), (-212, -184), (-60, -244), (150, -226), (226, -60), (206, 160), (50, 236), (-160, 212)])
    fill(c, "#a3745a")
    c.save()
    c.scale(.84, .84)
    hand_on_rock(c, "#b98a6c")
    c.restore()


def _beast_legs(c, xs, y0, y1, w, dark, base, t, walk=5):
    for i, x in enumerate(xs):
        s = walk * math.sin(t * 2.4 + i * 1.9)
        limb(c, [(x, y0), (x + s, y1)], w, dark if i % 2 else base)


def mammoth(c, t):
    base, dark, lit = "#7a4a34", "#53302c", "#a56a48"
    _beast_legs(c, (-128, -78, 40, 92), 60, 178, 54, dark, base, t)
    for x in (-128, -78, 40, 92):
        d.rrect(c, x - 29, 180, 60, 18, 8)
        fill(c, "#d9b48a")
    limb(c, [(-186, -20), (-204, 50 + 6 * math.sin(t * 2))], 13, dark)
    solid(c, [(-198, 20), (-170, -96), (-60, -132), (50, -120), (130, -90), (150, 40), (110, 110), (-60, 120), (-170, 100)],
          (base, dark, lit), [(-130, 0)], [(60, -200), (30, -90), (-60, -98), (900, -98)])
    for i in range(13):                                          # long hair under the belly
        x = -168 + i * 24
        d.poly(c, [(x - 15, 84), (x + 15, 84), (x + 4 * math.sin(t * 2 + i), 136 + 9 * (i % 3))])
        fill(c, dark if i % 2 else base)
    solid(c, [(66, -60), (92, -176), (150, -196), (200, -150), (212, -40), (170, 20), (96, 10)], (base, dark, lit), [(80, 0)], [(178, -100)])
    blob(c, [(60, -110), (96, -128), (110, -60), (84, -28), (56, -60)])
    fill(c, dark)
    sw = 14 * math.sin(t * 1.3)
    c.move_to(196, -56)
    c.curve_to(224, 20, 208 + sw, 80, 222 + sw, 142)
    d.stroke(c, rgb(base), 40)
    c.move_to(176, -14)
    c.curve_to(188, 84, 262, 98, 262, 6)
    d.stroke(c, rgb("#fff3d9"), 19)
    d.circle(c, 172, -98, 12)
    fill(c, "#ffffff")
    d.circle(c, 175, -97, 7)
    fill(c, INK)
    for q in range(5):
        d.poly(c, [(104 + q * 19, -178), (126 + q * 19, -180), (108 + q * 17, -214 + 6 * abs(q - 2))])
        fill(c, dark)


def sloth(c, t):
    """A giant ground sloth standing up to smell the air."""
    base, dark, lit = "#a5744a", "#7a5236", "#cf9c68"
    c.save()
    c.rotate(.03 * math.sin(t * 1.2))
    limb(c, [(-60, 130), (-150, 186)], 54, dark)
    for x in (-34, 50):
        limb(c, [(x, 110), (x + 10, 182)], 62, dark if x < 0 else base)
        d.rrect(c, x - 26, 172, 92, 26, 12)
        fill(c, "#5a3a28")
    solid(c, [(-110, 150), (-120, 0), (-60, -130), (30, -150), (90, -60), (110, 70), (80, 160)], (base, dark, lit), [(-60, 0)], [(60, 0)])
    lift = 8 * math.sin(t * 1.6)
    for y, col in ((-60, dark), (-30, base)):
        limb(c, [(30, y), (110, y + 30 - lift), (150, y - 20 - lift)], 40, col)
        for i in range(3):
            limb(c, [(150 + i * 9, y - 24 - lift), (172 + i * 11, y - 2 - lift)], 8, "#fff0d8")
    solid(c, [(-10, -130), (-6, -214), (60, -236), (132, -206), (136, -172), (70, -140)], (base, dark, lit), [(4, -200)], [(100, -200)])
    d.circle(c, 128, -190, 12)
    fill(c, "#3a2018")
    d.circle(c, 74, -200, 10)
    fill(c, "#ffffff")
    d.circle(c, 77, -200, 6)
    fill(c, INK)
    c.restore()


def _dog(c, t, base, dark, lit, eye, sit=False):
    wag = .5 * math.sin(t * 9) if sit else .12 * math.sin(t * 2)
    c.save()
    c.translate(-120, 50)
    c.rotate(-.9 + wag)
    blob(c, [(10, -18), (-96, -34), (-134, 0), (-90, 22), (10, 18)])
    fill(c, dark)
    c.restore()
    if sit:
        solid(c, [(-140, 170), (-130, 40), (-30, -50), (60, -60), (76, 60), (70, 180)], (base, dark, lit), [(-70, 0)], [(40, 0)])
        for x in (30, 66):
            limb(c, [(x, 40), (x, 176)], 40, dark if x < 40 else base)
            d.rrect(c, x - 22, 164, 62, 28, 13)
            fill(c, lit)
        d.rrect(c, -110, 160, 110, 32, 15)
        fill(c, lit)
    else:
        _beast_legs(c, (-104, -74, 40, 74), 50, 180, 28, dark, base, t)
        solid(c, [(-140, 30), (-120, -30), (0, -40), (90, -60), (104, 40), (60, 86), (-60, 74), (-130, 84)], (base, dark, lit), [(-90, 0)], [(50, 0)])
    hy = -110 if sit else -92
    c.save()
    c.translate(84, hy)
    c.rotate(.05 * math.sin(t * 2))
    for x in (-46, 14):
        blob(c, [(x - 22, -30), (x - 6, -106), (x + 30, -30)] if not sit else [(x - 34, -50), (x - 50, 24), (x - 14, 34), (x + 10, -46)])
        fill(c, dark)
    solid(c, [(-74, 20), (-64, -60), (0, -78), (56, -52), (70, 10), (30, 56), (-40, 56)], (base, dark, lit), [(-46, 0)], [(36, 0)])
    solid(c, [(30, -14), (96, -8), (118, 16), (100, 40), (34, 44)], (lit, dark, lit), [(0, 0)], [(80, 0)])
    d.circle(c, 112, 4, 13)
    fill(c, INK)
    d.circle(c, 24, -20, 15 if sit else 11)
    fill(c, eye)
    d.circle(c, 28, -20, 9 if sit else 5)
    fill(c, INK)
    d.circle(c, 31, -24, 3)
    fill(c, "#ffffff")
    c.restore()


def puppy(c, t):
    c.save()
    c.translate(0, 8)
    _dog(c, t, "#c98a52", "#8a5638", "#f2c48c", "#ffffff", True)
    c.restore()


def wolf(c, t):
    _dog(c, t, "#7d86a8", "#565d80", "#b6bfd9", "#ffd45c")


def antelope(c, t):
    base, dark, lit = "#d08a4a", "#a5633a", "#f0b878"
    for i, x in enumerate((-96, -66, 62, 88)):
        s = 13 * math.sin(t * 5 + i * 1.7)
        limb(c, [(x, 30), (x + s, 108), (x + s * .3, 192)], 17, dark if i % 2 else base)
    solid(c, [(-134, 10), (-110, -44), (20, -40), (100, -60), (116, 10), (70, 58), (-70, 50), (-124, 54)], (base, dark, lit), [(-90, 0)], [(-900, 0), (900, 26)][:1])
    limb(c, [(-60, 34), (76, 30)], 13, "#fff0d8")
    limb(c, [(90, -26), (136, -124)], 46, base)
    solid(c, [(110, -160), (160, -166), (222, -120), (212, -98), (140, -104)], (base, dark, lit), [(114, 0)], [(180, 0)])
    for x, k in ((126, -1), (142, 1)):
        c.move_to(x, -156)
        c.curve_to(x - 16, -200, x + 26, -214, x + 2 + 6 * k, -262)
        d.stroke(c, rgb("#3a2433"), 11)
    blob(c, [(112, -150), (70, -176), (90, -136)])
    fill(c, dark)
    d.circle(c, 166, -138, 8)
    fill(c, INK)


def lion(c, t):
    base, dark, lit = "#e0a445", "#b97a34", "#f7cc78"
    limb(c, [(-140, 20), (-200, -20), (-196, -80 + 10 * math.sin(t * 2))], 15, dark)
    d.circle(c, -196, -88 + 10 * math.sin(t * 2), 20)
    fill(c, "#7a3f28")
    _beast_legs(c, (-116, -80, 40, 82), 40, 178, 42, dark, base, t)
    solid(c, [(-156, 20), (-130, -56), (0, -60), (90, -50), (100, 60), (-20, 84), (-140, 80)], (base, dark, lit), [(-100, 0)], [(40, 0)])
    for i in range(16):
        a = i * math.pi / 8
        d.circle(c, 104 + 82 * math.cos(a), -66 + 82 * math.sin(a), 38)
        fill(c, "#8f4a2a" if i % 2 else "#a85a30")
    d.circle(c, 108, -64, 74)
    fill(c, base)
    blob(c, [(108, -64), (170, -70), (184, -34), (160, -6), (112, -10)])
    fill(c, lit)
    d.circle(c, 178, -52, 13)
    fill(c, "#3a2018")
    for x in (102, 140):
        d.circle(c, x, -86, 11)
        fill(c, "#ffffff")
        d.circle(c, x + 3, -85, 6)
        fill(c, INK)
        limb(c, [(x - 13, -108), (x + 13, -100)], 7, "#7a3f28")


def footprints(c, t):
    """Big steps, and small ones where a child was put down."""
    c.save()
    c.rotate(.42)
    blob(c, [(-230, 240), (-190, -240), (190, -240), (230, 240)])
    c.restore()
    fill(c, "#c9b08a", .22)
    for i in range(5):
        x, y, q = -170 + i * 84, 176 - i * 88, -1 if i % 2 else 1
        for dx, s, on in ((0, 1, True), (92, .5, i in (1, 2, 3))):
            if not on:
                continue
            c.save()
            c.translate(x + dx + q * 26 * s, y + (26 if s < 1 else 0))
            c.rotate(.75)
            c.scale(s, s)
            for k, col in ((1.18, "#f0dcb4"), (1, "#6b4a38")):
                c.save()
                c.scale(k, k)
                blob(c, [(-15, 50), (-22, 0), (-24, -30), (22, -36), (20, 0), (15, 50)])
                fill(c, col)
                for j in range(5):
                    d.circle(c, (-20 + j * 10) * q, -46 - 5 * (2 - abs(j - 1)), 8 - j)
                    fill(c, col)
                c.restore()
            c.restore()


def needle(c, t):
    c.save()
    c.rotate(.72 + .05 * math.sin(t * 1.3))
    c.move_to(0, -176)
    c.curve_to(90, -250, 130, -110 + 14 * math.sin(t * 2), 60, -60)
    c.curve_to(10, -20, 90, 40, 124, 90 + 14 * math.sin(t * 1.7))
    d.stroke(c, rgb("#d1694a"), 9)
    blob(c, [(-26, -170), (0, -236), (26, -170), (17, 40), (0, 250), (-17, 40)])
    fill(c, "#f7ead0")
    blob(c, [(2, -180), (12, -216), (26, -170), (17, 40), (0, 250), (4, 40)])
    fill(c, "#d9bf94")
    c.save()
    c.translate(0, -174)
    c.scale(1, 2)
    d.circle(c, 0, 0, 9)
    c.restore()
    fill(c, "#4a2a45")
    c.restore()


def spear(c, t):
    c.save()
    c.rotate(.6 + .04 * math.sin(t * 1.5))
    limb(c, [(0, 240), (0, -130)], 19, "#8a5a3c")
    limb(c, [(-4, 236), (-4, -126)], 6, "#c08a5c")
    d.poly(c, [(0, -256), (42, -170), (20, -110), (-20, -110), (-42, -170)])
    fill(c, "#8f9ab8")
    d.poly(c, [(0, -256), (42, -170), (20, -110), (0, -110)])
    fill(c, "#c9d3ea")
    for i in range(4):
        limb(c, [(-20, -122 + i * 13), (20, -130 + i * 13)], 8, "#5a3328")
    c.restore()


def raft(c, t):
    c.save()
    c.translate(0, 6 * math.sin(t * 1.4))
    c.rotate(.04 * math.sin(t * 1.1))
    limb(c, [(0, 100), (0, -190)], 15, "#7a4e35")
    puff = 14 * math.sin(t * 1.3)
    blob(c, [(10, -190), (150 + puff, -150), (170 + puff, -20), (120, 60), (10, 50)])
    fill(c, "#d9a066")
    for y in (-120, -60, 0):
        limb(c, [(14, y), (140 + puff * .8, y + 10)], 5, "#a8703f")
    for i in range(8):
        d.circle(c, -196 + i * 56, 122, 27)
        fill(c, "#8a5a3c" if i % 2 else "#a56e48")
        d.circle(c, -196 + i * 56, 122, 13)
        fill(c, "#e0b27a")
    for x, h, hair in ((-140, 92, "#2a1433"), (-80, 62, "#7a3420")):
        d.rrect(c, x - 26, 96 - h, 52, h, 20)
        fill(c, "#8a5a3c")
        d.circle(c, x, 80 - h, 25)
        fill(c, "#c9764f")
        c.arc(x, 76 - h, 27, math.pi, 2 * math.pi)
        c.close_path()
        fill(c, hair)
    c.restore()
    for i, (y, col) in enumerate(((160, "#3f8bff"), (184, "#2a5fd0"))):
        c.move_to(-236, 212)
        for x in range(-236, 240, 12):
            c.line_to(x, y + 9 * math.sin(x / 30 + t * 2 + i * 2))
        c.line_to(236, 212)
        c.close_path()
        fill(c, col)


def bone(c, t):
    """A tiny piece of bone next to the tip of a finger."""
    parts.glow(c, -60, -20, 200, "#fff0c8", .35)
    c.save()
    c.translate(-66, -30)
    c.rotate(.5 + .06 * math.sin(t * 1.4))
    d.poly(c, [(-34, -96), (22, -110), (40, -20), (30, 88), (-12, 104), (-40, 30)])
    fill(c, "#efdcb4")
    d.poly(c, [(4, -106), (22, -110), (40, -20), (30, 88), (8, 98), (16, -10)])
    fill(c, "#cdb284")
    for x, y in ((-14, -40), (-20, 14), (-2, 50)):
        d.circle(c, x, y, 6)
        fill(c, "#a88a60")
    c.restore()
    blob(c, [(60, 230), (62, -60), (112, -120), (166, -60), (172, 230)])
    fill(c, "#c9764f")
    blob(c, [(84, -30), (88, -86), (113, -104), (140, -86), (144, -30), (114, -16)])
    fill(c, "#f7cdb0")


def dna(c, t):
    parts.glow(c, 0, 0, 300, "#5fd6ff", .3)
    c.save()
    c.rotate(.35)
    n = 19
    pts = [(112 * math.sin(i * .62 + t * 1.2), -234 + i * 26, math.cos(i * .62 + t * 1.2)) for i in range(n)]
    for i, (x, y, z) in enumerate(pts):
        limb(c, [(x, y), (0, y)], 9, ("#ffd45c", "#ff7a8a")[i % 2])
        limb(c, [(0, y), (-x, y)], 9, ("#7ff5b0", "#b48aff")[i % 2])
    for q, col in ((1, "#5fd6ff"), (-1, "#ff9d5c")):
        limb(c, [(q * x, y) for x, y, z in pts], 17, col)
        for x, y, z in pts:
            d.circle(c, q * x, y, 14 + 4 * z * q)
            fill(c, col)
    c.restore()


def mothers(c, t):
    """A line of mothers, going back until they are too small to see."""
    row = 16
    for i in reversed(range(row)):
        k = .84 ** i
        x, y = 172 - 400 * (1 - k), 196 - 230 * (1 - k)
        coat = ("#f2a93b", "#d8433f", "#8a5a3c", "#a5325f")[i % 4] if i < 4 else "#8a5a3c"
        skin, hair = ("#c9764f", "#8d4f3a", "#eba47c", "#b97850")[i % 4], ("#24103a", "#5a3320", "#2a1433")[i % 3]
        sway = 3 * math.sin(t * 1.6 + i * .7) * k
        c.save()
        c.translate(x + sway, y)
        c.scale(k, k)
        blob(c, [(-24, -196), (24, -196), (50, -90), (66, 0), (-66, 0), (-50, -90)])
        fill(c, d_mix(coat, "#20123f", min(.75, i * .07)))
        blob(c, [(-44, -262), (0, -290), (44, -262), (50, -180), (-50, -180)])
        fill(c, d_mix(hair, "#20123f", min(.75, i * .07)))
        d.circle(c, 0, -226, 32)
        fill(c, d_mix(skin, "#20123f", min(.75, i * .07)))
        c.restore()
        if i:
            parts.glow(c, x, y - 120 * k, 40 * k, "#ffd98a", .20)


def mudhouse(c, t, shade=0.0):
    """A house of mud bricks with a flat roof and a ladder; shade 0 to 1 darkens it for the night."""
    def col(v):
        return d_mix(v, "#141a44", shade)
    d.poly(c, [(-170, 190), (-158, -90), (130, -90), (142, 190)])
    fill(c, col("#cf9058"))
    d.poly(c, [(130, -90), (196, -60), (206, 190), (142, 190)])
    fill(c, col("#a56a40"))
    d.poly(c, [(-172, -112), (136, -112), (204, -80), (196, -56), (130, -84), (-166, -84)])
    fill(c, col("#e8b27a"))
    for i in range(5):
        d.circle(c, -128 + i * 58, -70, 9)
        fill(c, col("#6b4030"))
    d.rrect(c, -42, 50, 82, 142, 26)
    fill(c, col("#4a2a28") if not shade else "#ffb84a")
    d.rrect(c, -128, 0, 48, 44, 8)
    fill(c, col("#4a2a28") if not shade else "#ffd27a")
    for x in (74, 112):
        limb(c, [(x, 190), (x - 14, -150)], 9, col("#7a4e35"))
    for i in range(7):
        limb(c, [(72 - i * 2, 160 - i * 46), (110 - i * 2, 160 - i * 46)], 8, col("#7a4e35"))


def furcoat(c, t):
    """A coat sewn from skins, with a thread along the seam."""
    c.save()
    c.rotate(.03 * math.sin(t * 1.4))
    for q in (-1, 1):
        limb(c, [(q * 92, -120), (q * 158, 0), (q * 172, 76)], 72, "#643c2c" if q < 0 else "#8a5a3c")
        d.circle(c, q * 173, 92, 42)
        fill(c, "#e8cfa8")
    solid(c, [(-110, -176), (110, -176), (128, 0), (146, 196), (-146, 196), (-128, 0)], ("#8a5a3c", "#643c2c", "#b9825a"),
          [(-60, 0)], [(76, 0)])
    for i in range(11):
        d.circle(c, -140 + i * 28, 200, 25)
        fill(c, "#e8cfa8")
    for i in range(9):
        a = math.pi * (i / 8)
        d.circle(c, 78 * math.cos(a), -176 + 44 * math.sin(a), 30)
        fill(c, "#f3e0be" if i < 5 else "#d9bd92")
    for i in range(7):
        y = -92 + i * 38
        limb(c, [(-15, y), (15, y + 13)], 8, "#f0d9a8")
        limb(c, [(15, y), (-15, y + 13)], 8, "#f0d9a8")
    for x, y in ((-78, -60), (-88, 40), (72, -30), (88, 90), (-60, 130), (60, 20)):
        d.circle(c, x, y, 12)
        fill(c, "#643c2c", .7)
    c.restore()


def bowl(c, t):
    """Water in a wooden bowl."""
    c.arc(0, 0, 200, 0, math.pi)
    c.close_path()
    fill(c, "#7a4a30")
    c.save()
    c.arc(0, 0, 200, 0, math.pi)
    c.close_path()
    c.clip()
    d.circle(c, 90, -60, 190)
    fill(c, "#a56a44")
    c.restore()
    for w, h, col in ((200, 50, "#c98a5a"), (178, 40, "#2a78c8"), (150, 30, "#58b4f0")):
        c.save()
        c.scale(1, h / w)
        d.circle(c, 0, 0, w)
        c.restore()
        fill(c, col)
    k = (t * .7) % 1
    c.save()
    c.scale(1, .2)
    d.circle(c, 0, 0, 20 + 110 * k)
    c.restore()
    d.stroke(c, rgb("#d5f2ff"), 6, 1 - k)
    y = -190 + 180 * k * k
    c.move_to(0, y - 34)
    c.curve_to(30, y, 24, y + 24, 0, y + 24)
    c.curve_to(-24, y + 24, -30, y, 0, y - 34)
    fill(c, "#8fd8ff")


def bigbone(c, t):
    c.save()
    c.rotate(-.5 + .05 * math.sin(t * 1.5))
    for col, dy in (("#cdb284", 9), ("#f3e6c8", 0)):
        limb(c, [(-130, dy), (130, dy)], 58, col)
        for x in (-1, 1):
            for y in (-1, 1):
                d.circle(c, x * 156, y * 32 + dy, 43)
                fill(c, col)
    limb(c, [(-110, -14), (100, -14)], 10, "#ffffff")
    c.restore()


def wheel(c, t):
    """One of the first wheels: three planks and two battens."""
    c.save()
    c.rotate(t * .5)
    d.circle(c, 0, 0, 216)
    fill(c, "#5f3626")
    d.circle(c, 0, 0, 198)
    fill(c, "#a86c44")
    c.save()
    d.circle(c, 0, 0, 198)
    c.clip()
    c.rectangle(-66, -200, 132, 400)
    fill(c, "#c08552")
    for x in (-66, 66):
        limb(c, [(x, -200), (x, 200)], 8, "#5f3626")
    for y in (-96, 96):
        limb(c, [(-150, y), (150, y)], 30, "#7d4a30")
    c.restore()
    d.circle(c, 0, 0, 46)
    fill(c, "#5f3626")
    d.circle(c, 0, 0, 24)
    fill(c, "#e0b27a")
    c.restore()


def piano(c, t):
    d.rrect(c, -210, -170, 420, 330, 20)
    fill(c, "#2a1a3d")
    d.rrect(c, -190, -150, 380, 120, 12)
    fill(c, "#4a2f66")
    d.rrect(c, -226, 0, 452, 92, 12)
    fill(c, "#3a2452")
    for i in range(12):
        down = 7 if int(t * 5) % 12 == (i * 5) % 12 else 0
        d.rrect(c, -210 + i * 35, 8 + down, 32, 72, 5)
        fill(c, "#ffffff" if not down else "#ffd98a")
    for i in (0, 1, 3, 4, 5, 7, 8, 10):
        d.rrect(c, -188 + i * 35, 6, 22, 44, 4)
        fill(c, "#1b0b33")
    for x in (-196, 176):
        c.rectangle(x, 90, 22, 110)
        fill(c, "#2a1a3d")
    for i in range(2):                                           # notes
        k = (t * .5 + i * .5) % 1
        x, y = -60 + i * 110, -120 - 100 * k
        d.circle(c, x, y, 15)
        fill(c, "#ffd45c", 1 - k)
        c.move_to(x + 13, y)
        c.line_to(x + 13, y - 50)
        d.stroke(c, rgb("#ffd45c"), 7, 1 - k)


def midnight(c, t):
    """A clock in the last few seconds before twelve; it waits there."""
    d.circle(c, 0, 0, 226)
    fill(c, "#ffc75f")
    d.circle(c, 0, 0, 200)
    fill(c, "#1c2454")
    for i in range(12):
        a = i * math.pi / 6
        limb(c, [(176 * math.sin(a), -176 * math.cos(a)), (150 * math.sin(a), -150 * math.cos(a))], 13 if i % 3 == 0 else 7, "#fff0d8")
    sec = 54 + min(int(t * 1.0), 5)
    for turn, ln, w, col in ((-.012, 96, 19, "#ffffff"), (-.03, 142, 13, "#ffffff"), (sec / 60 * 2 * math.pi, 164, 6, "#ff5a6e")):
        limb(c, [(0, 0), (ln * math.sin(turn), -ln * math.cos(turn))], w, col)
    d.circle(c, 0, 0, 16)
    fill(c, "#ff5a6e")


# ------------------------------------------------------------------ two neighbours
CARS = {"red": ("#e23d46", "#a8263f", "#ff8078"), "green": ("#5f9a62", "#43734f", "#8fc48a"),
        "yellow": ("#e8b43a", "#b9822c", "#ffd97a"), "blue": ("#3f7be0", "#2a53a8", "#86b4ff"),
        "white": ("#e6e9f7", "#aab0d2", "#ffffff")}


def car(c, t, col, running=True):
    """A car from the side, about 480 wide with its wheels at 100: the green and yellow ones are old."""
    base, dark, lit = CARS[col]
    old = col in ("green", "yellow")
    shake = 2 * math.sin(t * 30) if old and running else 0
    c.save()
    c.scale(1, .16)
    d.circle(c, 0, 108 / .16, 250)
    c.restore()
    fill(c, "#12062b", .35)
    if old and running:                                          # it coughs
        for i in range(3):
            k = (t * .6 + i / 3) % 1
            d.circle(c, -236 - 80 * k, 62 - 30 * k, 9 + 24 * k)
            fill(c, "#8b86a5", .55 * (1 - k))
    c.save()
    c.translate(0, shake)
    if old:
        roof = [(-150, -20), (-128, -118), (-90, -128), (76, -128), (104, -112), (142, -20)]
        body = [(-216, -26), (-60, -34), (150, -30), (214, -8), (220, 62), (-222, 62)]
    else:
        roof = [(-168, -22), (-96, -104), (-30, -122), (48, -114), (150, -24)]
        body = [(-236, -34), (-150, -42), (120, -36), (226, -2), (244, 60), (-240, 62)]
    d.poly(c, roof)
    fill(c, dark)
    for x0, x1 in ((-118, -14), (4, 100)):
        d.poly(c, [(x0 if x0 > -100 or old else x0 + 6, -28), (max(x0 + 8, -112 if old else -84), -102), (min(x1, 72 if old else 44), -102), (x1 + (12 if x1 > 50 else 0), -28)])
        fill(c, "#bfe4ff")
        d.poly(c, [(x0 + 34, -28), (x0 + 58, -102), (x0 + 74, -102), (x0 + 50, -28)])
        fill(c, "#ffffff", .5)
    blob(c, body)
    fill(c, base)
    c.save()
    blob(c, body)
    c.clip()
    c.rectangle(-260, 30, 520, 50)
    fill(c, dark)
    c.rectangle(-260, -46, 520, 18)
    fill(c, lit)
    if old:
        for x, y, r in ((-170, 34, 17), (-150, 42, 11), (150, 30, 14), (30, 46, 12)):   # rust
            d.circle(c, x, y, r)
            fill(c, "#9a5534", .8)
    if col == "yellow":                                          # a door from another car
        c.rectangle(-6, -60, 108, 118)
        fill(c, "#5f9ad0")
    c.restore()
    c.move_to(-8, -34)
    c.line_to(-8, 44)
    d.stroke(c, rgb(dark), 4)
    limb(c, [(16, -8), (42, -8)], 7, dark if old else "#ffffff")
    d.circle(c, 212, 8, 14)
    fill(c, "#fff3b8")
    c.rectangle(-232, -8, 14, 26)
    fill(c, "#ff5a5f" if not old else "#8a2f3a")
    c.restore()
    for x in (-134, 138):
        d.circle(c, x, 62, 47)
        fill(c, "#1b1230")
        d.circle(c, x, 62, 27)
        fill(c, "#e6e9ff" if not old else "#8b86a5")
        for i in range(5):
            a = i * 2 * math.pi / 5
            limb(c, [(x, 62), (x + 22 * math.cos(a), 62 + 22 * math.sin(a))], 5, "#6b6a90")
    if col in ("red", "blue"):                                   # it shines
        k = (t * .5) % 1.6
        if k < 1:
            parts.glow(c, -150 + 330 * k, -40, 50, "#ffffff", .8 * math.sin(math.pi * k))


def redcar(c, t):
    car(c, t, "red")


def greencar(c, t):
    car(c, t, "green")


def yellowcar(c, t):
    car(c, t, "yellow")


def bluecar(c, t):
    car(c, t, "blue")


def whitecar(c, t):
    car(c, t, "white")


def towtruck(c, t):
    """The red car is taken away."""
    c.save()
    c.translate(3 * math.sin(t * 9), 0)
    c.save()
    c.translate(-104, -34)
    c.rotate(-.10)
    c.scale(.56, .56)
    car(c, 0, "red")
    c.restore()
    c.rectangle(-238, 36, 330, 28)
    fill(c, "#3f3568")
    solid(c, [(84, -96), (176, -96), (232, -10), (240, 66), (84, 66)], ("#f2a93b", "#c97a2c", "#ffd27a"), [(100, 0)], [(210, 0)])
    d.poly(c, [(118, -72), (168, -72), (206, -12), (118, -12)])
    fill(c, "#bfe4ff")
    d.rrect(c, 104, -124, 56, 26, 8)
    fill(c, "#ff5a5f" if int(t * 4) % 2 else "#ffd45c")
    for x in (-170, -80, 168):
        d.circle(c, x, 84, 40)
        fill(c, "#1b1230")
        d.circle(c, x, 84, 18)
        fill(c, "#8b86a5")
    c.restore()


def souppot(c, t):
    for i in range(3):                                           # steam
        c.move_to(-70 + i * 70, -110)
        c.curve_to(-100 + i * 70 + 14 * math.sin(t * 2 + i), -160, -40 + i * 70, -190, -70 + i * 70 + 10 * math.sin(t * 2 + i), -240)
        d.stroke(c, rgb("#ffffff"), 13, .45)
    for q in (-1, 1):
        d.rrect(c, q * 205 - 38, -34, 76, 40, 18)
        fill(c, "#2f3a5a")
    d.rrect(c, -190, -84, 380, 270, 54)
    fill(c, "#d9483f")
    c.save()
    d.rrect(c, -190, -84, 380, 270, 54)
    c.clip()
    c.rectangle(-200, -90, 60, 300)
    fill(c, "#a8303a")
    c.rectangle(112, -90, 40, 300)
    fill(c, "#ff8a78")
    c.restore()
    for w, h, col in ((200, 44, "#b8343a"), (174, 34, "#f2a93b")):
        c.save()
        c.translate(0, -84)
        c.scale(1, h / w)
        d.circle(c, 0, 0, w)
        c.restore()
        fill(c, col)
    for x, y, col in ((-90, -86, "#e4572e"), (-20, -74, "#5fae5a"), (54, -92, "#e4572e"), (110, -80, "#fff0d8")):
        d.circle(c, x, y + 3 * math.sin(t * 2 + x), 15)
        fill(c, col)


def broom(c, t):
    c.save()
    c.rotate(.22 + .06 * math.sin(t * 2.2))
    limb(c, [(0, -240), (0, 90)], 21, "#b9824f")
    limb(c, [(-4, -236), (-4, 86)], 6, "#e0b27a")
    d.poly(c, [(-34, 84), (34, 84), (92, 236), (-92, 236)])
    fill(c, "#e8b43a")
    for i in range(7):
        limb(c, [(-24 + i * 8, 110), (-72 + i * 24, 232)], 5, "#b9822c")
    c.rectangle(-40, 76, 80, 26)
    fill(c, "#d9483f")
    c.restore()


def watch(c, t):
    for y0, y1 in ((-256, -110), (110, 256)):
        d.rrect(c, -62, y0, 124, y1 - y0, 22)
        fill(c, "#e0a63a")
        for i in range(4):
            c.rectangle(-62, y0 + 20 + i * 34, 124, 7)
            fill(c, "#b57a28")
    d.circle(c, 0, 0, 158)
    fill(c, "#ffd45c")
    d.circle(c, 0, 0, 128)
    fill(c, "#1c2454")
    for i in range(12):
        a = i * math.pi / 6
        limb(c, [(110 * math.sin(a), -110 * math.cos(a)), (94 * math.sin(a), -94 * math.cos(a))], 8, "#ffd45c")
    for a, ln, w, col in ((1.0, 58, 13, "#ffffff"), (-.9, 84, 9, "#ffffff"), (t, 96, 4, "#ff5a6e")):
        limb(c, [(0, 0), (ln * math.sin(a), -ln * math.cos(a))], w, col)
    k = (t * .6) % 1.5
    if k < 1:
        parts.glow(c, 90, -90, 90, "#ffffff", math.sin(math.pi * k))


def _shoe(c, x, y, s, up, sole, lace):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    blob(c, [(-170, -110), (-60, -120), (10, -50), (130, -20), (196, 40), (190, 90), (-180, 90), (-186, 0)])
    fill(c, up)
    d.rrect(c, -188, 66, 386, 42, 18)
    fill(c, sole)
    for i in range(3):
        limb(c, [(-46 + i * 38, -82 + i * 30), (-10 + i * 40, -96 + i * 30)], 11, lace)
    c.restore()


def sneakers(c, t):
    k = 5 * math.sin(t * 1.6)
    _shoe(c, 36, -66 + k, .9, "#dfe6fb", "#b9c4ea", "#8fa2dc")
    _shoe(c, -30, 78 + k, 1.0, "#ffffff", "#d5def8", "#ff5a6e")
    for i, (x, y) in enumerate(((-190, -110), (196, -30), (150, -170))):
        a = max(0, math.sin(t * 3 + i * 2))
        limb(c, [(x - 20 * a, y), (x + 20 * a, y)], 6, "#fff3b8")
        limb(c, [(x, y - 20 * a), (x, y + 20 * a)], 6, "#fff3b8")


def oldshoes(c, t):
    _shoe(c, 36, -66, .9, "#7a5238", "#4a3024", "#c9a27a")
    _shoe(c, -30, 78, 1.0, "#94684a", "#5a3a2a", "#e0c09a")
    d.circle(c, 92, 92, 26)                                      # a hole with a toe
    fill(c, "#3a2018")
    d.circle(c, 96, 92 + 3 * math.sin(t * 3), 16)
    fill(c, "#f2b48c")
    limb(c, [(-150, 40), (-110, 60), (-130, 20)], 6, "#5a3a2a")


def jacket(c, t):
    """The old grey jacket: one button is missing."""
    c.save()
    c.rotate(.025 * math.sin(t * 1.3))
    for q in (-1, 1):
        limb(c, [(q * 96, -130), (q * 168, 10), (q * 176, 130)], 72, "#6b6e86" if q < 0 else "#8f93a8")
    solid(c, [(-116, -180), (116, -180), (134, 0), (140, 210), (-140, 210), (-134, 0)], ("#8f93a8", "#6b6e86", "#b9bdd0"),
          [(-66, 0)], [(80, 0)])
    d.poly(c, [(-60, -186), (60, -186), (0, -70)])
    fill(c, "#fff0d8")
    for q in (-1, 1):
        d.poly(c, [(q * 62, -190), (q * 92, -150), (q * 4, -52)])
        fill(c, "#5a5d75")
    limb(c, [(0, -60), (0, 206)], 6, "#5a5d75")
    for y in (-20, 130):
        d.circle(c, 22, y, 14)
        fill(c, "#3a3f5a")
    sway = 5 * math.sin(t * 2)
    c.move_to(22, 50)                                            # only the thread is left
    c.curve_to(30, 64, 12 + sway, 74, 24 + sway, 96)
    d.stroke(c, rgb("#ffffff"), 5)
    d.rrect(c, -108, 70, 72, 72, 8)
    fill(c, "#b5836a")
    for i in range(4):
        limb(c, [(-112, 82 + i * 16), (-102, 82 + i * 16)], 5, "#fff0d8")
        limb(c, [(-42, 82 + i * 16), (-32, 82 + i * 16)], 5, "#fff0d8")
    c.restore()


def tshirt(c, t):
    """A T-shirt with the big face of a singer nobody in particular."""
    c.save()
    c.rotate(.03 * math.sin(t * 1.5))
    d.poly(c, [(-90, -190), (90, -190), (232, -110), (186, -6), (130, -34), (130, 216), (-130, 216), (-130, -34), (-186, -6), (-232, -110)])
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    fill(c, "#ff8a3d")
    c.save()
    c.scale(1, .5)
    d.circle(c, 0, -380, 62)
    c.restore()
    fill(c, "#c95a2a")
    blob(c, [(-92, -40), (-60, -118), (60, -118), (96, -40), (84, 70), (-84, 70)])       # big hair
    fill(c, "#5a2f1c")
    blob(c, [(-62, -52), (62, -52), (60, 60), (0, 118), (-60, 60)])
    fill(c, "#f5c09a")
    for q in (-1, 1):
        d.rrect(c, q * 30 - 25, -26, 50, 34, 12)
        fill(c, "#1b0b33")
    limb(c, [(-10, -14), (10, -14)], 6, "#1b0b33")
    c.move_to(-26, 56)
    c.curve_to(-14, 78, 14, 78, 26, 56)
    c.close_path()
    fill(c, "#ffffff")
    for i in range(3):
        a = max(0, math.sin(t * 3 + i * 2))
        d.circle(c, (-84, 88, 60)[i], (150, 130, 180)[i], 10 * a)
        fill(c, "#ffe27a")
    c.restore()


def sofa(c, t):
    d.rrect(c, -216, -112, 432, 210, 56)
    fill(c, "#2a7f8a")
    for x in (-196, 6):
        d.rrect(c, x, -86, 190, 140, 34)
        fill(c, "#3fa3a8")
    for x in (-196, 6):
        d.rrect(c, x, 26, 190, 78, 24)
        fill(c, "#5fc4c0")
    for x in (-246, 176):
        d.rrect(c, x, -30, 70, 160, 32)
        fill(c, "#247078")
    for x in (-206, 180):
        c.rectangle(x, 126, 24, 44)
        fill(c, "#5a3328")


def mansion(c, t):
    c.rectangle(-240, -56, 480, 230)
    fill(c, "#efe6d6")
    c.rectangle(150, -56, 90, 230)
    fill(c, "#cfc0a6")
    d.poly(c, [(-256, -56), (-200, -124), (200, -124), (256, -56)])
    fill(c, "#6b4a7a")
    d.poly(c, [(-92, -70), (0, -160), (92, -70)])
    fill(c, "#fffaf0")
    for x in (-74, -28, 28, 74):
        c.rectangle(x - 9, -66, 18, 240)
        fill(c, "#ffffff")
    for i, x in enumerate((-216, -156, 118, 178)):
        for y in (-26, 70):
            on = math.sin(t * .8 + i * 2 + y) > -.3
            c.rectangle(x, y, 38, 58)
            fill(c, "#ffd27a" if on else "#5a4a6b")
    d.rrect(c, -17, 74, 34, 100, 12)
    fill(c, "#8a3f35")
    c.save()                                                     # one of the pools
    c.translate(-110, 208)
    c.scale(1, .24)
    d.circle(c, 0, 0, 110)
    c.restore()
    fill(c, "#58b4f0")


def sprout(c, t):
    """A plant that grows coins."""
    k = min(1, .35 + t * .22)
    d.poly(c, [(-92, 90), (92, 90), (68, 222), (-68, 222)])
    fill(c, "#c9683f")
    d.rrect(c, -106, 62, 212, 48, 12)
    fill(c, "#e4875a")
    h = 270 * k
    c.move_to(0, 64)
    c.curve_to(-16, 64 - h * .4, 18, 64 - h * .7, 0, 64 - h)
    d.stroke(c, rgb("#3f9a55"), 17)
    for i, (q, y) in enumerate(((-1, .30), (1, .48), (-1, .68), (1, .86))):
        g = max(0, min(1, (k - y * .8) * 4))
        yy, x = 64 - h * y, q * 92 * g
        blob(c, [(0, yy), (x * .4, yy - 34 * g), (x, yy - 26 * g), (x * .5, yy + 8 * g)])
        fill(c, "#5fc46a")
        d.circle(c, x * 1.25, yy - 30 * g + 4 * math.sin(t * 2 + i), 31 * g)
        fill(c, "#e09a2c")
        d.circle(c, x * 1.25, yy - 30 * g + 4 * math.sin(t * 2 + i), 22 * g)
        fill(c, "#ffd45c")


def newspaper(c, t):
    c.save()
    c.rotate(-.06 + .02 * math.sin(t * 1.4))
    d.rrect(c, -180, -210, 372, 430, 8)
    fill(c, "#cfc6b4")
    d.rrect(c, -192, -222, 372, 430, 8)
    fill(c, "#fbf5e6")
    c.rectangle(-164, -192, 316, 48)
    fill(c, "#2a2438")
    for i in range(9):
        c.rectangle(-164, -118 + i * 34, 144, 12)
        c.rectangle(8, 60 + i * 34 if i < 4 else 60, 144, 12)
        fill(c, "#b8ae9c")
    d.rrect(c, 8, -118, 144, 150, 6)
    fill(c, "#e6dcc8")
    limb(c, [(20, 10), (52, -28), (82, -8), (138, -92)], 11, "#2f9a6a")
    c.restore()


def bathtub(c, t):
    for i in range(12):
        r = random.Random(i)
        d.circle(c, -170 + i * 31, -56 + r.uniform(-20, 12) + 4 * math.sin(t * 2 + i), r.uniform(26, 46))
        fill(c, "#ffffff" if i % 3 else "#d5ecff")
    blob(c, [(-236, -50), (236, -50), (224, 80), (160, 150), (-160, 150), (-224, 80)])
    fill(c, "#ffffff")
    d.rrect(c, -250, -66, 500, 40, 20)
    fill(c, "#e3e8fb")
    for x in (-150, 126):
        d.rrect(c, x, 128, 32, 58, 12)
        fill(c, "#ffc75f")
    limb(c, [(206, -70), (206, -170), (150, -170), (150, -136)], 20, "#ffc75f")
    k = (t * 1.1) % 1
    d.circle(c, 150, -120 + 60 * k, 9)
    fill(c, "#8fd8ff", 1 - k)


def washer(c, t):
    """A washing machine that breaks: it shakes and leaks."""
    c.save()
    c.translate(4 * math.sin(t * 24), 0)
    d.rrect(c, -176, -210, 352, 400, 24)
    fill(c, "#eef1ff")
    c.rectangle(-176, -140, 352, 8)
    fill(c, "#c5cbea")
    d.circle(c, 116, -176, 17)
    fill(c, "#ff5a5f" if int(t * 3) % 2 else "#8a2f3a")
    d.rrect(c, -146, -192, 130, 34, 8)
    fill(c, "#c5cbea")
    d.circle(c, 0, 30, 126)
    fill(c, "#8f98c8")
    d.circle(c, 0, 30, 98)
    fill(c, "#2a5fa8")
    for i, col in enumerate(("#ff7f9f", "#ffd45c", "#86ecb4")):
        a = t * 5 + i * 2.1
        d.circle(c, 52 * math.cos(a), 40 + 46 * math.sin(a), 30)
        fill(c, col)
    c.restore()
    blob(c, [(-210, 206), (-90, 184), (120, 190), (236, 210), (110, 232), (-110, 230)])
    fill(c, "#58b4f0")


def stones(c, t):
    """A heap of small stones, each with its price: small payments that weigh a lot together."""
    n = min(15, 3 + int(t * 5))
    spots = [(-190 + i * 76, 176) for i in range(6)] + [(-152 + i * 76, 106) for i in range(5)] + [(-76 + i * 76, 36) for i in range(3)] + [(0, -34)]
    for i, (x, y) in enumerate(spots[:n]):
        r = random.Random(i + 2)
        base = ("#8f88b0", "#7d769e", "#a39cc4")[i % 3]
        blob(c, [(x - 46, y + 30), (x - 40, y - 22), (x + r.uniform(-8, 12), y - 42), (x + 42, y - 18), (x + 46, y + 30)])
        fill(c, base)
        blob(c, [(x - 22, y - 16), (x, y - 32), (x + 24, y - 16), (x, y - 8)])
        fill(c, "#ffffff", .22)
        d.text(c, "$", x, y + 6, 36, col=rgb("#ffe27a"))


def pool(c, t):
    """A swimming pool seen from the side and a little from above."""
    d.poly(c, [(-170, -80), (190, -80), (256, 130), (-256, 130)])
    fill(c, "#f6ead2")
    c.save()
    d.poly(c, [(-142, -56), (162, -56), (214, 104), (-214, 104)])
    fill(c, "#3fa9ee")
    d.poly(c, [(-142, -56), (162, -56), (214, 104), (-214, 104)])
    c.clip()
    for i in range(5):
        y, a = -34 + i * 30, t * 1.6 + i
        c.move_to(-230, y)
        for k in range(6):
            x = -230 + k * 80
            c.curve_to(x + 26, y - 12 + 4 * math.sin(a), x + 54, y + 12 + 4 * math.sin(a), x + 80, y)
        d.stroke(c, rgb("#bfe9ff"), 7, .8)
    c.restore()
    for x in (108, 158):                                         # the ladder
        c.move_to(x, 30)
        c.line_to(x, -100)
        c.curve_to(x, -140, x + 38, -140, x + 38, -96)
        d.stroke(c, rgb("#e6e9ff"), 11)
    for y in (-60, -20):
        limb(c, [(108, y), (158, y)], 9, "#e6e9ff")
    y = 34 + 6 * math.sin(t * 1.6)
    d.circle(c, -92, y, 40)
    d.stroke(c, rgb("#ff5a6e"), 22)
    c.arc(-92, y, 40, -.4, .5)
    d.stroke(c, rgb("#ffffff"), 22)


def elevator(c, t):
    """An elevator whose doors open and close."""
    c.rectangle(-160, -200, 320, 400)
    fill(c, "#6b5a94")
    c.rectangle(-126, -150, 252, 350)
    fill(c, "#ffe2a0")
    limb(c, [(-90, 80), (90, 80)], 10, "#c98a3d")
    k = 104 * (.5 - .5 * math.cos(t * 1.6))
    c.save()
    c.rectangle(-126, -150, 252, 350)
    c.clip()
    for q in (-1, 1):
        c.rectangle(q * k + (-126 if q < 0 else 0), -150, 126, 350)
        fill(c, "#c5cbea" if q < 0 else "#aab0d2")
        c.rectangle(q * k + (-10 if q < 0 else 0), -150, 10, 350)
        fill(c, "#7f86b5")
    c.restore()
    d.rrect(c, -44, -190, 88, 30, 8)
    fill(c, "#1b1230")
    d.poly(c, [(-14, -166), (14, -166), (0, -184)])
    fill(c, "#ffd45c")
    d.circle(c, 144, 30, 9)
    fill(c, "#ffd45c")


def hospital(c, t):
    c.rectangle(-230, -40, 460, 230)
    fill(c, "#dfe6fb")
    c.rectangle(-110, -170, 220, 360)
    fill(c, "#ffffff")
    c.rectangle(70, -170, 40, 360)
    fill(c, "#c9d3f2")
    c.rectangle(-122, -184, 244, 20)
    fill(c, "#2f9a8a")
    d.rrect(c, -46, -142, 92, 84, 14)
    fill(c, "#2f9a8a")
    d.text(c, "H", 0, -100, 66, col=rgb("#ffffff"))
    for i, (x, y) in enumerate([(q * x, y) for q in (-1, 1) for x in (150, 200) for y in (-4, 66)] + [(-70, -24), (0, -24), (70, -24)]):
        c.rectangle(x - 16, y, 32, 42)
        fill(c, "#ffd27a" if math.sin(t * .7 + i * 1.9) > -.4 else "#7f9ad0")
    d.rrect(c, -44, 84, 88, 106, 8)
    fill(c, "#7fc4f0")
    limb(c, [(0, 90), (0, 188)], 6, "#ffffff")


def woodpile(c, t):
    """Cut wood with an axe in it."""
    spots = [(-150 + i * 100, 140) for i in range(4)] + [(-100 + i * 100, 54) for i in range(3)]
    for i, (x, y) in enumerate(spots):
        d.circle(c, x, y, 50)
        fill(c, "#7a4a2c")
        d.circle(c, x, y, 39)
        fill(c, "#e6b57c")
        for r in (26, 13):
            d.circle(c, x, y, r)
            d.stroke(c, rgb("#c28a52"), 5)
    c.save()
    c.translate(0, 6)
    c.rotate(.5 + .02 * math.sin(t * 2))
    limb(c, [(0, -10), (0, -210)], 20, "#b9824f")
    blob(c, [(-12, -34), (52, -44), (78, 18), (40, 10), (-12, 14)])
    fill(c, "#c5cbea")
    c.restore()


def pinnedcoat(c, t):
    """An old brown coat that is closed with safety pins."""
    c.save()
    c.rotate(.025 * math.sin(t * 1.3))
    for q in (-1, 1):
        limb(c, [(q * 96, -130), (q * 168, 10), (q * 176, 130)], 72, "#74553b" if q < 0 else "#9a7650")
    solid(c, [(-116, -180), (116, -180), (134, 0), (146, 222), (-146, 222), (-134, 0)], ("#9a7650", "#74553b", "#c49d72"),
          [(-66, 0)], [(80, 0)])
    d.poly(c, [(-60, -186), (60, -186), (0, -96)])
    fill(c, "#c9d6f2")
    for q in (-1, 1):
        d.poly(c, [(q * 62, -190), (q * 96, -150), (q * 4, -78)])
        fill(c, "#5f4430")
    limb(c, [(0, -84), (0, 218)], 6, "#5f4430")
    for i, y in enumerate((-40, 50, 140)):
        c.save()
        c.translate(0, y)
        c.rotate(.12 * (-1) ** i)
        d.rrect(c, -58, -15, 104, 30, 15)
        d.stroke(c, rgb("#eef1ff"), 7)
        d.circle(c, 50, 0, 18)
        fill(c, "#aeb6d8")
        c.restore()
    c.restore()


def bills(c, t):
    """A leaning pile of bills, the top one with a red stamp."""
    for i in range(9):
        c.save()
        c.translate(14 * math.sin(i * 2.3), 150 - i * 22)
        c.rotate(.05 * math.sin(i * 1.7))
        d.rrect(c, -190, -14, 380, 30, 6)
        fill(c, ("#fff0d8", "#e6d9f5", "#ffffff")[i % 3])
        c.rectangle(-190, 8, 380, 8)
        fill(c, "#2a0f3d", .22)
        if i % 3 == 1:
            c.rectangle(-190, -14, 46, 30)
            fill(c, "#e23d46")
        c.restore()
    c.save()
    c.translate(0, -112)
    c.rotate(-.06 + .012 * math.sin(t * 2))
    d.poly(c, [(-200, 70), (160, 70), (214, -90), (-120, -90)])
    fill(c, "#ffffff")
    for i in range(3):
        limb(c, [(-96 - i * 22, -54 + i * 34), (60 - i * 22, -54 + i * 34)], 9, "#a89ccc")
    d.rrect(c, 40, -34, 120, 62, 10)
    d.stroke(c, rgb("#e23d46"), 9)
    limb(c, [(62, -2), (136, -2)], 9, "#e23d46")
    c.restore()


def jar(c, t):
    """A glass jar that slowly fills with coins, one falling in now and then."""
    for i in range(16):
        x, y = -92 + (i % 4) * 60 + 14 * (i // 4 % 2), 150 - (i // 4) * 44
        k = d.win(t, .12 * i, .3)
        if k <= 0:
            break
        c.save()
        c.translate(x, y - 260 * (1 - k) ** 2)
        c.scale(1, .62)
        d.circle(c, 0, 9, 40)
        fill(c, "#b9762c")
        d.circle(c, 0, 0, 40)
        fill(c, "#ffc83f")
        d.circle(c, 0, 0, 25)
        fill(c, "#ffe08a")
        c.restore()
    d.rrect(c, -140, -130, 280, 326, 56)
    fill(c, "#bfe9ff", .28)
    d.rrect(c, -140, -130, 280, 326, 56)
    d.stroke(c, rgb("#e6f6ff"), 9, .9)
    limb(c, [(-104, -70), (-104, 110)], 15, "#ffffff")
    d.rrect(c, -112, -172, 224, 46, 14)
    fill(c, "#e4572e")
    c.rectangle(-46, -172, 92, 11)
    fill(c, "#7d1d45")


def calculator(c, t):
    d.rrect(c, -130, -190, 260, 380, 30)
    fill(c, "#2a1a55")
    d.rrect(c, -130, -190, 246, 366, 30)
    fill(c, "#5a4aa0")
    d.rrect(c, -100, -160, 186, 80, 12)
    fill(c, "#c9f2d0")
    d.text(c, f"-{(int(t * 6) * 37) % 900 + 60}", -8, -120, 56, col=rgb("#1b3a2f"))
    press = int(t * 6) % 12
    for i in range(12):
        x, y = -74 + (i % 3) * 66, -40 + (i // 3) * 54
        d.rrect(c, x - 25, y - 20 + 4 * (i == press), 50, 40, 10)
        fill(c, "#ff8a5c" if i % 3 == 2 else "#ffd45c" if i == press else "#e6e2fb")


THINGS = {f.__name__: f for f in (brain, alarm, cells, hourglass, coffee, drink, keys, coat, dolphin, bird, penguin, virus, photos, maze,
                                  wash, trophy, ball, bigsun, blacksun, orbit, earth, iceworld, jupiter, bee, rooster, sandwich, tomato, soup,
                                  snowflake, wheat, snowwheat, cablecar, mirrors, volcano, worms, monster, breakfast, campfire, handprint, mammoth, sloth, puppy,
                                  wolf, antelope, lion, footprints, needle, spear, raft, bone, dna, mothers, mudhouse, furcoat, bowl, bigbone, wheel,
                                  piano, midnight, redcar, greencar, yellowcar, bluecar, towtruck, souppot, broom, watch, sneakers,
                                  oldshoes, jacket, tshirt, sofa, mansion, sprout, newspaper, bathtub, washer, stones,
                                  whitecar, pool, elevator, hospital, woodpile, pinnedcoat, bills, jar, calculator)}


def thing(c, name, x, y, r, t):
    """Draws a thing, or any icon, about 2r across around (x, y); nothing at size 0."""
    if r <= .5:
        return
    c.save()
    c.translate(x, y)
    if name in THINGS:
        c.scale(r / 230, r / 230)
        THINGS[name](c, t)
    else:
        parts.icon(c, name, 0, 0, r * 1.7, 1, .04 * math.sin(t * 2))
    c.restore()
