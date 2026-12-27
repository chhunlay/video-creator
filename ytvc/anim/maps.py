"""The "map" animation: countries whose borders draw in and fill, places marked by pins, and routes that travel.

Map data is Natural Earth (public domain): today's borders, drawn as they are controlled in practice.
"""
import difflib
import hashlib
import json
import math
import random
import unicodedata
import urllib.request
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import cairo

from . import draw as d
from . import parts
from .icons import icon
from ..errors import PackError

DATA_DIR = Path.home() / "Library/Application Support/ytvc/maps"
BASE_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/"
COUNTRIES, PLACES = "ne_50m_admin_0_countries.geojson", "ne_10m_populated_places_simple.geojson"
FILES = {COUNTRIES: "3e458fc036ad0a66411f2c1e6cac49c5d7bfb81cb1123bc513b22511a2b7fdeb",
         PLACES: "fd3fa867a320cbd5c5b6bb5bc550afeec2939fb2cef688e508007282a55ac42f"}
ALIASES = {"usa": "United States of America", "us": "United States of America", "america": "United States of America",
           "uk": "United Kingdom", "britain": "United Kingdom", "great britain": "United Kingdom", "burma": "Myanmar",
           "holland": "Netherlands", "turkiye": "Turkey", "swaziland": "eSwatini", "macedonia": "North Macedonia",
           "cape verde": "Cabo Verde", "dr congo": "Dem. Rep. Congo", "drc": "Dem. Rep. Congo",
           "vatican city": "Vatican"}

FIT = (170, 130, d.W - 170, d.H - 120)      # items are fitted into this part of the frame
TITLE_ROOM = 110                            # extra space at the top when the scene has a title
MAX_SCALE = d.W / 16                        # pixels per degree: never closer than about 16 degrees across
MARGIN = 40                                 # labels keep this far from the frame's edge
WIDE = 0.82                                 # the camera starts this far out and settles in
# What to keep of the world: more than the frame, for the wide start and for Shorts, whose tall frame shows more map
EXTENT = (-450, -1700, 2370, 3150)
LABEL_SIZE, LABEL_H = 44, 74
BADGE = (0.24, 0.31, 0.46)                  # behind a travelling icon: white and coloured icons both show on it
LIGHT = {"sea": (0.70, 0.86, 0.95), "land": (0.96, 0.93, 0.85), "line": (0.77, 0.72, 0.62)}
BOLD = {   # sea: middle to edge; shallow: bands along the coast; land: (base, shadow, light)
    "sky": dict(sea=("#2fa3dc", "#1a6fb8"), shallow="#7fdcf0", land=("#7ccb7a", "#2f8a6a", "#b4e88e"), line="#4fa56c",
                edge="#0d3a6a", cloud="#ffffff"),
    "plain": dict(sea=("#4a2a9c", "#23115c"), shallow="#8a4fd0", land=("#c4568f", "#5c1f6e", "#ff9a8a"), line="#8f3480",
                  edge="#0f0529", cloud="#ffb0c0"),
    "night": dict(sea=("#1d3278", "#0b1440"), shallow="#3a63b8", land=("#3d5a9e", "#16245c", "#7a9be0"), line="#2a4080",
                  edge="#03051a", cloud="#9fb0ff"),
}
BOLD["city"] = BOLD["plain"]
LIFT = 13                                   # how far a highlighted country rises off the map
NIGHT = {"sea": (0.07, 0.10, 0.20), "land": (0.19, 0.24, 0.37), "line": (0.33, 0.39, 0.54)}


# ------------------------------------------------------------------ data
def ensure_data(folder=None):
    """Downloads the map data once and checks it; returns its folder."""
    folder = Path(folder or DATA_DIR)
    for name, sha in FILES.items():
        out = folder / name
        if out.exists():
            continue
        folder.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(BASE_URL + name, timeout=60) as r:
                data = r.read()
        except OSError as e:
            raise PackError(f"Could not download the map data ({e}). Check the internet connection and try again.") \
                from None
        if hashlib.sha256(data).hexdigest() != sha:
            raise PackError("The map data arrived damaged; check the internet connection and try again.")
        tmp = out.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.rename(out)
    return folder


def _key(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return " ".join("".join(ch if ch.isalnum() else " " for ch in s).split())


@dataclass(frozen=True, eq=False)
class Country:
    name: str
    code: str
    polygons: tuple                  # each a tuple of rings (outline first, then holes) of (lon, lat)
    centre: tuple

    @property
    def main(self):
        """The polygons that make up the country itself, without overseas parts and small islands."""
        areas = [_area(p[0]) for p in self.polygons]
        return [p for p, a in zip(self.polygons, areas) if a >= 0.2 * max(areas)]


def _area(ring):
    k = math.cos(math.radians(sum(y for _, y in ring) / len(ring)))
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:]))) / 2 * k


