"""A harbour town of the Middle Ages: you, Agata and their two rooms, the bell, the flea, ships and streets. In a film script: from ytvc.anim.medieval import *"""
from .office import *
from .actor import _look, BROWN, DARK, LIGHT, PEACH, TAN

DOOR, WOOL, LINEN = "#2f7fd8", "#c2503f", "#efe4cc"                            # the linen comes after the wool is burnt
HOSE = ("#4a3040", "#6b4658", "#94687c")
LEATHER = dict(shoe="#4a2c22", sole="#8a5f45", belt="#4a2c22")
_L = actor.LOOKS


def _dress(name, of, coat, hem=52, **more):
    """A person of the cast in a long belted tunic."""
    _L[name] = {**_L[of], "coat": coat, "leg": HOSE, "shirt": None, "scarf": None, "hem": hem, "wide": 70, **LEATHER, **more}


_dress("you", "ben", ("#f0c04a", "#c98f2c", "#ffe08a"), 46)
_dress("agata", "mara", ("#e8694a", "#b8432f", "#ff9a72"), 74, belt="#fff4e0")
_dress("doctor", "ravi", ("#8a2f5a", "#641f45", "#b85582"), 96, belt="#e0a83a")
_dress("sailor", "omar", ("#7fa0b8", "#587a94", "#a9c6d8"), 30)
_dress("sailor2", "tom", ("#b8b0a0", "#8f8676", "#d8d2c4"), 30)
_dress("rich", "guide", ("#6a3fa8", "#4b2a80", "#9a6fd8"), 90, belt="#ffd45c")
for _i, (_of, _c) in enumerate((("tom", ("#8f6a4a", "#6b4c34", "#b88f68")), ("ines", ("#5f8a6a", "#43674d", "#8ab592")), ("ravi", ("#7a6a9a", "#594c74", "#a294c4")), ("ada", ("#c98a4a", "#9a6430", "#ecb274")),
                                ("omar", ("#a85a4a", "#7f3f34", "#d08271")), ("lin", ("#4f7f9f", "#375c76", "#7fadca")), ("sam", ("#a89a6a", "#7d7148", "#cfc293")), ("nora", ("#9a5a7a", "#703d57", "#c485a4")))):
    _dress(f"folk{_i + 1}", _of, _c, 44 + 8 * (_i % 4))
_dress("kid", "zoe", ("#6fae7a", "#4c8558", "#9ad2a3"), 60)
CROWD = tuple(f"folk{i}" for i in range(1, 9))


# ---- things
def bell(c, x, y, s, t, ring=0.0, face=False):
    """A church bell hanging from (x, y), about 300 * s wide; `ring` 0-1 is how far it swings."""
    if s < .02:
        return
    a = .55 * ring * sin(t * 6)
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    c.save()
    c.rotate(-.7 * a)
    limb(c, [(0, 160), (0, 306)], 16, "#7a4a1a")
    d.circle(c, 0, 316, 28)
    fill(c, "#7a4a1a")
    c.restore()

    def body(c):
        box(c, -26, -14, 52, 54, "#b8741f", 14)
        blob(c, [(0, 24), (70, 44), (92, 130), (112, 220), (160, 276), (0, 292), (-160, 276), (-112, 220), (-92, 130), (-70, 44)])
        fill(c, "#e0a02e")
        blob(c, [(-52, 60), (-24, 52), (-44, 160), (-74, 246), (-106, 250), (-78, 150)])
        fill(c, "#ffd878")
        box(c, -108, 212, 216, 12, "#b8741f", 6)
    light.lit(c, body, 1)
    if face:
        c.save()
        c.translate(8, 150)
        b.face(c, .8, (0, .3), faces.blink(t, 0), "doubt", "#e0a02e", 54)
        c.restore()
    c.restore()
    if ring > .1:
        for q in (-1, 1):
            for i in range(3):
                r = (210 + i * 60 + (t * 90) % 60) * s
                c.new_sub_path()
                c.arc(x, y + 170 * s, r, (-.35 if q > 0 else pi - .35), (.35 if q > 0 else pi + .35))
                d.stroke(c, rgb("#ffe6a0"), 9 * s, .75 * ring * (1 - i / 3.2))


def rings(c, t, when, n=None):
    """The end of a life: the picture goes dark, and the bell rings."""
    k = ease(t, when - .55, when - .05)
    if k <= 0:
        return
    c.rectangle(-200, -200, W + 400, H + 400)
    fill(c, "#0d0726", k)
    if k > .5:
        parts.glow(c, 960, 520, 620, "#ffb84a", .4 * k)
        bell(c, 960, 300, 1.35 * pop(t, when - .25), t, ease(t, when - .1, when + .2))


def morning(c, t, n, until=1.9):
    """Which morning it is, in the corner of the picture."""
    k = pop(t, .15) * (1 - ease(t, until, until + .25))
    if k > .02:
        with move.still(c):
            tag(c, f"morning {n}", 960, 130, k, 70, ORANGE, None)


def loaf(c, x, y, s, t=0, steam=True):
    """A round loaf standing on y."""
    def draw(c):
        faces.squircle(c, 0, -2, 104, 12)
        fill(c, "#1a0a28", .3)
        blob(c, [(-104, -10), (-92, -64), (-40, -98), (40, -98), (92, -64), (104, -10), (0, 0)])
        fill(c, "#b8692c")
        blob(c, [(-88, -24), (-78, -66), (-34, -90), (36, -90), (76, -62), (70, -34), (0, -28)])
        fill(c, "#e39a4a")
        for i in range(3):
            limb(c, [(-46 + i * 36, -78), (-30 + i * 36, -46)], 9, "#ffd9a0")
        if steam:
            for i in range(3):
                limb(c, [(-36 + i * 36 + 8 * sin(t * 2.4 + i + j * 1.2), -112 - j * 17) for j in range(4)], 6, "#fff4e0")
    scaled(c, x, y, s, draw)


