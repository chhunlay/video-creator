"""Short texts that pop up over a bold scene when their words are spoken: a day counter, a number, a word, a name."""
import math

from . import draw as d
from . import parts
from .cast import fill, rgb

HOLD = {"day": 3.6, "number": 3.0, "word": 2.4, "name": 3.8}     # seconds on screen, less if another text follows
OUT = .25                                                       # fading out, the last part of HOLD
YELLOW, WHITE = "#ffd45c", "#ffffff"
SIDES = {"left": (490, 390, 880, 1.0), "right": (1430, 390, 880, 1.0),
         "center": (960, 190, 1500, .68)}                       # centre x, y, widest, size; the centre one is above the heads
LEFT = 100                                                      # where the day counter and the name card start


def number(item, k):
    """The value as shown when it has counted up by share k, e.g. "10,000" or "60%"."""
    value = item["value"]
    places = len(str(value).split(".")[1]) if isinstance(value, float) else 0
    return f"{item.get('prefix', '')}{value * k:,.{places}f}{item.get('suffix', '')}"


def _shadow(c, x, y, w, h):
    """A soft dark patch, so the text reads on any backdrop."""
    c.save()
    c.translate(x, y)
    c.scale(1, h / w)
    parts.glow(c, 0, 0, w, "#12062b", .55)
    c.restore()


def _letters(c, s, x, y, size, since, tired, face):
    """
    Heavy text centred on (x, y) that is as tired as its reader.

    0 pops in, 1 trembles, 2 also sees double, 3 arrives letter by letter and sags.
    """
    if not tired:
        parts.big_text(c, s, x, y, size, scale=d.pop(d.win(since, 0, .4)), face=face)
        return
    w = d.text_width(s, size, "ExtraBold")
    c.push_group()
    parts.big_text(c, s, x, y, size, face=face)
    whole = c.pop_group()
    if tired > 1:
        for way in (-1, 1):
            c.save()
            c.translate(way * size * (.07 + .03 * math.sin(since * 2.3)), way * size * .02)
            c.set_source(whole)
            c.paint_with_alpha(.30 * d.win(since, .1, .5))
            c.restore()
    for i, _ in enumerate(s):
        a, b = (x - w / 2 + d.text_width(s[:n], size, "ExtraBold") if n else x - w / 2 for n in (i, i + 1))
        start = i * .10 if tired == 3 else 0
        if since < start or s[i] == " ":
            continue
        sag = d.win(since, start + .3, 1.4) if tired == 3 else 0
        k = d.pop(d.win(since, start, .4))
        mid = (a + b) / 2
        c.save()
        c.translate(mid + tired * 1.3 * math.sin(since * 21 + i * 2), y + tired * 1.3 * math.sin(since * 26 + i * 3)
                    + sag * size * (.05 + .16 * abs(math.sin(i * 2.1 + 1))))
        c.rotate(sag * .17 * math.sin(i * 1.7 + 1))
        c.scale(k, k)
        c.translate(-mid, -y)
        c.rectangle(a - (30 if i == 0 else 0), y - size, b - a + (30 if i == 0 else 0) + (30 if i == len(s) - 1 else 0), size * 2)
        c.clip()
        c.set_source(whole)
        c.paint()
        c.restore()


def _corner(c, item, since, slide):
    """The day counter (top left, or right) or the name card (bottom left), sliding in from its side."""
    day = item["kind"] == "day"
    s, y = item["text"].upper() if day else item["text"], 140 if day else 850
    size = d.fit_size(s, 130 if day else 88, 900, "ExtraBold")
    sub = d.fit_size(item.get("sub", ""), 50, 900, "ExtraBold")
    w = max(d.text_width(s, size, "ExtraBold"), d.text_width(item.get("sub", ""), sub, "ExtraBold"))
    right = item.get("side") == "right"
    c.translate((1 if right else -1) * (LEFT + w + 80) * (1 - slide) + (d.W - 2 * LEFT - w if right else 0), 0)
    _shadow(c, LEFT + w / 2, y + 40, w * .8 + 160, 190)
    if not day:
        d.rrect(c, LEFT - 34, y - 46, 12, 150 if item.get("sub") else 92, 6)
        fill(c, YELLOW)
    _letters(c, s, LEFT + d.text_width(s, size, "ExtraBold") / 2, y, size, since + (0 if item.get("tired") else 1),
             item.get("tired", 0), YELLOW if day else WHITE)
    if item.get("sub"):
        parts.big_text(c, item["sub"], LEFT + d.text_width(item["sub"], sub, "ExtraBold") / 2, y + size * .5 + 44, sub,
                       face=WHITE if day else YELLOW)


def _middle(c, item, since):
    """A number that counts up, or a word."""
    x, y, room, k = SIDES[item.get("side", "right")]
    final = number(item, 1) if item["kind"] == "number" else item["text"].upper()
    s = number(item, 1 - (1 - d.win(since, 0, .8)) ** 3) if item["kind"] == "number" else final
    size = d.fit_size(final, int((270 if item["kind"] == "number" else 170) * k), room, "ExtraBold")
    _shadow(c, x, y + 20, min(room, d.text_width(final, size, "ExtraBold")) * .62 + 160, size * 1.5)
    _letters(c, s, x, y, size, since, item.get("tired", 0), YELLOW)
    if item.get("sub"):
        parts.big_text(c, item["sub"], x, y + size * .62 + 62 * k, int(84 * k), room, d.pop(d.win(since, .2, .4)), WHITE)


def draw(c, t, items, times):
    """Draws the text that is up at time t: only ever one, the next takes over from the one before."""
    for i, (item, at) in enumerate(zip(items, times)):
        end = min([at + HOLD[item["kind"]]] + list(times[i + 1:]))
        if not at <= t < end:
            continue
        c.save()
        c.push_group()
        if item["kind"] in ("day", "name"):
            _corner(c, item, t - at, 1 - (1 - d.win(t, at, .45)) ** 3)
        else:
            _middle(c, item, t - at)
        c.pop_group_to_source()
        c.paint_with_alpha(1 - d.win(t, end - OUT, OUT))
        c.restore()
