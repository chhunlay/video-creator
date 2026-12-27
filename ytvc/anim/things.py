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


THINGS = {f.__name__: f for f in (brain, alarm, cells, hourglass, coffee, drink, keys, coat, dolphin, bird, penguin, virus, photos, maze,
                                  wash, trophy, ball, bigsun, blacksun, orbit, earth, iceworld, jupiter, bee, rooster, sandwich, tomato, soup,
                                  snowflake, wheat, snowwheat, cablecar, mirrors, volcano, worms, monster, breakfast)}


def thing(c, name, x, y, r, t):
    """Draws a thing, or any icon, about 2r across around (x, y)."""
    c.save()
    c.translate(x, y)
    if name in THINGS:
        c.scale(r / 230, r / 230)
        THINGS[name](c, t)
    else:
        parts.icon(c, name, 0, 0, r * 1.7, 1, .04 * math.sin(t * 2))
    c.restore()