def blanket(c, x, y, w, h, t=0, col=WOOL, wave=5):
    """The wool blanket seen flat, its middle at (x, y)."""
    c.save()
    c.translate(x, y)
    top = [(-w / 2 + w * i / 10, -h / 2 + wave * sin(i * 1.5 + t)) for i in range(11)]
    low = [(w / 2 - w * i / 10, h / 2 + wave * sin(i * 1.3 + t + 1)) for i in range(11)]
    d.poly(c, top + low)
    fill(c, col)
    d.poly(c, top + low)
    c.clip()
    for i, k in enumerate((.12, .22, .74, .84)):
        box(c, -w / 2, -h / 2 + h * k, w, h * .05, "#ffd9a0" if i % 3 else "#7a2a3a")
    for i in range(int(w / 26)):
        box(c, -w / 2 + i * 26, -h / 2 - 10, 5, h + 20, "#5a1a2a", 0, .16)
    c.restore()
    for i in range(int(w / 30)):
        px = x - w / 2 + 14 + i * 30
        limb(c, [(px, y + h / 2), (px + 3 * sin(t + i), y + h / 2 + 18)], 6, "#ffd9a0")


def wrapped(c, x, y, s, t=0, left=False):
    """The blanket around the shoulders of somebody who sits or stands with the feet on y (drawn over a person of scale s, about 520 tall)."""
    q = -1 if left else 1
    c.save()
    c.translate(x, y)
    c.scale(q * s, s)
    blob(c, [(-44, -372), (24, -374), (62, -300), (78, -190), (66, -120), (-10, -104), (-86, -118), (-84, -230)])
    fill(c, WOOL)
    limb(c, [(-60, -300), (4, -276), (62, -292)], 13, "#ffd9a0")
    limb(c, [(-82, -160), (-4, -138), (72, -156)], 13, "#ffd9a0")
    limb(c, [(16, -366), (30, -240), (22, -116)], 7, "#7a2a3a")
    c.restore()


def flea(c, x, y, s, t, mood="worried", look=(.4, 0), blocked=1.0, hop=0.0, mouth=0.0, bib=False, left=False):
    """
    The flea, (x, y) the middle of its body, about 420 * s wide.

    Parameters:
    blocked (float): 0-1, how full its stomach is with bacteria.
    hop (float): 0-1, how high it jumps up and down.
    mouth (float): 0-1, open and hungry.
    """
    if s < .02:
        return
    c.save()
    c.translate(x, y - 70 * s * hop * abs(sin(t * 5)))
    c.scale(-s if left else s, s)
    for i in range(3):                                                        # legs, the last one made for jumping
        x0 = 60 - i * 74
        w = 5 * sin(t * 4 + i * 2)
        far = [(x0 - 14, 80), (x0 - 40 + w, 140), (x0 - 18 + w, 190)]
        near = [(x0, 86), (x0 + (34 if i < 2 else -80) + w, 134 if i < 2 else 104), (x0 + (18 if i < 2 else -46) + w, 196), (x0 + (40 if i < 2 else -10) + w, 200)]
        limb(c, far, 13, "#5a2418")
        limb(c, near, 17, "#8a3f26")
    br = 1 + .02 * sin(t * 3)
    c.save()
    c.scale(br, br)
    blob(c, [(120, -40), (60, -128), (-50, -150), (-150, -96), (-186, 0), (-130, 82), (-20, 106), (80, 84), (128, 30)])
    fill(c, "#8a3f26")
    blob(c, [(104, -50), (52, -118), (-46, -138), (-138, -90), (-168, -10), (-110, 40), (0, 56), (96, 30)])
    fill(c, "#c2643a")
    for i in range(4):
        px = -128 + i * 46
        c.move_to(px, -112 - 20 * sin(i))
        c.curve_to(px - 26, -40, px - 22, 20, px + 6, 74)
        d.stroke(c, rgb("#8a3f26"), 7, .8)
    if blocked > .02:                                                         # its stomach, stuffed
        faces.squircle(c, -44, -12, 82, 60)
        fill(c, "#ffe0b8", .92)
        r = rng(8)
        for i in range(int(26 * blocked)):
            a, q = r.uniform(0, TAU), r.uniform(0, 1) ** .5
            germ(c, -44 + 64 * q * cos(a) + 2 * sin(t * 3 + i), -12 + 44 * q * sin(a), .17, t + i, None, a * 2)
    c.restore()
    faces.squircle(c, 146, -26, 76, 72)
    fill(c, "#a34c2c")
    faces.squircle(c, 150, -32, 66, 60)
    fill(c, "#d97c4a")
    for q in (0, 1):
        limb(c, [(150 + q * 26, -92), (170 + q * 34, -140 + 6 * sin(t * 3 + q))], 8, "#8a3f26")
    c.save()
    c.translate(164, -36)
    b.face(c, .92, look, faces.blink(t + .4, 0), mood, "#d97c4a", 52, cheeks=True)
    c.restore()
    if mouth > .02:
        faces.squircle(c, 168, 2, 18, 18 * mouth)
        fill(c, "#4a1020")
    if bib:
        d.poly(c, [(104, 36), (196, 36), (150, 116)])
        fill(c, "#ffffff")
    c.restore()


