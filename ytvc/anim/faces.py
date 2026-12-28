"""The people of the bold style seen from the front: a big face that looks at the viewer, for close-ups."""
import math

import cairo

from . import draw as d
from . import parts
from .cast import FURS, NEANDERTHALS, PALE, PEOPLE, blob, d_mix, fill, limb, rgb

INK, MOUTH = "#1b0b33", "#6b1f3a"
SHIRT = {"man": "#fff0d8", "woman": "#fff0d8", "child": "#ffffff", "elder": "#ffb03a", "teen": "#ffffff", "host": "#ffffff",
         "scientist": "#8fc0ee", "scholar": "#fff0d8", "lady": "#fff0d8", "neanderthal": "#fff0d8",
         "neanderthalwoman": "#fff0d8", "neighbor": "#fff0d8", "janitor": "#c9d6f2", "girl": "#ffffff"}
TIE = {"host": "#e23d52", "scientist": "#3a3560"}
# mood: (inner end of the brow, outer end, height of the brows, bend of the mouth, its half width)
MOODS = {"calm": (0, 0, -54, 3, 22), "happy": (-4, 2, -58, 20, 30), "sad": (-13, 9, -56, -12, 22),
         "worried": (-15, 7, -60, -6, 16), "think": (4, -10, -56, 0, 16), "angry": (13, -9, -48, -12, 22),
         "surprised": (-4, 2, -62, 0, 0), "asleep": (0, 4, -42, 6, 20)}
LIDS = (0, .26, .42, .54)                                       # how far the lids hang, by how tired


def squircle(c, x, y, a, b, n=2.5):
    """A rounded box, between an ellipse (n = 2) and a rectangle; heads, eyes and pillows are made of it."""
    c.new_sub_path()
    for i in range(72):
        u, v = math.cos(i * math.pi / 36), math.sin(i * math.pi / 36)
        c.line_to(x + a * math.copysign(abs(u) ** (2 / n), u), y + b * math.copysign(abs(v) ** (2 / n), v))
    c.close_path()


