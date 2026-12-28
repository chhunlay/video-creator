"""The bold style: rich colours, layered hills that move at different speeds, light and shadow, and a cast of people
in many places by day, at sunset and at night. A story uses it with "style": "bold" in story.json."""
import math
import random

import cairo

from . import cast
from . import draw as d
from .cast import blob, d_mix, fill, limb, rgb, solid

GROUND = 925                      # where people's feet are
SCALE = 1.12                      # the size of the people in a story scene
INDOORS = ("home", "kitchen", "shop", "office", "bedroom", "lab", "studio", "cave")

# sky: top to horizon; hills: far to near, each a light band; path: the ground, top to bottom
TIMES = {
    "day": dict(sky=("#1f6fd0", "#3f9fe8", "#8fd3f2", "#ffe9bd"), orb="#fff3b0", orb_dark="#ffe27a", glow="#fff0a0",
                cloud="#ffffff", far=("#6fb7d8", "#5aa3cc", "#4a8fbf"), mid=("#4cae9a", "#3b9a8b", "#2f867d"),
                near=("#3f9a55", "#33864c", "#287243"), tree=("#1f6b4a", "#2f8f5a", "#63c274"),
                path=("#f2b45c", "#e0964a", "#c97a40", "#a75f3a"), front=("#14533f", "#1b6a4b", "#268457"),
                haze="#ffe9bd", wall=("#ffd9a0", "#f2b277", "#ffe9c4"), lit="#bfe9ff", edge="#0d2c4a", star=0),
    "sunset": dict(sky=("#1a0f4f", "#4a1f86", "#c23a86", "#ffb066"), orb="#ffe6c4", orb_dark="#ffcfa6", glow="#ffb0a0",
                   cloud="#ff9fa8", far=("#b23a8c", "#9c3189", "#872a85"), mid=("#6f2a94", "#5d2489", "#4c1e7c"),
                   near=("#2f4aa8", "#28388f", "#231f73"), tree=("#1b2a78", "#2a5aa8", "#4f97c9"),
                   path=("#e8743b", "#c9553f", "#9c3a52", "#6a2658"), front=("#160a3a", "#221052", "#31186b"),
                   haze="#ff8a72", wall=("#b0528f", "#8a3f86", "#d9739a"), lit="#ffd15c", edge="#0f0529", star=.7),
    "night": dict(sky=("#080a2b", "#141a55", "#2a3288", "#4f58b0"), orb="#f4f0ff", orb_dark="#d3d2f2", glow="#9fb0ff",
                  cloud="#6f7fd0", far=("#2f3a92", "#283180", "#22296f"), mid=("#1f3f7e", "#1a346d", "#162a5c"),
                  near=("#1b5570", "#17465f", "#13384f"), tree=("#0c2140", "#123a5c", "#256a80"),
                  path=("#3f5f8f", "#334c7c", "#283a68", "#1d2a53"), front=("#050a22", "#091233", "#0f1c47"),
                  haze="#5f74d8", wall=("#41417f", "#313068", "#5a5aa0"), lit="#ffd15c", edge="#03051a", star=1),
}
TIMES["aurora"] = dict(TIMES["night"], aurora=("#3dffa8", "#ff4f7a", "#5affc4"))
TIMES["dark"] = dict(TIMES["night"], sunless=True, sky=("#02030f", "#050820", "#0a1034", "#141c4e"), glow="#5f74d8", edge="#010208")
TIMES["frozen"] = dict(TIMES["dark"], snow=True, sky=("#02040f", "#061028", "#0d1c44", "#1c3264"), cloud="#8fa3d6",
                       far=("#3a4585", "#323c78", "#2b346b"), mid=("#5a6cae", "#4c5c9c", "#404e8a"),
                       near=("#8fa6d8", "#7a90c6", "#667bb2"), tree=("#5a74a8", "#9fb6e0", "#e6efff"),
                       path=("#dfe9ff", "#b9c8ee", "#9db0de", "#7f93c8"), front=("#2a3768", "#44548c", "#8fa3d6"),
                       wall=("#3a4a80", "#2a3768", "#5468a4"))
TIMES["dim"] = dict(TIMES["day"], sky=("#4a4550", "#6d625f", "#8f7f70", "#ab957a"), orb="#dccba0", orb_dark="#cdb98c", glow="#c9b48c",
                    cloud="#5f5650", far=("#7f7468", "#736a60", "#676058"), mid=("#665f52", "#5a5448", "#4f4a40"),
                    near=("#5c5a42", "#504f3a", "#454432"), tree=("#3c4232", "#4d5540", "#6b7355"),
                    path=("#93805f", "#826f52", "#6f5e47", "#5b4d3c"), front=("#2f3328", "#3c4232", "#4d5540"),
                    haze="#ab957a", wall=("#a08a72", "#867361", "#bba388"), lit="#ffd98a", edge="#1f1a18")
KIND_TIME = {"sky": ("countryside", "day"), "city": ("street", "sunset"), "night": ("countryside", "night")}