def _features(name):
    return json.loads((ensure_data() / name).read_text(encoding="utf-8"))["features"]


@lru_cache(maxsize=1)
def _countries():
    """(all countries, everyday name -> country, code -> country)."""
    every, rows = [], []
    for f in _features(COUNTRIES):
        p, g = f["properties"], f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        co = Country(p["NAME"], p["ADM0_A3"], tuple(tuple(tuple((x, y) for x, y, *_ in r) for r in poly)
                                                    for poly in polys), (p["LABEL_X"], p["LABEL_Y"]))
        every.append(co)
        rows.append((p, co))
    names, codes = {}, {}
    for field in ("NAME", "NAME_LONG", "ADMIN", "FORMAL_EN", "GEOUNIT", "BRK_NAME"):    # best name first
        for p, co in rows:
            if p.get(field):
                names.setdefault(_key(p[field]), co)
    for alias, name in ALIASES.items():
        names[alias] = names[_key(name)]
    for field in ("ADM0_A3", "ISO_A3_EH"):
        for p, co in rows:
            codes.setdefault(p[field].lower(), co)
    return every, names, codes


@lru_cache(maxsize=1)
def _places():
    """name -> [(population, lon, lat, {region and country names})], biggest first."""
    out = {}
    for f in _features(PLACES):
        p = f["properties"]
        lon, lat = f["geometry"]["coordinates"][:2]
        region = {_key(p[k]) for k in ("adm0name", "adm1name", "sov0name") if p.get(k)}
        names = {p["name"], p["nameascii"], *(p.get("namealt") or "").split("|")}
        for n in {_key(x) for x in names if x} - {""}:
            out.setdefault(n, []).append((p["pop_max"], lon, lat, region))
    for hits in out.values():
        hits.sort(key=lambda h: -h[0])
    return out


def _suggest(name, known):
    close = difflib.get_close_matches(_key(name), known, n=2, cutoff=0.7)
    return " Did you mean " + " or ".join(c.title() for c in close) + "?" if close else ""


def country(name):
    """
    The country with this everyday name or three-letter code.

    Raises:
    PackError: When there is none (the message suggests a close name).
    """
    _, names, codes = _countries()
    found = names.get(_key(name)) or codes.get(name.strip().lower())
    if not found:
        raise PackError(f"No country called \"{name}\" on today's map.{_suggest(name, names)}")
    return found


def place(where):
    """
    Longitude and latitude of a stop or pin.

    Parameters:
    where (str | dict): A country, a city ("Paris"; "Birmingham, Alabama" for one that isn't the biggest),
        or {"place", "lat", "lon"} for anything else.

    Returns:
    tuple[float, float]: (lon, lat).

    Raises:
    PackError: When the name isn't known.
    """
    if isinstance(where, dict):
        if "lat" in where:
            return float(where["lon"]), float(where["lat"])
        where = where["place"]
    names = _countries()[1]
    if _key(where) in names:
        return names[_key(where)].centre
    city, _, region = where.partition(",")
    for _, lon, lat, regions in _places().get(_key(city), []):
        if not region or _key(region) in regions or names.get(_key(region)) in {names[r] for r in regions if r in names}:
            return lon, lat
    raise PackError(f"No place called \"{where}\" on the map.{_suggest(where, _places())} "
                    "For an old or small place add its \"lat\" and \"lon\".")


def _name(where):
    """The label of a stop; None for a point that is only there to bend the route."""
    if isinstance(where, dict) and "place" not in where:
        return None
    return (where["place"] if isinstance(where, dict) else where).partition(",")[0].strip()


# ------------------------------------------------------------------ the view
def _merc(lat):
    return math.degrees(math.asinh(math.tan(math.radians(max(-85.0, min(85.0, lat))))))


@dataclass(frozen=True)
class View:
    """Mercator map placed on the 1920x1080 frame."""
    lon: float
    mid: float                       # Mercator height at the centre
    scale: float                     # pixels per degree of longitude
    cx: float
    cy: float

    def xy(self, lon, lat):
        return self.cx + ((lon - self.lon + 180) % 360 - 180) * self.scale, self.cy - (_merc(lat) - self.mid) * self.scale


def _outline_points(co):
    pts = []
    for poly in co.main:
        xs, ys = zip(*poly[0])
        steps = max(1, math.ceil((max(xs) - min(xs)) / 30))
        pts += [(min(xs) + (max(xs) - min(xs)) * i / steps, y) for i in range(steps + 1) for y in (min(ys), max(ys))]
    return pts


