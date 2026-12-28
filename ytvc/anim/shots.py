"""The bold style's camera shots: a face, one idea on a dark ground, a split screen, and somebody small and alone."""
import math
import random

import cairo

from . import cast, faces, pops, things
from . import draw as d
from . import parts
from .cast import blob, d_mix, fill, limb, rgb
from .faces import squircle

# middle and edge of a shot's ground
TONES = {"purple": ("#4a2390", "#0d0628"), "blue": ("#1f56b8", "#071036"), "red": ("#a5245c", "#2a0730"), "green": ("#14806f", "#041f33"),
         "orange": ("#e0662f", "#4a1038"), "yellow": ("#ffb93a", "#a53a3a"), "navy": ("#27358c", "#060a26"), "grey": ("#5f5a90", "#17132f")}
MOOD_TONE = {"happy": "orange", "angry": "red", "surprised": "purple", "sad": "navy", "worried": "navy", "think": "green", "calm": "blue",
             "asleep": "navy"}
SIDE = {"left": 620, "center": 960, "right": 1300}


def _side(spec):
    """Where the picture goes: where the spec says, else away from a text that will pop up beside it."""
    if "side" in spec:
        return spec["side"]
    for p in spec.get("pops", []):
        if p["kind"] in ("number", "word") and p.get("side", "right") != "center":
            return {"left": "right", "right": "left"}[p.get("side", "right")]
    return "center"


def _ground(c, tone, x=960, y=500, r=1150):
    a, b = TONES[tone]
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgb(0, *rgb(a))
    g.add_color_stop_rgb(1, *rgb(b))
    c.set_source(g)
    c.paint()


def _dust(c, t, n=46):
    for i in range(n):
        r = random.Random(i)
        d.circle(c, r.uniform(0, d.W) + 14 * math.sin(t * .5 + i), (r.uniform(0, d.H) - t * r.uniform(4, 14)) % d.H, r.uniform(1.5, 4))
        fill(c, "#e6d4ff", r.uniform(.12, .5))


def _dark_edges(c, x, y, near, far, a):
    g = cairo.RadialGradient(x, y, near, x, y, far)
    g.add_color_stop_rgba(0, .05, .01, .15, 0)
    g.add_color_stop_rgba(1, .05, .01, .15, a)
    c.set_source(g)
    c.paint()


def _burst(c, x, y, r0, r1, t, col, seed):
    rnd, pts = random.Random(seed), []
    for i in range(34):
        a, r = i * math.pi / 17, r0 if i % 2 else r1 * rnd.uniform(.8, 1.15) * (1 + .05 * math.sin(t * 7 + i * 2))
        pts.append((x + r * math.cos(a), y + r * math.sin(a) * .8))
    d.poly(c, pts)
    fill(c, col)


def _eyes(c, t, spec, look, closed):
    """Nothing but the eyes, as wide as the frame."""
    who, tired, mood = spec["who"], spec.get("tired", 0), spec.get("mood", "calm")
    base, dark, lit = faces.skin_of(who, tired)
    c.set_source_rgb(*rgb(base))
    c.paint()
    c.save()
    c.translate(960, 560 + 6 * math.sin(t * 1.3))
    c.scale(5.6, 5.6)
    faces.across(c, -170, 170, (0, dark, .9), (.4, base, 0), (1, lit, .7))
    c.paint()
    inner, outer, by, _, _ = faces.MOODS[mood]
    lid = 1 if mood == "asleep" else 0 if mood == "surprised" else faces.LIDS[tired]
    lid += (1 - lid) * closed
    for q in (-1, 1):
        faces.eye(c, q * 74, 0, 1.45, look, lid, tired, d_mix(base, dark, .55), mood == "surprised")
        c.move_to(q * 32, by - 14 + inner)
        c.curve_to(q * 60, by - 34 + (inner + outer) / 2, q * 96, by - 30 + (inner + outer) / 2, q * 122, by - 8 + outer)
        d.stroke(c, rgb(cast.PEOPLE[who]["hair"][1 if who in ("elder", "scientist") else 0]), 17)
    c.move_to(-14, 58)
    c.curve_to(-20, 82, 20, 82, 14, 58)
    d.stroke(c, rgb(dark), 8)
    c.restore()
    _dark_edges(c, 960, 540, 500, 1150, .55 + .1 * tired)


