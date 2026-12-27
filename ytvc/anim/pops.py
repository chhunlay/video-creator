"""Short texts over a bold scene when their words are spoken: a day ribbon, a number, a word, a name tag."""
from . import draw as d
from . import parts
from .cast import fill, rgb

HOLD = {"day": 3.6, "number": 3.0, "word": 2.4, "name": 3.8}     # seconds on screen, less if another text follows
OPEN, OUT = .3, .25                                             # opening at the start of HOLD, fading out at its end
YELLOW, WHITE = "#ffd45c", "#ffffff"
RIBBON, FOLD = "#b8305a", "#7d1d45"
SIDES = {"left": (490, 390, 880, 1.0), "right": (1430, 390, 880, 1.0),
         "center": (960, 190, 1500, .68)}                       # centre x, y, widest, size; the centre one is above the heads


def number(item, k):
    """The value as shown when it has counted up by share k, e.g. "10,000" or "60%"."""
    value = item["value"]
    places = len(str(value).split(".")[1]) if isinstance(value, float) else 0
    return f"{item.get('prefix', '')}{value * k:,.{places}f}{item.get('suffix', '')}"


def tag(c, s, x, y, size, room, since, point=0):
    """
    White text on a coloured plate that opens from its middle, then stands still.

    Parameters:
    x (float): The middle of the plate.
    room (float): The widest the text may be; longer text gets smaller.
    point (int): How far the ends reach out to a point, as on a ribbon; 0 for a plain tag.
    """
    size = d.fit_size(s, size, room)
    k = 1 - (1 - d.win(since, 0, OPEN)) ** 3
    w, h = (d.text_width(s, size) / 2 + size * .62) * k, size * .86
    for dy, col in ((7, FOLD), (0, RIBBON)):
        d.poly(c, [(x - w, y - h + dy), (x + w, y - h + dy), (x + w + point * k, y + dy), (x + w, y + h + dy),
                   (x - w, y + h + dy), (x - w - point * k, y + dy)])
        fill(c, col)
    y += size * .10 * any(ch in "gjpqy" for ch in s)            # d.text centres the ink; keep the capitals in the middle
    d.text(c, s, x, y, size, col=rgb(WHITE), alpha=d.win(since, OPEN * .6, .2))


def _sub(c, s, x, y, size, room, since):
    """The small line that belongs to a text, faded in after it."""
    if s:
        parts.big_text(c, s, x, y, size, room, alpha=float(since >= OPEN))


def _number(c, item, since):
    x, y, room, k = SIDES[item.get("side", "right")]
    final = number(item, 1)
    size = d.fit_size(final, int(250 * k), room * .82, "ExtraBold")     # clear of the picture beside it
    parts.big_text(c, number(item, 1 - (1 - d.win(since, 0, .8)) ** 3), x, y, size, face=YELLOW)
    _sub(c, item.get("sub"), x, y + size * .62 + 58 * k, int(80 * k), room, since)


def _draw(c, item, since):
    kind, s, sub = item["kind"], item.get("text"), item.get("sub")
    if kind == "number":
        _number(c, item, since)
    elif kind == "day":
        tag(c, s, d.W / 2, 100, 56, 1100, since, 34)
        _sub(c, sub, d.W / 2, 190, 40, 1100, since)
    elif kind == "word":
        x, y, room, k = SIDES[item.get("side", "right")]
        tag(c, s, x, y, int(92 * max(k, .8)), room - 140, since)
        _sub(c, sub, x, y + 128, 46, room, since)
    else:
        size = d.fit_size(s, 62, 800)
        x = 100 + d.text_width(s, size) / 2 + size * .62
        tag(c, s, x, 860, size, 800, since)
        _sub(c, sub, 100 + d.text_width(sub or "", 42, "ExtraBold") / 2, 955, 42, None, since)


def draw(c, t, items, times):
    """Draws the text that is up at time t: only ever one, the next takes over from the one before."""
    for i, (item, at) in enumerate(zip(items, times)):
        end = min([at + HOLD[item["kind"]]] + list(times[i + 1:]))
        if not at <= t < end:
            continue
        c.save()
        c.push_group()
        _draw(c, item, t - at)
        c.pop_group_to_source()
        c.paint_with_alpha(min(1, (t - at) / .1 + .2) * (1 - d.win(t, end - OUT, OUT)))
        c.restore()