def _fit(points, title):
    """The view that holds all (lon, lat) points, crossing the date line when that is the shorter way."""
    lons = sorted(p[0] % 360 for p in points)
    gaps = [((lons[(i + 1) % len(lons)] - lon) % 360 or (360 if len(set(lons)) == 1 else 0), i)
            for i, lon in enumerate(lons)]
    gap, i = max(gaps)
    span = 360 - gap
    mid_lon = lons[(i + 1) % len(lons)] + span / 2
    heights = [_merc(p[1]) for p in points]
    x0, y0, x1, y1 = FIT
    y0 += TITLE_ROOM if title else 0
    scale = min(MAX_SCALE, 0.92 * (x1 - x0) / max(span, 1e-6),
                0.92 * (y1 - y0) / max(max(heights) - min(heights), 1e-6))
    return View(mid_lon, (max(heights) + min(heights)) / 2, scale, (x0 + x1) / 2, (y0 + y1) / 2)


def _pixels(ring, view):
    """The ring on the frame, once for every turn of the globe that shows; points closer than a pixel are dropped."""
    out = []
    ys = [view.cy - (_merc(lat) - view.mid) * view.scale for _, lat in ring]
    if max(ys) < EXTENT[1] or min(ys) > EXTENT[3]:
        return out
    base = [view.cx + (lon - view.lon) * view.scale for lon, _ in ring]
    for turn in (-2, -1, 0, 1, 2):
        dx = turn * 360 * view.scale
        if max(base) + dx < EXTENT[0] or min(base) + dx > EXTENT[2]:
            continue
        pts = []
        for (lon, _), x, y in zip(ring, base, ys):
            seam = abs(lon) > 179.99                 # the data cuts countries at the date line; that isn't a border
            if not pts or seam or abs(x + dx - pts[-1][0]) + abs(y - pts[-1][1]) > 1:
                pts.append((x + dx, y, seam))
        if len(pts) > 3:
            out.append(pts)
    return out


# ------------------------------------------------------------------ planning labels
@dataclass
class Label:
    text: str
    box: tuple                       # x0, y0, x1, y1
    item: int
    after: float = 0.0               # how far along a route (0-1) it appears
    leader: tuple | None = None      # the point it belongs to, when it sits beside it


@dataclass
class Plan:
    view: View
    countries: dict                  # item number -> [[(x, y, seam), ...] per ring]
    routes: dict                     # item number -> [(x, y, distance so far)]
    stops: dict                      # item number -> [(x, y, share of the route)]
    pins: dict                       # item number -> (x, y)
    labels: list


