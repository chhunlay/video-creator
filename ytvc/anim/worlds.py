"""The bold style's little worlds: people and things together in a place, filmed by a camera with near and far layers."""
import math
from functools import lru_cache

import cairo
from PIL import Image, ImageFilter

from . import bold, cast, faces, parts, pops, things
from . import draw as d
from .cast import blob, fill, limb, rgb

# zoom and sideways shift of the camera, from the start of the scene to its end
MOVES = {"push": (1.0, 1.12, 0, 0), "pull": (1.12, 1.0, 0, 0), "left": (1.1, 1.1, 55, -55), "right": (1.1, 1.1, -55, 55),
         "still": (1.0, 1.0, 0, 0)}
FAR, MID, NEAR = .45, 1.0, 1.9          # how strongly a layer follows the camera
CAM = 3840                              # where the camera of an outdoor place stands: the houses of the suburb are whole
SIDE_MOODS = ("happy", "sad", "think", "surprised", "angry")     # what a face from the side can show
TABLE = 780                             # the back edge of the table
SOFT = 4                                # blurred layers are drawn this much smaller: softer and faster
WOOD = ("#a8603f", "#7b3f36", "#d98d57")


def _move(c, name, p, depth):
    """Moves the picture for a layer; p is how far through the scene we are, 0 to 1."""
    z0, z1, x0, x1 = MOVES[name]
    z = 1 + (z0 + (z1 - z0) * p - 1) * depth
    c.translate(d.W / 2 + (x0 + (x1 - x0) * p) * depth, d.H / 2)
    c.scale(z, z)
    c.translate(-d.W / 2, -d.H / 2)


def _soft(c, paint, blur):
    """Paints a layer out of focus: `paint(context)` draws it at full size."""
    w, h = d.W // SOFT, d.H // SOFT
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    b = cairo.Context(small)
    b.scale(1 / SOFT, 1 / SOFT)
    paint(b)
    small.flush()
    # the four channels are blurred alike, so their order does not matter
    im = Image.frombuffer("RGBA", (w, h), bytes(small.get_data()), "raw", "RGBA", small.get_stride(), 1)
    data = bytearray(im.filter(ImageFilter.GaussianBlur(blur / SOFT)).tobytes())
    pat = cairo.SurfacePattern(cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, w, h))
    pat.set_extend(cairo.EXTEND_PAD)
    pat.set_filter(cairo.FILTER_BILINEAR)
    c.save()
    c.rectangle(0, 0, d.W, d.H)
    c.clip()
    c.scale(SOFT, SOFT)
    c.set_source(pat)
    c.paint()
    c.restore()


