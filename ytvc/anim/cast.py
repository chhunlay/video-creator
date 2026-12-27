"""The characters of the bold style: people built from the same jointed body, shaded, who act out a scene."""
import math

import cairo

from . import draw as d
from .spec import CARRIED, HELD


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def fill(c, h, alpha=1.0):
    d.fill(c, rgb(h), alpha)


def blob(c, pts):
    """A closed smooth shape through the middles of the sides of `pts`."""
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:] + pts[:1])]
    c.move_to(*mid[-1])
    for i, p in enumerate(pts):
        s, e = mid[i - 1], mid[i]
        c.curve_to(s[0] + (p[0] - s[0]) * 2 / 3, s[1] + (p[1] - s[1]) * 2 / 3,
                   e[0] + (p[0] - e[0]) * 2 / 3, e[1] + (p[1] - e[1]) * 2 / 3, *e)
    c.close_path()


def solid(c, pts, tones, back, front):
    """A shape in (base, shadow, light): shadow left of the line `back`, light right of the line `front`."""
    base, dark, lit = tones
    blob(c, pts)
    fill(c, base)
    c.save()
    blob(c, pts)
    c.clip()
    for line, side, col in ((back, -900, dark), (front, 900, lit)):
        c.move_to(side, line[0][1] - 400)
        c.line_to(line[0][0], line[0][1] - 400)
        for p in line:
            c.line_to(*p)
        c.line_to(line[-1][0], line[-1][1] + 400)
        c.line_to(side, line[-1][1] + 400)
        c.close_path()
        fill(c, col)
    c.restore()


def limb(c, pts, w, col):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    d.stroke(c, rgb(col), w)


# coat, far/near leg and skin are (base, shadow, light)
PEOPLE = {
    "man": dict(size=1.0, head=1.0, coat=("#e4572e", "#b23a48", "#ff9558"), far="#1d2b5e", leg=("#2c4488", "#5b84d6"),
                skin=("#c9764f", "#a4533f", "#eb9d6c"), hair=("#2a1433", "#4b2458"), shoe="#1a0f33", sole="#ffd9a8"),
    "woman": dict(size=.96, head=1.0, coat=("#f2a93b", "#d47a2c", "#ffd672"), far="#7a2350", leg=("#a5325f", "#e0658a"),
                  skin=("#8d4f3a", "#6d3636", "#b87552"), hair=("#24103a", "#4a2370"), shoe="#2a0f3d", sole="#ffd9a8"),
    "child": dict(size=.70, head=1.28, coat=("#3f7be0", "#2c50b0", "#7fb4ff"), far="#3a2f6e",
                  leg=("#574a9e", "#8f82da"), skin=("#f2a57c", "#d17c66", "#ffc9a0"), hair=("#7a3420", "#b4552e"),
                  shoe="#c42f4b", sole="#ffffff"),
    "elder": dict(size=.97, head=1.0, coat=("#1f8f86", "#176b70", "#5fd6a8"), far="#2b1a55",
                  leg=("#3d2a78", "#7a4fb0"), skin=("#f08a68", "#d06a5c", "#ffb489"), hair=("#f7f2ff", "#cfc3ea"),
                  shoe="#2a0f3d", sole="#ff9a5c"),
    "teen": dict(size=.92, head=1.08, coat=("#d8433f", "#a52c45", "#ff8468"), far="#2b3a6b", leg=("#40589c", "#7d9ae0"),
                 skin=("#f0b08a", "#cf8570", "#ffd3ae"), hair=("#5a3320", "#8f5a34"), shoe="#f4efff", sole="#c42f4b"),
    "host": dict(size=1.0, head=1.0, coat=("#3b3f7d", "#282a5c", "#666cb8"), far="#1f2150", leg=("#333770", "#5a60aa"),
                 skin=("#eba47c", "#c97b66", "#ffcaa2"), hair=("#1c1230", "#54407c"), shoe="#140b28", sole="#6b5a8e"),
    "scientist": dict(size=.99, head=1.0, coat=("#e8e6f7", "#b3aed6", "#ffffff"), far="#3a3560", leg=("#544d85", "#8179bb"),
                      skin=("#b97850", "#935540", "#dba072"), hair=("#8d88ab", "#c3bfdc"), shoe="#2a1a3d", sole="#c9b8a0"),
}
PEOPLE["scholar"] = dict(size=.98, head=1.0, coat=("#8a5fc0", "#653f98", "#b793e6"), far="#4a2f6e", leg=("#5a3a86", "#7f5cb0"),
                         skin=("#d99468", "#b37353", "#f5bd8f"), hair=("#3a241c", "#6a4632"), shoe="#5a3320", sole="#c98a62")