def germ(c, x, y, s, t, mood="happy", turn=0.0, col="#4fc98a"):
    """A plague bacterium: a short rod with darker ends."""
    if s < .02:
        return

    def draw(c):
        c.rotate(.08 * sin(t * 2.2))
        d.rrect(c, -120, -62, 240, 124, 62)
        fill(c, d_mix(col, "#0a3a3a", .35))
        d.rrect(c, -108, -56, 216, 100, 50)
        fill(c, col)
        for q in (-1, 1):
            faces.squircle(c, q * 78, -4, 27, 42)
            fill(c, d_mix(col, "#0a3a4a", .5))
        if mood:
            c.rotate(-turn)
            b.face(c, .62, (.3 * sin(t), 0), faces.blink(t, 0), mood, col, 46, cheeks=False)
    scaled(c, x, y, s, draw, turn)


def rat(c, x, y, s, t, mood="doubt", left=False, sign=None):
    """A rat that sits up, on y, about 330 * s high."""
    if s < .02:
        return
    c.save()
    c.translate(x, y)
    c.scale(-s if left else s, s)
    limb(c, [(-60, -14), (-150, -10), (-210, -50 + 12 * sin(t * 2)), (-250, -20)], 13, "#e0909a")
    blob(c, [(-90, -4), (-104, -90), (-60, -180), (10, -196), (66, -150), (78, -60), (60, -2)])
    fill(c, "#6f6888")
    blob(c, [(-6, -10), (-14, -90), (20, -150), (56, -110), (60, -30)])
    fill(c, "#a8a2bc")
    for q in (0, 1):
        faces.squircle(c, 10 + q * 54, -6, 34, 13)
        fill(c, "#e0909a")
    for q in (-1, 1):
        d.circle(c, 18 + q * 56, -300, 40)
        fill(c, "#6f6888")
        d.circle(c, 18 + q * 56, -298, 25)
        fill(c, "#e0909a")
    blob(c, [(-58, -240), (-20, -306), (50, -306), (96, -250), (130, -206), (80, -172), (0, -168)])
    fill(c, "#857ea0")
    c.save()
    c.translate(34, -246)
    b.face(c, .74, (.4, 0), faces.blink(t + 1, 0), mood, "#857ea0", 50, cheeks=False)
    c.restore()
    d.circle(c, 128, -210, 13)
    fill(c, "#e0708a")
    limb(c, [(50, -130), (92, -104), (104 + 4 * sin(t * 3), -128)], 20, "#6f6888")
    c.restore()


def galley(c, x, y, s, t, sail="#fff0d8", left=False, dark=0.0, crew=False):
    """A ship with a slanting sail and oars, its water line on y, about 640 * s long."""
    if s < .02:
        return
    hull, trim = d_mix("#8a4a2c", "#1a0f3a", dark), d_mix("#e0a83a", "#1a0f3a", dark)
    c.save()
    c.translate(x, y + 7 * s * sin(t * 1.3 + x))
    c.rotate(.018 * sin(t * 1.1 + x))
    c.scale(-s if left else s, s)
    limb(c, [(-10, -60), (0, -430)], 17, d_mix("#5a3020", "#1a0f3a", dark))
    limb(c, [(-210, -210), (170, -470)], 12, d_mix("#5a3020", "#1a0f3a", dark))
    c.move_to(-206, -208)
    c.line_to(168, -466)
    c.curve_to(196 + 10 * sin(t), -330, 176, -210, 118, -122)
    c.curve_to(20, -150, -110, -166, -206, -208)
    c.close_path()
    fill(c, d_mix(sail, "#1a0f3a", dark))
    c.move_to(-60, -308)
    c.line_to(20, -363)
    c.curve_to(50, -270, 50, -210, 30, -146)
    c.line_to(-44, -166)
    c.close_path()
    fill(c, d_mix("#c2402f", "#1a0f3a", dark))
    blob(c, [(-330, -120), (-290, -60), (-150, -52), (160, -52), (290, -84), (360, -140), (300, 0), (210, 40), (-210, 40), (-290, 0)])
    fill(c, hull)
    limb(c, [(-306, -70), (-150, -40), (170, -40), (330, -102)], 12, trim)
    for i in range(9):
        a = .22 * sin(t * 1.6 + i * .16)
        limb(c, [(-200 + i * 46, -14), (-240 + i * 46 + 60 * a, 74)], 8, d_mix("#d99a62", "#1a0f3a", dark))
    c.restore()


def coin(c, x, y, r, turn=0.0, up=True, t=0):
    """A coin; `turn` in half turns. One side smiles, the other sleeps."""
    if r < 3:
        return
    k = cos(turn * pi)
    side = (k >= 0) == up
    c.save()
    c.translate(x, y)
    c.scale(1, max(.06, abs(k)))
    d.circle(c, 0, 9, r)
    fill(c, "#9a5a14")
    d.circle(c, 0, 0, r)
    fill(c, "#ffc83a" if side else "#8f86b0")
    d.circle(c, 0, 0, r * .84)
    d.stroke(c, rgb("#d98a1f" if side else "#5f5684"), r * .06)
    b.face(c, r / 130, (0, 0), 0 if side else 1, "happy" if side else "asleep", "#ffc83a" if side else "#8f86b0", 56)
    c.restore()