def _bed(c, t, spec, look, closed):
    """Somebody in bed, seen from the ceiling."""
    tired = spec.get("tired", 0)
    c.set_source_rgb(*rgb("#1c1f5c"))
    c.paint()
    c.save()
    c.translate({"left": -420, "center": 0, "right": 400}[_side(spec)], 0)
    for i in range(-3, 15):
        c.rectangle(i * 160, 0, 5, d.H)
        fill(c, "#15174a")
    d.poly(c, [(1500, 0), (2400, 0), (2400, 420), (1250, 1080), (900, 1080)])       # moonlight
    fill(c, "#5f74d8", .22)
    d.rrect(c, 520, 40, 880, 1200, 40)
    fill(c, "#5f2f3a")
    d.rrect(c, 556, 110, 808, 1200, 30)
    fill(c, "#e6e2fb")
    squircle(c, 960, 312, 300, 160, 3.2)
    fill(c, "#b9b6e2")
    squircle(c, 960, 302, 296, 152, 3.2)
    fill(c, "#ffffff")
    faces.head(c, 960, 330, 1.12, spec["who"], spec.get("mood", "calm"), tired, look, closed, .03 * math.sin(t * .7), True)
    up = 7 * math.sin(t * 1.4)                                                      # breathing

    def cover(y):
        c.move_to(530, 560 + y)
        c.curve_to(760, 484 + y - up, 1160, 484 + y - up, 1390, 560 + y)
    cover(0)
    c.line_to(1390, 1100)
    c.line_to(530, 1100)
    c.close_path()
    faces.across(c, 530, 1390, (0, "#28469c"), (.4, "#3f73d8"), (1, "#7fb4ff"))
    c.fill()
    cover(0)
    c.line_to(1390, 640)
    c.curve_to(1160, 564 - up, 760, 564 - up, 530, 640)
    c.close_path()
    fill(c, "#a9d0ff")
    base, dark, _ = faces.skin_of(spec["who"], tired)
    for x, col in ((800, dark), (1120, base)):
        squircle(c, x, 568 - up * .6, 40, 30)
        fill(c, col)
    if _side(spec) == "center":                                                     # bedside clock, unless a text goes there
        d.rrect(c, 1450, 130, 240, 240, 18)
        fill(c, "#8a4b3a")
        parts.glow(c, 1570, 250, 330, "#ff4f5f", .45)
        d.rrect(c, 1476, 204, 188, 92, 16)
        fill(c, "#1a0f33")
        for i, ch in enumerate(spec.get("clock", "11:00").split(":")):
            d.text(c, ch, 1570 + (i * 2 - 1) * 46, 250, 64, col=rgb("#ff5a5f"))
        for y in (236, 264):
            d.circle(c, 1570, y, 5)
            fill(c, "#ff5a5f", 1 if t % 1 < .5 else .25)
    _dark_edges(c, 960, 420, 380, 1150, .8)
    c.restore()


def _wheel(c, t, spec):
    """The wheel with the driver's hands on it, and the light of a phone in the lap."""
    parts.glow(c, 960, 900, 460, "#8fc4ff", .22 + .02 * math.sin(t * 5))
    c.save()                                                                 # the wheel
    c.translate(960, 1050)
    c.scale(1, .82)
    d.circle(c, 0, 0, 300)
    d.stroke(c, rgb("#150d26"), 54)
    c.arc(0, 0, 300, math.pi * 1.15, math.pi * 1.6)
    d.stroke(c, rgb("#4a3b6b"), 12)
    for a in (math.pi * 1.0, 0, math.pi * .5):
        limb(c, [(0, 0), (290 * math.cos(a), 290 * math.sin(a))], 44, "#150d26")
    d.circle(c, 0, 0, 84)
    fill(c, "#241838")
    c.restore()
    for q in (-1, 1):                                                        # hands on the wheel
        d.circle(c, 960 + q * 262, 930, 46)
        fill(c, faces.skin_of(spec["who"], spec.get("tired", 0))[0 if q > 0 else 1])