PEOPLE["lady"] = dict(size=.95, head=1.0, coat=("#6fa8c9", "#4a7fa6", "#a9d6ea"), far="#2f4a6e", leg=("#3f6488", "#5f8ab0"),
                      skin=("#f5c4a4", "#d99a86", "#ffe0c8"), hair=("#8a3f22", "#c46a38"), shoe="#3a2433", sole="#c9a080")
PEOPLE["neanderthal"] = dict(size=.90, head=1.12, coat=("#8a5a3c", "#643c2c", "#b9825a"), far="#a8705a", leg=("#d99a7c", "#f0bb9c"),
                             skin=("#e0a184", "#b97a66", "#f6c4a6"), hair=("#7d3a1c", "#b86232"), shoe="#4a2a20", sole="#8a5a3c")
PEOPLE["neanderthalwoman"] = dict(PEOPLE["neanderthal"], size=.86, hair=("#6b2f1c", "#a4552e"))
PEOPLE["neighbor"] = dict(size=.95, head=1.02, coat=("#8f93a8", "#6b6e86", "#b9bdd0"), far="#3a3f5a", leg=("#4f5a7d", "#7c88ad"),
                          skin=("#e8a87c", "#c98362", "#ffd0a6"), hair=("#3a2030", "#6a4052"), shoe="#6b4a38", sole="#c9a27a")
PEOPLE["janitor"] = dict(size=.96, head=1.0, coat=("#9a7650", "#74553b", "#c49d72"), far="#2f3a52", leg=("#46557a", "#6f80a8"),
                         skin=("#f0b795", "#cf907a", "#ffd9bd"), hair=("#d5d3de", "#f3f1f8"), shoe="#4a3428", sole="#a08468")
PEOPLE["girl"] = dict(PEOPLE["child"], coat=("#ff7f9f", "#d9557f", "#ffb0c2"), far="#8a3f5f", leg=("#fff0d8", "#ffffff"),
                      hair=("#2a1433", "#5a2f62"), shoe="#7a4fb0")
NEANDERTHALS = ("neanderthal", "neanderthalwoman")
FURS = ("#8a5a3c", "#643c2c", "#b9825a")         # base, shadow, light
PALE = ("#c9b3c4", "#8f7a9c", "#e2d3da")        # what tired skin fades towards
HEIGHT = 520                      # of the man at scale 1, hat and hair included
STEP = 5.2                        # walking pace, radians a second
WALK_SPEED = 270                  # pixels a second at scale 1 that match STEP, so feet don't slide
SEAT = 104                        # height of a stool


def _leg(c, hip, thigh, knee, p, near):
    """One leg from the hip; angles in radians from straight down, positive forwards."""
    k = (hip[0] + 86 * math.sin(thigh), hip[1] + 86 * math.cos(thigh))
    a = (k[0] + 88 * math.sin(thigh - knee), k[1] + 88 * math.cos(thigh - knee))
    limb(c, [hip, k, a], 42, p["leg"][0] if near else p["far"])
    if near:
        limb(c, [(hip[0] + 9, hip[1]), (k[0] + 9, k[1]), (a[0] + 8, a[1] - 10)], 12, p["leg"][1])
    c.save()
    c.translate(*a)
    c.rotate((knee - thigh) * .6)
    blob(c, [(-26, -16), (16, -18), (52, 6), (50, 24), (-26, 24)])
    fill(c, p["shoe"])
    c.rectangle(-23, 17, 73, 7)
    fill(c, p["sole"])
    c.restore()


def _arm(c, shoulder, up, fore, p, near):
    """One arm; returns where its hand is."""
    e = (shoulder[0] + 62 * math.sin(up), shoulder[1] + 62 * math.cos(up))
    h = (e[0] + 56 * math.sin(fore), e[1] + 56 * math.cos(fore))
    base, dark, lit = p["coat"]
    limb(c, [shoulder, e, h], 34, d_mix(base, lit, .18) if near else dark)
    if near:
        limb(c, [(shoulder[0] + 8, shoulder[1] + 2), (e[0] + 7, e[1] - 2)], 9, lit)
    d.circle(c, h[0] + 7 * math.sin(fore), h[1] + 7 * math.cos(fore), 17)
    fill(c, p["skin"][0] if near else p["skin"][1])
    return h


def d_mix(a, b, k):
    return "#" + "".join(f"{round(255 * v):02x}" for v in d.mix(rgb(a), rgb(b), k))