def candle(c, x, y, s, t, on=1.0, tall=1.0):
    h = 130 * tall
    if on > .05:
        parts.glow(c, x, y - (h + 40) * s, 330 * s, "#ffb84a", .6 * on)
    scaled(c, x, y, s, lambda c: (faces.squircle(c, 0, -6, 52, 14), fill(c, "#8a6a3a"), box(c, -21, -h, 42, h - 6, "#fff4dc", 8), limb(c, [(0, -h), (0, -h - 14)], 5, "#3a1a2a")))
    if on > .05:
        fy = y - (h + 16) * s
        w = 3 * sin(t * 9)
        blob(c, [(x - 15 * s * on, fy - 8 * s), (x + w, fy - 66 * s * on), (x + 15 * s * on, fy - 8 * s), (x, fy + 5 * s)])
        fill(c, "#ff9a2e")
        blob(c, [(x - 7 * s * on, fy - 4 * s), (x + w * .6, fy - 36 * s * on), (x + 7 * s * on, fy - 4 * s), (x, fy + 2 * s)])
        fill(c, "#fff0b0")


# ---- places of 1347
TIMES = {"day": ("#3f9fe0", "#d6f0f4", 0.0), "dawn": ("#5a6fc8", "#ffc49a", .14), "sunset": ("#5a3f9f", "#ff9a6a", .30), "night": ("#0d1240", "#3a3f8a", .60)}
WALLS = ("#e8b072", "#d98f62", "#f0cf9a", "#c9805f", "#e3a08a", "#d8b98a")


def shaded(col, time):
    return d_mix(col, "#1c1450", TIMES[time][2])


def house(c, x, y, w, h, col, time="day", door_=None, lit_=False, seed=0, open_=0.0):
    """A house of the old town, its foot on y, its left side at x."""
    col = shaded(col, time)
    box(c, x, y - h, w, h, col)
    box(c, x + w * .78, y - h, w * .22, h, d_mix(col, "#3a1a50", .18))
    d.poly(c, [(x - 22, y - h), (x + w + 22, y - h), (x + w - 14, y - h - 66), (x + 14, y - h - 66)])
    fill(c, shaded("#c2583a", time))
    for i in range(int(w / 34)):
        limb(c, [(x + 22 + i * 34, y - h - 58), (x + 10 + i * 34 + (i - w / 68) * 3, y - h - 6)], 6, shaded("#93402c", time))
    r = rng(seed + 11)
    for i in range(7):
        box(c, x + r.uniform(8, w - 60), y - r.uniform(20, h - 20), r.uniform(28, 48), 13, d_mix(col, "#7a4a3a", .22), 4)
    for q in range(2 if w > 250 else 1):
        wx = x + w * (.5 if w <= 250 else .2 + .42 * q)
        box(c, wx - 29, y - h + 54, 58, 80, shaded("#5a3428", time), 26)
        box(c, wx - 21, y - h + 62, 42, 72, "#ffd46a" if lit_ else shaded("#2a1c3a", time), 20)
    if door_:
        door(c, x + w * .5, y, 250, shaded(door_, time), open_, shaded("#f4dcb4", time), light_="#ffcf7a" if lit_ else None)


def stonefloor(c, y, time="day", col="#c9a078", seed=2):
    col = shaded(col, time)
    box(c, -200, y, W + 400, H - y + 200, col)
    box(c, -200, y, W + 400, 12, d_mix(col, "#ffffff", .35))
    r = rng(seed)
    for i in range(54):
        yy = r.uniform(y + 26, H + 10)
        k = .5 + (yy - y) / 200
        faces.squircle(c, r.uniform(-60, W + 60), yy, 44 * k * r.uniform(.6, 1.2), 11 * k)
        fill(c, d_mix(col, "#4a2a4a" if i % 2 else "#ffffff", .15))


def street(c, t, time="day", door_open=0.0, agata_lit=False, you_lit=False, y=860, closed=False):
    """Your street: the blue door is in the middle, Agata's red one to the right of it."""
    sky(c, TIMES[time][0], TIMES[time][1], 760)
    if time == "night":
        stars(c, t, 90, 7, 1, 420)
    for i in range(9):                                                        # roofs behind
        house(c, -120 + i * 250 - move.shift(.0)[0], y, 220, 480 + 90 * sin(i * 2.1), d_mix(WALLS[(i * 2) % 6], TIMES[time][1], .45), time, None, False, i)
    r = 0
    for i, (x, w, h, col, dr) in enumerate(((-190, 330, 500, 1, "#7a5a3a"), (150, 330, 430, 0, "#5f8a5a"), (1500, 300, 520, 3, "#6a4a7a"), (1810, 330, 430, 0, "#8a5a3a"))):
        house(c, x, y, w, h, WALLS[col], time, dr, time in ("night", "sunset") and not closed, i)
    house(c, 520, y, 440, 480, WALLS[2], time, DOOR, you_lit, 21, door_open)
    house(c, 1000, y, 440, 450, WALLS[4], time, "#c2402f", agata_lit, 22)
    limb(c, [(1000 + 330, y - 262), (1000 + 420, y - 262)], 9, shaded("#5a3428", time))   # the baker's sign
    scaled(c, 1390, y - 186 + 3 * sin(t * 1.4), .42, lambda c: (box(c, -92, -112, 184, 128, shaded("#fff0d0", time), 12), loaf(c, 0, -6, .74, t, False)))
    stonefloor(c, y, time)