@lru_cache(maxsize=None)
def foot(name):
    """How far below its middle a thing ends, for a radius of 1, so it can stand on a table without floating."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 300)
    things.thing(cairo.Context(s), name, 150, 150, 75, 0)
    s.flush()
    alpha = Image.frombuffer("RGBA", (300, 300), bytes(s.get_data()), "raw", "BGRA", 0, 1).getchannel("A")
    box = alpha.point(lambda a: 255 if a > 150 else 0).getbbox()        # soft shadows and glows don't count
    return (box[3] - 150) / 75 if box else 1.0


def _thing(c, t, it, since, floor):
    """One thing standing on `floor`, or floating where its "y" says; it pops up when its words are spoken."""
    k = d.pop(d.win(since, 0, .4)) if it.get("at") else 1
    if k <= .01:
        return
    x, r = it.get("x", 50) / 100 * d.W, it.get("size", 130)
    if "y" in it:
        y = it["y"] / 100 * d.H + 7 * math.sin(t * 1.3 + x)
    else:
        y = floor - foot(it["thing"]) * r * k
        c.save()
        c.translate(x, floor)
        c.scale(1, .16)
        d.circle(c, 0, 0, r * 1.05 * k)
        c.restore()
        fill(c, "#1a0820", .35)
    things.thing(c, it["thing"], x, y, r * k, t)


def _thought(c, t, name, x, y, way):
    """A cloud with a thing in it, beside the head at (x, y); way is 1 for right of it, -1 for left."""
    k = d.pop(d.win(t, .35, .45))
    if k <= .01:
        return
    for i, (dx, dy, r) in enumerate(((150, -40, 13), (196, -84, 21))):
        d.circle(c, x + way * dx, y + dy + 4 * math.sin(t * 2 + i), r * min(1, k))
        fill(c, "#ffffff", .95)
    c.save()
    c.translate(x + way * 390, max(y - 150, 225) + 7 * math.sin(t * 1.4))
    c.scale(k, k)
    for dx, dy, r in ((-120, 24, 92), (-62, -62, 104), (48, -74, 110), (128, 8, 96), (54, 66, 104), (-58, 72, 98), (0, 0, 140)):
        d.circle(c, dx, dy, r)
        fill(c, "#ffffff")
    things.thing(c, name, 0, 0, 118, t)
    c.restore()


def _mood(m, t, at):
    """(mood, bounce): somebody with "then" changes their face when the words in "at" are spoken."""
    if m.get("then") and t >= at:
        return m["then"], 16 * math.sin(math.pi * d.win(t, at, .35))
    return m.get("mood", "calm"), 0


def _sitter(c, t, i, m, at):
    """Somebody behind the table, from the front. Their arms are drawn later, over the table."""
    mood, hop = _mood(m, t, at)
    x, s = m.get("x", 50) / 100 * d.W, m.get("size", 100) / 100 * 1.34
    side = {"left": -.85, "right": .85}.get(m.get("look"), 0)
    look = (side + .15 * math.sin(t * .8 + i), (.6 if m.get("look") == "down" else 0) + .08 * math.sin(t * 1.2))
    lean = .05 * (side > 0) - .05 * (side < 0) + (.05 if mood in ("sad", "think") else 0)
    y = TABLE - 345 * s + (26 * s if m.get("do") == "cheeks" else 0) - hop
    breathe = 5 * math.sin(t * 1.6 + i)
    faces.bust(c, x, y, s, m["who"], m.get("wear"), breathe, mood=mood, tired=m.get("tired", 0), look=look,
               closed=0 if mood in ("surprised", "asleep") else faces.blink(t + i * 1.3, m.get("tired", 0)),
               tilt=lean + .015 * math.sin(t * .9 + i))
    return x, y + breathe * .5, s


def _table(c, look):
    dark = .45 * look["star"]
    base, edge, lit = (cast.d_mix(v, "#1a1048", dark) for v in WOOD)
    c.rectangle(-600, TABLE, d.W + 1200, 2200)                  # far beyond the frame: a Short shows more of it
    fill(c, base)
    for i, y in enumerate((TABLE + 74, TABLE + 160, TABLE + 262)):
        c.rectangle(-600, y, d.W + 1200, 4 + i)
        fill(c, edge, .55)
    c.rectangle(-600, TABLE, d.W + 1200, 12)
    fill(c, lit)
    parts.glow(c, d.W / 2, TABLE + 90, 760, "#ffd98a", .20 + .16 * look["star"])


def _behind(c, t, m):
    """Somebody close to the camera with their back to us, looking into the scene."""
    s = m.get("size", 100) / 100 * 1.5
    faces.back(c, m.get("x", 25) / 100 * d.W, 610, s, m["who"], m.get("wear"), 5 * math.sin(t * 1.4),
               .03 * math.sin(t * .7) + {"left": -.06, "right": .06}.get(m.get("look"), 0))


def _window(c, t):
    """We stand indoors at a window: frame, sill and curtains around the view."""
    for x, y, w, h in ((-300, -200, 520, 1500), (1700, -200, 520, 1500), (-300, -200, 2520, 262), (-300, 960, 2520, 400)):
        c.rectangle(x, y, w, h)
        fill(c, "#4a2a5c")
    for x, y, w, h in ((206, 48, 26, 930), (1690, 48, 26, 930), (206, 48, 1510, 26), (948, 48, 22, 930)):
        c.rectangle(x, y, w, h)
        fill(c, "#fff0d8")
    c.rectangle(120, 946, 1680, 40)
    fill(c, "#f2cfa0")
    for x, way in ((150, 1), (1770, -1)):
        sway = 10 * math.sin(t * .8 + x)
        blob(c, [(x - 190, -120), (x + 190, -120), (x + 120 * way + sway, 480), (x + 40 * way + sway, 1000), (x - 190, 1100)])
        fill(c, "#b8305a")
        for q in (-60, 20, 90):
            limb(c, [(x + q, -60), (x + q * .6 + sway, 900)], 12, "#8f2650")


def _leaves(c, t):
    for x, y, a0, col in ((-40, 1120, -.2, "#14533f"), (1960, 1120, -1.35, "#0f4436"), (1980, -60, 2.5, "#1b6a4b")):
        for i in range(5):
            c.save()
            c.translate(x, y)
            c.rotate(a0 + i * .38 + .03 * math.sin(t * 1.2 + i))
            blob(c, [(-34, 0), (-74, -170), (0, -400), (74, -170), (34, 0)])
            fill(c, col)
            c.restore()


def _dashboard(c, t):
    """We sit in a car: roof, pillars, dashboard, wheel and a mirror."""
    d.poly(c, [(-300, -200), (2220, -200), (2220, 90), (-300, 90)])
    fill(c, "#241838")
    for q in (-1, 1):
        d.poly(c, [(960 + q * 1260, 60), (960 + q * 830, 60), (960 + q * 940, 860), (960 + q * 1260, 860)])
        fill(c, "#2f2048")
    blob(c, [(-400, 1400), (-300, 800), (500, 760), (1500, 760), (2300, 800), (2300, 1400)])
    fill(c, "#1b112c")
    limb(c, [(-60, 838), (960, 800), (1980, 838)], 10, "#4a3b6b")
    d.rrect(c, 830, 60, 260, 84, 30)
    fill(c, "#150d26")
    c.save()
    c.translate(560, 1130)
    c.scale(1, .8)
    d.circle(c, 0, 0, 300)
    d.stroke(c, rgb("#0d0818"), 56)
    c.arc(0, 0, 300, math.pi * 1.15, math.pi * 1.7)
    d.stroke(c, rgb("#5a4a80"), 11)
    c.restore()


FRAMES = {"window": _window, "leaves": _leaves, "car": _dashboard}


def _rain(c, t, clouds):
    """Grey light and rain; `clouds` hide the sky and the Sun, but not in a close shot, where heads would be in them."""
    c.rectangle(-100, -100, d.W + 200, d.H + 3000)
    fill(c, "#26345e", .45)
    for i in range(16 if clouds else 0):
        x = i * 150 - 130 + 16 * math.sin(t * .4 + i)
        d.circle(c, x, 60 + 46 * math.sin(i * 2.1), 200)
        fill(c, ("#4a5680", "#556290", "#404b74")[i % 3])
    for i in range(130):
        x, v = (i * 397) % 2100 - 60, 1500 + (i * 53) % 500
        y = ((i * 211) % 1300 + t * v) % 1300 - 110
        c.move_to(x - y * .10, y)
        c.line_to(x - y * .10 - 6, y + 58)
        d.stroke(c, rgb("#cfe0ff"), 3, .38)


def _walkers(c, t, dur, crew):
    """People in the place itself, from the side; somebody who walks comes in and stops at their spot."""
    arrive = min(2.4, dur * .5)
    for i, (m, at) in enumerate(crew):
        left, do, x = m.get("turn") == "left", m.get("do", "stand"), m.get("x", 50) / 100 * d.W
        s, (mood, hop) = m.get("size", 100) / 100 * bold.SCALE, _mood(m, t, at)
        if do == "walk":
            x += (1 if left else -1) * cast.WALK_SPEED * s * cast.PEOPLE[m["who"]]["size"] * max(0, arrive - t)
            do = "walk" if t < arrive else "stand"
        cast.character(c, x, bold.GROUND - hop, s, m["who"], t + i * .9, do, mood if mood in SIDE_MOODS else "think", m.get("holds"),
                       left, do == "talk", m.get("wear"), m.get("tired", 0))


def _table_scene(c, t, look, crew, items):
    seats = [(m,) + _sitter(c, t, i, m, at) for i, (m, at) in enumerate(crew)]
    _table(c, look)
    for m, x, y, s in seats:
        faces.arms(c, x, y, s, m["who"], m.get("wear"), m.get("do", "rest"), t, (TABLE + 62 - y) / s, m.get("tired", 0), m.get("holds"))
    for it, at in items:
        _thing(c, t, it, t - at, TABLE + 130)
    for m, x, y, s in seats:
        if m.get("thinks"):
            _thought(c, t, m["thinks"], x, y - 20, 1 if x < d.W * .55 else -1)


def world(c, t, dur, spec, reveals):
    """
    A place with things and people in it, filmed by a moving camera.

    "view": "table" puts them at a table in front of the blurred place; "wide" (the default) stands them in the place
    itself, where "zoom" and "focus" go closer to a part of it. People with "back" are near the camera, and a "frame"
    (a window, leaves, a car) is nearer still.
    """
    table, look = spec.get("view") == "table", bold._look(spec)
    move, p = spec.get("move", "push"), d.smooth(d.clamp(t / max(dur, .1)))
    times = iter(reveals)
    items = [(it, next(times) if it.get("at") else 0) for it in spec.get("things", [])]
    crew = [(m, next(times) if m.get("at") else 0) for m in spec.get("cast", [])]
    near = [m for m, _ in crew if m.get("back")]
    crew = [(m, at) for m, at in crew if not m.get("back")]
    zoom, (fx, fy) = spec.get("zoom", 1.35 if table else 1), spec.get("focus", (50, 45))
    left = min(max(fx / 100 * d.W - d.W / zoom / 2, 0), d.W - d.W / zoom)
    top = min(max(fy / 100 * d.H - d.H / zoom / 2, 0), d.H - d.H / zoom)

    def closer(b, depth):
        _move(b, move, p, depth)
        b.scale(zoom, zoom)
        b.translate(-left, -top)

    def place(b):
        closer(b, FAR if table else MID)
        bold.PLACES[spec["place"]](b, t, look, CAM)

    if not spec.get("_no_bg"):
        if table or near:                                       # what is close is sharp, so the rest is not
            _soft(c, place, 10 if table else 2.5)
        else:
            c.save()
            place(c)
            c.restore()
    c.save()
    if table:
        _move(c, move, p, MID)
        _table_scene(c, t, look, crew, items)
    else:
        closer(c, MID)
        _walkers(c, t, dur, crew)
        for it, at in items:
            _thing(c, t, it, t - at, bold.GROUND + 34)
        if spec["place"] == "shop":
            bold.shop_counter(c)
        for m, _ in crew:
            if m.get("thinks"):
                size = m.get("size", 100) / 100 * bold.SCALE * cast.PEOPLE[m["who"]]["size"]
                x = m.get("x", 50) / 100 * d.W
                _thought(c, t, m["thinks"], x, bold.GROUND - 430 * size, 1 if x < d.W * .55 else -1)
    c.restore()
    if spec.get("rain"):
        _rain(c, t, zoom < 1.3)
    c.save()
    _move(c, move, p, NEAR)
    for m in near:
        _behind(c, t, m)
    c.restore()
    if spec.get("frame"):
        def frame(b):
            _move(b, move, p, 1.4)
            FRAMES[spec["frame"]](b, t)
        _soft(c, frame, 14 if spec["frame"] == "leaves" else 2)
    bold._edges(c, look)
    for text in spec.get("pops", []):                           # quiet the picture behind a big text
        if text["kind"] in ("number", "word"):
            x, y = pops.SIDES[text.get("side", "right")][:2]
            parts.glow(c, x, y + 40, 700, "#120a30", .62)
    parts.heading(c, t, spec.get("title", ""), start=.1)