def _behind_the_wheel(c, t, spec, look, closed):
    """Somebody sitting in a car, seen through the windscreen: at night, or by day with another tone. "wheel": false is a passenger."""
    _ground(c, spec.get("tone", "navy"), 960, 420, 1300)
    for q in (-1, 1) if spec.get("tone", "navy") == "navy" else ():          # lit windows of the houses behind, by night
        for i, (x, y) in enumerate(((620, 250), (760, 250), (620, 380), (880, 330))):
            c.rectangle(960 + q * x - 34, y, 68, 58)
            fill(c, "#ffd27a", .5 if i % 2 else .22)
    d.rrect(c, 640, 250, 640, 900, 120)                                      # the seat
    fill(c, "#2a1f3f")
    d.rrect(c, 770, 150, 380, 240, 80)
    fill(c, "#352850")
    faces.bust(c, 960, 500, 1.75, spec["who"], spec.get("wear"), 5 * math.sin(t * 1.4), mood=spec.get("mood", "calm"),
               tired=spec.get("tired", 0), look=look, closed=closed, tilt=.02 * math.sin(t * .8) + (.05 if spec.get("mood") == "sad" else 0))
    if spec.get("wheel", True):
        _wheel(c, t, spec)
    frame = "#4b1428" if spec.get("wear") != "yellow" else "#8a6420"
    d.poly(c, [(0, 0), (1920, 0), (1920, 96), (0, 96)])                      # roof and pillars
    fill(c, frame)
    for q in (-1, 1):
        d.poly(c, [(960 + q * 960, 0), (960 + q * 700, 90), (960 + q * 880, 1080), (960 + q * 960, 1080)])
        fill(c, frame)
        d.poly(c, [(960 + q * 720, 90), (960 + q * 700, 90), (960 + q * 880, 1080), (960 + q * 900, 1080)])
        fill(c, "#7f2a45")
    d.rrect(c, 850, 70, 220, 62, 24)
    fill(c, "#150d26")
    d.poly(c, [(420, 96), (560, 96), (340, 1080), (150, 1080)])              # light on the glass
    fill(c, "#ffffff", .05)
    _dark_edges(c, 960, 480, 420, 1200, .7)


def face(c, t, dur, spec, reveals):
    """One person looking at the viewer: head and shoulders, just the eyes, in bed from above, or in a burst of shock."""
    tired, mood, shot = spec.get("tired", 0), spec.get("mood", "calm"), spec.get("shot", "bust")
    at = {"left": -.8, "right": .8}.get(spec.get("look"), 0)
    look = (at + .18 * math.sin(t * .9) + (.0 if at else .25 * math.sin(t * .37)), (-.45 if mood == "think" else .1) + .08 * math.sin(t * 1.3))
    closed = 0 if mood in ("surprised", "asleep") else faces.blink(t, tired)
    if shot == "eyes":
        _eyes(c, t, spec, look, closed)
    elif shot == "bed":
        _bed(c, t, spec, look, closed)
    elif shot == "car":
        _behind_the_wheel(c, t, spec, look, closed)
    else:
        x = SIDE[_side(spec)]
        shake = 0
        if not spec.get("_no_bg"):
            _ground(c, spec.get("tone") or MOOD_TONE[mood], x)
        if shot == "burst":
            k = d.pop(d.win(t, 0, .35))
            for r0, r1, col, seed in ((600, 1050, "#ff8a3d", 3), (470, 820, "#ffd45c", 5), (400, 620, "#fff3b8", 7)):
                _burst(c, x, 560, r0 * k, r1 * k, t, col, seed)
            shake = 7 * (1 - d.win(t, 0, .7)) * math.sin(t * 60)
        elif not spec.get("_no_bg"):
            _dust(c, t)
            for r in (540, 420):
                d.circle(c, x, 520, r)
                fill(c, "#ffffff", .05)
        ribbon = any(p["kind"] == "day" for p in spec.get("pops", []))         # it needs the space over the head
        size = 1.95 if ribbon else 2.25 if shot == "burst" else 2.35
        faces.bust(c, x + shake, 600 if ribbon else 500, size, spec["who"], spec.get("wear"), 6 * math.sin(t * 1.5), mood=mood, tired=tired,
                   look=look, closed=closed, tilt=.02 * math.sin(t * .8) + (.07 if mood in ("sad", "think") else 0))
    parts.heading(c, t, spec.get("title", ""), start=.1)


def idea(c, t, dur, spec, reveals):
    """One glowing thing on a dark ground, with a small tag under it."""
    tone, x = spec.get("tone", "purple"), {"left": 680, "center": 960, "right": 1240}[_side(spec)]
    if not spec.get("_no_bg"):
        _ground(c, tone, x, 480, 1000)
        _dust(c, t)
    y = 470 if spec.get("label") else 520
    for r in (400, 320):
        d.circle(c, x, y, r + 6 * math.sin(t * 1.5))
        fill(c, "#ffffff", .045)
    parts.glow(c, x, y, 560, d_mix(TONES[tone][0], "#ffffff", .3), .4)
    k = d.pop(d.win(t, 0, .45))
    c.save()
    c.translate(x, y + 9 * math.sin(t * 1.2))
    c.scale(k, k)
    things.thing(c, spec["thing"], 0, 0, 325, t)
    c.restore()
    if spec.get("label") and t > .35:
        pops.tag(c, spec["label"], x, 930, 60, 1300, t - .35)
    parts.heading(c, t, spec.get("title", ""), start=.1)