def across(c, x0, x1, *stops):
    """A gradient from left to right as the source; stops are (position, colour) or (position, colour, alpha)."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for at, col, *a in stops:
        g.add_color_stop_rgba(at, *rgb(col), a[0] if a else 1)
    c.set_source(g)


def skin_of(who, tired):
    return tuple(d_mix(a, b, .13 * tired) for a, b in zip(PEOPLE[who]["skin"], PALE))


def eye(c, x, y, s, look, lid, tired, col, wide=False):
    """
    One eye, about 60 wide at scale 1.

    Parameters:
    look (tuple): Where it looks, -1 to 1 across and down.
    lid (float): How far it is closed, 0 to 1.
    col (str): The colour of the lid.
    """
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    k = 1.22 if wide else 1
    if tired:
        c.move_to(-26, 36)
        c.curve_to(-10, 50 + 5 * tired, 10, 50 + 5 * tired, 26, 36)
        c.curve_to(10, 44, -10, 44, -26, 36)
        fill(c, "#5b2f6b", .22 + .14 * tired)
    if lid > .9:
        c.move_to(-30, 4)
        c.curve_to(-14, 22, 14, 22, 30, 4)
        d.stroke(c, rgb(INK), 7)
        for lx in (-24, 0, 24):
            c.move_to(lx, 14 - abs(lx) * .2)
            c.line_to(lx * 1.25, 25 - abs(lx) * .2)
            d.stroke(c, rgb(INK), 4)
        c.restore()
        return
    squircle(c, 0, 0, 30 * k, 36 * k, 2.2)
    fill(c, "#fffdf6")
    c.save()
    squircle(c, 0, 0, 30 * k, 36 * k, 2.2)
    c.clip()
    if tired > 1:
        for a in (.2, .5, 2.7, 3.0, 3.4, 5.9):
            c.move_to(36 * math.cos(a), 38 * math.sin(a))
            c.curve_to(28 * math.cos(a + .1), 28 * math.sin(a + .1), 26 * math.cos(a - .1), 26 * math.sin(a - .1),
                       20 * math.cos(a), 20 * math.sin(a))
            d.stroke(c, rgb("#ff7a7a"), 2)
    px, py = look[0] * 10, look[1] * 10
    r = 14 if wide else 19
    d.circle(c, px, py, r)
    fill(c, "#5a2f1c")
    d.circle(c, px, py, r * .66)
    fill(c, INK)
    d.circle(c, px + 6, py - 8, 5.5)
    fill(c, "#ffffff")
    d.circle(c, px - 5, py + 7, 2.6)
    fill(c, "#ffffff", .8)
    top = -36 * k + 72 * k * lid
    c.rectangle(-40, -60, 80, 60 + top)
    fill(c, col)
    c.restore()
    if lid > .03:
        w = 28 * min(1, lid * 2.5)
        c.move_to(-w, top)
        c.curve_to(-10, top + 5, 10, top + 5, w, top)
        d.stroke(c, rgb(INK), 5)
    c.restore()


def blink(t, tired):
    """How far the eyes are closed by a blink at time t; tired people blink slower and more often."""
    every, takes = 3.3 - .45 * tired, .16 + .16 * tired
    x = ((t + .9) % every) / takes
    return math.sin(math.pi * x) ** .6 if x < 1 else 0


def _hair_behind(c, who, hair, tired):
    base = hair[0]
    if who == "woman":
        for q in (-1, 1):                                       # long hair on both sides, clear of the chin
            blob(c, [(q * 60, -120), (q * 150, -70), (q * 168, 90), (q * 140, 214), (q * 98, 190), (q * 92, 60)])
            fill(c, base)
        d.circle(c, 0, -178, 62)
        fill(c, base)
        d.circle(c, 14, -190, 34)
        fill(c, hair[1])
    if who == "girl":                                           # two tails
        for q in (-1, 1):
            blob(c, [(q * 110, -40), (q * 176, -50), (q * 196, 40), (q * 168, 128), (q * 132, 90), (q * 118, 20)])
            fill(c, base)
            d.circle(c, q * 128, -30, 20)
            fill(c, "#ffd45c")
    if who == "janitor":
        for q in (-1, 1):
            squircle(c, q * 114, -14, 30, 52)
            fill(c, base)
        return
    if who == "lady":                                           # curls beside the cheeks
        for q in (-1, 1):
            for y, r in ((10, 30), (52, 26), (88, 21)):
                d.circle(c, q * 134, y, r)
                fill(c, base if y != 52 else d_mix(*hair, .3))
    if who == "scientist":
        for q in (-1, 1):
            squircle(c, q * 112, -24, 34, 52)
            fill(c, base)
    elif who == "elder":
        for q in (-1, 1):
            squircle(c, q * 112, 10, 34, 62)
            fill(c, d_mix(base, hair[1], .5))
    else:
        squircle(c, 0, -26, 128, 122, 2.4)
        fill(c, base)
    if who in ("scientist", "elder"):
        return
    for a, ln in ((-.95, 74), (-.35, 92), (.2, 96), (.7, 96), (-1.35, 56), (1.15, 74))[:2 * tired]:
        ln *= .52 + .07 * tired
        c.save()
        c.translate(112 * math.sin(a), -46 - 100 * math.cos(a))
        c.rotate(a * 1.1)
        c.move_to(-26, 16)
        c.curve_to(-14, -ln * .4, 0, -ln * .8, 8, -ln)
        c.curve_to(12, -ln * .5, 20, -4, 26, 16)
        c.close_path()
        fill(c, base)
        c.restore()


def _hairline(c, who, hair):
    """The hair that lies on the forehead; drawn inside the head."""
    c.move_to(150, -160)
    if who in ("man", "woman", "girl"):
        c.line_to(132, -44)                                     # high enough to leave both brows free
        c.curve_to(112, -80, 80, -104, 42, -102)
        c.curve_to(0, -98, -50, -86, -96, -80)
        c.curve_to(-106, -44, -110, -10, -114, 24)
    elif who in ("teen", "child"):
        c.line_to(120, -60)
        c.curve_to(60, -96, -50, -96, -104, -50)
        c.line_to(-116, 0)
    elif who == "lady":                                         # a middle parting
        c.line_to(134, 10)
        c.curve_to(118, -50, 60, -84, 0, -116)
        c.curve_to(-60, -84, -118, -50, -134, 10)
    elif who == "scholar":
        c.line_to(124, -40)
        c.curve_to(70, -86, -70, -86, -124, -40)
    elif who == "host":
        c.line_to(120, -40)
        c.curve_to(90, -92, 10, -104, -56, -84)
        c.curve_to(-90, -76, -104, -40, -112, 0)
    else:
        c.new_path()
        return
    c.line_to(-150, 24)
    c.line_to(-150, -160)
    c.close_path()
    across(c, -120, 130, (0, hair[0]), (.55, hair[0]), (1, hair[1] if who != "host" else hair[0]))
    c.fill()


def _hair_top(c, who, hair, in_bed):
    shape = {"man": [(-110, -104), (-70, -164), (20, -176), (108, -150), (136, -92), (96, -86), (0, -116)],
             "woman": [(-126, -70), (-100, -150), (0, -172), (104, -150), (130, -70), (90, -92), (0, -116)],
             "teen": [(-104, -76), (-90, -150), (0, -190), (116, -196), (132, -120), (100, -74), (0, -100)],
             "child": [(-126, -56), (-136, -140), (-78, -140), (-60, -204), (0, -160), (52, -214), (76, -150), (140, -150),
                       (126, -56), (70, -92), (30, -66), (-20, -96), (-60, -62)],
             "host": [(-128, -40), (-126, -130), (0, -164), (126, -130), (128, -40), (100, -96), (0, -118), (-96, -90)]}.get(who)
    if shape:
        blob(c, shape)
        across(c, -120, 140, (0, hair[0]), (.5, hair[0]), (1, hair[1] if who != "host" else d_mix(*hair, .4)))
        c.fill()
    if who == "girl":
        blob(c, [(-128, -40), (-116, -138), (0, -172), (116, -138), (132, -50), (92, -92), (0, -114), (-86, -84)])
        across(c, -120, 140, (0, hair[0]), (.5, hair[0]), (1, hair[1]))
        c.fill()
    if who == "neighbor":                                       # curls under a knitted hat
        for q in (-1, 1):
            for y, r in ((-46, 26), (-14, 22)):
                d.circle(c, q * 122, y, r)
                fill(c, hair[0])
        if in_bed:                                              # no hat in bed, so the curls go over the top
            for x, y, r in ((-108, -84, 34), (-72, -118, 38), (-26, -136, 42), (26, -136, 42), (72, -118, 38), (108, -84, 34)):
                d.circle(c, x, y, r)
                fill(c, hair[0])
        else:
            d.circle(c, 0, -226, 34)
            fill(c, "#ffc75f")
            blob(c, [(-134, -76), (-122, -176), (0, -232), (122, -176), (134, -76), (0, -100)])
            across(c, -120, 130, (0, "#1f6b64"), (.4, "#2f8f7a"), (1, "#5fc9a8"))
            c.fill()
            limb(c, [(-114, -84), (-50, -102), (50, -102), (114, -84)], 42, "#ffc75f")
            for x in range(-100, 101, 25):
                limb(c, [(x, -78 - 12 * (1 - abs(x) / 100)), (x, -104 - 12 * (1 - abs(x) / 100))], 5, "#e09a3a")
    if who == "janitor" and not in_bed:                         # the cap
        blob(c, [(-128, -80), (-116, -176), (0, -210), (116, -176), (128, -80), (0, -104)])
        across(c, -120, 130, (0, "#2f4778"), (.4, "#3f5f9a"), (1, "#6f92d0"))
        c.fill()
        blob(c, [(-120, -92), (0, -122), (120, -92), (104, -62), (0, -78), (-104, -62)])
        fill(c, "#2a3e6c")
    if who == "scholar":                                        # short curls
        for i in range(9):
            a = math.pi * (1.04 + i * .115)
            d.circle(c, 122 * math.cos(a), -46 + 104 * math.sin(a), 34)
            fill(c, hair[0] if i < 6 else d_mix(*hair, .45))
    if who == "lady":
        blob(c, [(-134, -30), (-120, -140), (0, -172), (120, -140), (134, -30), (90, -96), (0, -128), (-90, -96)])
        across(c, -120, 140, (0, hair[0]), (.5, hair[0]), (1, hair[1]))
        c.fill()
        c.move_to(0, -150)
        c.line_to(0, -112)
        d.stroke(c, rgb(d_mix(hair[0], "#000000", .3)), 5)
    if who in NEANDERTHALS or (who == "elder" and in_bed):     # long and wild
        blob(c, [(-150, 60), (-146, -110), (-70, -186), (40, -190), (140, -120), (152, 60), (116, 40), (104, -60), (30, -104), (-60, -96), (-112, -40), (-118, 40)])
        across(c, -130, 140, (0, hair[0]), (.5, hair[0]), (1, hair[1]))
        c.fill()
    if who == "elder" and not in_bed:                           # the hat
        blob(c, [(-104, -96), (-92, -206), (0, -222), (92, -206), (104, -96), (0, -84)])
        across(c, -110, 110, (0, "#7b2d6b"), (.4, "#a63d78"), (1, "#e0608a"))
        c.fill()
        c.rectangle(-97, -126, 194, 26)
        fill(c, "#ffc75f")
        blob(c, [(-180, -92), (0, -124), (180, -92), (176, -66), (0, -84), (-176, -66)])
        fill(c, "#7b2d6b")


def head(c, x, y, s, who, mood="calm", tired=0, look=(0, 0), closed=0.0, tilt=0.0, in_bed=False):
    """
    A head from the front, about 270 wide and 330 tall at scale 1, centred on the eyes.

    Parameters:
    mood (str): One of MOODS.
    tired (int): 0 to 3: heavy lids, red eyes, bags, pale skin, messy hair.
    look (tuple): Where the eyes look, -1 to 1 across and down.
    closed (float): How far a blink has closed the eyes, 0 to 1.
    in_bed (bool): No hat and no glasses.
    """
    skin, hair = skin_of(who, tired), PEOPLE[who]["hair"]
    base, dark, lit = skin
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s, s)
    _hair_behind(c, who, hair, tired)
    for q in (-1, 1):
        squircle(c, q * 122, 14, 24, 32)
        fill(c, dark if q < 0 else base)
        squircle(c, q * 122, 16, 12, 18)
        fill(c, d_mix(dark, "#7a2f3f", .4))
        if who == "woman":
            d.circle(c, q * 128, 58, 11)
            fill(c, "#ffd672")

    def shape():
        blob(c, [(-122, -120), (0, -150), (122, -120), (128, 20), (96, 112), (0, 146), (-96, 112), (-128, 20)])
    shape()
    across(c, -120, 120, (0, dark), (.35, base), (.72, base), (1, lit))
    c.fill()
    c.save()
    shape()
    c.clip()
    g = cairo.LinearGradient(0, 60, 0, 130)
    g.add_color_stop_rgba(0, *rgb(dark), 0)
    g.add_color_stop_rgba(1, *rgb(dark), .5)
    c.set_source(g)
    c.paint()
    for q in (-1, 1):
        parts.glow(c, q * 72, 58, 44, "#ff5a5a", .42 if tired < 2 else .18)
    _hairline(c, who, hair)
    c.restore()
    _hair_top(c, who, hair, in_bed)

    lid = 1 if mood == "asleep" else 0 if mood == "surprised" else LIDS[tired]
    lid = max(lid, lid + (1 - lid) * closed)
    for q in (-1, 1):
        eye(c, q * 50, 2, 1, look, lid, tired, d_mix(base, dark, .55), mood == "surprised")
    if who in ("scientist", "janitor") and not in_bed:
        for q in (-1, 1):
            squircle(c, q * 50, 2, 44, 46, 2.4)
            d.stroke(c, rgb("#2a1a4a"), 7)
        c.move_to(-8, -4)
        c.curve_to(-3, -10, 3, -10, 8, -4)
        d.stroke(c, rgb("#2a1a4a"), 7)
    inner, outer, by, bend, wide = MOODS[mood]
    by += 3 * tired * (mood != "surprised")
    for q in (-1, 1):
        i, o = (inner, outer) if mood != "think" or q > 0 else (0, 4)       # one brow up
        c.move_to(q * 24, by + i)
        c.curve_to(q * 42, by + (i + o) / 2 - 8, q * 62, by + (i + o) / 2 - 6, q * 78, by + o)
        d.stroke(c, rgb(hair[1] if who in ("scientist", "elder") else hair[0]), 13)
    c.move_to(-9, 38)
    c.curve_to(-14, 52, 14, 52, 9, 38)
    d.stroke(c, rgb(dark), 6)
    if who == "elder":                                          # beard and moustache
        blob(c, [(-126, 30), (-96, 62), (0, 58), (96, 62), (126, 30), (104, 150), (0, 214), (-104, 150)])
        across(c, -120, 120, (0, hair[1]), (.4, hair[0]), (1, hair[0]))
        c.fill()
    if who in NEANDERTHALS:                                     # a heavy brow and a broad nose
        blob(c, [(-104, -58), (0, -46), (104, -58), (100, -26), (0, -20), (-100, -26)])
        fill(c, d_mix(base, dark, .55))
        limb(c, [(-88, -46), (-22, -36)], 15, hair[0])
        limb(c, [(22, -36), (88, -46)], 15, hair[0])
        blob(c, [(-24, 4), (24, 4), (44, 46), (0, 64), (-44, 46)])
        fill(c, d_mix(base, dark, .35))
    if who == "janitor":                                        # stubble
        blob(c, [(-122, 34), (-84, 66), (0, 62), (84, 66), (122, 34), (100, 116), (0, 152), (-100, 116)])
        fill(c, hair[0], .7)
    if who == "neanderthal":                                    # a beard
        blob(c, [(-128, 20), (-92, 76), (0, 62), (92, 76), (128, 20), (112, 136), (0, 194), (-112, 136)])
        across(c, -120, 120, (0, hair[0]), (.6, hair[0]), (1, hair[1]))
        c.fill()
    if who == "scholar":                                        # a short beard
        blob(c, [(-128, 24), (-88, 66), (0, 60), (88, 66), (128, 24), (108, 130), (0, 178), (-108, 130)])
        across(c, -120, 120, (0, hair[0]), (.6, hair[0]), (1, hair[1]))
        c.fill()
    if mood == "surprised":
        squircle(c, 0, 90, 24, 27)
        fill(c, MOUTH)
        c.save()
        squircle(c, 0, 90, 24, 27)
        c.clip()
        squircle(c, 0, 112, 20, 14)
        fill(c, "#ff6f7f")
        c.restore()
    else:
        skew = 5 if mood == "think" else 0
        c.move_to(-wide, 84 - bend * .3 + skew)
        c.curve_to(-wide * .4, 84 + bend * .8, wide * .4, 84 + bend * .8, wide, 84 - bend * .3 - skew)
        d.stroke(c, rgb(MOUTH), 8)
    c.restore()


def _fur_collar(c, sag, base, dark, lit):
    """Tufts of fur around the neck and a few spots."""
    for ring, (rx, ry, col) in enumerate(((150, 120, dark), (112, 96, base))):
        for i in range(13):
            a = math.pi * i / 12
            x, y = rx * math.cos(a), 168 + sag + ry * math.sin(a)
            c.save()
            c.translate(x, y)
            c.rotate(a - math.pi / 2)
            blob(c, [(-26, -20), (26, -20), (16, 26), (0, 54), (-16, 26)])
            c.restore()
            fill(c, lit if i < 4 and ring else col)
    for x, y in ((-150, 260), (-120, 350), (140, 330), (60, 380), (-30, 400), (170, 240)):
        d.circle(c, x, y, 13)
        fill(c, dark)


def _coat_of(who, wear):
    return FURS if wear == "furs" or who in NEANDERTHALS else parts.TONES[wear] if wear else PEOPLE[who]["coat"]


def _torso(c, sag, tones):
    base, dark, lit = tones
    blob(c, [(-90, 150 + sag), (90, 150 + sag), (196, 190 + sag), (224, 420), (224, 700), (-224, 700), (-224, 420),
             (-196, 190 + sag)])
    across(c, -210, 210, (0, dark), (.3, base), (.75, base), (1, lit))
    c.fill()


def back(c, x, y, s, who, wear=None, breathe=0.0, tilt=0.0):
    """Head and shoulders of somebody who looks away from us; (x, y) is where the eyes would be."""
    hair, (base, dark, _) = PEOPLE[who]["hair"], PEOPLE[who]["skin"]
    c.save()
    c.translate(x, y + breathe)
    c.scale(s, s)
    c.rectangle(-38, 80, 76, 104)
    fill(c, dark)
    _torso(c, 0, _coat_of(who, wear))
    blob(c, [(-70, 146), (0, 138), (70, 146), (56, 176), (0, 186), (-56, 176)])     # the collar
    fill(c, _coat_of(who, wear)[1])
    c.rotate(tilt)
    _hair_behind(c, who, hair, 0)
    for q in (-1, 1):
        squircle(c, q * 122, 14, 24, 32)
        fill(c, dark if q < 0 else base)
    blob(c, [(-126, -120), (0, -156), (126, -120), (134, 20), (98, 112), (0, 134), (-98, 112), (-134, 20)])
    across(c, -120, 130, (0, hair[0]), (.6, hair[0]), (1, hair[1]))
    c.fill()
    _hair_top(c, who, hair, False)
    c.restore()


def arms(c, x, y, s, who, wear=None, do="rest", t=0.0, table=330, tired=0, holds=None):
    """
    The arms of a bust(), drawn over the table in front of it.

    Parameters:
    do (str): rest (on the table), cheeks (the head in both hands), chin, hold (something, in both hands) or up (hurray).
    table (float): How far below the eyes the table is, at scale 1.
    holds (str | None): The thing between the hands for "hold".
    """
    base, dark, lit = _coat_of(who, wear)
    skin, sway = skin_of(who, tired), 4 * math.sin(t * 1.7)
    poses = {"rest": ((236, table - 14), (84, table + 6)), "cheeks": ((178, table), (108, 98)), "chin": ((178, table), (44, 142)),
             "hold": ((232, table - 26), (92, table - 84 + sway)), "up": ((292, 130 + sway), (258, -96 + 5 * sway))}
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if holds:
        from . import things                                    # things.py draws with this module's helpers
        things.thing(c, holds, 0, table - 92 + sway, 84, t)
    for q in (-1, 1):
        pose = "rest" if do == "chin" and q < 0 else do
        elbow, hand = poses[pose]
        col = dark if q < 0 else d_mix(base, lit, .25)
        shoulder = (q * 186, 236)
        limb(c, [shoulder, (q * elbow[0], elbow[1]), (q * hand[0], hand[1])], 62, col)
        ax, ay = q * (hand[0] + (elbow[0] - hand[0]) * .12), hand[1] + (elbow[1] - hand[1]) * .12
        d.circle(c, ax, ay, 30)                                 # the cuff
        fill(c, SHIRT[who])
        d.circle(c, q * hand[0], hand[1], 31)
        fill(c, skin[1] if q < 0 else skin[0])
        for i in range(3):                                      # fingers, towards the middle or up the cheek
            fx, fy = ((-q * 24, (i - 1) * 17) if pose in ("rest", "hold") else (q * (i - 1) * 15, -26))
            d.circle(c, q * hand[0] + fx, hand[1] + fy, 12)
            fill(c, skin[1] if q < 0 else skin[0])
    c.restore()


def bust(c, x, y, s, who, wear=None, breathe=0.0, **face):
    """Head and shoulders; (x, y) is the middle of the eyes, `face` as for head()."""
    tired = face.get("tired", 0)
    furs = wear == "furs" or who in NEANDERTHALS
    base, dark, lit = _coat_of(who, wear)
    neck = skin_of(who, tired)[1]
    sag = 4 * tired
    c.save()
    c.translate(x, y + breathe)
    c.scale(s, s)
    c.rectangle(-36, 100, 72, 84)
    fill(c, neck)
    _torso(c, sag, (base, dark, lit))
    blob(c, [(-50, 146), (50, 146), (46, 200), (0, 300), (-46, 200)])
    fill(c, neck if furs else SHIRT[who])
    if who in TIE and not furs:
        d.poly(c, [(-15, 190), (15, 190), (20, 290), (0, 320), (-20, 290)])
        fill(c, TIE[who])
    blob(c, [(-38, 136), (38, 136), (30, 178), (0, 196), (-30, 178)])
    fill(c, neck)
    if furs:
        _fur_collar(c, sag, base, dark, lit)
        face = dict(face, in_bed=True)                          # no hat and no glasses in the Ice Age
    else:
        for q in (-1, 1):
            c.move_to(q * 50, 158 + sag)
            c.curve_to(q * 56, 220, q * 20, 280, 0, 330)
            d.stroke(c, rgb(dark if q < 0 else d_mix(base, dark, .5)), 9)
        c.move_to(0, 330)
        c.line_to(0, 700)
        d.stroke(c, rgb(dark), 5)
    c.restore()
    head(c, x, y + breathe * .5 + sag * s, s, who, **face)