def _pose(do, t, holds):
    """(near upper, near fore, far upper, far fore) arm angles."""
    s = math.sin
    near, far = (.10 + .04 * s(t * 2), .30), (-.12, .08)
    if do == "walk":
        near, far = (-.5 * s(t * STEP), -.5 * s(t * STEP) + .5), (.5 * s(t * STEP), .5 * s(t * STEP) + .5)
    elif do == "talk":
        near, far = (.55 + .18 * s(t * 3.1), 1.75 + .4 * s(t * 4.3)), (.35, 1.5 + .25 * s(t * 3.7 + 1))
    elif do == "point":
        near = (1.42 + .03 * s(t * 3), 1.55 + .03 * s(t * 3))
    elif do == "wave":
        near = (1.85, 2.62 + .30 * s(t * 9))
    elif do == "sit":
        near, far = (.45, 1.25), (.35, 1.15)
    if holds:                       # the thing is carried in the far hand, so the near one stays free to act
        far = (.55, 1.62)
        if do in ("stand", "walk", "sit"):
            near = (.30, 1.35)
    return near + far


def _tired_eye(c, tired, wide):
    """The heavy lid and the bag of one eye, drawn over the eyeball at the origin."""
    r = 10.5 * wide
    deep = 4 + 3 * tired
    c.move_to(-11, 7)
    c.curve_to(-8, 9 + deep, 8, 9 + deep, 11, 7)
    c.curve_to(6, 13, -6, 13, -11, 7)
    fill(c, "#6a3f78", .45 + .12 * tired)
    c.save()
    d.circle(c, 0, 0, r + 1)
    c.clip()
    c.rectangle(-r - 2, -r - 2, 2 * r + 4, 2 * r * (.22, .38, .52)[tired - 1] + 2)
    fill(c, "#8c5a78")
    c.restore()


def _messy(c, p, tired):
    """Tufts of hair standing up, more and longer the more tired the person is."""
    for x, y, dx, dy in ((-30, -58, -16, -26), (6, -62, 8, -30), (-46, -38, -26, -10), (30, -60, 20, -20),
                         (-12, -62, -8, -32), (-50, -16, -24, 8))[:tired * 2]:
        k = .75 + .12 * tired
        nx, ny = -dy * .42, dx * .42                     # half the width of the tuft at its root
        c.move_to(x - nx, y - ny)
        c.curve_to(x - nx * .6 + dx * k * .5, y - ny * .6 + dy * k * .5, x + dx * k * .8, y + dy * k * .9, x + dx * k, y + dy * k)
        c.curve_to(x + nx * .8 + dx * k * .5, y + ny * .8 + dy * k * .5, x + nx, y + ny, x + nx, y + ny)
        c.close_path()
        fill(c, p["hair"][0])


def _glasses(c):
    for ex in (12, 41):
        d.circle(c, ex, -8, 15)
        d.stroke(c, rgb("#2a1a4a"), 4)
    limb(c, [(-3, -9), (-34, -14)], 4, "#2a1a4a")


def _face(c, p, who, mood, t, talking, tired=0):
    base, dark, lit = p["skin"]
    look = 1.5 * math.sin(t * .8)
    blink = (t + len(who)) % (3.1 - .4 * tired) < .12 + .12 * tired      # tired people blink slower and more often
    wide = {"surprised": 1.3, "sad": .9}.get(mood, 1.0)
    for ex in (12, 41):
        if blink:
            c.move_to(ex - 9, -7)
            c.curve_to(ex - 4, -2, ex + 4, -2, ex + 9, -7)
            d.stroke(c, rgb("#1f0c30"), 4.5)
            continue
        c.save()
        c.translate(ex, -8)
        d.circle(c, 0, 0, 10.5 * wide)
        fill(c, "#ffffff")
        d.circle(c, 2.5 + look, 1.5 if mood == "sad" else (-2.5 if mood == "think" else 0), 6)
        fill(c, "#1f0c30")
        if tired:
            _tired_eye(c, tired, wide)
        c.restore()
    # inner end of each brow is on the side of the nose bridge between the eyes (x = 27)
    inner, outer = {"happy": (-30, -29), "sad": (-34, -24), "think": (-28, -32), "surprised": (-37, -37),
                    "angry": (-20, -32)}[mood]
    brow = p["hair"][1] if who == "elder" else p["hair"][0]
    limb(c, [(2, outer), (20, inner)], 6.5, brow)
    limb(c, [(34, inner), (50, outer - (5 if mood == "think" else 0))], 6.5, brow)
    solid(c, [(42, -8), (64, -2), (62, 15), (42, 15)], (lit, dark, lit), [(30, 0)], [(60, 0)])
    d.circle(c, -2, 14, 9)
    fill(c, "#ff5a6e", .28)
    if who == "elder":
        blob(c, [(-20, 12), (16, 18), (54, 14), (56, 44), (28, 76), (-10, 62)])
        fill(c, p["hair"][0])
        blob(c, [(-20, 12), (4, 20), (6, 60), (-10, 62)])
        fill(c, p["hair"][1])
    if who == "scholar":                                 # a short beard
        blob(c, [(-22, 14), (14, 22), (54, 16), (54, 40), (24, 62), (-14, 54)])
        fill(c, p["hair"][0])
    if who == "scientist":
        _glasses(c)
    mx, my = 32, 29
    if talking or mood == "surprised":
        o = 9 if mood == "surprised" and not talking else 3 + 7 * abs(math.sin(t * 9) * math.sin(t * 5.3 + 1))
        c.save()
        c.translate(mx, my + 2)
        c.scale(1.15, max(.25, o / 10))
        d.circle(c, 0, 0, 10)
        c.restore()
        fill(c, "#6b1f3a")
    else:
        bend = {"happy": 9, "sad": -8, "think": 0, "angry": -5}[mood]
        c.move_to(mx - 12, my - bend / 3)
        c.curve_to(mx - 5, my + bend, mx + 6, my + bend, mx + 13, my - bend / 3 - (3 if mood == "think" else 0))
        d.stroke(c, rgb("#6b1f3a"), 5)