def harbor(c, t, time="day", ships=(), y=880, col=None):
    """The harbour: ships are (x, y, scale) or (x, y, scale, options)."""
    top, low, k = TIMES[time]
    sky(c, top, low, 560)
    if time == "night":
        stars(c, t, 90, 7, 1, 420)
    parts.glow(c, 1500, 230, 380, "#ffe9b0", .6)
    d.circle(c, 1500, 230, 66)
    fill(c, "#ffe9b0" if time != "night" else "#e8ecff")
    c.move_to(-200, 600)                                                      # the mainland across the strait
    for i in range(24):
        c.line_to(-200 + i * 104, 470 + 40 * sin(i * .8) + 26 * sin(i * 1.9))
    c.line_to(W + 260, 600)
    c.close_path()
    fill(c, d_mix(shaded("#6f8fc0", time), low, .35))
    for i, yy in enumerate((540, 610, 690, 780)):
        c.move_to(-200, H + 100)
        for j in range(60):
            c.line_to(-200 + j * 40, yy + (4 + 3 * i) * sin(j * .7 + t * (1 + .2 * i) + i * 2))
        c.line_to(W + 200, H + 100)
        c.close_path()
        fill(c, shaded(("#4fb0cc", "#3a97bd", "#2b7cab", "#1f6496")[i], time))
        for ship in ships:
            if (0, 610, 690, 780)[i] <= ship[1] < (610, 690, 780, 2000)[i] or (i == 0 and ship[1] < 610):
                galley(c, ship[0], ship[1], ship[2], t, dark=k * .6, **(ship[3] if len(ship) > 3 else {}))
    stonefloor(c, y, time, "#b8a08a")
    for i in range(6):
        px = 60 + i * 380
        box(c, px - 24, y - 66, 48, 80, shaded("#6b4638", time), 10)
        box(c, px - 30, y - 74, 60, 18, shaded("#8f6450", time), 8)


def cypress(c, x, y, h, col):
    blob(c, [(x - h * .02, y), (x - h * .13, y - h * .25), (x - h * .08, y - h * .7), (x, y - h), (x + h * .08, y - h * .7), (x + h * .13, y - h * .25), (x + h * .02, y)])
    fill(c, col)


def road(c, t, time="day", cam=0.0, y=850, city=0.0):
    """The road south along the coast, with the great volcano; `city` (0-1) brings Catania's wall in from the right."""
    top, low, k = TIMES[time]
    sky(c, top, low, 700)
    m = -cam * .08
    d.poly(c, [(560 + m, 720), (1010 + m, 330), (1070 + m, 316), (1130 + m, 332), (1660 + m, 720)])
    fill(c, d_mix(shaded("#7a78b8", time), low, .3))
    d.poly(c, [(888 + m, 436), (1010 + m, 330), (1070 + m, 316), (1130 + m, 332), (1250 + m, 420), (1180 + m, 408), (1100 + m, 446), (1020 + m, 404), (960 + m, 450)])
    fill(c, "#f4f4ff")
    for i in range(5):
        d.circle(c, 1070 + m + i * 34, 286 - i * 36 + 5 * sin(t + i), 24 + i * 9)
        fill(c, "#ffffff", .5 - .07 * i)
    for i, (yy, col, sp) in enumerate(((650, "#9ac07a", .2), (720, "#74a862", .45), (790, "#4f8f52", .8))):
        c.move_to(-200, H + 40)
        for j in range(60):
            px = -200 + j * 40
            c.line_to(px, yy + 30 * sin((px + cam * sp) * .0042 + i * 2))
        c.line_to(W + 200, H + 40)
        c.close_path()
        fill(c, shaded(col, time))
        for j in range(9):
            px = (j * 330 + i * 120 - cam * sp) % 2700 - 380
            if (j + i) % 3:
                cypress(c, px, yy + 46 + 30 * sin((px + cam * sp) * .0042 + i * 2), 130 + 50 * i, shaded(("#5f9060", "#3f7a55", "#2a5f48")[i], time))
            else:
                limb(c, [(px, yy + 50), (px + 8, yy - 14)], 13, shaded("#7a5a48", time))
                faces.squircle(c, px + 6, yy - 42, 56 + 10 * i, 36 + 6 * i)
                fill(c, shaded("#8fae78", time))
    stonefloor(c, y, time, "#d9a868")
    if city > .01:
        x = lerp(W + 120, 1190, city)
        col = shaded("#d8a878", time)
        for i in range(5):
            house(c, x + 60 + i * 190, 560, 170, 150 + 50 * (i % 2), WALLS[i % 6], time, None, False, i)
        box(c, x, 430, 1100, y - 420, col)
        for i in range(12):
            box(c, x + i * 96, 384, 56, 56, col)
        for i in range(26):
            box(c, x + 24 + (i * 137) % 1000, 460 + (i * 71) % 350, 66, 20, d_mix(col, "#7a4a3a", .2), 4)
        box(c, x + 130, 560, 220, y - 560, shaded("#5a3428", time), 100)
        box(c, x + 130, 660, 220, y - 660, shaded("#5a3428", time))
        for i in range(4):
            box(c, x + 150 + i * 50, 600, 12, y - 600, shaded("#8a5a44", time))


