"""The things an "idea" or "split" shot can show, each drawn around (0, 0) within about 250 pixels, and moving."""
import math
import random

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


THINGS = {f.__name__: f for f in (brain, alarm, cells, hourglass, coffee, drink, keys, coat, dolphin, bird, penguin, virus, photos, maze,
                                  wash, trophy, ball)}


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