def _hair_back(c, p, who):
    if who == "woman":
        solid(c, [(-58, -48), (0, -66), (-6, 40), (-40, 62), (-72, 30)], (p["hair"][0],) * 2 + (p["hair"][1],),
              [(-80, 0)], [(-30, 0)])
        d.circle(c, -44, -62, 25)
        fill(c, p["hair"][0])
        d.circle(c, -38, -68, 13)
        fill(c, p["hair"][1])


    if who == "lady":                                    # pinned up at the back
        d.circle(c, -50, -30, 27)
        fill(c, p["hair"][0])
        d.circle(c, -46, -36, 14)
        fill(c, p["hair"][1])


def _furs(c, p, coat, hem):
    """Skins over one shoulder: a bare shoulder, a ragged hem, spots and a belt of leather."""
    base, dark, lit = p["coat"]
    c.save()
    blob(c, coat)
    c.clip()
    d.poly(c, [(8, -180), (80, -180), (80, -92), (44, -112)])
    fill(c, p["skin"][0])
    limb(c, [(2, -176), (62, -96)], 13, lit)
    for x, y, r in ((-22, -120, 9), (6, -92, 7), (-34, -72, 8), (28, -66, 8), (-8, 6, 10), (34, 16, 8), (-44, 22, 8)):
        d.circle(c, x, y, r)
        fill(c, dark, .8)
    c.rectangle(-90, -44, 190, 14)
    fill(c, "#3a2018")
    c.restore()
    for i in range(7):
        x = -66 + i * 21
        d.poly(c, [(x, hem - 8), (x + 22, hem - 8), (x + 10, hem + 22 + 6 * (i % 2))])
        fill(c, dark if i < 2 else base if i < 5 else lit)