def _hit(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def _best(w, spots, blocked, lines):
    """The candidate (cost, centre x, centre y) whose w-wide label is inside the frame and covers the least."""
    best = None
    for cost, x, y in spots:
        cx = min(max(x, MARGIN + w / 2), d.W - MARGIN - w / 2)
        cy = min(max(y, MARGIN + LABEL_H / 2), d.H - MARGIN - LABEL_H / 2)
        box = (cx - w / 2, cy - LABEL_H / 2, cx + w / 2, cy + LABEL_H / 2)
        cost += (abs(cx - x) + abs(cy - y)) / 100
        cost += sum(20 + _hit(box, b) / 100 for b in blocked if _hit(box, b))
        cost += 0.8 * sum(box[0] < px < box[2] and box[1] < py < box[3] for px, py in lines)
        if best is None or cost < best[0]:
            best = (cost, box)
    return best[1]


def _around(x, y, w, half_w=0, half_h=0, gap=30):
    """Spots beside a point or small area: right first, then left, then all around and further away."""
    out = []
    for ring in range(6):
        reach = gap + ring * 45
        for turn in (0, 8, 1, 15, 7, 9, 4, 12, 2, 14, 6, 10, 3, 13, 5, 11):
            a = turn * math.pi / 8
            out.append((ring * 1.0 + 0.02 * len(out), x + math.cos(a) * (half_w + w / 2 + reach),
                        y + math.sin(a) * (half_h + LABEL_H / 2 + reach)))
    return out


def _inside(ring, x, y):
    odd = False
    for (x0, y0, _), (x1, y1, _) in zip(ring, ring[1:] + ring[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            odd = not odd
    return odd


def _roomy_spots(rings, w):
    """Spots inside a country's visible part, the ones furthest from its borders first."""
    out = []
    for ring in rings:
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        x0, x1 = max(min(xs), MARGIN + w / 2), min(max(xs), d.W - MARGIN - w / 2)
        y0, y1 = max(min(ys), 200), min(max(ys), d.H - 80)
        if x0 >= x1 or y0 >= y1:
            continue
        thin = ring[::max(1, len(ring) // 150)]
        for i in range(1, 14):
            for j in range(1, 10):
                x, y = x0 + (x1 - x0) * i / 14, y0 + (y1 - y0) * j / 10
                if _inside(thin, x, y):
                    room = min(math.hypot((px - x) / 2, py - y) for px, py, _ in thin)
                    out.append((3 - min(room, 150) / 50, x, y))
    return out


def _curve(points):
    """A line bowed a little upward between each pair of stops, with the distance travelled at every point."""
    out, total, marks = [], 0.0, [0.0]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0, x0 - x1) if x1 > x0 else (y0 - y1, x1 - x0)
        cx, cy = (x0 + x1) / 2 + nx * 0.18, (y0 + y1) / 2 + ny * 0.18
        steps = max(8, int(length / 12))
        for i in range(0 if not out else 1, steps + 1):
            u = i / steps
            x = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * cx + u * u * x1
            y = (1 - u) ** 2 * y0 + 2 * u * (1 - u) * cy + u * u * y1
            if out:
                total += math.hypot(x - out[-1][0], y - out[-1][1])
            out.append((x, y, total))
        marks.append(total)
    return out, [m / (total or 1) for m in marks]


def _bend(points):
    """A smooth line through all points (Catmull-Rom), with the distance at every step and the share at every point."""
    ends = [points[0], *points, points[-1]]
    out, total, marks = [(*points[0], 0.0)], 0.0, [0.0]
    for p0, p1, p2, p3 in zip(ends, ends[1:], ends[2:], ends[3:]):
        steps = max(8, int(math.dist(p1, p2) / 12))
        for i in range(1, steps + 1):
            u = i / steps
            x, y = (0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3)
                    for a, b, c, e in zip(p0, p1, p2, p3))
            total += math.dist((x, y), out[-1][:2])
            out.append((x, y, total))
        marks.append(total)
    return out, [m / (total or 1) for m in marks]


def plan(spec):
    """
    Places a map scene on the frame: the view, the shapes in pixels, and labels that don't cover each other.

    Parameters:
    spec (dict): A checked "map" entry (see anim/spec.py).

    Returns:
    Plan: Shared between calls with the same map, so don't change it.
    """
    return _plan(json.dumps({k: spec.get(k) for k in ("title", "items", "focus")}, sort_keys=True))


def _group(item):
    """The countries of an item, and the label they get when it has none: the names as written, a code spelled out."""
    names = [item["country"]] if isinstance(item["country"], str) else item["country"]
    found = [country(n) for n in names]
    known = _countries()[1]
    return found, " and ".join(n.strip() if _key(n) in known else co.name for n, co in zip(names, found))


@lru_cache(maxsize=4)
def _plan(key):
    spec = json.loads(key)
    items = list(enumerate(spec["items"]))
    points = []
    for _, it in items:                                    # look everything up, so a wrong name always shows
        if "country" in it:
            points += [p for co in _group(it)[0] for p in _outline_points(co)]
        else:
            points += [place(s) for s in it.get("route", [it])]
    if spec["focus"]:
        points = []
        for name in spec["focus"]:
            known = _countries()[1].get(_key(name))
            points += _outline_points(known) if known else [place(name)]
    view = _fit(points, spec["title"])
    out = Plan(view, {}, {}, {}, {}, [])

    blocked = [(d.W / 2 - 640, 50, d.W / 2 + 640, 185)] if spec["title"] else []
    beside, inside, lines = [], [], []                      # labels to place: beside something, or inside a country
    pinned = {_key(_name(it)) for _, it in items if "place" in it}
    for i, it in items:
        if "place" in it:
            x, y = out.pins[i] = view.xy(*place(it))
            blocked.append((x - 34, y - 96, x + 34, y + 14))
            beside.append((it.get("label") or _name(it), i, 0.0, (x, y), (10, 20), None))
        elif "route" in it:
            stops = [view.xy(*place(s)) for s in it["route"]]
            names = [_name(s) for s in it["route"]]
            line, marks = _curve(stops) if all(names) else _bend(stops)
            out.routes[i] = line
            out.stops[i] = [(x, y, m) for (x, y), m, name in zip(stops, marks, names) if name]
            lines += [(x, y) for x, y, _ in line[::4]]
            if it.get("icon"):
                x, y, _ = line[-1]
                blocked.append((x - 48, y - 118, x + 48, y - 20))
            for name, (x, y, m) in zip(filter(None, names), out.stops[i]):
                blocked.append((x - 18, y - 18, x + 18, y + 18))
                if _key(name) not in pinned:
                    pinned.add(_key(name))
                    beside.append((name, i, m, (x, y), (0, 0), None))
            if it.get("label"):
                x, y, _ = line[len(line) // 2]
                beside.append((it["label"], i, 0.5, (x, y), (0, 0), None))
        else:
            group, text = _group(it)
            out.countries[i] = [px for co in group for poly in co.polygons for r in poly for px in _pixels(r, view)]
            main = [px for co in group for poly in co.main for px in _pixels(poly[0], view)]
            text = it.get("label") or text
            w = d.text_width(text, LABEL_SIZE) + 44
            xs, ys = [p[0] for r in main for p in r], [p[1] for r in main for p in r]
            if main and (max(xs) - min(xs) < w * 1.15 or max(ys) - min(ys) < LABEL_H * 1.6):
                mid = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
                beside.append((text, i, 0.0, mid, ((max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2), mid))
                blocked.append((min(xs), min(ys), max(xs), max(ys)))
            else:
                inside.append((text, i, main, group[0]))
    for text, i, after, (x, y), (hw, hh), leader in beside:
        w = min(620, d.text_width(text, LABEL_SIZE) + 44)
        box = _best(w, _around(x, y, w, hw, hh), blocked, lines)
        blocked.append(box)
        out.labels.append(Label(text, box, i, after, leader))
    for text, i, main, co in inside:
        w = min(620, d.text_width(text, LABEL_SIZE) + 44)
        box = _best(w, _roomy_spots(main, w) or _around(*view.xy(*co.centre), w), blocked, lines)
        blocked.append(box)
        out.labels.append(Label(text, box, i))
    return out


def check(spec, where):
    """Looks up every name of a map scene; a PackError names the scene and the unknown place."""
    try:
        plan(spec)
    except PackError as e:
        raise PackError(f"{where}: {e}") from None


# ------------------------------------------------------------------ drawing
def _trace(c, pts, close=True):
    """Adds a ring to the path; without `close`, the cut at the date line is left open."""
    pen = False
    for i, (x, y, seam) in enumerate(pts):
        if pen and not (not close and seam and pts[i - 1][2]):
            c.line_to(x, y)
        else:
            c.move_to(x, y)
        pen = True
    if close:
        c.close_path()


def _path(rings, close=True):
    c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 1, 1))
    for r in rings:
        _trace(c, r, close)
    return c.copy_path()


@lru_cache(maxsize=4)
def _world(view):
    """The land and the borders of the whole view as ready cairo paths (building them takes most of the time)."""
    rings = [px for co in _countries()[0] for poly in co.polygons for px in _pixels(poly[0], view)]
    return _path(rings), _path(rings, close=False)


@lru_cache(maxsize=16)
def _shape(key, i):
    """A highlighted country: its filled path, its border path, and (path, length) per ring for drawing the border in."""
    rings = _plan(key).countries[i]
    return _path(rings), _path(rings, close=False), [
        (_path([r], close=False), sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(r, r[1:]))) for r in rings]


def travel_time(dur, at, legs):
    """Seconds a route takes: about a second a leg, but always done before the scene ends."""
    return max(0.4, min(0.9 + 0.8 * legs, dur - at - 0.35))


def _draw_label(c, lb, k, col):
    x0, y0, x1, y1 = lb.box
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    if lb.leader:
        c.move_to(x, y)
        c.line_to(*lb.leader)
        d.stroke(c, d.NAVY, 5, min(1.0, k))
        d.circle(c, *lb.leader, 9 * k)
        d.fill(c, d.NAVY)
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    w, h = x1 - x0, y1 - y0
    d.flat_shadow(c, lambda: d.rrect(c, -w / 2, -h / 2, w, h, 18), 6, 0.18)
    d.rrect(c, -w / 2, -h / 2, w, h, 18)
    d.fill(c, d.WHITE)
    d.rrect(c, -w / 2, -h / 2, w, h, 18)
    d.stroke(c, col, 5)
    d.text(c, lb.text, 0, 0, LABEL_SIZE, max_w=w - 36)
    c.restore()


def _draw_route(c, line, stops, k, col, ic, pinned):
    """The route drawn up to share k; its icon shrinks away on arrival when a pin already marks the last stop."""
    total = line[-1][2]
    reach = total * k
    c.move_to(*line[0][:2])
    x, y = line[0][:2]
    for (ax, ay, a), (bx, by, b) in zip(line, line[1:]):
        if a >= reach:
            break
        f = min(1.0, (reach - a) / ((b - a) or 1))
        x, y = ax + (bx - ax) * f, ay + (by - ay) * f
        c.line_to(x, y)
    path = c.copy_path()
    d.stroke(c, d.WHITE, 17)
    c.append_path(path)
    d.stroke(c, col, 9)
    for sx, sy, mark in stops:
        if k >= mark:
            d.circle(c, sx, sy, 15)
            d.fill(c, col)
            d.circle(c, sx, sy, 7)
            d.fill(c, d.WHITE)
    if ic:
        size = 1 - d.smooth((k - 0.93) / 0.07) if pinned else 1
        if size > 0:
            d.circle(c, x, y - 68, 44 * size)
            d.fill(c, d.WHITE)
            d.circle(c, x, y - 68, 38 * size)
            d.fill(c, BADGE)
            icon(c, ic, x, y - 68, 56, size)
    elif k < 1:
        d.circle(c, x, y, 13)
        d.fill(c, col)


def _draw_pin(c, x, y, t, col):
    """A map pin that drops in, with a ring spreading from its foot."""
    k = d.smooth(d.win(t, 0, 0.35))
    ring = (t - 0.3) / 1.6 % 1.0 if t > 0.3 else 0
    if ring:
        d.circle(c, x, y, 14 + 50 * ring)
        d.stroke(c, col, 5, 0.6 * (1 - ring))
    y -= 130 * (1 - k)
    d.poly(c, [(x, y), (x - 25, y - 45), (x + 25, y - 45)])
    d.circle(c, x, y - 58, 30)
    d.fill(c, col, k)
    d.circle(c, x, y - 58, 12)
    d.fill(c, d.WHITE, k)


def _bold_ground(c, t, look, view):
    """Sea with depth and shallow bands along the coast, and land that stands above it."""
    g = cairo.RadialGradient(d.W / 2, d.H / 2, 100, d.W / 2, d.H / 2, 1300)
    g.add_color_stop_rgb(0, *parts.rgb(look["sea"][0]))
    g.add_color_stop_rgb(1, *parts.rgb(look["sea"][1]))
    c.set_source(g)
    c.paint()
    for i in range(70):                                              # little waves drifting on the water
        rnd = random.Random(i)
        x = (rnd.uniform(-300, d.W + 300) + t * rnd.uniform(6, 16) + 300) % (d.W + 600) - 300
        y, w = rnd.uniform(-900, d.H + 900), rnd.uniform(18, 46)
        c.move_to(x - w, y)
        c.curve_to(x - w * .5, y - 9, x - w * .5, y - 9, x, y)
        c.curve_to(x + w * .5, y - 9, x + w * .5, y - 9, x + w, y)
        d.stroke(c, parts.rgb(look["shallow"]), 4, .32 + .22 * math.sin(t * 1.5 + i))
    land, borders = _world(view)
    for w, a in ((74, .16), (44, .20), (20, .30)):
        c.append_path(land)
        d.stroke(c, parts.rgb(look["shallow"]), w, a)
    base, dark, lit = look["land"]
    c.save()
    c.translate(0, 11)
    c.append_path(land)
    parts.fill(c, dark)
    c.restore()
    c.append_path(land)
    g = cairo.LinearGradient(d.W, 0, 0, d.H)                          # light from the upper right, like the scenes
    g.add_color_stop_rgb(0, *parts.rgb(parts.d_mix(base, lit, .55)))
    g.add_color_stop_rgb(.55, *parts.rgb(base))
    g.add_color_stop_rgb(1, *parts.rgb(parts.d_mix(base, dark, .35)))
    c.set_source(g)
    c.fill()
    c.append_path(borders)
    d.stroke(c, parts.rgb(look["line"]), 2.5, .8)


def _bold_country(c, key, i, tone, g):
    """A country that rises off the map with a thick side; g is how far it is up."""
    base, dark, lit = tone
    fill_path, border, _ = _shape(key, i)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.save()
    c.translate(-6 * g, 16 * g)
    c.append_path(fill_path)
    parts.fill(c, "#12062b", .35 * g)
    c.restore()
    for dy in range(int(LIFT * g), 0, -3):
        c.save()
        c.translate(0, dy - LIFT * g + 8)
        c.append_path(fill_path)
        parts.fill(c, dark, g)
        c.restore()
    c.translate(0, -LIFT * g)
    c.append_path(fill_path)
    x0, y0, x1, y1 = c.path_extents()
    shine = cairo.LinearGradient(x1, y0, x0, y1)
    shine.add_color_stop_rgba(0, *parts.rgb(lit), g)
    shine.add_color_stop_rgba(.5, *parts.rgb(base), g)
    shine.add_color_stop_rgba(1, *parts.rgb(parts.d_mix(base, dark, .5)), g)
    c.set_source(shine)
    c.fill()
    c.append_path(border)
    d.stroke(c, parts.rgb(parts.d_mix(lit, "#ffffff", .5)), 3.5, g)
    c.set_fill_rule(cairo.FILL_RULE_WINDING)


def _at_share(line, k):
    """The point at share k of a route's length."""
    reach = line[-1][2] * k
    for (ax, ay, a), (bx, by, b) in zip(line, line[1:]):
        if reach <= b:
            f = (reach - a) / ((b - a) or 1)
            return ax + (bx - ax) * f, ay + (by - ay) * f
    return line[-1][:2]


def _bold_route(c, t, line, stops, k, tone, ic, pinned):
    """A glowing line with lights running along it, also after it has arrived."""
    base, dark, lit = tone
    reach = line[-1][2] * k
    pts = [p[:2] for p in line if p[2] < reach] + [_at_share(line, k)]

    def trace(dy=0.0):
        c.move_to(pts[0][0], pts[0][1] + dy)
        for x, y in pts[1:]:
            c.line_to(x, y + dy)
    trace(12)
    d.stroke(c, parts.rgb("#12062b"), 12, .32)
    for w, a in ((44, .14), (28, .24)):
        trace()
        d.stroke(c, parts.rgb(base), w, a)
    for w, col in ((15, dark), (9, base), (3, lit)):
        trace()
        d.stroke(c, parts.rgb(col), w)
    n = max(2, int(line[-1][2] / 230))
    for i in range(n):
        u = (t * 210 / max(line[-1][2], 1) + i / n) % 1.0
        if u < k:
            x, y = _at_share(line, u)
            parts.glow(c, x, y, 26, "#fff6c8", .85)
            d.circle(c, x, y, 5.5)
            parts.fill(c, "#ffffff")
    for x, y, mark in stops:
        if k >= mark:
            ring = (t * .55) % 1.0
            d.circle(c, x, y, 16 + 32 * ring)
            d.stroke(c, parts.rgb(lit), 4, .7 * (1 - ring))
            for r, col in ((18, dark), (15, base), (8, "#ffffff")):
                d.circle(c, x, y, r)
                parts.fill(c, col)
    x, y = pts[-1]
    if ic:
        size = 1 - d.smooth((k - 0.93) / 0.07) if pinned else 1
        if size > 0:
            y -= 74 + 5 * math.sin(t * 4)
            parts.badge(c, x, y, 50, tone, size)
            parts.icon(c, ic, x, y, 68, size)
    elif k < 1:
        parts.glow(c, x, y, 60, lit, .9)
        d.circle(c, x, y, 12)
        parts.fill(c, "#ffffff")


def _bold_pin(c, x, y, t, tone):
    """A solid pin that drops and bounces, its shadow growing as it lands."""
    base, dark, lit = tone
    k = d.pop(d.win(t, 0, 0.5))
    for i in range(2):
        ring = (t * .6 + i / 2) % 1.0
        if t > 0.4:
            c.save()
            c.translate(x, y)
            c.scale(1, .5)
            d.circle(c, 0, 0, 16 + 70 * ring)
            c.restore()
            d.stroke(c, parts.rgb(lit), 5, 0.7 * (1 - ring))
    c.save()
    c.translate(x, y)
    c.scale(1, .4)
    d.circle(c, 0, 0, 22 * min(1, k))
    c.restore()
    parts.fill(c, "#12062b", .5)
    c.save()
    c.translate(x, y - 150 * (1 - min(k, 1.15)))

    def drop():
        c.move_to(0, 0)
        c.curve_to(-8, -26, -40, -46, -40, -80)
        c.arc(0, -80, 40, math.pi, 2 * math.pi)
        c.curve_to(40, -46, 8, -26, 0, 0)
        c.close_path()
    drop()
    parts.fill(c, base, min(1, k))
    c.save()
    drop()
    c.clip()
    c.rectangle(-50, -130, 34, 140)
    parts.fill(c, dark, min(1, k))
    c.rectangle(20, -130, 40, 140)
    parts.fill(c, lit, min(1, k))
    c.restore()
    d.circle(c, 0, -80, 17)
    parts.fill(c, parts.CREAM, min(1, k))
    c.restore()


def _bold_label(c, lb, k, tone):
    """A pale plate with a coloured foot."""
    x0, y0, x1, y1 = lb.box
    x, y, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if lb.leader:
        c.move_to(x, y)
        c.line_to(*lb.leader)
        d.stroke(c, parts.rgb(parts.CREAM), 5, min(1.0, k))
        d.circle(c, *lb.leader, 9 * k)
        parts.fill(c, parts.CREAM)
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    for dy, col, a in ((13, "#12062b", .35), (6, tone[1], 1), (0, parts.CREAM, 1)):
        d.rrect(c, -w / 2, -h / 2 + dy, w, h, 18)
        parts.fill(c, col, a)
    d.text(c, lb.text, 0, 0, LABEL_SIZE, col=parts.rgb(parts.INK), max_w=w - 36)
    c.restore()


def _bold_map(c, t, dur, spec, reveals):
    """The map in the bold style: the same plan (places, sizes, timing) as the classic one."""
    key = json.dumps({k: spec.get(k) for k in ("title", "items", "focus")}, sort_keys=True)
    p, look = _plan(key), BOLD[spec.get("bg", "plain")]
    tone = [parts.tones(it, i) for i, it in enumerate(spec["items"])]
    c.save()
    k = WIDE + (1 - WIDE) * d.smooth(d.win(t, 0, 1.8)) + .02 * t / max(dur, 1)
    c.translate(d.W / 2, d.H / 2)
    c.scale(k, k)
    c.translate(-d.W / 2, -d.H / 2)
    _bold_ground(c, t, look, p.view)
    for i in p.countries:
        g = d.pop(d.win(t, reveals[i], 0.6)) if t >= reveals[i] else 0
        if g > 0:
            c.save()
            _bold_country(c, key, i, tone[i], min(g, 1.0))
            c.restore()
    for i in range(4):                                               # thin clouds passing under the labels
        x = (i * 640 + t * (16 + 5 * i)) % (d.W + 700) - 350
        for dx, dy, w in ((0, 0, 250), (60, -26, 140), (-40, 24, 170)):
            d.rrect(c, x + dx - w / 2, 170 + i * 235 + dy, w, 26, 13)
            parts.fill(c, look["cloud"], .13)
    run = {i: travel_time(dur, reveals[i], len(p.stops[i]) - 1) for i in p.routes}
    for i, line in p.routes.items():
        if t >= reveals[i]:
            _bold_route(c, t, line, p.stops[i], d.smooth(d.win(t, reveals[i], run[i])), tone[i],
                        spec["items"][i].get("icon"), any(math.dist(line[-1][:2], xy) < 1 for xy in p.pins.values()))
    for i, (x, y) in p.pins.items():
        if t >= reveals[i]:
            _bold_pin(c, x, y, t - reveals[i], tone[i])
    for lb in p.labels:
        at = reveals[lb.item] + (run[lb.item] * lb.after if lb.item in run else 0.35)
        if t >= at:
            _bold_label(c, lb, d.pop(d.win(t, at, 0.4)), tone[lb.item])
    c.restore()
    x0, y0, x1, y1 = c.clip_extents()                                # a Short shows more above and below
    far = math.hypot(x1 - x0, y1 - y0) / 2
    g = cairo.RadialGradient(d.W / 2, d.H / 2, far * .56, d.W / 2, (y0 + y1) / 2, far * 1.18)
    g.add_color_stop_rgba(0, *parts.rgb(look["edge"]), 0)
    g.add_color_stop_rgba(1, *parts.rgb(look["edge"]), .5)
    c.set_source(g)
    c.paint()
    parts.heading(c, t, spec.get("title", ""), start=0.1)


def draw_map(c, t, dur, spec, reveals):
    """Scene type "map"; same arguments as the scenes in scenes.py."""
    if spec.get("_style") == "bold":
        _bold_map(c, t, dur, spec, reveals)
        return
    key = json.dumps({k: spec.get(k) for k in ("title", "items", "focus")}, sort_keys=True)
    p = _plan(key)
    look = NIGHT if spec.get("bg") == "night" else LIGHT
    cols = [d.COLORS.get(it.get("color"), d.ACCENTS[i % len(d.ACCENTS)]) for i, it in enumerate(spec["items"])]
    c.save()
    k = WIDE + (1 - WIDE) * d.smooth(d.win(t, 0, 1.8))
    c.translate(d.W / 2, d.H / 2)
    c.scale(k, k)
    c.translate(-d.W / 2, -d.H / 2)
    c.set_source_rgb(*look["sea"])
    c.paint()
    land, borders = _world(p.view)
    c.append_path(land)
    d.fill(c, look["land"])
    for i in p.countries:
        a = d.smooth(d.win(t, reveals[i] + 0.35, 0.7))
        if a > 0:
            c.append_path(_shape(key, i)[0])
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            d.fill(c, d.mix(look["land"], cols[i], 0.85), a)
            c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.append_path(borders)
    d.stroke(c, look["line"], 2)
    for i in p.countries:
        g = d.smooth(d.win(t, reveals[i], 1.0))
        if g <= 0:
            continue
        edge = d.shade(cols[i], 0.72)
        if g >= 1:
            c.append_path(_shape(key, i)[1])
            d.stroke(c, edge, 5)
            continue
        for ring, length in _shape(key, i)[2]:
            c.append_path(ring)
            c.set_dash([max(0.1, length * g), length + 10])
            d.stroke(c, edge, 5)
        c.set_dash([])
    run = {i: travel_time(dur, reveals[i], len(p.stops[i]) - 1) for i in p.routes}
    for i, line in p.routes.items():
        if t >= reveals[i]:
            _draw_route(c, line, p.stops[i], d.smooth(d.win(t, reveals[i], run[i])), cols[i], spec["items"][i].get("icon"),
                        any(math.dist(line[-1][:2], xy) < 1 for xy in p.pins.values()))
    for i, (x, y) in p.pins.items():
        if t >= reveals[i]:
            _draw_pin(c, x, y, t - reveals[i], cols[i])
    for lb in p.labels:
        at = reveals[lb.item] + (run[lb.item] * lb.after if lb.item in run else 0.35)
        if t >= at:
            _draw_label(c, lb, d.pop(d.win(t, at, 0.4)), cols[lb.item])
    c.restore()
    d.heading(c, t, spec.get("title", ""), start=0.1)