# ------------------------------------------------------------------ pieces
def _linear(c, y0, y1, *stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for at, col, a in stops:
        g.add_color_stop_rgba(at, *rgb(col), a)
    c.set_source(g)


def _glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for at, k in ((0, 1), (.4, .35), (1, 0)):
        g.add_color_stop_rgba(at, *rgb(col), a * k)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def _box(c, x, y, w, h, tones, split=.3, r=0):
    """A box in light from the left: shadow side on the right."""
    base, dark, lit = tones
    d.rrect(c, x, y, w, h, r) if r else c.rectangle(x, y, w, h)
    c.save()
    c.clip()
    c.rectangle(x, y, w, h)
    fill(c, base)
    c.rectangle(x + w * (1 - split), y, w * split + 1, h)
    fill(c, dark)
    c.rectangle(x, y, min(14, w * .1), h)
    fill(c, lit)
    c.restore()


def _sky(c, t, look, cam=0.0, orb=(1400, 270, 110)):
    s = look["sky"]
    _linear(c, 0, 800, (0, s[0], 1), (.36, s[1], 1), (.74, s[2], 1), (1, s[3], 1))
    c.paint()
    if look["star"]:
        rnd = random.Random(7)
        for i in range(110):
            x, y, r = (rnd.uniform(0, d.W) - cam * .02) % d.W, rnd.uniform(0, 520), rnd.uniform(1, 3.2)
            d.circle(c, x, y, r)
            fill(c, "#fff1dc", max(0, (1 - y / 560) * look["star"] * (.65 + .35 * math.sin(t * 2.4 + i))))
    if look.get("sunless"):                                                 # thousands of stars and the Milky Way
        rnd = random.Random(11)
        for i in range(5):
            x = 300 + i * 330
            _glow(c, x, 470 - i * 95, 330, "#7f8fe0", .16)
        for i in range(700):
            band = i % 2
            x = rnd.uniform(0, d.W)
            y = 560 - x * .29 + rnd.gauss(0, 75) if band else rnd.uniform(0, 700)
            d.circle(c, x, y, rnd.uniform(1, 3.4))
            fill(c, ("#ffffff", "#cfdcff", "#ffe9c4")[i % 3], (.72 + .28 * math.sin(t * rnd.uniform(1, 3) + i)) * (.85 if band else 1))
    for i, col in enumerate(look.get("aurora", ())):                        # curtains of light, waving slowly
        for x in range(-20, d.W + 40, 26):
            foot = 330 + i * 95 + 60 * math.sin(x / 260 + t * .5 + i * 2) + 24 * math.sin(x / 90 - t * .8 + i)
            tall = 250 + 70 * math.sin(x / 150 + t * .9 + i * 3)
            a = .30 + .16 * math.sin(x / 70 + t * 1.6 + i)
            _linear(c, foot - tall, foot, (0, col, 0), (.8, col, a), (1, col, 0))
            c.rectangle(x, foot - tall, 27, tall)
            c.fill()
    if look.get("sunless"):
        return
    x, y, r = orb[0] - cam * .03, orb[1], orb[2]
    _glow(c, x, y, r * 3.7, look["glow"], .55)
    d.circle(c, x, y, r)
    fill(c, look["orb"])
    c.save()
    d.circle(c, x, y, r)
    c.clip()
    d.circle(c, x - r * .38, y + r * .23, r * 1.08)
    fill(c, look["orb_dark"])
    if look["star"]:
        for dx, dy, q in ((-.33, -.25, .18), (.22, .28, .25), (.4, -.37, .11), (-.12, .52, .10)):
            d.circle(c, x + dx * r, y + dy * r, q * r)
            fill(c, d_mix(look["orb_dark"], look["glow"], .45))
    c.restore()
    for i, (x, y, w, a) in enumerate(((300, 230, 300, .5), (900, 150, 220, .4), (1700, 400, 340, .5), (620, 400, 260, .45))):
        x = (x - cam * .06 - t * (7 + 3 * i)) % (d.W + 600) - 300
        for dx, dy, ww in ((0, 0, w), (50, -24, w * .55), (-30, 22, w * .7)):
            d.rrect(c, x + dx - ww / 2, y + dy - 13, ww, 26, 13)
            fill(c, look["cloud"], a * .7)


def _ridge(c, y, seed, off, amp, cols, band):
    """A range of hills with stepped bands of colour under its crest; returns its height at x."""
    rnd = random.Random(seed)
    a, b, e = ((rnd.uniform(.6, 1.4), rnd.uniform(0, 6.3)) for _ in range(3))

    def crest(x):
        x += off
        return y + amp * (math.sin(x / 310 * a[0] + a[1]) + .5 * math.sin(x / 140 * b[0] + b[1])
                          + .18 * math.sin(x / 52 * e[0] + e[1]))
    for i, col in enumerate(cols):
        c.move_to(-10, d.H + 10)
        for x in range(-10, d.W + 20, 10):
            c.line_to(x, crest(x + i * 26) + i * band + (6 * math.sin((x + off) / 70 + i * 2) if i else 0))
        c.line_to(d.W + 10, d.H + 10)
        c.close_path()
        fill(c, col)
    return crest


def _pine(c, x, y, s, tones, t):
    dark, mid, lit = tones
    c.save()
    c.translate(x, y)
    c.rotate(.012 * math.sin(t * 1.4 + x * .01))
    c.scale(s, s)
    c.rectangle(-8, -40, 16, 44)
    fill(c, d_mix(dark, "#2a1140", .5))
    for i, w in enumerate((88, 70, 50)):
        y0, y1 = -28 - i * 62, -150 - i * 66
        c.move_to(-w, y0)
        c.curve_to(-w * .5, y0 - 20, -14, y1 + 30, 0, y1)
        c.curve_to(14, y1 + 30, w * .5, y0 - 20, w, y0)
        c.curve_to(w * .4, y0 + 16, -w * .4, y0 + 16, -w, y0)
        fill(c, mid)
        c.move_to(0, y1)
        c.curve_to(14, y1 + 30, w * .5, y0 - 20, w, y0)
        c.curve_to(w * .6, y0 + 10, w * .2, y0 + 12, w * .1, y0 + 11)
        c.curve_to(w * .3, y0 - 30, 6, y1 + 40, 0, y1)
        fill(c, lit)
        c.move_to(-w, y0)
        c.curve_to(-w * .4, y0 + 16, w * .1, y0 + 13, w * .1, y0 + 11)
        c.curve_to(-w * .2, y0 - 4, -w * .6, y0 - 8, -w, y0)
        fill(c, dark)
    c.restore()


def _bush(c, x, y, s, tones):
    for dx, r, col in ((-34, 34, 0), (30, 38, 0), (0, 48, 1), (18, 30, 2)):
        d.circle(c, x + dx * s, y - r * .55 * s, r * s)
        fill(c, tones[col])


def _repeat(cam, gap, speed=1.0, around=2):
    """(index, x) of things that repeat every `gap` pixels as the camera moves; an index always looks the same."""
    first = int(cam * speed // gap)
    for k in range(first - around, first + int(d.W / gap) + around + 1):
        yield k, k * gap - cam * speed


def _path(c, look, cam, y=905, pebbles=True):
    _ridge(c, y, 3, cam, 7, look["path"], 44)
    if pebbles:
        for k, x in _repeat(cam, 170):
            rnd = random.Random(k * 7 + 1)
            x += rnd.uniform(-50, 50)
            c.save()
            c.translate(x, rnd.uniform(985, 1050))
            c.scale(1, .42)
            d.circle(c, 0, 0, rnd.uniform(16, 38))
            c.restore()
            fill(c, look["path"][3], .7)


def _sparks(c, t, cam, look):
    """Fireflies at night, dust in the light by day, thin dry snow in the frozen world."""
    if look.get("snow"):
        for i in range(90):
            rnd = random.Random(i + 90)
            x = (rnd.uniform(0, d.W) - cam * rnd.uniform(.5, 1.2) + 40 * math.sin(t * .6 + i)) % d.W
            d.circle(c, x, (rnd.uniform(0, d.H) + t * rnd.uniform(45, 95)) % d.H, rnd.uniform(1.5, 5))
            fill(c, "#ffffff", rnd.uniform(.35, .9))
    if look.get("sunless"):                                                 # nothing flies in the dark
        return
    for i in range(22):
        rnd = random.Random(i + 50)
        x = (rnd.uniform(0, d.W) - cam * rnd.uniform(.5, 1.2) + 20 * math.sin(t + i)) % d.W
        y, a = rnd.uniform(600, 1000) + 14 * math.sin(t * 1.6 + i), .5 + .5 * math.sin(t * 3 + i * 2)
        if look["star"]:
            _glow(c, x, y, 20, "#fff0a8", .5 * a)
        d.circle(c, x, y, 2.6)
        fill(c, "#fff7cf", a * (1 if look["star"] else .5))


def _edges(c, look):
    """Darker corners pull the eye to the middle."""
    g = cairo.RadialGradient(d.W / 2, d.H * .48, 600, d.W / 2, d.H * .48, 1260)
    g.add_color_stop_rgba(0, *rgb(look["edge"]), 0)
    g.add_color_stop_rgba(1, *rgb(look["edge"]), .5 if look["star"] else .22)
    c.set_source(g)
    c.paint()


def _window_light(c, x, y, w, h, look, on=True):
    c.rectangle(x - 6, y - 6, w + 12, h + 12)
    fill(c, look["edge"], .75)
    c.rectangle(x, y, w, h)
    on = on and not look.get("out")
    fill(c, look["lit"] if on else d_mix(look["wall"][1], look["edge"], .45))
    if on:
        c.rectangle(x, y, w, h * .3)
        fill(c, "#ffffff", .35)


def _room(c, look, wall):
    """The back wall and floor of an indoor place, with a skirting board."""
    base, dark, lit = wall
    _linear(c, 0, 860, (0, dark, 1), (.6, base, 1), (1, lit, 1))
    c.paint()
    floor = d_mix("#8a4b3a", look["edge"], .15 + .35 * look["star"])
    c.rectangle(0, 850, d.W, 230)
    fill(c, floor)
    for i, y in enumerate((905, 965, 1030)):
        c.rectangle(0, y, d.W, 4)
        fill(c, d_mix(floor, "#000000", .25))
        for x in range((i * 170) % 340, d.W, 340):
            c.rectangle(x, y - 60, 4, 60)
            fill(c, d_mix(floor, "#000000", .18))
    c.rectangle(0, 836, d.W, 22)
    fill(c, d_mix(lit, "#ffffff", .3))


def _view(c, t, look, x, y, w, h):
    """A window with the outside world in it."""
    d.rrect(c, x - 18, y - 18, w + 36, h + 36, 10)
    fill(c, "#fff0d8")
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    c.translate(x, y)
    k = max(w / 1000, h / 760)
    c.scale(k, k)
    c.translate(-480, -60)
    _sky(c, t, look, orb=(900, 260, 80))
    _ridge(c, 640, 5, 200, 40, look["mid"], 40)
    crest = _ridge(c, 740, 9, 100, 26, look["near"], 34)
    for tx in (560, 1120, 1330):
        _pine(c, tx, crest(tx) + 20, .9, look["tree"], t)
    c.restore()
    if look.get("snow"):                                                    # frost grows in from the corners
        for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            for k, a in ((.62, .28), (.42, .4), (.24, .6)):
                c.move_to(cx, cy)
                c.line_to(cx + sx * w * k, cy)
                c.curve_to(cx + sx * w * k * .4, cy + sy * h * k * .12, cx + sx * w * k * .12, cy + sy * h * k * .4, cx, cy + sy * h * k)
                c.close_path()
                fill(c, "#e6f4ff", a)
    for bx, by, bw, bh in ((x + w / 2 - 6, y, 12, h), (x, y + h / 2 - 6, w, 12)):
        c.rectangle(bx, by, bw, bh)
        fill(c, "#fff0d8")
    c.rectangle(x - 34, y + h + 14, w + 68, 20)
    fill(c, "#f2cfa0")


def _plant(c, x, y, s, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for i, a in enumerate((-.8, -.4, 0, .42, .82)):
        c.save()
        c.translate(0, -70)
        c.rotate(a + .03 * math.sin(t * 1.3 + i))
        blob(c, [(-16, 0), (-34, -80), (0, -170), (34, -80), (16, 0)])
        fill(c, ("#1f6b5a", "#2f8f6a", "#49b98a")[i % 3])
        c.restore()
    solid(c, [(-48, -84), (48, -84), (40, 6), (-40, 6)], ("#e4572e", "#e4572e", "#ff9558"), [(-90, 0)], [(20, -40)])
    c.restore()


# ------------------------------------------------------------------ places: draw(c, t, look, cam)
def countryside(c, t, look, cam):
    _sky(c, t, look, cam)
    _ridge(c, 600, 1, cam * .08, 46, look["far"], 42)
    _ridge(c, 690, 5, cam * .18, 40, look["mid"], 40)
    _linear(c, 600, 820, (0, look["haze"], 0), (1, look["haze"], .3))
    c.rectangle(0, 600, d.W, 220)
    c.fill()
    crest = _ridge(c, 770, 9, cam * .40, 28, look["near"], 34)
    for k, x in _repeat(cam, 290, .40):
        rnd = random.Random(k)
        x += rnd.uniform(-60, 60)
        _pine(c, x, crest(x) + 26, rnd.uniform(.75, 1.15), look["tree"], t)
    _path(c, look, cam)
    for k, x in _repeat(cam, 380):
        rnd = random.Random(k * 11 + 2)
        _bush(c, x + rnd.uniform(-90, 90), 925, rnd.uniform(.6, .95), look["tree"])


def street(c, t, look, cam):
    _sky(c, t, look, cam)
    for speed, gap, tones, base in ((.12, 150, look["far"], 760), (.26, 190, look["mid"], 820)):
        for k, x in _repeat(cam, gap, speed):
            rnd = random.Random(k * 31 + gap)
            h, w = rnd.uniform(190, 430), gap * rnd.uniform(.72, .98)
            _box(c, x, base - h, w, h + 200, (tones[0], tones[2], d_mix(tones[0], "#ffffff", .15)))
            for wy in range(int(base - h) + 26, base - 30, 46):
                for wx in range(3):
                    if rnd.random() < .45:
                        c.rectangle(x + 20 + wx * w * .27, wy, w * .14, 20)
                        fill(c, look["lit"], .75 if look["star"] else .5)
    fronts = (("#e4572e", "#b23a48", "#ff8a5c"), ("#2f8f8a", "#1f6b70", "#5fc9b0"), ("#f2a93b", "#d47a2c", "#ffd27a"),
              ("#7a4fb0", "#573285", "#a57ad6"))
    dim = .30 * look["star"]
    for k, x in _repeat(cam, 430):
        rnd = random.Random(k * 17 + 3)
        tones = tuple(d_mix(v, look["sky"][0], dim) for v in fronts[k % 4])
        h = rnd.uniform(400, 520)
        _box(c, x, 900 - h, 400, h, tones, .22)
        c.rectangle(x - 12, 900 - h - 22, 424, 34)
        fill(c, d_mix(tones[1], "#000000", .2))
        if look.get("snow"):
            blob(c, [(x - 16, 900 - h - 14), (x - 10, 900 - h - 54), (x + 120, 900 - h - 44), (x + 260, 900 - h - 62), (x + 412, 900 - h - 46),
                     (x + 418, 900 - h - 12), (x + 200, 900 - h - 16)])
            fill(c, "#f2f7ff")
        for j in range(3):
            _window_light(c, x + 42 + j * 118, 900 - h + 62, 70, 92, look, rnd.random() < .7)
        for j in range(8):                                                 # striped awning over the shop window
            c.rectangle(x + 34 + j * 26, 668, 26, 46)
            fill(c, "#fff0d8" if j % 2 else tones[1])
        _window_light(c, x + 40, 720, 196, 130, look)
        d.rrect(c, x + 276, 700, 84, 200, 10)
        fill(c, d_mix(tones[1], "#000000", .3))
        d.circle(c, x + 345, 806, 6)
        fill(c, "#ffd27a")
    c.rectangle(0, 896, d.W, 190)
    fill(c, look["path"][1])
    c.rectangle(0, 896, d.W, 14)
    fill(c, d_mix(look["path"][0], "#ffffff", .25))
    c.rectangle(0, 1000, d.W, 90)
    fill(c, look["path"][3])
    for k, x in _repeat(cam, 300):
        c.rectangle(x, 1034, 150, 12)
        fill(c, "#ffe9c4", .7)
    for k, x in _repeat(cam, 860):
        x += 415
        limb(c, [(x, 960), (x, 520)], 14, look["edge"])
        limb(c, [(x, 520), (x + 60, 500)], 10, look["edge"])
        d.rrect(c, x + 34, 496, 64, 26, 10)
        fill(c, look["edge"])
        if look["star"] and not look.get("out"):
            _glow(c, x + 66, 530, 210, "#ffd98a", .5)
        d.rrect(c, x + 42, 518, 48, 14, 7)
        fill(c, "#5a5f86" if look.get("out") else "#fff3b8")


def _candlelight(c, t):
    """A room in a power cut: dark in the corners, with a warm, flickering light in the middle."""
    c.rectangle(0, 0, d.W, d.H)
    fill(c, "#060a24", .42)
    _glow(c, 960, 800, 760, "#ff9d4a", .42 + .04 * math.sin(t * 7) * math.sin(t * 2.3))


def home(c, t, look, cam):
    _room(c, look, look["wall"])
    _view(c, t, look, 210, 210, 430, 340)
    d.rrect(c, 1230, 210, 250, 190, 8)
    fill(c, "#7a4e35")
    c.save()
    c.rectangle(1246, 226, 218, 158)
    c.clip()
    c.rectangle(1246, 226, 218, 158)
    fill(c, "#ffd27a")
    blob(c, [(1220, 400), (1270, 300), (1340, 350), (1410, 280), (1500, 400)])
    fill(c, "#2f8f8a")
    d.circle(c, 1420, 266, 20)
    fill(c, "#e4572e")
    c.restore()
    c.save()                                                                # rug
    c.translate(960, 985)
    c.scale(1, .13)
    d.circle(c, 0, 0, 660)
    c.restore()
    fill(c, "#a5325f")
    c.save()
    c.translate(960, 985)
    c.scale(1, .13)
    d.circle(c, 0, 0, 560)
    c.restore()
    fill(c, "#f2a93b", .55)
    tones = ("#2f6f8f", "#23536f", "#5aa3c0")                               # sofa
    solid(c, [(790, 640), (1170, 640), (1190, 860), (770, 860)], tones, [(800, 700)], [(1120, 700)])
    for x in (740, 1130):
        _box(c, x, 720, 90, 170, tones, .3, 34)
    _box(c, 815, 770, 330, 100, (tones[2], tones[0], "#8fd0e0"), .3, 22)
    limb(c, [(1650, 880), (1650, 470)], 12, "#4a2a45")                      # lamp
    c.save()
    c.translate(1650, 884)
    c.scale(1, .25)
    d.circle(c, 0, 0, 62)
    c.restore()
    fill(c, "#4a2a45")
    out = look.get("out")
    if not out:
        _glow(c, 1650, 450, 430, "#ffd98a", .30 + .35 * look["star"])
    d.poly(c, [(1590, 380), (1710, 380), (1750, 500), (1550, 500)])
    fill(c, "#6f6a92" if out else "#ffe9a8")
    d.poly(c, [(1680, 380), (1710, 380), (1750, 500), (1700, 500)])
    fill(c, "#575279" if out else "#ffc75f")
    _plant(c, 110, 900, 1.25, t)
    if out:
        _candlelight(c, t)


def shop(c, t, look, cam):
    _room(c, look, tuple(d_mix(a, b, .35) for a, b in zip(look["wall"], ("#2f8f8a", "#1f6b70", "#8fe0c0"))))
    goods = ("#e4572e", "#ffd27a", "#3f7be0", "#5fd6a8", "#e0608a", "#fff0d8", "#7a4fb0")
    for row, y in enumerate((330, 500, 670)):
        rnd = random.Random(row + 4)
        x = 120
        while x < d.W - 170:
            w, h = rnd.uniform(38, 74), rnd.uniform(58, 118)
            col = rnd.choice(goods)
            if rnd.random() < .35:
                d.rrect(c, x + w * .3, y - h - 14, w * .4, 30, 6)
                fill(c, d_mix(col, "#000000", .25))
            _box(c, x, y - h, w, h, (col, d_mix(col, "#2a0f3d", .3), d_mix(col, "#ffffff", .4)), .3, 9)
            x += w + rnd.uniform(8, 30)
        c.rectangle(80, y, d.W - 160, 18)
        fill(c, "#8a4b3a")
        c.rectangle(80, y + 18, d.W - 160, 10)
        fill(c, "#000000", .2)
    for x in range(200, d.W, 380):                                          # lamps
        limb(c, [(x, 0), (x, 90)], 5, look["edge"])
        _glow(c, x, 130, 250, "#ffe9a8", .22 + .25 * look["star"])
        blob(c, [(x - 52, 128), (x - 26, 78), (x + 26, 78), (x + 52, 128)])
        fill(c, "#e4572e")
        d.circle(c, x, 122, 14)
        fill(c, "#fff3b8")


def shop_counter(c):
    """Stands in front of the people behind it, so it is drawn after them."""
    _box(c, 1130, 760, 640, 230, ("#c9553f", "#9c3a52", "#ff8a5c"), .2, 12)
    d.rrect(c, 1100, 738, 700, 34, 12)
    fill(c, "#fff0d8")
    _box(c, 1570, 640, 130, 100, ("#4a2482", "#35186a", "#7a4fb0"), .3, 12)
    d.rrect(c, 1588, 656, 74, 34, 6)
    fill(c, "#8fe0c0")


def office(c, t, look, cam):
    _room(c, look, tuple(d_mix(a, b, .4) for a, b in zip(look["wall"], ("#6f8fd6", "#4f68b0", "#b8ccff"))))
    x, y, w, h = 180, 170, 1080, 410
    c.rectangle(x - 16, y - 16, w + 32, h + 32)
    fill(c, "#e9f0ff")
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    _sky(c, t, look, orb=(1040, 290, 70))
    for gap, tones, base, seed in ((90, look["far"], 520, 3), (130, look["mid"], 600, 8)):
        rnd = random.Random(seed)
        for bx in range(x - 20, x + w, gap):
            bh = rnd.uniform(90, 300)
            _box(c, bx, base - bh, gap * .86, bh + 60, (tones[0], tones[2], d_mix(tones[0], "#ffffff", .2)))
            for wy in range(int(base - bh) + 16, base, 30):
                if rnd.random() < .6:
                    c.rectangle(bx + 14, wy, gap * .4, 11)
                    fill(c, look["lit"], .7)
    c.restore()
    for i in range(1, 4):
        c.rectangle(x + w * i / 4 - 5, y, 10, h)
        fill(c, "#e9f0ff")
    d.circle(c, 1500, 290, 78)
    fill(c, "#fff0d8")
    d.circle(c, 1500, 290, 72)
    d.stroke(c, rgb("#4a2482"), 12)
    for a, ln in ((t * .1, 50), (t * .1 / 12 + 2, 34)):
        limb(c, [(1500, 290), (1500 + ln * math.sin(a), 290 - ln * math.cos(a))], 7, "#4a2482")
    _plant(c, 1800, 900, 1.35, t)
    d.rrect(c, 700, 712, 520, 26, 8)                                       # desk with a laptop
    fill(c, "#f2b277")
    for lx in (726, 1176):
        c.rectangle(lx, 738, 18, 150)
        fill(c, "#8a4b3a")
    d.rrect(c, 868, 588, 190, 124, 10)
    fill(c, "#2a1a55")
    d.rrect(c, 878, 598, 170, 102, 5)
    fill(c, "#8fd3f2")
    for i in range(3):
        c.rectangle(894, 616 + i * 24, (120, 90, 134)[i], 10)
        fill(c, "#ffffff", .85)


def _sea(c, t, look, cam):
    sea = {0: ("#2f9fc9", "#2585b8", "#1c6ca3", "#155688"), .7: ("#c4508f", "#7a3a9a", "#4a2c8f", "#2f2378"),
           1: ("#24458f", "#1c377a", "#152a65", "#0f1f52")}[look["star"]]
    if look.get("snow"):                                                    # the sea is ice
        sea = ("#c9dafc", "#b4c8f2", "#9db3e4", "#869dd4")
    still = .12 if look.get("snow") else 1
    for i, col in enumerate(sea):
        y = 560 + i * 80
        c.move_to(-10, d.H)
        for x in range(-10, d.W + 20, 12):
            c.line_to(x, y + (5 + 3 * i) * math.sin((x + cam * (.2 + .15 * i)) / (70 + 22 * i) + t * still * (1.1 + .25 * i) + i * 2))
        c.line_to(d.W + 10, d.H)
        c.close_path()
        fill(c, col)
    for i in range(0 if look.get("sunless") else 16):                       # light on the water
        rnd = random.Random(i)
        w = rnd.uniform(40, 150)
        d.rrect(c, 945 + rnd.uniform(-90, 90) - w / 2 + 10 * math.sin(t * 2 + i), 585 + i * 17, w, 7, 3)
        fill(c, look["orb"], .35 + .3 * math.sin(t * 2.5 + i))


def shore(c, t, look, cam):
    """An empty beach, long before there were piers and boats."""
    _sky(c, t, look, cam, orb=(985, 300, 120))
    _sea(c, t, look, cam)
    sand = _dry(look)[1]
    for lift, col in ((0, d_mix("#ffffff", look["sky"][1], .10 + .5 * look["star"])), (16, d_mix(sand[2], look["sky"][0], .25)), (34, sand[0])):
        c.move_to(-10, d.H)
        for x in range(-10, d.W + 20, 12):                                  # waves run up the sand
            c.line_to(x, 838 + lift + 9 * math.sin(x / 150 + cam * .004) + (10 - lift * .2) * math.sin(t * .9 + x / 420))
        c.line_to(d.W + 10, d.H)
        c.close_path()
        fill(c, col)
    for k, x in _repeat(cam, 130):                                          # shells and stones
        rnd = random.Random(k * 7)
        sx, sy, w = x + rnd.uniform(-50, 50), rnd.uniform(960, 1060), rnd.uniform(8, 24)
        blob(c, [(sx - w, sy - 7), (sx + w, sy - 7), (sx + w, sy + 7), (sx - w, sy + 7)])
        fill(c, sand[2] if k % 3 else "#fff0d8", .8)


def ocean(c, t, look, cam):
    _sky(c, t, look, cam, orb=(985, 300, 120))
    _sea(c, t, look, cam)
    c.save()                                                                # a sailing boat far out
    c.translate(470 - cam * .1, 596 + 5 * math.sin(t * 1.2))
    c.rotate(.03 * math.sin(t * 1.2 + 1))
    d.poly(c, [(-6, -20), (-6, -170), (-96, -20)])
    fill(c, "#ffe9c4")
    d.poly(c, [(6, -20), (6, -150), (76, -20)])
    fill(c, "#ffb489")
    blob(c, [(-120, -14), (110, -14), (70, 34), (-80, 34)])
    fill(c, "#8a2f4d")
    c.restore()
    c.rectangle(0, 892, d.W, 200)                                           # the pier
    fill(c, d_mix("#a8623f", look["sky"][0], .35 * look["star"]))
    c.rectangle(0, 892, d.W, 14)
    fill(c, d_mix("#e39a62", look["sky"][1], .25 * look["star"]))
    for k, x in _repeat(cam, 120):
        c.rectangle(x, 906, 5, 180)
        fill(c, "#2a0f3d", .35)
    for k, x in _repeat(cam, 480):
        _box(c, x + 60, 800, 40, 130, ("#7a4236", "#572c34", "#b0684a"), .3, 8)


def seabed(c, t, look, cam):
    deep = {0: ("#1f8fc0", "#12629a", "#0b3f74"), .7: ("#3b4fb0", "#2a2f86", "#1a1a5c"),
            1: ("#14306a", "#0d2050", "#081338")}[look["star"]]
    _linear(c, 0, d.H, (0, deep[0], 1), (.5, deep[1], 1), (1, deep[2], 1))
    c.paint()
    if look.get("sunless"):
        c.rectangle(0, 0, d.W, d.H)
        fill(c, "#01030f", .85)
    for i in range(0 if look.get("sunless") else 5):                        # rays from the surface
        x = 160 + i * 380 + 50 * math.sin(t * .4 + i)
        d.poly(c, [(x, -10), (x + 110, -10), (x - 130, 900), (x - 380, 900)])
        fill(c, "#bff0ff", .05 + .02 * math.sin(t * .8 + i))
    _ridge(c, 760, 4, cam * .2, 50, tuple(d_mix(deep[1], v, .3) for v in ("#5a7fd0", "#4a5fb0", "#3a4a90")), 40)
    _ridge(c, 890, 6, cam, 12, tuple(d_mix(v, deep[2], .25 + .3 * look["star"])
                                     for v in ("#e0a86a", "#c98a5a", "#a86c52", "#84504a")), 46)
    if look.get("sunless"):                                                 # a garden of tube worms around hot springs
        from .things import worms                                           # things.py draws with this module's helpers
        for q, x in _repeat(cam, 560):
            c.save()
            c.translate(x + 280, 800 + 40 * (q % 2))
            c.scale(1.05 - .3 * (q % 2), 1.05 - .3 * (q % 2))
            worms(c, t + q)
            c.restore()
        for i in range(18):
            rnd = random.Random(i + 80)
            d.circle(c, rnd.uniform(0, d.W), (rnd.uniform(0, d.H) - t * rnd.uniform(30, 70)) % d.H, rnd.uniform(3, 9))
            d.stroke(c, rgb("#bff0ff"), 2.5, .35)
        return
    corals = (("#ff6f61", "#ffa07a"), ("#e0608a", "#ff9fc0"), ("#ffb03a", "#ffd77a"))
    for k, x in _repeat(cam, 310):
        rnd = random.Random(k * 5 + 1)
        x, (base, lit) = x + rnd.uniform(-80, 80), rnd.choice(corals)
        for j in range(5):
            a = (j - 2) * .34 + .05 * math.sin(t * 1.4 + j + k)
            ln = rnd.uniform(70, 150)
            tip = (x + ln * math.sin(a), 910 - ln * math.cos(a))
            limb(c, [(x, 930), tip], 22, base)
            d.circle(c, *tip, 13)
            fill(c, lit)
    pts = [(x, 962 + 16 * math.sin((x + cam) / 190)) for x in range(-20, d.W + 40, 20)]    # the cable
    limb(c, [(x, y + 14) for x, y in pts], 30, "#081338")
    limb(c, pts, 30, "#2a1a55")
    limb(c, [(x, y - 8) for x, y in pts], 7, "#8f7fe0")
    for i in range(4):                                                      # messages running through it
        x = (t * 520 + i * 560) % (d.W + 240) - 120
        y = 962 + 16 * math.sin((x + cam) / 190)
        _glow(c, x, y, 70, "#7ff5ff", .8)
        d.circle(c, x, y, 9)
        fill(c, "#ffffff")
    for i in range(9):                       # fish
        rnd = random.Random(i + 20)
        way = 1 if i % 2 else -1
        x = (rnd.uniform(0, d.W + 400) + way * t * rnd.uniform(40, 95) - cam * .4) % (d.W + 400) - 200
        base, lit = rnd.choice(corals)
        c.save()
        c.translate(x, rnd.uniform(180, 720) + 14 * math.sin(t * 1.5 + i))
        s = rnd.uniform(.6, 1.2)
        c.scale(way * s, s)
        wag = 8 * math.sin(t * 9 + i)
        d.poly(c, [(-34, 0), (-66, -24 + wag), (-66, 24 + wag)])
        fill(c, base)
        solid(c, [(-46, 0), (-10, -34), (46, -16), (52, 6), (-6, 32)], (base, base, lit), [(-90, 0)], [(6, 0)])
        d.circle(c, 28, -6, 5)
        fill(c, "#1f0c30")
        c.restore()
    for i in range(18):
        rnd = random.Random(i + 80)
        d.circle(c, rnd.uniform(0, d.W) + 10 * math.sin(t * 2 + i), (rnd.uniform(0, 900) - t * rnd.uniform(40, 90)) % 900,
                 rnd.uniform(4, 13))
        d.stroke(c, rgb("#d8fbff"), 2.5, .55)


def space(c, t, look, cam):
    sky = {0: ("#1b2a6e", "#31419a", "#4f62c0"), .7: ("#1a0b45", "#46207f", "#9c3a8f"),
           1: ("#05061c", "#0d1140", "#1d2468")}[look["star"]]
    _linear(c, 0, 900, (0, sky[0], 1), (.6, sky[1], 1), (1, sky[2], 1))
    c.paint()
    for x, y, r, col in ((500, 300, 560, "#e0608a"), (1300, 520, 620, "#3f7be0")):
        _glow(c, x, y, r, col, .28)
    rnd = random.Random(12)
    for i in range(190):
        x, y, r = (rnd.uniform(0, d.W) - cam * .02) % d.W, rnd.uniform(0, 860), rnd.uniform(.8, 3.4)
        d.circle(c, x, y, r)
        fill(c, "#ffffff", .45 + .45 * math.sin(t * rnd.uniform(1, 3) + i))
    x, y, r = 1390, 330, 190                                                # the Earth
    _glow(c, x, y, r * 2, "#7fc4ff", .5)
    c.save()
    d.circle(c, x, y, r)
    c.clip()
    c.rectangle(x - r, y - r, 2 * r, 2 * r)
    fill(c, "#2f7fe0")
    turn = t * 9
    for dx, dy, s in ((-150, -70, 1.1), (60, 30, 1.3), (260, -90, 1), (-320, 60, 1.2)):
        X = x + (dx + turn + 420) % 840 - 420
        blob(c, [(X - 70 * s, y + dy - 20), (X - 10, y + dy - 66 * s), (X + 74 * s, y + dy - 24), (X + 40, y + dy + 60 * s),
                 (X - 40 * s, y + dy + 40)])
        fill(c, "#4cc07f")
    for dy, w in ((-96, 150), (20, 210), (104, 130)):
        d.rrect(c, x - 60 - w / 2 + turn * .6, y + dy, w, 20, 10)
        fill(c, "#ffffff", .75)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.arc_negative(x - 70, y - 40, r * 1.12, 2 * math.pi, 0)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    fill(c, "#0b1340", .5)
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.restore()
    grey = tuple(d_mix(v, sky[1], .25) for v in ("#c9c6e6", "#a9a5d0", "#8a86b8", "#6b679c"))
    _ridge(c, 790, 14, cam * .3, 34, grey[1:], 36)
    _ridge(c, 896, 3, cam, 8, grey, 44)
    for k, x in _repeat(cam, 330):
        rnd = random.Random(k * 3 + 9)
        r = rnd.uniform(40, 95)
        c.save()
        c.translate(x + rnd.uniform(-80, 80), rnd.uniform(985, 1050))
        c.scale(1, .3)
        d.circle(c, 0, 0, r)
        fill(c, grey[3])
        d.circle(c, 0, 10, r * .82)
        fill(c, grey[2])
        c.restore()


def bedroom(c, t, look, cam):
    _room(c, look, tuple(d_mix(a, b, .45) for a, b in zip(look["wall"], ("#4a5fb8", "#33408c", "#8f9fe8"))))
    _view(c, t, look, 170, 190, 400, 330)
    for x, way in ((118, 1), (622, -1)):                                    # curtains
        solid(c, [(x - 52, 130), (x + 52, 130), (x + 40 - 20 * way, 420), (x + 56, 640), (x - 56, 640), (x - 40 - 20 * way, 420)],
              ("#c8365a", "#8f2650", "#f0607a"), [(x - 24, 200)], [(x + 30, 200)])
    d.rrect(c, 60, 116, 620, 20, 10)
    fill(c, "#fff0d8")
    d.circle(c, 1230, 330, 74)                                               # clock
    fill(c, "#fff0d8")
    d.circle(c, 1230, 330, 70)
    d.stroke(c, rgb("#2a1a55"), 11)
    for a, ln in ((t * .5, 50), (t * .5 / 12 + 5.8, 33)):
        limb(c, [(1230, 330), (1230 + ln * math.sin(a), 330 - ln * math.cos(a))], 7, "#2a1a55")
    wood = ("#8a4b3a", "#5f2f3a", "#b56a4a")
    _box(c, 1560, 520, 44, 372, wood, .3, 14)                               # bed, its head on the right
    _box(c, 830, 690, 36, 202, wood, .3, 12)
    _box(c, 850, 800, 730, 58, wood, .2)
    _box(c, 860, 728, 704, 82, ("#fff0d8", "#d9c3cf", "#ffffff"), .15, 20)
    solid(c, [(1380, 650), (1550, 640), (1568, 740), (1376, 744)], ("#ffffff", "#cfd3f0", "#ffffff"), [(1395, 660)], [(1700, 660)])
    solid(c, [(852, 716), (1100, 690), (1376, 706), (1400, 820), (1360, 846), (860, 846)], ("#3f7be0", "#2c50b0", "#7fb4ff"),
          [(890, 720)], [(1330, 700), (1350, 850)])
    _box(c, 1660, 740, 170, 152, wood, .3, 10)                              # bedside table with a lamp
    d.circle(c, 1745, 812, 9)
    fill(c, "#ffd27a")
    limb(c, [(1745, 740), (1745, 660)], 12, "#fff0d8")
    out = look.get("out")
    if not out:
        _glow(c, 1745, 620, 380, "#ffd98a", .24 + .34 * look["star"])
    d.poly(c, [(1705, 560), (1785, 560), (1815, 668), (1675, 668)])
    fill(c, "#6f6a92" if out else "#ffe9a8")
    d.poly(c, [(1765, 560), (1785, 560), (1815, 668), (1782, 668)])
    fill(c, "#575279" if out else "#ffc75f")
    if out:
        _candlelight(c, t)


def lab(c, t, look, cam):
    _room(c, look, tuple(d_mix(a, b, .55) for a, b in zip(look["wall"], ("#4fa8b0", "#2f7a8c", "#a8e8e0"))))
    d.rrect(c, 150, 180, 640, 380, 24)                                      # monitor with brain waves
    fill(c, "#e9f0ff")
    d.rrect(c, 172, 202, 596, 336, 12)
    fill(c, "#12204a")
    for row, (col, quick, tall) in enumerate((("#5fd6a8", 34, 30), ("#ffd27a", 15, 44), ("#ff7a8a", 60, 20))):
        y = 270 + row * 100
        for i in range(0, 561, 4):
            x = 190 + i
            v = math.sin((i + t * 90) / quick) * (.55 + .45 * math.sin((i + t * 90) / 97 + row))
            (c.move_to if i == 0 else c.line_to)(x, y + tall * v)
        d.stroke(c, rgb(col), 6)
    limb(c, [(470, 560), (470, 650)], 22, "#c3cbe8")
    d.rrect(c, 1010, 210, 330, 250, 10)                                     # a board with the head of a sleeper
    fill(c, "#fff0d8")
    d.rrect(c, 1150, 390, 50, 70, 8)
    fill(c, "#d17c66")
    for x in (1108, 1242):
        d.circle(c, x, 342, 15)
        fill(c, "#d17c66")
    d.rrect(c, 1110, 240, 130, 176, 62)
    fill(c, "#f2a57c")
    for x in (1146, 1204):                                                  # eyes closed
        c.move_to(x - 15, 338)
        c.curve_to(x - 8, 350, x + 8, 350, x + 15, 338)
        d.stroke(c, rgb("#6b1f3a"), 5)
    c.move_to(1160, 384)
    c.curve_to(1168, 391, 1182, 391, 1190, 384)
    d.stroke(c, rgb("#6b1f3a"), 5)
    for i, (x, y) in enumerate(((1128, 290), (1156, 262), (1194, 262), (1222, 290))):      # sensors and their wires
        c.move_to(x, y)
        c.curve_to(x, y - 30, 1280, 230, 1318, 250 + i * 18)
        d.stroke(c, rgb("#7f9be0"), 3)
        d.circle(c, x, y, 9 + 2 * math.sin(t * 3 + i))
        fill(c, ("#ff5a6e", "#ffc63d", "#1b8f7a")[i % 3])
    for y in (340, 520):                                                    # shelves of bottles
        c.rectangle(1450, y, 380, 16)
        fill(c, "#e9f0ff")
        for i in range(5):
            col, h = ("#5fd6a8", "#ff7a8a", "#ffd27a", "#7fb4ff", "#c79bff")[(i + y // 180) % 5], (70, 100, 84, 60, 92)[(i + y) % 5]
            d.rrect(c, 1470 + i * 72, y - h, 48, h, 12)
            fill(c, "#ffffff", .75)
            d.rrect(c, 1470 + i * 72, y - h * .6, 48, h * .6, 12)
            fill(c, col)
    _box(c, 130, 650, 700, 40, ("#ffffff", "#c3cbe8", "#ffffff"), .2, 8)    # bench
    for x in (160, 780):
        c.rectangle(x, 690, 20, 200)
        fill(c, "#8f9bc8")
    solid(c, [(1130, 740), (1700, 740), (1712, 806), (1120, 806)], ("#ffffff", "#c3cbe8", "#ffffff"), [(1140, 740)], [(1690, 740)])
    _box(c, 1130, 790, 570, 34, ("#7f9be0", "#5a74bc", "#a8c0ff"), .2, 8)   # a couch for the sleeper
    solid(c, [(1580, 690), (1690, 690), (1700, 750), (1570, 752)], ("#cfe0ff", "#a8b8ea", "#ffffff"), [(1590, 700)], [(1690, 700)])
    for x in (1160, 1650):
        c.rectangle(x, 822, 18, 70)
        fill(c, "#8f9bc8")


def studio(c, t, look, cam):
    """A radio studio with glass walls in the middle of a big city."""
    _sky(c, t, look, orb=(1560, 230, 70))
    for gap, tones, base, seed, tall in ((150, look["far"], 760, 4, 480), (230, look["mid"], 800, 11, 560)):
        rnd = random.Random(seed)
        for x in range(-40, d.W, gap):
            h = rnd.uniform(.5, 1) * tall
            _box(c, x, base - h, gap * .9, h + 100, (tones[0], tones[2], d_mix(tones[0], "#ffffff", .2)))
            for wy in range(int(base - h) + 22, base, 42):
                for wx in range(int(x + 18), int(x + gap * .9 - 30), 44):
                    if rnd.random() < .5:
                        c.rectangle(wx, wy, 22, 20)
                        fill(c, look["lit"], .75)
    for i, (x, y, w, h, col) in enumerate(((190, 280, 200, 120, "#ff4f7a"), (462, 430, 140, 165, "#ffd45c"), (1330, 270, 230, 110, "#4fd8ff"),
                                           (1620, 440, 190, 130, "#ff8a3d"))):      # bright signs, with shapes and no brands
        on = .72 + .28 * math.sin(t * (2 + i) + i * 2)
        _glow(c, x + w / 2, y + h / 2, w * 1.3, col, .45 * on)
        d.rrect(c, x, y, w, h, 12)
        fill(c, "#1a0b3a")
        d.rrect(c, x + 9, y + 9, w - 18, h - 18, 8)
        fill(c, col, on)
        r, mx, my = min(w, h) * .3, x + w / 2, y + h / 2
        if i % 2:
            d.circle(c, mx, my, r * .85)
        else:
            d.poly(c, [(mx + r * (1, .45)[k % 2] * math.sin(k * math.pi / 5), my - r * (1, .45)[k % 2] * math.cos(k * math.pi / 5))
                       for k in range(10)])
        fill(c, "#ffffff", .9)
    c.rectangle(0, 0, d.W, 850)                                             # the glass
    fill(c, "#bfe9ff", .10)
    for x in (150, 830, 1400):
        d.poly(c, [(x, 80), (x + 110, 80), (x - 190, 850), (x - 300, 850)])
        fill(c, "#ffffff", .10)
    for x in (0, 630, 1270, 1894):
        c.rectangle(x, 60, 26, 800)
        fill(c, "#2a1a55")
        c.rectangle(x, 60, 7, 800)
        fill(c, "#6a55b0")
    c.rectangle(0, 0, d.W, 78)
    fill(c, "#2a1a55")
    c.rectangle(0, 850, d.W, 230)
    fill(c, "#4a2838")
    for y in (850, 920, 1000):
        c.rectangle(0, y, d.W, 6)
        fill(c, "#2f1830")
    _glow(c, 960, 130, 260, "#ff4a55", .35 + .15 * math.sin(t * 3))
    d.rrect(c, 820, 86, 280, 88, 14)
    fill(c, "#ff3b4a")
    d.text(c, "ON AIR", 960, 130, 52, col=rgb("#ffffff"))
    _box(c, 760, 716, 420, 30, ("#b56a4a", "#8a4b3a", "#e0906a"), .2, 8)    # desk, record player and microphone
    for x in (790, 1130):
        c.rectangle(x, 746, 20, 144)
        fill(c, "#5f2f3a")
    _box(c, 960, 676, 200, 40, ("#e4572e", "#b23a48", "#ff9558"), .3, 8)
    c.save()
    c.translate(1050, 672)
    c.scale(1, .22)
    d.circle(c, 0, 0, 82)
    fill(c, "#1a0f33")
    c.rotate(t * 3)
    c.rectangle(20, -5, 50, 10)
    fill(c, "#6a55b0")
    d.circle(c, 0, 0, 24)
    fill(c, "#ffd27a")
    c.restore()
    limb(c, [(820, 716), (820, 620), (866, 584)], 10, "#1a0f33")
    d.rrect(c, 852, 530, 46, 76, 23)
    fill(c, "#c3bfdc")
    c.rectangle(852, 572, 46, 8)
    fill(c, "#ffc63d")


def _snow(look):
    return tuple(d_mix(white, tint, .16 + .34 * look["star"]) for white, tint in
                 zip(("#ffffff", "#e6f1fb", "#c9dff2", "#a9c6e4"), (look["haze"], look["mid"][0], look["mid"][1], look["mid"][2])))


def _penguin(c, x, y, s, t):
    """A chinstrap penguin that keeps nodding off."""
    nap = max(0, math.sin(t * .9)) ** .5
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for fx in (-20, 14):
        d.rrect(c, fx - 12, -10, 34, 12, 6)
        fill(c, "#ff8f5a")
    solid(c, [(-40, -150), (36, -150), (58, -70), (44, 0), (-44, 0), (-58, -70)], ("#1c1a3e", "#110f2a", "#3a3a78"), [(-30, -120)], [(44, -120)])
    blob(c, [(0, -128), (34, -120), (46, -60), (34, -6), (-10, -6), (-14, -70)])
    fill(c, "#ffffff")
    c.translate(4, -146 + 9 * nap)
    c.rotate(.28 * nap)
    d.circle(c, 0, -20, 36)
    fill(c, "#1c1a3e")
    d.circle(c, 9, -13, 26)
    fill(c, "#ffffff")
    c.move_to(-16, -4)
    c.curve_to(-4, 14, 20, 14, 33, -2)
    d.stroke(c, rgb("#1c1a3e"), 4)
    d.poly(c, [(30, -24), (58, -13), (30, -8)])
    fill(c, "#2a2550")
    if nap > .45:
        c.move_to(9, -20)
        c.curve_to(13, -15, 19, -15, 23, -20)
        d.stroke(c, rgb("#1c1a3e"), 4)
    else:
        d.circle(c, 16, -21, 5)
        fill(c, "#1c1a3e")
    c.restore()


def ice(c, t, look, cam):
    """The snow of Antarctica, with its penguins."""
    snow = _snow(look)
    _sky(c, t, look, cam)
    _ridge(c, 560, 21, cam * .12, 70, (snow[1], snow[2], snow[3]), 46)
    c.rectangle(0, 690, d.W, 200)
    fill(c, d_mix(look["sky"][1], "#2f8fc0", .5))
    for i in range(16):
        rnd = random.Random(i + 31)
        d.rrect(c, (rnd.uniform(0, d.W) - cam * .3 + 14 * math.sin(t + i)) % (d.W + 200) - 100, rnd.uniform(706, 800), rnd.uniform(60, 170), 6, 3)
        fill(c, "#ffffff", .35)
    for k, x in _repeat(cam, 760, .4):                                      # icebergs
        rnd = random.Random(k * 5 + 2)
        s, y = rnd.uniform(.7, 1.2), 756 + 5 * math.sin(t * .8 + k)
        d.poly(c, [(x - 150 * s, y), (x - 96 * s, y - 110 * s), (x - 20 * s, y - 80 * s), (x + 44 * s, y - 170 * s), (x + 150 * s, y)])
        fill(c, snow[0])
        d.poly(c, [(x + 44 * s, y - 170 * s), (x + 150 * s, y), (x + 20 * s, y)])
        fill(c, snow[3])
    _ridge(c, 850, 6, cam, 12, snow, 52)
    for k, x in _repeat(cam, 330):
        rnd = random.Random(k * 11 + 4)
        _penguin(c, x + rnd.uniform(-70, 70), rnd.uniform(868, 892), rnd.uniform(.72, .95), t + rnd.uniform(0, 7))
    for i in range(70):
        rnd = random.Random(i + 90)
        fall = rnd.uniform(40, 110)
        d.circle(c, (rnd.uniform(0, d.W) - cam * .7 - t * 40 + 20 * math.sin(t + i)) % d.W, (rnd.uniform(0, d.H) + t * fall) % d.H, rnd.uniform(2, 5))
        fill(c, "#ffffff", .75)


def mind(c, t, look, cam):
    """Inside somebody's head: brain cells that light up, and memories hanging like photographs."""
    tint = look["star"] * .4
    a, b, e = (d_mix(x, look["edge"], tint) for x in ("#5a2a9c", "#a8328f", "#ff7a8a"))
    _linear(c, 0, 960, (0, a, 1), (.6, b, 1), (1, e, 1))
    c.paint()
    rnd = random.Random(5)
    cells = [(120 + (i % 7) * 280 + rnd.uniform(-90, 90), 120 + (i // 7) * 210 + rnd.uniform(-60, 60)) for i in range(21)]
    pairs = [(i, j) for i, p in enumerate(cells) for j, q in enumerate(cells) if i < j and math.dist(p, q) < 330]
    for n, (i, j) in enumerate(pairs):
        (x0, y0), (x1, y1) = cells[i], cells[j]
        c.move_to(x0, y0)
        c.curve_to(x0 + 60, y0 + 40, x1 - 60, y1 - 40, x1, y1)
        d.stroke(c, rgb("#ffb0d8"), 7, .32)
        k = (t * .6 + n * .37) % 1                                          # a signal on its way
        u = 1 - k
        x = u ** 3 * x0 + 3 * u * u * k * (x0 + 60) + 3 * u * k * k * (x1 - 60) + k ** 3 * x1
        y = u ** 3 * y0 + 3 * u * u * k * (y0 + 40) + 3 * u * k * k * (y1 - 40) + k ** 3 * y1
        _glow(c, x, y, 26, "#fff0a8", .8)
    for i, (x, y) in enumerate(cells):
        on = .5 + .5 * math.sin(t * 1.7 + i * 2.1)
        _glow(c, x, y, 90, "#ffd45c", .5 * on)
        d.circle(c, x, y, 26)
        fill(c, "#7340c4")
        d.circle(c, x, y, 16)
        fill(c, d_mix("#c79bff", "#fff0a8", on))
    for i, x in enumerate((170, 560, 1340, 1730)):                          # photographs on strings
        y, sway = (420, 330, 360, 450)[i], .05 * math.sin(t * 1.1 + i)
        c.save()
        c.translate(x, 0)
        c.rotate(sway)
        c.move_to(0, 0)
        c.line_to(0, y)
        d.stroke(c, rgb("#ffe0f0"), 3)
        d.rrect(c, -86, y, 172, 180, 8)
        fill(c, "#fff8ec")
        c.rectangle(-70, y + 16, 140, 112)
        fill(c, ("#7fc4ff", "#ffb066", "#8fd3a8", "#c79bff")[i])
        d.circle(c, 34, y + 48, 16)
        fill(c, "#fff0a8")
        d.poly(c, [(-70, y + 128), (-20, y + 66), (16, y + 104), (40, y + 82), (70, y + 128)])
        fill(c, ("#2f7a5f", "#a5325f", "#1f6b70", "#4a2482")[i])
        c.restore()
    _ridge(c, 850, 8, cam, 16, ("#8a2f8c", "#6a2580", "#4a1c6c", "#2f1456"), 48)


def _dome(c, x, y, r, tones, gold="#ffd27a"):
    base, dark, lit = tones
    c.move_to(x - r, y)
    c.arc(x, y, r, math.pi, 2 * math.pi)
    c.close_path()
    c.save()
    c.clip()
    c.rectangle(x - r, y - r, 2 * r, r)
    fill(c, base)
    c.rectangle(x + r * .35, y - r, r, r)
    fill(c, dark)
    c.rectangle(x - r, y - r, r * .4, r)
    fill(c, lit)
    c.restore()
    limb(c, [(x, y - r), (x, y - r - r * .28)], max(4, r * .05), gold)
    d.circle(c, x, y - r - r * .3, max(5, r * .06))
    fill(c, gold)


def oldcity(c, t, look, cam):
    """A great old city of domes behind its walls, as Constantinople may have looked."""
    _sky(c, t, look, cam)
    _ridge(c, 640, 3, cam * .08, 30, look["far"], 40)
    shade = .55 * look["star"] + (.35 if look["orb"] == TIMES["dim"]["orb"] else 0)
    def tone(*cols):
        return tuple(d_mix(v, look["sky"][1], shade) for v in cols)
    roof, stone, wall = tone("#5fa8a0", "#3f7f86", "#9fd6c4"), tone("#e0a878", "#b87a5c", "#ffd0a0"), tone("#c98a62", "#9c6450", "#eab080")
    for k, x in _repeat(cam, 210, .3):                                      # houses on the hill
        rnd = random.Random(k * 7 + 1)
        h = rnd.uniform(110, 230)
        _box(c, x, 790 - h, 170, h + 90, stone, .3)
        d.poly(c, [(x - 12, 790 - h), (x + 85, 730 - h), (x + 182, 790 - h)])
        fill(c, d_mix(wall[1], "#b23a48", .4))
        for j in range(2):
            c.rectangle(x + 40 + j * 62, 830 - h, 24, 40)
            fill(c, look["lit"] if rnd.random() < .5 and look["star"] else d_mix(stone[1], "#000000", .35))
    x = 960 - (cam - 4000) * .3                                             # the great church
    _box(c, x - 330, 560, 660, 330, stone, .3)
    for q in (-1, 1):
        _box(c, x + q * 290 - 60, 500, 120, 390, wall, .3)
        _dome(c, x + q * 290, 500, 66, roof)
    for q in (-1, 1):
        _dome(c, x + q * 165, 565, 105, roof)
    _box(c, x - 165, 450, 330, 120, stone, .3)
    _dome(c, x, 455, 172, roof)
    for j in range(7):
        c.new_sub_path()
        c.arc(x - 132 + j * 44, 495, 11, math.pi, 2 * math.pi)
        c.rectangle(x - 143 + j * 44, 495, 22, 34)
        fill(c, look["lit"] if look["star"] else d_mix(stone[1], "#000000", .4))
    c.rectangle(0, 770, d.W, 130)                                           # the city wall
    fill(c, wall[0])
    c.rectangle(0, 770, d.W, 12)
    fill(c, wall[2])
    for k, x in _repeat(cam, 90):
        c.rectangle(x, 738, 52, 36)
        fill(c, wall[0])
        c.rectangle(x + 38, 738, 14, 36)
        fill(c, wall[1])
    for k, x in _repeat(cam, 700):
        _box(c, x + 90, 660, 170, 240, wall, .32)
        for j in range(3):
            c.rectangle(x + 90 + j * 64, 634, 42, 28)
            fill(c, wall[0])
    _path(c, look, cam)


def valley(c, t, look, cam):
    """A town at the bottom of a deep valley in Norway: mirrors on the mountain throw the Sun into its square."""
    s = look["sky"]
    _sky(c, t, look, cam, orb=(330, 130, 70))
    shine = not look["star"] and look["orb"] != TIMES["dim"]["orb"]
    rock = tuple(d_mix(v, s[0], .35 + .35 * look["star"]) for v in ("#4a5f9c", "#35457c", "#6f86c4"))
    for pts, lit in (([(-40, 330), (260, 190), (520, 420), (760, 760), (760, 900), (-40, 900)], False),
                     ([(1960, 60), (1650, 130), (1380, 330), (1130, 700), (1100, 900), (1960, 900)], True)):
        d.poly(c, pts)
        c.save()
        c.clip()
        c.rectangle(-40, 0, 2000, 900)
        fill(c, rock[1] if not lit else rock[0])
        for i in range(9):                                                  # snow and rock bands
            rnd = random.Random(i + 40 * lit)
            y = 170 + i * 82
            d.poly(c, [(-40, y), (400, y + rnd.uniform(-30, 30)), (900, y + 20), (1400, y + rnd.uniform(-30, 30)), (1960, y - 20),
                       (1960, y + 26), (1000, y + 50), (-40, y + 24)])
            fill(c, "#e6efff", .10 if not lit else .16)
        if lit and shine:                                                   # only the top still gets the Sun
            _linear(c, 0, 480, (0, "#ffd98a", .75), (.6, "#ffb066", .35), (1, "#ffb066", 0))
            c.paint()
        c.restore()
    mirrors = [(1395 + i * 92, 352 - i * 44) for i in range(3)] if shine else []       # none before 2013: other times show the old valley
    if shine:                                                               # the light, down to the square
        for i, (x, y) in enumerate(mirrors):
            d.poly(c, [(x - 34, y), (x + 34, y), (1330, 905), (600, 905)])
            _linear(c, 200, 905, (0, "#fff3b0", .5), (1, "#ffe27a", .16 + .03 * math.sin(t * 2 + i)))
            c.fill()
    for i, (x, y) in enumerate(mirrors):
        limb(c, [(x, y + 8), (x + 4, y + 84)], 10, "#3a3560")
        c.save()
        c.translate(x, y)
        c.rotate(-.30 + .02 * math.sin(t * .6))
        c.rectangle(-40, -34, 80, 62)
        fill(c, "#fff6c8")
        c.rectangle(-40, -34, 80, 62)
        d.stroke(c, rgb("#3a3560"), 7)
        c.restore()
        _glow(c, x, y, 150, "#fff3b0", .7)
    fronts = ("#b23a48", "#d47a2c", "#2f6f8a", "#7a4fb0", "#c9553f", "#2f8f7a")
    for k in range(8):                                                      # wooden houses
        x, h = -60 + k * 262, 170 + 46 * (k * 7 % 3)
        col = d_mix(fronts[k % 6], s[0], .22 + .3 * look["star"])
        _box(c, x, 890 - h, 216, h, (col, d_mix(col, "#000000", .25), d_mix(col, "#ffffff", .2)), .3)
        d.poly(c, [(x - 18, 894 - h), (x + 108, 806 - h), (x + 234, 894 - h)])
        fill(c, "#eef4ff")
        for j in range(2):
            _window_light(c, x + 36 + j * 86, 920 - h, 50, 58, look, (k + j) % 3 > 0)
    c.rectangle(0, 888, d.W, 200)
    fill(c, d_mix("#c9d8f7", s[0], .25 + .3 * look["star"]))
    if shine:
        for r, a in ((1, .35), (.82, .5)):                                  # the square of Sun
            c.save()
            c.translate(965, 950)
            c.scale(1, .17)
            d.circle(c, 0, 0, 470 * r)
            c.restore()
            fill(c, "#ffe27a", a)


def _dry(look):
    """The colours of dry grass in this light: (near, mid, far, path)."""
    def tone(*cols, far=0.0):
        return tuple(d_mix(d_mix(v, look["sky"][1], .55 * look["star"]), look["sky"][2], far) for v in cols)
    return (tone("#e0a83e", "#c98a30", "#a86c2a"), tone("#d9b25c", "#c79a48", "#b0843c"),
            tone("#b98a5c", "#a8784e", "#956842", far=.45), tone("#d99a4a", "#c08440", "#a56e38", "#875630"))


def _acacia(c, x, y, s, look, t):
    dark = d_mix("#3f5a2a", look["sky"][0], .15 + .45 * look["star"])
    lit = d_mix("#7f9a3a", look["sky"][0], .10 + .45 * look["star"])
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for a, b in (((0, 0), (-10, -120)), ((-10, -120), (-80, -210)), ((-10, -120), (60, -220)), ((0, -60), (40, -150))):
        limb(c, [a, b], 15, d_mix("#5a3a28", look["sky"][0], .4 * look["star"]))
    sway = 5 * math.sin(t * .8 + x)
    for cx, cy, w in ((-90, -220, 130), (70, -236, 150), (-10, -262, 150)):
        for dy, col, k in ((0, dark, 1), (-16, lit, .78)):
            c.save()
            c.translate(cx + sway, cy + dy)
            c.scale(1, .24)
            d.circle(c, 0, 0, w * k)
            c.restore()
            fill(c, col)
    c.restore()


def _tufts(c, cam, y, gap, cols, t, h=46, speed=1.0):
    for k, x in _repeat(cam, gap, speed):
        rnd = random.Random(k * 3 + int(y))
        x, y1 = x + rnd.uniform(-20, 20), y + rnd.uniform(-10, 14)
        for j in range(5):
            tip = (x + (j - 2) * 17 + 6 * math.sin(t * 1.6 + k + j), y1 - h * rnd.uniform(.6, 1.15))
            d.poly(c, [(x + (j - 2) * 5 - 5, y1), tip, (x + (j - 2) * 5 + 5, y1)])
            fill(c, cols[j % len(cols)])


def savanna(c, t, look, cam):
    """Dry grass, flat trees and a table mountain."""
    _sky(c, t, look, cam)
    near, mid, far, path = _dry(look)
    x = 420 - (cam - 4000) * .08
    d.poly(c, [(x - 420, 720), (x - 250, 520), (x - 120, 496), (x + 210, 500), (x + 330, 560), (x + 520, 720)])
    fill(c, far[1])
    d.poly(c, [(x + 90, 498), (x + 210, 500), (x + 330, 560), (x + 520, 720), (x + 230, 720)])
    fill(c, far[0])
    _ridge(c, 690, 3, cam * .16, 14, far, 30)
    _ridge(c, 756, 8, cam * .28, 16, mid, 34)
    for k, tx in _repeat(cam, 760, .34):
        rnd = random.Random(k * 5)
        _acacia(c, tx + rnd.uniform(-160, 160), 790, rnd.uniform(.8, 1.15), look, t)
    _ridge(c, 826, 4, cam * .5, 14, near, 34)
    _tufts(c, cam, 868, 70, near[:2] + (mid[0],), t, 40, .5)
    _path(c, dict(look, path=path), cam)
    _tufts(c, cam, 924, 210, near[:2] + (mid[0],), t, 60)


def cave(c, t, look, cam):
    """Inside a rock shelter: the way out on the left, hands on the wall, a fire in front (drawn with the people)."""
    rock = ("#5a3b3a", "#3f2a34", "#7a5146")
    _linear(c, 0, d.H, (0, "#1c1226", 1), (.5, rock[1], 1), (1, rock[0], 1))
    c.paint()
    mouth = [(60, 830), (40, 420), (170, 210), (420, 170), (600, 330), (640, 620), (600, 830)]
    c.save()
    blob(c, mouth)
    c.clip()
    c.save()
    c.translate(-560, 40)
    _sky(c, t, look, orb=(960, 260, 74))
    c.restore()
    near, mid, far, _ = _dry(look)
    _ridge(c, 640, 6, 300, 26, far, 34)
    _ridge(c, 720, 2, 100, 22, mid, 34)
    c.restore()
    blob(c, mouth)
    d.stroke(c, rgb("#2a1a26"), 26)
    if not look.get("out"):
        _glow(c, 1125, 760, 1000, "#ff9d4a", .42 + .05 * math.sin(t * 7) * math.sin(t * 2.7))
    for i in range(6):                                                      # layers in the rock
        rnd = random.Random(i + 4)
        x0, y0 = 680 + rnd.uniform(0, 260), 160 + i * 112
        c.move_to(x0, y0)
        c.curve_to(x0 + 300, y0 - 40, x0 + 700, y0 + 50, 1960, y0 + rnd.uniform(-30, 30))
        d.stroke(c, rgb("#2a1a26"), 7, .45)
    if look.get("hands"):
        from .things import hand_on_rock                                    # things.py draws with this module's helpers
        for x, y, s, a in ((1390, 330, .36, -.2), (1560, 260, .30, .15), (1690, 410, .38, .3), (1510, 460, .26, -.05), (1230, 270, .28, -.35)):
            c.save()
            c.translate(x, y)
            c.rotate(a)
            c.scale(s, s)
            hand_on_rock(c, "#6d4640")
            c.restore()
    c.move_to(0, 1080)
    c.line_to(0, 850)
    c.curve_to(500, 820, 1300, 870, 1920, 836)
    c.line_to(1920, 1080)
    c.close_path()
    _linear(c, 840, 1080, (0, "#7a5146", 1), (.35, "#5a3b3a", 1), (1, "#33222c", 1))
    c.fill()
    for i in range(12):                                                     # stones
        rnd = random.Random(i + 70)
        x, y, w = rnd.uniform(0, 1920), rnd.uniform(1000, 1070), rnd.uniform(20, 50)
        blob(c, [(x - w, y), (x - w * .5, y - w * .6), (x + w * .6, y - w * .5), (x + w, y)])
        fill(c, "#2a1a26", .7)


def tundra(c, t, look, cam):
    """The Ice Age: a wall of ice, snow, dead grass and mammoths far away."""
    _sky(c, t, look, cam)
    white = _snow(look)
    x = -(cam * .06) % 640 - 640
    while x < d.W + 640:                                                    # the ice sheet
        pts = [(x, 780), (x, 520), (x + 120, 470), (x + 260, 505), (x + 420, 452), (x + 560, 500), (x + 641, 520), (x + 641, 780)]
        d.poly(c, pts)
        fill(c, d_mix("#a9d4f2", look["sky"][1], .12 + .45 * look["star"]))
        for a, b, w in ((120, 470, 74), (420, 452, 66)):
            d.poly(c, [(x + a, b), (x + a + w, b + 24), (x + a + w * .7, 700), (x + a - 26, 700)])
            fill(c, d_mix("#e2f3ff", look["sky"][1], .10 + .45 * look["star"]))
        x += 640
    _ridge(c, 690, 5, cam * .2, 24, (white[2], white[3], white[3]), 40)
    from .things import mammoth                                             # things.py draws with this module's helpers
    for k, mx in _repeat(cam, 900, .28):
        for dx, s in ((0, .42), (190, .30), (-150, .22)):
            c.save()
            c.translate(mx + 330 + dx - 14 * t * (1 if s > .25 else .8), 716 - 160 * s)
            c.scale(-s, s)
            mammoth(c, t + dx)
            c.restore()
    _ridge(c, 780, 9, cam * .45, 22, (white[1], white[2], white[3]), 36)
    dry = _dry(look)[0]
    _tufts(c, cam, 860, 260, dry, t, 34, .6)
    _path(c, dict(look, path=white), cam, pebbles=False)
    _tufts(c, cam, 930, 520, dry, t, 46)
    for i in range(70):
        rnd = random.Random(i + 300)
        sx = (rnd.uniform(0, d.W) - cam * rnd.uniform(.5, 1.2) - t * rnd.uniform(40, 120)) % d.W
        d.circle(c, sx, (rnd.uniform(0, d.H) + t * rnd.uniform(50, 110)) % d.H, rnd.uniform(1.5, 5))
        fill(c, "#ffffff", rnd.uniform(.4, .9))


def village(c, t, look, cam):
    """One of the first farming villages: houses of mud with flat roofs, and a field of wheat."""
    _sky(c, t, look, cam)
    near, mid, far, path = _dry(look)
    _ridge(c, 640, 2, cam * .1, 40, far, 40)
    _ridge(c, 740, 7, cam * .22, 22, tuple(d_mix(v, look["near"][0], .4) for v in mid), 36)
    from .things import mudhouse                                            # things.py draws with this module's helpers
    for k, x in _repeat(cam, 520, .5):
        rnd = random.Random(k * 9 + 1)
        for dx, s in ((0, rnd.uniform(.80, .95)), (250, rnd.uniform(.58, .72))):
            c.save()
            c.translate(x + dx, 850 - 190 * s)
            c.scale(s, s)
            mudhouse(c, t, .42 * look["star"])
            c.restore()
    for row, (y, h) in enumerate(((880, 74), (912, 88))):                   # the field
        for k, x in _repeat(cam, 34, .85 + .15 * row):
            sway = 7 * math.sin(t * 1.4 + x / 120)
            limb(c, [(x, y + 10), (x + sway, y - h)], 5, near[1])
            c.save()
            c.translate(x + sway, y - h)
            c.rotate(.12 + sway / 60)
            c.scale(.42, 1)
            d.circle(c, 0, 0, 17)
            c.restore()
            fill(c, near[0] if k % 2 else mid[0])
    _path(c, dict(look, path=path), cam)


def suburb(c, t, look, cam):
    """A street with two houses, a new one on the left and a small old one on the right; look["cars"] stand in front."""
    from .things import car                                                 # things.py draws with this module's helpers
    _sky(c, t, look, cam, orb=(985, 220, 90))
    _ridge(c, 650, 4, cam * .1, 30, look["mid"], 36)
    _ridge(c, 760, 8, cam * .25, 18, look["near"], 30)
    dim = .42 * look["star"]

    def tone(*cols):
        return tuple(d_mix(v, look["sky"][0], dim) for v in cols)
    for k, x0 in _repeat(cam, 1920):
        for px in (930, 1010, 1880):
            _pine(c, x0 + px, 800, .8, look["tree"], t)
        x = x0 + 110                                                        # the new house
        _box(c, x + 300, 420, 400, 420, tone("#f4efff", "#cfc6e8", "#ffffff"), .2)
        _box(c, x, 540, 420, 300, tone("#e8e2f7", "#c2b8df", "#ffffff"), .1)
        c.rectangle(x - 14, 522, 448, 24)
        c.rectangle(x + 284, 400, 434, 26)
        fill(c, *tone("#5a4a86"))
        _window_light(c, x + 336, 470, 326, 120, look)
        d.rrect(c, x + 40, 610, 270, 230, 8)                                # the garage
        fill(c, *tone("#b7abd8"))
        for i in range(4):
            c.rectangle(x + 40, 650 + i * 46, 270, 6)
            fill(c, *tone("#9488bd"))
        d.rrect(c, x + 470, 650, 100, 190, 6)
        fill(c, *tone("#3f3568"))
        d.circle(c, x + 552, 750, 7)
        fill(c, "#ffd27a")
        x = x0 + 1110                                                       # the old house
        _box(c, x + 40, 580, 520, 260, tone("#d99a6a", "#b0744e", "#f2bd8e"), .16)
        d.poly(c, [(x, 596), (x + 130, 420), (x + 470, 420), (x + 600, 596)])
        fill(c, *tone("#8a4038"))
        d.poly(c, [(x + 330, 420), (x + 470, 420), (x + 600, 596), (x + 430, 596)])
        fill(c, *tone("#6e3030"))
        c.rectangle(x + 420, 380, 56, 110)
        fill(c, *tone("#a35a48"))
        for i in range(3):                                                  # smoke from the chimney
            q = (t * .25 + i / 3) % 1
            d.circle(c, x + 448 + 26 * math.sin(t + i * 2) * q, 370 - 130 * q, 16 + 22 * q)
            fill(c, "#ffffff", .4 * (1 - q))
        _window_light(c, x + 90, 650, 120, 96, look)
        _window_light(c, x + 420, 650, 100, 96, look)
        d.rrect(c, x + 262, 656, 92, 184, 40)
        fill(c, *tone("#2f7a6b"))
        for i in range(9):                                                  # flowers
            fx = x + 60 + i * 60
            if not 250 < fx - x < 370:
                limb(c, [(fx, 846), (fx + 3 * math.sin(t * 1.5 + i), 812)], 5, tone("#2f8f5a")[0])
                d.circle(c, fx + 3 * math.sin(t * 1.5 + i), 808, 12)
                fill(c, *tone(("#ff7f9f", "#ffd45c", "#ffffff")[i % 3]))
        for side, col in enumerate(look.get("cars") or ()):
            if col:
                c.save()
                c.translate(x0 + (500, 1420)[side], 790)
                c.scale(1.06, 1.06)
                car(c, t, col, running=False)
                c.restore()
    c.rectangle(0, 886, d.W, 200)
    fill(c, look["path"][1])
    c.rectangle(0, 886, d.W, 14)
    fill(c, d_mix(look["path"][0], "#ffffff", .3))
    c.rectangle(0, 1000, d.W, 90)
    fill(c, look["path"][3])


def kitchen(c, t, look, cam):
    """Cupboards, a stove with a kettle, a window over the sink and a lamp."""
    _room(c, look, tuple(d_mix(a, b, .4) for a, b in zip(look["wall"], ("#7fb8a8", "#4f8f88", "#bfe6d2"))))
    _view(c, t, look, 700, 170, 460, 300)
    dim = .3 * look["star"]
    wood, top = tuple(d_mix(v, look["edge"], dim) for v in ("#d9774a", "#b0573c", "#f29a68")), d_mix("#fff0d8", look["edge"], dim)
    for x in (120, 330, 1290, 1500):                                        # cupboards on the wall
        _box(c, x, 130, 196, 300, wood, .14, 10)
        d.circle(c, x + (166 if x in (120, 1290) else 30), 384, 9)
        fill(c, "#ffd27a")
    c.rectangle(100, 640, 1720, 24)                                         # worktop and the doors under it
    fill(c, top)
    for i in range(8):
        _box(c, 110 + i * 214, 664, 206, 206, wood, .12, 8)
        d.circle(c, 290 + i * 214, 700, 8)
        fill(c, "#ffd27a")
    _box(c, 1396, 664, 300, 206, ("#e8ecff", "#b3b8dc", "#ffffff"), .16, 8)     # the stove
    d.rrect(c, 1440, 730, 210, 100, 12)
    fill(c, "#2a1a55")
    _glow(c, 1545, 780, 110, "#ff9d4a", .25 + .05 * math.sin(t * 3))
    solid(c, [(1480, 560), (1610, 560), (1636, 640), (1454, 640)], ("#e23d46", "#a8263f", "#ff8078"), [(1490, 600)], [(1600, 600)])
    limb(c, [(1500, 560), (1512, 520), (1578, 520), (1590, 560)], 10, "#2a1a55")
    for i in range(3):                                                      # steam
        q = (t * .4 + i / 3) % 1
        d.circle(c, 1440 - 20 * q + 10 * math.sin(t * 2 + i), 570 - 130 * q, 12 + 20 * q)
        fill(c, "#ffffff", .28 * (1 - q))
    limb(c, [(930, 640), (930, 560), (980, 556), (980, 584)], 14, "#c9cfe8")   # tap
    for i, col in enumerate(("#ffb03a", "#e0608a", "#3f8bff", "#5fd6a8")):     # jars
        _box(c, 170 + i * 76, 576 - 8 * (i % 2), 56, 64 + 8 * (i % 2), (col, d_mix(col, "#2a0f3d", .3), d_mix(col, "#ffffff", .4)), .3, 10)
    _plant(c, 640, 642, .62, t)
    limb(c, [(1230, 0), (1230, 96)], 6, look["edge"])                       # lamp
    if not look.get("out"):
        _glow(c, 1230, 160, 420, "#ffd98a", .22 + .32 * look["star"])
    blob(c, [(1150, 176), (1186, 84), (1274, 84), (1310, 176)])
    fill(c, "#ffc75f" if not look.get("out") else "#6f6a92")
    if look.get("out"):
        _candlelight(c, t)


def parking(c, t, look, cam):
    """An empty car park at the edge of the town."""
    from .things import car                                                 # things.py draws with this module's helpers
    _sky(c, t, look, cam, orb=(1450, 260, 84))
    _ridge(c, 640, 4, cam * .1, 26, look["mid"], 34)
    for k, x in _repeat(cam, 210, .3):
        h = random.Random(k * 5).uniform(80, 230)
        _box(c, x, 760 - h, 180, h + 60, (look["mid"][0], look["mid"][2], d_mix(look["mid"][0], "#ffffff", .15)), .3)
        for i in range(int(h // 60)):
            _window_light(c, x + 34, 784 - h + i * 56, 34, 24, look, (k + i) % 3 > 0)
    c.rectangle(0, 800, d.W, 300)
    fill(c, d_mix("#5a5f86", look["edge"], .15 + .4 * look["star"]))
    c.rectangle(0, 800, d.W, 10)
    fill(c, d_mix("#8f95ba", look["edge"], .3 * look["star"]))
    for i in range(-1, 8):                                                  # the painted bays
        d.poly(c, [(i * 290 + 60, 826), (i * 290 + 76, 826), (i * 290 + 24, 1000), (i * 290, 1000)])
        fill(c, "#ffffff", .5)
    for x in (330, 1590):
        limb(c, [(x, 830), (x, 330), (x + 90, 300)], 13, look["edge"])
        _glow(c, x + 96, 318, 300, "#ffe9a8", .12 + .45 * look["star"])
        d.rrect(c, x + 60, 294, 84, 22, 10)
        fill(c, "#ffe9a8")
    if (look.get("cars") or (None,))[0]:
        c.save()
        c.translate(960, 850)
        c.scale(1.15, 1.15)
        car(c, t, look["cars"][0], running=False)
        c.restore()


def station(c, t, look, cam):
    """A gas station of a small town, as it looked fifty years ago."""
    _sky(c, t, look, cam, orb=(330, 230, 90))
    _ridge(c, 640, 4, cam * .1, 60, look["far"], 40)
    crest = _ridge(c, 730, 9, cam * .2, 30, look["near"], 34)
    for x in (90, 250, 640, 1830):
        _pine(c, x, crest(x) + 40, 1.0, look["tree"], t)
    dim = .42 * look["star"]

    def tone(*cols):
        return tuple(d_mix(v, look["sky"][0], dim) for v in cols)
    _box(c, 1010, 520, 720, 330, tone("#fff0d8", "#dcc3a8", "#ffffff"), .18)
    _box(c, 990, 480, 760, 52, tone("#e4572e", "#b23a48", "#ff9558"), .18)
    _window_light(c, 1060, 600, 250, 130, look)
    d.rrect(c, 1400, 590, 250, 260, 8)
    fill(c, *tone("#2f6f8f"))
    for i in range(4):
        c.rectangle(1400, 640 + i * 52, 250, 6)
        fill(c, *tone("#23536f"))
    _box(c, 330, 430, 620, 44, tone("#e4572e", "#b23a48", "#ff9558"), .1, 10)     # the roof over the pumps
    for x in (390, 860):
        _box(c, x, 470, 26, 390, tone("#fff0d8", "#dcc3a8", "#ffffff"), .3)
    for x in (520, 690):
        _box(c, x, 640, 92, 220, tone("#e23d46", "#a8263f", "#ff8078"), .24, 14)
        d.circle(c, x + 46, 622, 36)
        fill(c, "#fff3b8")
        d.rrect(c, x + 14, 668, 64, 50, 6)
        fill(c, "#fff0d8")
        c.move_to(x + 90, 720)
        c.curve_to(x + 140, 760, x + 128, 830, x + 92, 800)
        d.stroke(c, rgb("#2a1a55"), 9)
    c.rectangle(0, 850, d.W, 240)
    fill(c, look["path"][1])
    c.rectangle(0, 850, d.W, 12)
    fill(c, d_mix(look["path"][0], "#ffffff", .3))
    c.rectangle(0, 1000, d.W, 90)
    fill(c, look["path"][3])


PLACES = {"home": home, "street": street, "shop": shop, "office": office, "countryside": countryside, "ocean": ocean,
          "seabed": seabed, "space": space, "bedroom": bedroom, "lab": lab, "studio": studio, "ice": ice, "mind": mind,
          "oldcity": oldcity, "valley": valley, "savanna": savanna, "cave": cave, "tundra": tundra, "village": village, "shore": shore, "suburb": suburb,
          "kitchen": kitchen, "parking": parking, "station": station}
FOOT = {**dict.fromkeys(INDOORS, "#4a2838"), "mind": "#2f1456"}         # below the frame in a Short; others: the look


def _abstract(c, t):
    """The calm backdrop of charts and icons: deep indigo with slow shapes, so white text and discs stand out."""
    _linear(c, 0, d.H, (0, "#1c1458", 1), (.55, "#3a1f7e", 1), (1, "#6a2a8c", 1))
    c.paint()
    for i, (x, y, r, col) in enumerate(((260, 190, 330, "#5a3fc0"), (1690, 300, 390, "#a5328f"), (980, 1060, 560, "#2f4aa8"),
                                        (1480, 980, 260, "#e0608a"), (420, 900, 240, "#1f8f9a"))):
        x, y = x + 26 * math.sin(t * .3 + i), y + 20 * math.cos(t * .25 + i)
        for k, a in ((1, .16), (.74, .16), (.48, .16)):
            d.circle(c, x, y, r * k)
            fill(c, col, a)
    for i in range(40):
        rnd = random.Random(i + 5)
        d.circle(c, rnd.uniform(0, d.W), (rnd.uniform(0, d.H) - t * rnd.uniform(6, 20)) % d.H, rnd.uniform(1.2, 3.4))
        fill(c, "#ffd8f0", .3 + .25 * math.sin(t * 2 + i))


# ------------------------------------------------------------------ what the scene types use
def background(c, t, kind):
    """The bold version of a scene's "bg"."""
    if kind == "plain":
        _abstract(c, t)
        _edges(c, TIMES["sunset"])
        return
    place, time = KIND_TIME[kind]
    PLACES[place](c, t, TIMES[time], t * 14)
    _sparks(c, t, t * 14, TIMES[time])
    _edges(c, TIMES[time])


def setting(spec):
    """(place, time) of a scene's backdrop; place is None for the calm chart backdrop."""
    if spec["type"] in ("story", "world"):
        return spec["place"], spec.get("time", "sunset")
    return KIND_TIME.get(spec["_kind"], (None, "sunset"))


def ground(spec):
    """(y of the ground, its colour at the bottom of the frame) for a tall Short; (None, None) for the chart backdrop."""
    place, time = setting(spec)
    if place is None:
        return None, None
    if place in ("ice", "tundra"):
        return GROUND, rgb(_snow(TIMES[time])[3])
    return GROUND, rgb(FOOT.get(place, TIMES[time]["path"][3]))


def _spots(n):
    return {0: [], 1: [860], 2: [600, 1290], 3: [430, 960, 1500]}[n]


def _facing_left(member, i, n):
    return member.get("face", "left" if n > 1 and i == n - 1 else "right") == "left"


def _look(spec):
    """The colours of a "story" scene; "lights": false puts its lamps and windows out."""
    look = dict(TIMES[spec.get("time", "sunset")], hands=spec.get("hands", False), cars=spec.get("cars", (None, None)))
    return look if spec.get("lights", True) else dict(look, out=True, lit="#1a2148")


def camera(spec, t):
    """How far the camera has moved: it follows the cast when they all walk through an outdoor place."""
    people = spec.get("cast", [])
    walking = people and all(m.get("do") == "walk" for m in people) and len({_facing_left(m, 0, 1) for m in people}) == 1
    if walking and spec["place"] not in INDOORS:
        return t * cast.WALK_SPEED * SCALE * (-1 if _facing_left(people[0], 0, 1) else 1)
    return None


def frame_view(c, spec):
    """For "view": "close", moves the picture so the first person's face fills one side of it."""
    if spec.get("view") != "close":
        return
    m, k = spec["cast"][0], 2.3
    x = _spots(len(spec["cast"]))[0]
    face = GROUND - cast.HEIGHT * SCALE * cast.PEOPLE[m["who"]]["size"] * .80 + (62 * SCALE if m.get("do") == "sit" else 0)
    left = min(max(x - 620 / k, 0), d.W - d.W / k)
    top = min(max(face - 560 / k, 0), d.H - d.H / k)
    c.scale(k, k)
    c.translate(-left, -top)


def backdrop(c, t, spec):
    """Paints the place of a "story" scene."""
    look, cam = _look(spec), camera(spec, t)
    PLACES[spec["place"]](c, t, look, 4000 + (cam if cam is not None else t * 10 * (spec["place"] not in INDOORS)))


def people(c, t, dur, spec, reveals):
    """The cast of a "story" scene, their speech bubbles and what stands in front of them."""
    crew, look, cam = spec.get("cast", []), _look(spec), camera(spec, t)
    times = iter(reveals)
    bubbles = []
    arrive = min(2.4, dur * .45)
    for i, (m, x) in enumerate(zip(crew, _spots(len(crew)))):
        left = _facing_left(m, 0, 1) if cam is not None else _facing_left(m, i, len(crew))
        do, at = m.get("do", "stand"), next(times) if m.get("say") else None
        if do == "walk" and cam is None:                                   # walks in, then stops at the spot
            size = SCALE * cast.PEOPLE[m["who"]]["size"]
            x += (1 if left else -1) * cast.WALK_SPEED * size * max(0, arrive - t)
            do = "walk" if t < arrive else "stand"
        speaking = at is not None and at <= t < at + .4 + .06 * len(m["say"])
        cast.character(c, x, GROUND, SCALE, m["who"], t + i * .9, do, m.get("mood", "happy"), m.get("holds"), left, speaking,
                       m.get("wear"), m.get("tired", 0))
        if at is not None and t >= at:
            bubbles.append((m, x, d.pop(d.win(t, at, .4))))
    if spec["place"] == "shop":
        shop_counter(c)
    if spec["place"] == "cave" and not look.get("out"):
        from .things import campfire               # things.py draws with this module's helpers
        c.save()
        c.translate(1125, 962)
        c.scale(.56, .56)
        campfire(c, t)
        c.restore()
    if spec["place"] == "countryside":
        for k, x in _repeat(4000 + (cam or t * 10), 560, 1.5):
            rnd = random.Random(k * 13 + 5)
            _bush(c, x + rnd.uniform(-90, 90), 1155, rnd.uniform(1.7, 2.4), look["front"])
    if spec["place"] not in INDOORS + ("seabed", "space"):
        _sparks(c, t, cam or 0, look)
    _edges(c, look)
    for m, x, k in bubbles:
        _bubble(c, m, x, k, len(crew), 22 if spec.get("title") else 60)


def _bubble(c, m, x, k, n, gap):
    """What someone says, `gap` pixels above their head (less under a heading, to stay clear of it)."""
    size, wrapped = 50, d.wrap(m["say"], 50, 620 if n < 3 else 440)
    while len(wrapped) > 3 and size > 30:
        size -= 4
        wrapped = d.wrap(m["say"], size, 620 if n < 3 else 440)
    p = cast.PEOPLE[m["who"]]
    top = GROUND - cast.HEIGHT * SCALE * p["size"] * (1.04 if m["who"] == "elder" else 1) + (
        62 * SCALE * p["size"] if m.get("do") == "sit" else 0)
    w = max(d.text_width(s, size) for s in wrapped) + 90
    h = len(wrapped) * size * 1.25 + 60
    bx = min(max(x - w / 2, 50), d.W - 50 - w)
    by = max(top - h - gap, 60)
    d.bubble(c, bx, by, w, h, (x + 20, min(top - 6, by + h + 60)), k)
    c.save()
    c.translate(bx + w / 2, by + h / 2)
    c.scale(k, k)
    for j, line in enumerate(wrapped):
        d.text(c, line, 0, (j - (len(wrapped) - 1) / 2) * size * 1.25, size)
    c.restore()


def walkers(c, t):
    """People crossing in front of a "place" scene."""
    for i, (who, way, s) in enumerate((("woman", 1, .60), ("elder", -1, .56), ("child", 1, .62))):
        span = d.W + 400
        v = cast.WALK_SPEED * s * cast.PEOPLE[who]["size"]
        x = (300 + i * 760 + way * t * v) % span - 200
        cast.character(c, x, 1010 - i * 8, s, who, t + i, "walk", left=way < 0)