def _hair_front(c, p, who, furs=False):
    base, lit = p["hair"]
    if who in NEANDERTHALS or (who == "elder" and furs):  # long and wild
        solid(c, [(-64, 44), (-66, -40), (-28, -78), (26, -76), (56, -44), (48, -26), (6, -46), (-22, -24), (-30, 40)],
              (base, base, lit), [(-90, 0)], [(12, -60)])
        if who in NEANDERTHALS:
            limb(c, [(0, -24), (52, -22)], 11, base)     # the heavy brow and the broad nose
            solid(c, [(40, -12), (70, 0), (68, 20), (40, 20)], (p["skin"][2], p["skin"][1], p["skin"][2]), [(28, 0)], [(60, 0)])
        if who == "neanderthal":
            blob(c, [(-20, 18), (10, 24), (54, 16), (54, 46), (24, 70), (-14, 58)])
            fill(c, base)
            c.move_to(20, 33)
            c.curve_to(27, 37, 38, 37, 45, 33)
            d.stroke(c, rgb("#6b1f3a"), 5)
    elif who == "elder":
        blob(c, [(-52, -24), (-28, -30), (-22, 14), (-44, 30), (-60, 8)])
        fill(c, "#e9e2f5")
        blob(c, [(-68, -32), (0, -46), (78, -34), (76, -22), (0, -30), (-66, -20)])
        fill(c, "#7b2d6b")
        hat = [(-44, -38), (-36, -92), (4, -100), (42, -90), (48, -38)]
        solid(c, hat, ("#a63d78", "#a63d78", "#e0608a"), [(-90, 0)], [(18, -60)])
        c.save()
        blob(c, hat)
        c.clip()
        c.rectangle(-60, -56, 120, 14)
        fill(c, "#ffc75f")
        c.restore()
    elif who == "neighbor":                              # a knitted hat over short curls
        for x, y, r in ((-44, 10, 14), (-50, -8, 15), (-44, -26, 15)):
            d.circle(c, x, y, r)
            fill(c, base)
        solid(c, [(-62, -22), (-54, -78), (-4, -98), (46, -78), (56, -30), (0, -34)], ("#2f8f7a", "#1f6b64", "#5fc9a8"),
              [(-34, 0)], [(26, -60)])
        limb(c, [(-54, -30), (0, -38), (52, -34)], 17, "#ffc75f")
        d.circle(c, -4, -98, 13)
        fill(c, "#ffc75f")
    elif who == "janitor":                               # a cap, white hair at the side and stubble
        solid(c, [(-52, -30), (-26, -34), (-24, 12), (-44, 26), (-56, 6)], (base, base, lit), [(-90, 0)], [(-30, 0)])
        blob(c, [(-20, 22), (14, 28), (52, 22), (50, 42), (22, 56), (-12, 48)])
        fill(c, base, .75)
        c.move_to(20, 33)
        c.curve_to(27, 39, 38, 39, 45, 32)
        d.stroke(c, rgb("#6b1f3a"), 5)
        solid(c, [(-56, -30), (-50, -74), (0, -86), (46, -70), (52, -34)], ("#3f5f9a", "#2f4778", "#6f92d0"), [(-34, 0)], [(26, -60)])
        blob(c, [(20, -42), (52, -46), (92, -32), (86, -22), (44, -28), (18, -28)])
        fill(c, "#2f4778")
        _glasses(c)
    elif who == "girl":                                  # a fringe and two tails
        for x, y in ((-60, 6), (-50, 30)):
            d.circle(c, x, y, 21)
            fill(c, base)
        solid(c, [(-54, 8), (-62, -46), (-20, -82), (30, -78), (58, -46), (46, -30), (4, -38), (-24, -24), (-32, 12)],
              (base, base, lit), [(-90, 0)], [(12, -60)])
        d.circle(c, -54, -12, 11)
        fill(c, "#ffd45c")
    elif who == "man":
        solid(c, [(-54, 6), (-62, -50), (-20, -84), (34, -80), (60, -52), (40, -40), (0, -44), (-24, -30), (-30, 8)],
              (base, base, lit), [(-90, 0)], [(12, -60)])
    elif who == "woman":
        solid(c, [(-52, 12), (-60, -42), (-22, -76), (28, -74), (56, -40), (30, -40), (-8, -34), (-28, -10), (-32, 20)],
              (base, base, lit), [(-90, 0)], [(8, -60)])
        d.circle(c, -26, 26, 6)
        fill(c, "#ffd672")
    elif who == "teen":                                  # short back and sides with a quiff
        solid(c, [(-52, 0), (-58, -48), (-26, -70), (14, -72), (44, -96), (66, -72), (52, -42), (10, -44), (-26, -34),
                  (-34, 0)], (base, base, lit), [(-90, 0)], [(20, -60)])
    elif who == "host":                                  # combed flat, with a side parting
        solid(c, [(-52, 10), (-60, -44), (-28, -72), (24, -74), (58, -50), (48, -32), (8, -50), (-22, -38), (-34, 10)],
              (base, base, lit), [(-90, 0)], [(26, -60)])
        c.move_to(-34, -52)
        c.curve_to(-14, -64, 10, -66, 32, -60)
        d.stroke(c, rgb(lit), 4)
    elif who == "scholar":                               # short curls
        for x, y, r in ((-44, 0, 16), (-52, -22, 19), (-46, -46, 21), (-22, -60, 23), (8, -64, 22), (34, -56, 19), (48, -40, 13)):
            d.circle(c, x, y, r)
            fill(c, base)
        for x, y, r in ((-14, -64, 9), (16, -68, 9), (38, -58, 7)):
            d.circle(c, x, y, r)
            fill(c, lit)
    elif who == "lady":                                  # parted in the middle, curls at the cheek
        solid(c, [(-52, 16), (-60, -40), (-24, -72), (24, -72), (54, -42), (44, -28), (8, -52), (-20, -30), (-32, 18)],
              (base, base, lit), [(-90, 0)], [(10, -60)])
        for x, y in ((-34, 12), (-32, 26)):
            d.circle(c, x, y, 9)
            fill(c, base)
    elif who == "scientist":                             # thin on top, bushy at the sides
        solid(c, [(-48, 22), (-72, 4), (-68, -46), (-30, -66), (16, -66), (30, -54), (-8, -48), (-26, -26), (-28, 18)],
              (base, base, lit), [(-90, 0)], [(-14, -60)])
    else:
        solid(c, [(-52, 4), (-64, -44), (-40, -70), (-30, -92), (-2, -72), (24, -94), (34, -68), (62, -52), (36, -36),
                  (14, -46), (-6, -32), (-28, -22), (-30, 6)], (base, base, lit), [(-90, 0)], [(10, -60)])