def split(c, t, dur, spec, reveals):
    """Two or three slanted panels; the things or faces in them come in one after another."""
    items, n = spec["items"], len(spec["items"])
    w = d.W / n
    if not spec.get("_no_bg"):
        c.set_source_rgb(*rgb("#12082e"))
        c.paint()
    for i, (it, at) in enumerate(zip(items, reveals)):
        k = 1 - (1 - d.win(t, .1 * i, .3)) ** 3
        since = t - (at if i else .1)
        if k <= 0:
            continue
        left, right = (-90, 0) if i == 0 else (i * w, 70), (d.W + 90, 0) if i == n - 1 else ((i + 1) * w, 70)
        c.save()
        c.translate(0, (1 - k) * d.H * (1 if i % 2 else -1))
        edge = [(left[0] + left[1], 0), (right[0] + right[1], 0), (right[0] - right[1], d.H), (left[0] - left[1], d.H)]
        c.save()
        d.poly(c, edge)
        c.clip()
        x = (i + .5) * w
        tone = it.get("tone") or ("orange", "blue", "green")[i]
        a, b = TONES[tone]
        g = cairo.RadialGradient(x, 480, 0, x, 480, 900)
        g.add_color_stop_rgb(0, *rgb(d_mix(a, "#ffffff", .18)))
        g.add_color_stop_rgb(1, *rgb(b))
        c.set_source(g)
        c.paint()
        inside = 1 - (1 - d.win(since, 0, .35)) ** 3                      # it rises into its panel when it is spoken about
        c.translate(0, (1 - inside) * d.H * 1.1)
        if inside <= 0:
            pass
        elif "who" in it:
            mood, tired = it.get("mood", "calm"), it.get("tired", 0)
            faces.bust(c, x, 470, 1.62 if n == 3 else 1.95, it["who"], it.get("wear"), 5 * math.sin(t * 1.5 + i), mood=mood, tired=tired,
                       look=(.2 * math.sin(t * .9 + i), .1), closed=0 if mood in ("surprised", "asleep") else faces.blink(t + i, tired))
        else:
            for r in (270, 205):
                d.circle(c, x, 470, r)
                fill(c, "#ffffff", .09)
            things.thing(c, it["thing"], x, 470, 205 if n == 3 else 250, t)
        c.restore()
        if i:
            c.move_to(*edge[0])
            c.line_to(*edge[3])
            d.stroke(c, rgb("#ffffff"), 14)
        c.restore()
        if it.get("label") and since > .25:
            pops.tag(c, it["label"], x - 30 * (n == 3), 900, 50, w - 230, since - .25)
    parts.heading(c, t, spec.get("title", ""), start=.1)


def alone(c, t, dur, spec, reveals):
    """One small person in a circle of light, with nothing around them, or only eyes."""
    if not spec.get("_no_bg"):
        c.set_source_rgb(*rgb("#0b0526"))
        c.paint()
        _dust(c, t, 24)
    flicker = 1 + .05 * math.sin(t * 7) * math.sin(t * 3.1)
    d.poly(c, [(880, -20), (1040, -20), (1330, 860), (590, 860)])
    g = cairo.LinearGradient(0, 0, 0, 860)
    g.add_color_stop_rgba(0, 1, .94, .66, .38 * flicker)
    g.add_color_stop_rgba(1, 1, .94, .66, .10 * flicker)
    c.set_source(g)
    c.fill()
    c.save()
    c.translate(960, 860)
    c.scale(1, .2)
    d.circle(c, 0, 0, 370)
    c.restore()
    fill(c, "#ffd45c")
    parts.glow(c, 960, 860, 560, "#ff9d5c", .35)
    cast.character(c, 940, 872, .78, spec["who"], t, spec.get("do", "stand"), spec.get("mood", "sad"), spec.get("holds"),
                   wear=spec.get("wear"), tired=spec.get("tired", 0))
    if spec.get("eyes"):
        spots = ((200, 300), (420, 520), (170, 690), (500, 210), (1500, 260), (1720, 480), (1460, 600), (1760, 760), (1640, 150))
        for i, (x, y) in enumerate(spots):
            k = d.win(t, .4 + i * .25, .3) * (0 if (t + i * .7) % 3.7 < .14 else 1)
            for q in (-1, 1):
                squircle(c, x + q * 27, y, 17, max(.5, 21 * k))
                fill(c, "#c79bff", .85 * k)
                d.circle(c, x + q * 27 + (6 if x < 960 else -6), y + 3, 8 * k)
                fill(c, faces.INK, k)
    parts.heading(c, t, spec.get("title", ""), start=.1)


SHOTS = {"face": face, "idea": idea, "split": split, "alone": alone}