def room(c, t, time="day", bed=True, window=True, open_=0.0, cover=True, x=1360, supplies=0.0, passing=None, door_col=DOOR):
    """Your room: straw bed on the left, the blue door on the right. The floor is at 880."""
    k = TIMES[time][2]
    wall = shaded("#d9a878", time)
    ground(c, d_mix(wall, "#ffffff", .10), d_mix(wall, "#4a1f4a", .45), 1100, 420, 1500)
    r = rng(6)
    for i in range(34):
        box(c, r.uniform(-100, W), r.uniform(60, 840), r.uniform(70, 130), 30, d_mix(wall, "#5a2a3a" if i % 2 else "#ffffff", .13), 9)
    box(c, -200, 0, W + 400, 46, shaded("#6b3f2c", time))
    for i in range(6):
        box(c, 80 + i * 370, 0, 60, 96, shaded("#54301f", time), 6)
    box(c, -200, 880, W + 400, 400, shaded("#8a5a44", time))
    box(c, -200, 880, W + 400, 12, shaded("#c08a66", time))
    for i in range(60):
        px, py = r.uniform(-60, W), r.uniform(900, 1070)
        limb(c, [(px, py), (px + r.uniform(20, 46), py + r.uniform(-9, 9))], 5, shaded("#e8c25a", time))
    if window:
        box(c, 700, 210, 260, 300, shaded("#7a4a34", time), 120)
        c.save()
        d.rrect(c, 722, 232, 216, 256, 100)
        c.clip()
        sky(c, *TIMES[time][:2], 520)
        if time == "night":
            stars(c, t, 40, 5, 1, 500)
        d.circle(c, 890, 300, 28)
        fill(c, "#fff0b8")
        for i in range(3):
            house(c, 700 + i * 100, 500, 90, 70 + 30 * (i % 2), WALLS[i], time, None, False, i)
        if passing is not None:                                               # people run past outside
            for i in range(7):
                folk(c, 560 + (passing * 520 + i * 150) % 1050, 720, .72, CROWD[i], t + i, "stand", "happy", gait="run", shadow=False)
        c.restore()
        box(c, 826, 232, 9, 256, shaded("#7a4a34", time))
        box(c, 690, 500, 280, 22, shaded("#93603f", time), 6)
    if time != "night":
        c.save()                                                              # light from the window
        d.poly(c, [(722, 488), (938, 488), (1240, 1080), (860, 1080)])
        fill(c, "#fff0b0", .13)
        c.restore()
    if supplies > 0:
        for i in range(4):
            q = max(0, min(1, supplies * 4 - i))
            if i < 2:
                sack(c, 1010 + i * 96, 900, .72 * pop(q, 0, .8), t, ("flour", "beans")[i])
            else:
                barrel(c, 1010 + (i - 2) * 96 + 200, 900, .62 * pop(q, 0, .8))
    door(c, x + 200, 880, 500, shaded(door_col, time), open_, shaded("#f4dcb4", time), light_=None if time == "night" else "#fff0c0")
    if bed:
        strawbed(c, 360, 900, time, cover)


def strawbed(c, x, y, time="day", cover=True, t=0):
    """A bed of straw, 620 wide, on y; its top is 120 high."""
    r = rng(9)
    box(c, x - 320, y - 60, 640, 60, shaded("#6b3f2c", time), 8)
    blob(c, [(x - 306, y - 50), (x - 290, y - 118), (x - 100, y - 128), (x + 120, y - 122), (x + 292, y - 112), (x + 308, y - 50)])
    fill(c, shaded("#e3b84a", time))
    for i in range(46):
        px, py = x + r.uniform(-290, 290), y - r.uniform(44, 122)
        limb(c, [(px, py), (px + r.uniform(-34, 34), py - r.uniform(2, 24))], 5, shaded("#ffe08a" if i % 2 else "#b88a2a", time))
    if cover:
        blanket(c, x + 90, y - 92, 400, 74, 1, shaded(WOOL, time), 4)


def sleeper(c, x, y, t, who="you", mood="asleep", sit=False, time="day", s=1.0, wool=True):
    """Somebody in the straw bed that stands at (x, y): under the blanket, or sitting up."""
    if sit:
        folk(c, x - 60, y - 112, .98 * s, who, t, "sit", mood, seat=0, look=(.7, 0))
        blanket(c, x + 86, y - 128, 380, 90, t, shaded(WOOL if wool else LINEN, time), 5)
        return
    folk(c, x + 10, y - 112, .92 * s, who, t, "lie", mood, shadow=False)
    blob(c, [(x - 80, y - 60), (x - 86, y - 176), (x - 10, y - 208 - 5 * sin(t * 1.7)), (x + 160, y - 196), (x + 286, y - 176), (x + 296, y - 60)])
    fill(c, shaded(WOOL if wool else LINEN, time))
    for i, q in enumerate((-40, 30, 200, 250)):
        limb(c, [(x + q, y - (196 if i in (1, 2) else 184)), (x + q + 6, y - 64)], 12 if wool else 5, shaded(("#ffd9a0" if i % 2 else "#7a2a3a") if wool else "#cdbf9c", time))


def sack(c, x, y, s, t, label="flour"):
    scaled(c, x, y, s, lambda c: (blob(c, [(-70, -6), (-84, -90), (-50, -170), (50, -170), (84, -90), (70, -6)]), fill(c, "#e0c496"), blob(c, [(-50, -166), (-66, -204), (0, -186), (66, -204), (50, -166)]), fill(c, "#cfae7a"),
                                  limb(c, [(-50, -168), (50, -168)], 11, "#8a4a2c"), d.text(c, label, 0, -86, 40, col=rgb("#7a4a2a"))))


def barrel(c, x, y, s):
    scaled(c, x, y, s, lambda c: (blob(c, [(-66, -4), (-86, -100), (-66, -196), (66, -196), (86, -100), (66, -4)]), fill(c, "#a8683a"), limb(c, [(-76, -46), (76, -46)], 15, "#5a3428"), limb(c, [(-76, -154), (76, -154)], 15, "#5a3428"),
                                  faces.squircle(c, 0, -196, 66, 13), fill(c, "#d99a62"), d.text(c, "fish", 0, -100, 40, col=rgb("#fff0d0"))))