def _carried(c, what, shoulder, t, furs, tired, mood):
    """A small child on the hip or a puppy on the arm, in front of the coat and behind the near arm."""
    c.save()
    c.translate(48, shoulder + 62 + 2 * math.sin(t * 2.1))
    c.rotate(-.06 + .02 * math.sin(t * 1.7))
    if what == "puppy":
        from .things import puppy                  # things builds on this module
        c.translate(8, -14)
        c.scale(.36, .36)
        puppy(c, t)
        c.restore()
        return
    p = PEOPLE["child"]
    if tired:
        p = dict(p, skin=tuple(d_mix(a, b, .15 * tired) for a, b in zip(p["skin"], PALE)))
    coat = FURS if furs else p["coat"]
    c.scale(.62, .62)
    for x, col in ((-6, p["skin"][1]), (22, p["skin"][0])):              # the legs hang down
        sway = 5 * math.sin(t * 2.4 + x)
        limb(c, [(x, 70), (x + 26, 122), (x + 18 + sway, 184)], 30, col)
        d.circle(c, x + 26 + sway, 190, 19)
        fill(c, "#4a2a20" if furs else p["shoe"])
    solid(c, [(-36, -34), (34, -34), (52, 40), (54, 104), (-46, 104), (-50, 30)], coat, [(-18, 0)], [(26, 0)])
    limb(c, [(6, -14), (-26, 26), (-52, 10)], 26, p["skin"][0])          # an arm around the neck
    c.translate(0, -78)
    c.scale(1.1, 1.1)
    solid(c, [(-46, -36), (6, -58), (50, -34), (52, 20), (20, 50), (-30, 44), (-52, 10)], p["skin"],
          [(-26, -60), (-22, 60)], [(40, -60), (44, 0), (30, 60)])
    _face(c, p, "child", mood if mood in ("sad", "surprised") else "happy", t + 1.3, False, tired)
    _hair_front(c, p, "child")
    c.restore()


def character(c, x, y, s, who, t, do="stand", mood="happy", holds=None, left=False, talking=False,
              wear=None, tired=0):
    """
    Draws one person with the feet at (x, y), facing right.

    Parameters:
    s (float): Scale; the man is HEIGHT pixels tall at 1.
    who (str): One of PEOPLE.
    do (str): stand, walk, talk, sit, point or wave.
    holds (str | None): An icon carried in the hand, or a child or puppy on the arm.
    left (bool): Face left.
    talking (bool): Move the mouth (while the speech bubble is up).
    wear (str | None): Another colour for the clothes, so one figure can play several people.
    tired (int): 0 to 3: heavy eyes, pale skin, messy hair, a hanging head.
    """
    p, furs = PEOPLE[who], wear == "furs" or who in NEANDERTHALS
    if furs:                                       # skins of animals, bare arms and legs
        p = dict(p, coat=FURS, leg=(p["skin"][0], p["skin"][2]), far=p["skin"][1], shoe="#4a2a20", sole="#8a5a3c")
    elif wear:
        from .parts import TONES                   # parts builds on this module
        p = dict(p, coat=TONES[wear])
    if tired:
        p = dict(p, skin=tuple(d_mix(a, b, .15 * tired) for a, b in zip(p["skin"], PALE)))
    k, ph = s * p["size"], t * STEP
    c.save()
    c.translate(x, y)
    c.scale(-k if left else k, k)
    c.save()
    c.scale(1, .15)
    d.circle(c, 6, 0, 116)
    c.restore()
    fill(c, "#12062b", .42)

    breathe = 2.2 * math.sin(t * 2.1 + len(who))
    hip = -196 + (-9 * abs(math.cos(ph)) if do == "walk" else 0)
    if do == "sit":
        hip = -SEAT - 34
        if furs:                                   # a rock
            solid(c, [(-92, 8), (-84, -SEAT * .7), (-50, -SEAT - 10), (30, -SEAT - 8), (66, -SEAT * .6), (74, 8)],
                  ("#7d6f86", "#5c5068", "#a294a8"), [(-46, 0)], [(34, 0)])
        else:
            d.rrect(c, -62, -SEAT, 108, 20, 8)
            fill(c, "#8a4b3a")
            for lx in (-50, 22):
                c.rectangle(lx, -SEAT + 18, 13, SEAT - 18)
                fill(c, "#5f2f3a")
    near_up, near_fore, far_up, far_fore = _pose(do, t, holds)
    bare = dict(p, coat=p["skin"]) if furs else p
    slump = 5 * tired
    shoulder = hip - 124 + breathe * .6 + slump
    hand = _arm(c, (-4, shoulder), far_up, far_fore, bare, False) if not holds else None
    if do == "walk":
        for a, near in ((ph + math.pi, False), (ph, True)):
            _leg(c, (4 if near else -4, hip + 14), .5 * math.sin(a), max(0, math.sin(a + 1.75)) * .95 + .06, p, near)
    elif do == "sit":
        _leg(c, (-2, hip + 14), 1.42, 1.36, p, False)
        _leg(c, (4, hip + 14), 1.50, 1.62, p, True)
    else:
        _leg(c, (-13, hip + 14), -.05, .02, p, False)
        _leg(c, (13, hip + 14), .06, .06, p, True)

    c.save()
    c.translate(0, hip)
    c.rotate(.05 if do == "walk" else (.03 * math.sin(t * 2.4) if do == "talk" else 0))
    hem = 26 if do == "sit" else 58 if furs else {"woman": 72, "scholar": 118, "lady": 150, "girl": 60}.get(who, 26)          # robes and dresses are long
    wide = {"woman": 74, "scholar": 76, "lady": 88, "girl": 78}.get(who, 66)
    b = breathe * .6 + slump
    coat = [(-44, -160 + b), (34, -162 + b), (56, -90), (wide, hem), (0, hem + 12), (-wide - 4, hem), (-62, -90)]
    solid(c, coat, p["coat"], [(-20, -150), (-34, -50), (-32, 90)], [(30, -150), (46, -50), (50, 90)])
    if furs:
        _furs(c, p, coat, hem)
    elif who == "elder":
        for i in range(3):
            d.circle(c, 18 + i * 3, -108 + i * 40, 5.5)
            fill(c, "#ffd27a")
    elif who == "neighbor":                              # an old jacket: a button is missing, a patch on the pocket
        limb(c, [(24, -156), (34, -60), (34, hem)], 5, p["coat"][1])
        for y in (-122, -34):
            d.circle(c, 20, y, 6)
            fill(c, "#3a3f5a")
        limb(c, [(18, -82), (24, -72)], 3, "#e8e6f7")    # only the thread is left
        d.rrect(c, -30, -46, 40, 40, 5)
        fill(c, "#b5836a")
        for x, y in ((-30, -46), (10, -46), (-30, -6), (10, -6)):
            limb(c, [(x - 5, y), (x + 5, y)], 4, "#fff0d8")
    elif who == "janitor":                               # held together by safety pins
        limb(c, [(22, -158), (32, -60), (30, hem)], 5, p["coat"][1])
        for y in (-128, -84, -40):
            limb(c, [(12, y), (38, y + 4)], 5, "#e8ecff")
            d.circle(c, 38, y + 4, 6)
            fill(c, "#aeb6d8")
    elif who == "girl":                                  # a dress and the straps of a school bag
        solid(c, [(-74, -150 + b), (-34, -156 + b), (-30, -60), (-70, -54)], ("#5f8ae8", "#3f62b8", "#8fb4ff"), [(-60, 0)], [(-40, 0)])
        limb(c, [(-34, -150), (-18, -112), (-32, -72)], 9, "#3f62b8")
        d.circle(c, 22, -120, 7)
        fill(c, "#ffffff")
    elif who == "man":
        blob(c, [(-6, -166), (34, -166), (40, -128), (22, -104), (2, -128)])
        fill(c, "#fff0d8")
    elif who == "child":
        d.rrect(c, -22, -64, 62, 40, 10)
        fill(c, p["coat"][1])
        for sx in (4, 20):
            limb(c, [(sx, -146), (sx + 2, -116)], 5, "#ffffff")
    elif who == "teen":                                  # a school jacket: white shirt, stripe at the hem
        blob(c, [(-2, -164), (34, -164), (38, -134), (24, -112), (6, -134)])
        fill(c, "#ffffff")
        c.save()
        blob(c, coat)
        c.clip()
        for y in (0, 14):
            c.rectangle(-90, y, 190, 7)
            fill(c, "#fff0d8")
        c.restore()
    elif who in ("host", "scientist"):                   # shirt, tie and lapels
        blob(c, [(-8, -166), (38, -166), (44, -120), (28, -78), (4, -120)])
        fill(c, "#ffffff" if who == "host" else "#8fc0ee")
        blob(c, [(14, -156), (30, -156), (34, -104), (26, -84), (16, -104)])
        fill(c, "#e23d52" if who == "host" else "#3a3560")
        limb(c, [(0, -152), (22, -72)], 7, p["coat"][1])
        if who == "scientist":
            d.rrect(c, -20, -66, 34, 40, 6)
            fill(c, p["coat"][1])
            limb(c, [(-8, -76), (-8, -54)], 5, "#ff5a5f")
            limb(c, [(2, -76), (2, -54)], 5, "#3f8bff")
    elif who == "scholar":                               # a robe with a golden edge and a sash over the shoulder
        c.save()
        blob(c, coat)
        c.clip()
        limb(c, [(-44, -170), (62, -20)], 26, "#fff0d8")
        c.rectangle(-100, hem - 26, 210, 14)
        fill(c, "#ffd27a")
        c.restore()
    elif who == "lady":                                  # a high-waisted dress of 1816
        c.save()
        blob(c, coat)
        c.clip()
        c.rectangle(-90, -112, 190, 13)
        fill(c, "#fff0d8")
        c.restore()
        blob(c, [(-10, -166), (36, -166), (38, -146), (14, -134), (-8, -146)])
        fill(c, "#fff0d8")
    else:
        c.save()
        blob(c, coat)
        c.clip()
        c.rectangle(-90, -34, 190, 16)
        fill(c, "#a5325f")
        c.restore()

    c.translate(4, -206 + b + (2 * math.sin(ph * 2) if do == "walk" else 0))
    limb(c, [(0, 28), (0, 54)], 32, p["skin"][1])
    if who == "elder" and not furs:
        sway = 8 * math.sin(t * 6) if do == "walk" else 3 * math.sin(t * 1.5)
        tail = [(-36, 52), (-80, 62 + sway), (-128, 54 - sway), (-132, 74 - sway), (-82, 86 + sway), (-34, 72)] \
            if do == "walk" else [(-38, 52), (-16, 56), (-18 + sway, 130), (-46 + sway, 128)]
        blob(c, tail)
        fill(c, "#ff8f2e")
        solid(c, [(-44, 40), (40, 36), (48, 64), (0, 74), (-50, 66)], ("#ffb03a", "#ff8f2e", "#ffd77a"),
              [(-24, 50)], [(20, 50)])
    c.scale(p["head"], p["head"])
    if p["head"] > 1:
        c.translate(0, -8)
    c.rotate({"sad": .10, "think": -.07}.get(mood, 0) + .055 * tired + (.03 * math.sin(t * 5) if talking else 0))
    _hair_back(c, p, who)
    solid(c, [(-46, -36), (6, -58), (50, -34), (52, 20), (20, 50), (-30, 44), (-52, 10)], p["skin"],
          [(-26, -60), (-22, 60)], [(40, -60), (44, 0), (30, 60)])
    _face(c, p, who, mood, t, talking, tired)
    if furs:
        _messy(c, p, max(tired, 1))
    elif tired and who != "elder":                       # a hat hides it
        _messy(c, p, tired)
    _hair_front(c, p, who, furs)
    c.restore()

    if holds in CARRIED:
        _carried(c, holds, shoulder, t, furs, tired, mood)
    elif holds:                     # in front of the coat, behind the near arm
        hand = _arm(c, (6, shoulder + 4), far_up, far_fore, bare, False)
        ix, iy = hand[0] + 34, hand[1] - 18
        c.save()
        c.translate(ix, iy)
        if left:
            c.scale(-1, 1)          # keep the thing itself the right way round
        if holds in HELD:
            from .things import THINGS             # things builds on this module
            tall = holds == "broom"
            c.translate(0, -30 if tall else -14)
            c.scale(*((.62, .62) if tall else (.24, .24)))
            THINGS[holds](c, t)
        else:
            d.circle(c, 0, 0, 70)
            fill(c, "#ffffff", .16)
            from .parts import icon                # parts builds on this module
            icon(c, holds, 0, 0, 118, 1, .04 * math.sin(t * 3))
        c.restore()
    _arm(c, (6, shoulder), near_up, near_fore, bare, True)
    c.restore()