def fish(c, x, y, s, t, col="#7fb0c8", turn=0.0):
    scaled(c, x, y, s, lambda c: (blob(c, [(-90, 0), (-30, -38), (60, -30), (96, 0), (60, 30), (-30, 38)]), fill(c, col), d.poly(c, [(-80, 0), (-136, -40), (-136, 40)]), fill(c, d_mix(col, "#1a2a5a", .25)), d.circle(c, 62, -8, 8), fill(c, INK)), turn)


def donkey(c, x, y, s, t, left=False, col="#8f86a0"):
    """A donkey on y, about 300 * s long."""
    def draw(c):
        c.scale(-1 if left else 1, 1)
        for i, lx in enumerate((-86, -58, 56, 84)):
            limb(c, [(lx, -100), (lx + 9 * sin(t * 5 + i * 1.6), -6)], 20, d_mix(col, "#2a1a4a", .3 * (i % 2)))
        blob(c, [(-118, -110), (-110, -180), (0, -186), (100, -184), (118, -120), (60, -84), (-70, -84)])
        fill(c, col)
        limb(c, [(-112, -170), (-138, -110 + 10 * sin(t * 3))], 9, "#4a4060")
        limb(c, [(96, -164), (142, -238)], 50, col)
        blob(c, [(116, -276), (160, -290), (228, -232), (222, -200), (180, -204), (120, -230)])
        fill(c, col)
        faces.squircle(c, 212, -214, 24, 18)
        fill(c, "#e8e0ec")
        for q in (0, 1):
            blob(c, [(118 + q * 24, -276), (104 + q * 26, -340 + 5 * sin(t * 2 + q)), (124 + q * 26, -350), (142 + q * 20, -282)])
            fill(c, d_mix(col, "#2a1a4a", .15 * (1 - q)))
        d.circle(c, 166, -250, 9)
        fill(c, "#ffffff")
        d.circle(c, 169, -250, 5)
        fill(c, INK)
        limb(c, [(82, -190), (112, -262)], 13, "#4a4060")
    scaled(c, x, y, s, draw)


def knocks(c, x, y, t, when, n=2, gap=.35):
    """Little arcs where somebody knocks on a wall."""
    for i in range(n):
        q = t - when - i * gap
        if 0 < q < .9:
            for j in range(3):
                c.new_sub_path()
                c.arc(x, y, 30 + 34 * j + 60 * q, -.8, .8)
                d.stroke(c, rgb("#ffe6a0"), 9, max(0, 1 - q / .9))
                c.new_sub_path()
                c.arc(x, y, 30 + 34 * j + 60 * q, pi - .8, pi + .8)
                d.stroke(c, rgb("#ffe6a0"), 9, max(0, 1 - q / .9))


def head_at(c, x, y, s, draw, left=False):
    """Draws something around the middle of the head of a standing person whose feet are at (x, y)."""
    c.save()
    c.translate(x, y)
    c.scale(-s if left else s, s)
    c.translate(4, -428)
    draw(c)
    c.restore()


def beak(c):
    """The mask of the 1600s, over a head at (0, 0)."""
    blob(c, [(-66, -30), (-30, -74), (30, -74), (62, -34), (58, 40), (0, 72), (-60, 50)])
    fill(c, "#3a2a3a")
    blob(c, [(20, -34), (60, -26), (130, 8), (196, 62), (120, 44), (50, 40), (16, 20)])
    fill(c, "#e8d8b8")
    d.circle(c, 22, -14, 21)
    fill(c, "#7a4a2a")
    d.circle(c, 22, -14, 14)
    fill(c, "#bfe6e0")
    faces.squircle(c, -4, -66, 98, 13)
    fill(c, "#1f1226")
    box(c, -48, -124, 90, 62, "#1f1226", 12)


def crown(c):
    d.poly(c, [(-50, -46), (-56, -104), (-26, -76), (0, -116), (26, -76), (54, -104), (48, -46)])
    fill(c, "#ffc83a")
    for i in range(3):
        d.circle(c, -26 + i * 26, -58, 7)
        fill(c, RED)


def partyhat(c):
    d.poly(c, [(-34, -118), (0, -216), (34, -118)])
    fill(c, "#ff6f9a")
    limb(c, [(-24, -146), (20, -160)], 9, "#ffe45c")
    d.circle(c, 0, -218, 14)
    fill(c, "#ffe45c")


def two_rooms(c, t, time="night", lights=1.0):
    """The wall between you (left) and Agata (right), cut open. The floor is at 900."""
    for x, col in ((-200, "#d9a878"), (980, "#d98f7a")):
        col = shaded(col, time)
        box(c, x, 0, 1160, H + 200, col)
        r = rng(int(x + 300))
        for i in range(16):
            box(c, x + r.uniform(20, 1000), r.uniform(120, 820), r.uniform(70, 120), 28, d_mix(col, "#4a1f4a", .14), 9)
    box(c, -200, 0, W + 400, 60, shaded("#6b3f2c", time))
    box(c, -200, 900, W + 400, 400, shaded("#8a5a44", time))
    box(c, 926, 0, 68, 912, shaded("#b88a68", time))
    for i in range(12):
        box(c, 930 + 8 * (i % 2), 70 + i * 70, 52, 9, shaded("#8f6450", time))
    if lights > 0:
        candle(c, 220, 902, .9, t, lights)
        candle(c, 1700, 902, .9, t + 2, lights)
    light.air("#ffd9a0", "#1a1048", .5)


SICILY = [(1500, 210), (1330, 250), (1130, 262), (930, 250), (760, 290), (600, 270), (470, 330), (420, 430), (530, 520), (700, 580), (860, 680), (1010, 750), (1150, 850), (1290, 880), (1330, 800), (1310, 690), (1350, 560), (1410, 400), (1500, 270)]


def sicily(c, t, sick=0.0):
    """A simple map of the island; `sick` 0-1 spreads from Messina in its north-east corner."""
    ground(c, "#4fb0cc", "#1f5f96")
    for i in range(26):
        x, y = (i * 271) % 1920, (i * 173) % 1080
        limb(c, [(x + 10 * sin(t + i), y), (x + 24 + 10 * sin(t + i), y - 7), (x + 48 + 10 * sin(t + i), y)], 5, "#8fd8e8")
    blob(c, [(1590, 90), (1700, 60), (2000, -40), (2000, 460), (1800, 420), (1640, 320), (1580, 200)])
    fill(c, "#e8cf9a")
    d.poly(c, [(x + 9, y + 16) for x, y in SICILY])
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    fill(c, "#143f6e", .5)
    d.poly(c, SICILY)
    fill(c, "#f2dca8")
    c.save()
    d.poly(c, SICILY)
    c.clip()
    if sick > 0:
        parts.glow(c, 1470, 250, 1500 * sick, "#d0304a", .9)
        for i in range(90):
            a, q = pi * .5 + (i * .618 % 1) * pi * .56, (i * .377 % 1)
            x, y = 1470 + 1150 * q * cos(a) , 250 + 800 * q * sin(a)
            if q < sick:
                d.circle(c, x, y, 13 + 4 * sin(t * 3 + i))
                fill(c, "#a81f3f", .75)
    d.poly(c, [(1240, 470), (1310, 380), (1370, 470)])
    fill(c, "#7a78b8")
    d.poly(c, [(1282, 416), (1310, 380), (1334, 416)])
    fill(c, "#ffffff")
    c.restore()


def crossfade(c, k, a, b_):
    """Two pictures, k = 0 is the first."""
    if k < 1:
        a(c)
    ghost(c, k, b_)


def tile(c, x, y, w, h, k, col, draw=None):
    """A small framed picture that pops up."""
    def paint(c):
        box(c, -w / 2 + 8, -h / 2 + 14, w, h, "#120830", 30, .4)
        box(c, -w / 2, -h / 2, w, h, "#fff4e0", 30)
        c.save()
        d.rrect(c, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 22)
        c.clip()
        box(c, -w / 2, -h / 2, w, h, col)
        if draw:
            draw(c)
        c.restore()
    scaled(c, x, y, k, paint)


def gone(c, x, y, s, who, t, k, **more):
    """Somebody who fades to a pale outline as k goes to 1."""
    ghost(c, 1 - .84 * k, lambda c: folk(c, x, y, s, who, t * (1 - k), more.get("keys", "stand"), more.get("mood", "calm"), left=more.get("left", False), look=more.get("look", (0, 0)), shadow=k < .5))


def wrapped_sit(c, x, y, s, t=0):
    """The blanket around somebody who sits on a stool, looking to the left, in the pose "sitslump"."""
    c.save()
    c.translate(x, y - 134 * s)
    c.scale(-s, s)
    c.rotate(.36)
    blob(c, [(-40, -176), (22, -180), (50, -120), (58, -40), (46, 26), (-20, 40), (-78, 26), (-76, -90)])
    fill(c, WOOL)
    for yy in (-112, -8):
        limb(c, [(-72, yy - 6), (-6, yy + 12), (52, yy)], 13, "#ffd9a0")
    limb(c, [(12, -172), (24, -80), (14, 30)], 7, "#7a2a3a")
    c.restore()


def dish(c, x, y, r, full=None):
    """A plain wooden bowl that stands on y; `full` is the colour of what is in it."""
    if r < 2:
        return
    blob(c, [(x - r, y - r * .72), (x + r, y - r * .72), (x + r * .72, y - r * .16), (x + r * .3, y), (x - r * .3, y), (x - r * .72, y - r * .16)])
    fill(c, "#8a4f2c")
    faces.squircle(c, x, y - r * .74, r, r * .2)
    fill(c, "#b8733f")
    faces.squircle(c, x, y - r * .74, r * .84, r * .14)
    fill(c, full or "#5a3018")


def north(c, t, y=860):
    """A town north of the Alps, with steep roofs and timber frames."""
    sky(c, "#4a4378", "#d98a6a", 760)
    for i in range(10):
        x, w, h = -120 + i * 214, 206, 380 + 60 * ((i * 5) % 3)
        col = d_mix(("#e8d8b8", "#d8b898", "#c9c2a8", "#e0c8a0")[i % 4], "#1c1450", .28)
        box(c, x, y - h, w, h, col)
        d.poly(c, [(x - 16, y - h), (x + w / 2, y - h - 190), (x + w + 16, y - h)])
        fill(c, "#5a3048" if i % 2 else "#6b3a44")
        beam = "#4a2a30"
        for q in (0, .5, 1):
            limb(c, [(x + 7 + q * (w - 14), y - h), (x + 7 + q * (w - 14), y)], 11, beam)
        for q in range(3):
            limb(c, [(x, y - h + 6 + q * 130), (x + w, y - h + 6 + q * 130)], 11, beam)
        limb(c, [(x + 8, y - h + 134), (x + w / 2, y - h + 8)], 9, beam)
        for q in (0, 1):
            box(c, x + 34 + q * 96, y - h + 164, 46, 62, "#241a3c", 5)
        if i % 2:
            box(c, x + 62, y - 170, 82, 170, "#3f2a3a", 8)
    stonefloor(c, y, "sunset", "#a8988f")
