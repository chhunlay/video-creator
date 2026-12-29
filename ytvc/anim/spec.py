"""What a scene's "anim" entry in story.json may contain. Kept free of cairo so story.json loads without it."""
import re

from ..errors import PackError

BGS = ("sky", "plain", "city", "night")
STYLES = ("classic", "bold")
WHO = ("man", "woman", "child", "elder", "teen", "host", "scientist", "scholar", "lady", "neanderthal",
       "neanderthalwoman", "neighbor", "janitor", "girl")
CARRIED = ("child", "puppy")                       # somebody small on the arm, besides the icons a hand can hold
HELD = ("coffee", "souppot", "broom")                 # things for a hand that are not icons
CAR_COLORS = ("red", "green", "yellow", "blue", "white")
ACTIONS = ("stand", "walk", "talk", "sit", "point", "wave")
PLACES = ("home", "street", "shop", "office", "countryside", "ocean", "seabed", "space",
          "bedroom", "lab", "studio", "ice", "mind", "oldcity", "valley",
          "savanna", "cave", "tundra", "village", "shore", "suburb",
          "kitchen", "parking", "station")
TIMES = ("day", "sunset", "night")
SKY_TIMES = ("aurora", "dark", "frozen", "dim")      # northern lights; no Sun and no Moon; the same under snow; a Sun behind ash
SKY_PLACES = ("home", "street", "countryside", "ocean", "bedroom", "ice", "oldcity", "valley")      # where those can be seen
POPS = {"day": ("text",), "number": ("value",), "word": ("text",), "name": ("text",), "key": ("text",), "ask": ("text",)}      # kind -> what it needs
POP_KEYS = {"day": {"text", "sub"}, "number": {"value", "prefix", "suffix", "sub", "side"}, "word": {"text", "sub", "side"},
            "name": {"text", "sub"}, "key": {"text", "side", "move"}, "ask": {"text", "options"}}
KEY_MOVES = ("slam", "drop", "shake", "whisper")      # how a key word reacts
MOODS = ("happy", "sad", "think", "surprised", "angry")
FACE_MOODS = MOODS + ("calm", "worried", "asleep")               # from the front there is room for more
FACE_SHOTS = ("bust", "eyes", "bed", "burst", "car")
THINGS = ("brain", "alarm", "cells", "hourglass", "coffee", "drink", "keys", "coat", "dolphin", "bird", "penguin", "virus", "photos",
          "maze", "wash", "trophy", "ball", "bigsun", "blacksun", "orbit", "earth", "iceworld", "jupiter", "bee", "rooster",
          "sandwich", "tomato", "soup", "snowflake", "wheat", "snowwheat", "cablecar", "mirrors", "volcano", "worms", "monster", "breakfast",
          "campfire", "handprint", "mammoth", "sloth", "puppy", "wolf", "antelope", "lion", "footprints", "needle", "spear", "raft",
          "bone", "dna", "mothers", "mudhouse", "furcoat", "bowl", "bigbone", "wheel", "piano", "midnight",
          "redcar", "greencar", "yellowcar", "bluecar", "towtruck", "souppot", "broom", "watch", "sneakers", "oldshoes", "jacket",
          "tshirt", "sofa", "mansion", "sprout", "newspaper", "bathtub", "washer", "stones",
          "whitecar", "pool", "elevator", "hospital", "woodpile", "pinnedcoat",
          "bills", "jar", "calculator")                      # what an "idea" or "split" can show besides the icons
LAMP_PLACES = ("home", "kitchen", "bedroom", "street", "cave")      # where "lights": false can be a power cut, or a fire that is out
WAYS = ("down", "up", "right", "left")                 # the ways the camera can whip from one film shot to the next
BOLD_ONLY = ("story", "world", "face", "idea", "split", "alone", "film")
VIEWS, FRAMES = ("wide", "table"), ("window", "leaves", "car")       # of a "world"
CAMERA = ("push", "pull", "left", "right", "still")
SITTING = ("rest", "cheeks", "chin", "hold", "up")                   # what somebody at a table does
COLOR_NAMES = ("blue", "red", "green", "yellow", "purple", "orange", "navy", "grey")
WEAR = COLOR_NAMES + ("furs",)                  # clothes: a colour, or the skins of the Ice Age
ICON_NAMES = (
    "coin", "cash", "bank", "house", "car", "shop", "card", "phone", "person", "people", "chart_up", "chart_down",
    "clock", "piggy", "gold", "shield", "lock", "question", "idea", "globe", "factory", "briefcase", "school",
    "heart", "warning", "check", "cross", "cart", "gift", "plane", "document", "calendar", "percent", "fire",
    "tree", "star", "candle", "lamp", "ship", "letter", "radio", "tv", "bell", "bed", "laptop", "robot", "hammer",
    "moon", "tap", "train", "sun", "telegraph", "hook", "drive", "microphone", "clipboard",
)

# type -> (required keys, optional keys, keys every item may have, item count range or None)
TYPES = {
    "title": (("text",), ("sub", "bg"), None, None),
    "icons": (("items",), ("title", "bg"), ("icon", "label", "at", "off"), (1, 5)),
    "flow": (("items",), ("title", "bg", "carry"), ("icon", "label", "at"), (2, 5)),
    "compare": (("left", "right"), ("title", "bg"), ("icon", "label", "value", "at"), None),
    "bars": (("items",), ("title", "bg", "prefix", "suffix"), ("label", "value", "color", "at"), (1, 6)),
    "counter": (("value",), ("from", "prefix", "suffix", "label", "icon", "decimals", "bg"), None, None),
    "person": ((), ("say", "mood", "icon", "title", "bg", "at", "who"), None, None),
    "pie": (("items",), ("title", "bg"), ("label", "value", "color", "at"), (2, 6)),
    "timeline": (("items",), ("title", "bg"), ("date", "label", "icon", "at"), (2, 6)),
    "place": (("icon",), ("title", "bg"), None, None),
    "map": (("items",), ("title", "bg", "focus"),
            ("country", "place", "route", "lat", "lon", "label", "color", "icon", "at"), (1, 8)),
    "story": (("place",), ("time", "cast", "title", "view", "lights", "hands", "cars"), None, None),
    "world": (("place",), ("time", "view", "move", "zoom", "focus", "frame", "rain", "lights", "cars", "things", "cast", "title"), None, None),
    "face": (("who",), ("mood", "tired", "shot", "look", "side", "wear", "tone", "clock", "wheel", "title"), None, None),
    "idea": (("thing",), ("label", "tone", "title"), None, None),
    "split": (("items",), ("title",), ("thing", "who", "mood", "tired", "wear", "tone", "label", "at"), (2, 3)),
    "alone": (("who",), ("mood", "tired", "do", "holds", "wear", "eyes", "title"), None, None),
    "film": (("file", "shot"), ("camera", "enter", "leave"), None, None),
}
ITEM_NEEDS = {"icons": ("icon",), "flow": ("icon",), "compare": ("label",), "bars": ("label", "value"),
              "pie": ("label", "value"), "timeline": ("label",)}


def _icon(name, where):
    if name not in ICON_NAMES:
        raise PackError(f"{where}: unknown icon \"{name}\" (use {', '.join(ICON_NAMES)}).")


def _holds(name, where):
    if name not in CARRIED + HELD:
        _icon(name, where)


def parts(spec):
    """The pieces of a scene that appear one after another (items, or left then right)."""
    if spec["type"] == "compare":
        return [spec["left"], spec["right"]]
    if spec["type"] == "person":
        return [spec] if spec.get("say") else []
    if spec["type"] == "story":
        return [m for m in spec.get("cast", []) if m.get("say")]
    if spec["type"] == "world":
        return [x for x in spec.get("things", []) + spec.get("cast", []) if x.get("at")]
    return list(spec.get("items", []))


def _coords(it, where):
    if ("lat" in it) != ("lon" in it):
        raise PackError(f"{where}: give both \"lat\" and \"lon\".")
    for k, top in (("lat", 85), ("lon", 180)):
        v = it.get(k, 0)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not -top <= v <= top:
            raise PackError(f"{where}: \"{k}\" must be a number from -{top} to {top}.")


def _names(v):
    return isinstance(v, list) and bool(v) and all(isinstance(x, str) and x.strip() for x in v)


def _map_item(it, where):
    if len({"country", "place", "route"} & set(it)) != 1:
        raise PackError(f"{where} needs one of country, place or route.")
    if "place" not in it and ("lat" in it or "lon" in it):
        raise PackError(f"{where}: \"lat\" and \"lon\" only go with \"place\".")
    if "icon" in it and "route" not in it:
        raise PackError(f"{where}: \"icon\" only goes with \"route\" (it travels along it).")
    if "country" in it and not _names(it["country"] if isinstance(it["country"], list) else [it["country"]]):
        raise PackError(f"{where}: \"country\" must be a name, or a list of names to show as one.")
    if "place" in it and not _names([it["place"]]):
        raise PackError(f"{where}: \"place\" must be a name.")
    _coords(it, where)
    if "route" not in it:
        return
    if not isinstance(it["route"], list) or not 2 <= len(it["route"]) <= 8:
        raise PackError(f"{where}: \"route\" must be a list of 2-8 stops.")
    for n, stop in enumerate(it["route"], 1):
        if isinstance(stop, dict) and set(stop) <= {"place", "lat", "lon"} and (
                _names([stop["place"]]) if "place" in stop else stop):
            _coords(stop, f"{where} stop {n}")
        elif not _names([stop]):
            raise PackError(f"{where} stop {n} must be a name or {{\"place\", \"lat\", \"lon\"}}.")
    if any(isinstance(s, dict) and "place" not in s for s in (it["route"][0], it["route"][-1])):
        raise PackError(f"{where}: the first and last stop of a route need a name.")


def _tired(m, where):
    if "tired" in m and (type(m["tired"]) is not int or not 0 <= m["tired"] <= 3):
        raise PackError(f"{where}: \"tired\" must be 0, 1, 2 or 3 (3 is worst).")


def _person(m, where, moods):
    _one_of(m["who"], WHO, "who", where)
    _one_of(m.get("mood", "sad"), moods, "mood", where)
    _one_of(m.get("wear", "blue"), WEAR, "wear", where)
    _tired(m, where)


def _shot(spec, where):
    """Checks a "face", "idea", "split" or "alone"."""
    kind = spec["type"]
    _one_of(spec.get("tone", "blue"), COLOR_NAMES, "tone", where)
    if kind == "face":
        _person(spec, where, FACE_MOODS)
        _one_of(spec.get("shot", "bust"), FACE_SHOTS, "shot", where)
        _one_of(spec.get("look", "ahead"), ("ahead", "left", "right"), "look", where)
        _one_of(spec.get("side", "center"), ("left", "center", "right"), "side", where)
        if "wheel" in spec and (not isinstance(spec["wheel"], bool) or spec.get("shot") != "car"):
            raise PackError(f"{where}: \"wheel\" must be true or false, and the shot \"car\".")
        if not re.fullmatch(r"\d{1,2}:\d\d", str(spec.get("clock", "11:00"))):
            raise PackError(f"{where}: \"clock\" must be a time like \"3:47\".")
    elif kind == "alone":
        _person(spec, where, MOODS)
        _one_of(spec.get("do", "stand"), ACTIONS, "do", where)
        if not isinstance(spec.get("eyes", False), bool):
            raise PackError(f"{where}: \"eyes\" must be true or false.")
        if "holds" in spec:
            _holds(spec["holds"], where)
    elif kind == "idea":
        _one_of(spec["thing"], THINGS + ICON_NAMES, "thing", where)
    else:
        for i, it in enumerate(spec["items"] if isinstance(spec["items"], list) else [], 1):
            at = f"{where} item {i}"
            if not isinstance(it, dict) or ("thing" in it) == ("who" in it):
                raise PackError(f"{at} needs a \"thing\" or a \"who\".")
            _one_of(it.get("tone", "blue"), COLOR_NAMES, "tone", at)
            if "who" in it:
                _person(it, at, FACE_MOODS)
            else:
                _one_of(it["thing"], THINGS + ICON_NAMES, "thing", at)


def _pops(items, where):
    """Checks "pops", the short texts over a scene."""
    if not isinstance(items, list) or not all(isinstance(p, dict) for p in items):
        raise PackError(f"{where}: \"pops\" must be a list like [{{\"kind\": \"word\", \"text\": \"Microsleep\"}}].")
    if not 1 <= len(items) <= 3:
        raise PackError(f"{where}: \"pops\" takes 1-3 texts, not {len(items)}.")
    for i, p in enumerate(items, 1):
        at = f"{where} text {i}"
        _one_of(p.get("kind"), tuple(POPS), "kind", at)
        extra = set(p) - POP_KEYS[p["kind"]] - {"kind", "at"}
        if extra:
            raise PackError(f"{at}: a \"{p['kind']}\" doesn't use {', '.join(sorted(extra))}.")
        for k in POPS[p["kind"]]:
            v = p.get(k)
            if not (type(v) in (int, float) if k == "value" else isinstance(v, str) and v.strip()):
                raise PackError(f"{at}: a \"{p['kind']}\" needs \"{k}\" ({'a number' if k == 'value' else 'some words'}).")
        if not all(isinstance(p.get(k, ""), str) for k in ("sub", "prefix", "suffix", "at")):
            raise PackError(f"{at}: sub, prefix, suffix and at must be words in quotes.")
        _one_of(p.get("side", "right"), ("left", "right", "center"), "side", at)
        _one_of(p.get("move", "slam"), KEY_MOVES, "move", at)
        choices = p.get("options", ["Yes", "No"])
        if not isinstance(choices, list) or len(choices) != 2 or not all(isinstance(x, str) and x.strip() for x in choices):
            raise PackError(f"{at}: \"options\" must be two answers, like [\"Stay\", \"Open the door\"].")


def _one_of(value, allowed, what, where):
    if value not in allowed:
        raise PackError(f"{where}: unknown {what} \"{value}\" (use {', '.join(allowed)}).")


def _number(v, low, high, what, where):
    if type(v) not in (int, float) or not low <= v <= high:
        raise PackError(f"{where}: \"{what}\" must be a number from {low} to {high}.")


def _entries(spec, key, most, allowed, needs, where):
    """The checked list under "things" or "cast" of a world."""
    items = spec.get(key, [])
    if not isinstance(items, list) or not all(isinstance(x, dict) for x in items):
        raise PackError(f"{where}: \"{key}\" must be a list like [{{\"{needs}\": ...}}].")
    if len(items) > most:
        raise PackError(f"{where}: \"{key}\" has room for at most {most}, not {len(items)}.")
    for i, x in enumerate(items, 1):
        at = f"{where} {key} {i}"
        extra = set(x) - allowed
        if extra:
            raise PackError(f"{at} doesn't use {', '.join(sorted(extra))}.")
        if needs not in x:
            raise PackError(f"{at} needs \"{needs}\".")
        if "at" in x and (not isinstance(x["at"], str) or not x["at"].strip()):
            raise PackError(f"{at}: \"at\" must be words that are spoken.")
        _number(x.get("x", 50), 0, 100, "x", at)
    return items


def _world(spec, where):
    """Checks a "world": a place with things and people in it."""
    _setting(spec, where)
    table = spec.get("view") == "table"
    _one_of(spec.get("view", "wide"), VIEWS, "view", where)
    _one_of(spec.get("move", "push"), CAMERA, "move", where)
    _one_of(spec.get("frame", "window"), FRAMES, "frame", where)
    _number(spec.get("zoom", 1), 1, 3, "zoom", where)
    if not isinstance(spec.get("rain", False), bool):
        raise PackError(f"{where}: \"rain\" must be true or false.")
    focus = spec.get("focus", [50, 50])
    if not isinstance(focus, list) or len(focus) != 2:
        raise PackError(f"{where}: \"focus\" must be two numbers, across and down, like [50, 50].")
    for v in focus:
        _number(v, 0, 100, "focus", where)
    for i, it in enumerate(_entries(spec, "things", 6, {"thing", "x", "y", "size", "at"}, "thing", where), 1):
        at = f"{where} things {i}"
        _one_of(it["thing"], THINGS + ICON_NAMES, "thing", at)
        _number(it.get("y", 50), 0, 100, "y", at)
        _number(it.get("size", 130), 20, 400, "size", at)
    keys = {"who", "do", "mood", "holds", "wear", "tired", "x", "size", "look", "turn", "thinks", "back", "then", "at"}
    for i, m in enumerate(_entries(spec, "cast", 4, keys, "who", where), 1):
        at = f"{where} cast {i}"
        _person(m, at, FACE_MOODS)
        _number(m.get("size", 100), 30, 200, "size", at)
        if not isinstance(m.get("back", False), bool):
            raise PackError(f"{at}: \"back\" must be true or false.")
        _one_of(m.get("do", "rest" if table else "stand"), SITTING if table else ACTIONS, "do", at)
        _one_of(m.get("look", "ahead"), ("ahead", "left", "right", "down"), "look", at)
        _one_of(m.get("turn", "right"), ("left", "right"), "turn", at)
        if "thinks" in m:
            _one_of(m["thinks"], THINGS + ICON_NAMES, "thinks", at)
        if "holds" in m and table:
            _one_of(m["holds"], THINGS + ICON_NAMES, "holds", at)
        elif "holds" in m:
            _holds(m["holds"], at)
        if ("then" in m) != ("at" in m):
            raise PackError(f"{at}: \"then\" (the new mood) and \"at\" (the words that change it) go together.")
        _one_of(m.get("then", "calm"), FACE_MOODS, "then", at)


def _setting(spec, where):
    """Checks the place, its time, its lights and its cars."""
    _one_of(spec["place"], PLACES, "place", where)
    time = spec.get("time", "sunset")
    _one_of(time, TIMES + SKY_TIMES, "time", where)
    places = SKY_PLACES + (("seabed",) if time == "dark" else ())
    if time in SKY_TIMES and spec["place"] not in places:
        raise PackError(f"{where}: \"time\": \"{time}\" can only be seen from {', '.join(places)}.")
    if "lights" in spec and (not isinstance(spec["lights"], bool) or spec["place"] not in LAMP_PLACES):
        raise PackError(f"{where}: \"lights\" must be true or false, and the place one of {', '.join(LAMP_PLACES)}.")
    if "hands" in spec and (not isinstance(spec["hands"], bool) or spec["place"] != "cave"):
        raise PackError(f"{where}: \"hands\" (the prints on the wall) must be true or false, and the place a cave.")
    cars = spec.get("cars", [])
    if "cars" in spec and (spec["place"] not in ("suburb", "parking") or not isinstance(cars, list) or len(cars) != 2
                           or not all(x is None or x in CAR_COLORS for x in cars)):
        raise PackError(f"{where}: \"cars\" must be two of {', '.join(CAR_COLORS)} or null (left and right), and the place suburb or parking.")


def _story(spec, where):
    _setting(spec, where)
    cast = spec.get("cast", [])
    if not isinstance(cast, list) or not all(isinstance(m, dict) for m in cast):
        raise PackError(f"{where}: \"cast\" must be a list like [{{\"who\": \"man\", \"do\": \"walk\"}}].")
    if len(cast) > 3:
        raise PackError(f"{where}: a story scene has room for at most 3 people, not {len(cast)}.")
    for i, m in enumerate(cast, 1):
        at = f"{where} person {i}"
        extra = set(m) - {"who", "do", "mood", "holds", "say", "at", "face", "wear", "tired"}
        if extra:
            raise PackError(f"{at} doesn't use {', '.join(sorted(extra))}.")
        if "who" not in m:
            raise PackError(f"{at} needs \"who\" ({', '.join(WHO)}).")
        _one_of(m["who"], WHO, "who", at)
        _one_of(m.get("do", "stand"), ACTIONS, "do", at)
        _one_of(m.get("mood", "happy"), MOODS, "mood", at)
        _one_of(m.get("face", "left"), ("left", "right"), "face", at)
        _one_of(m.get("wear", "blue"), WEAR, "wear", at)
        _tired(m, at)
        if "holds" in m:
            _holds(m["holds"], at)
        if "say" in m and (not isinstance(m["say"], str) or not m["say"].strip()):
            raise PackError(f"{at}: \"say\" must be some words.")
        if "at" in m and "say" not in m:
            raise PackError(f"{at}: \"at\" needs \"say\" (it is when they speak).")
    _one_of(spec.get("view", "wide"), ("wide", "close"), "view", where)
    if spec.get("view") == "close":
        if not cast:
            raise PackError(f"{where}: a close view needs somebody in \"cast\" (it shows the first one's face).")
        if any(m.get("say") for m in cast):
            raise PackError(f"{where}: a close view has no speech bubble; use \"pops\" or the wide view.")
        if cast[0].get("do") == "walk":
            raise PackError(f"{where}: somebody in a close view can't walk.")


def _cuts(cuts, where):
    """Checks "cuts", the jumps to another angle inside a scene."""
    if not isinstance(cuts, list) or not cuts:
        raise PackError(f"{where}: \"cuts\" must be a list of [words or seconds, zoom, x, y].")
    for cut in cuts:
        if (not isinstance(cut, list) or len(cut) != 4 or any(isinstance(v, bool) for v in cut)
                or not (isinstance(cut[0], (int, float)) and cut[0] > 0 or isinstance(cut[0], str) and cut[0].strip())
                or not all(isinstance(v, (int, float)) for v in cut[1:]) or not 1 <= cut[1] <= 4):
            raise PackError(f"{where}: a cut is [words or seconds, zoom from 1 to 4, x, y], not {cut}.")


def _film(spec, where):
    """Checks a "film": the name of a script in the story folder, the shot in it, and how the camera moves."""
    file = spec["file"]
    if not isinstance(file, str) or not re.fullmatch(r"(?:[\w -]+/)*[A-Za-z_]\w*\.py", file):
        raise PackError(f"{where}: \"file\" must be a script in the story folder, like \"Animation/part1.py\".")
    if not isinstance(spec["shot"], str) or not re.fullmatch(r"[a-z]\w*", spec["shot"]):
        raise PackError(f"{where}: \"shot\" must be the name of a function in {file}.")
    for key in ("enter", "leave"):
        if spec.get(key) is not None and spec[key] not in WAYS:
            raise PackError(f"{where}: \"{key}\" must be one of {', '.join(WAYS)}.")
    stops = spec.get("camera")
    if stops is None or stops is False:
        return
    if not isinstance(stops, list) or not stops:
        raise PackError(f"{where}: \"camera\" must be a list of [words, zoom, x, y], or false for a camera that stands still.")
    for stop in stops:
        if not isinstance(stop, (list, tuple)) or len(stop) != 4 or not (stop[0] is None or isinstance(stop[0], str)) \
                or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in stop[1:]) or not 1 <= stop[1] <= 6:
            raise PackError(f"{where}: a camera stop is [words or null, zoom from 1 to 6, x, y], not {stop}.")


def validate(spec, where, style="classic"):
    """
    Checks one "anim" entry and raises a plain-language PackError naming the problem.

    Parameters:
    spec (dict): The "anim" value of a scene in story.json.
    where (str): How to name the scene in messages, e.g. "Scene 4".
    style (str): The story's style; some things only exist in "bold".
    """
    if not isinstance(spec, dict) or "type" not in spec:
        raise PackError(f"{where}: \"anim\" needs a \"type\" ({', '.join(TYPES)}).")
    kind = spec["type"]
    if kind not in TYPES:
        raise PackError(f"{where}: unknown animation type \"{kind}\" (use {', '.join(TYPES)}).")
    need, opt, item_keys, count = TYPES[kind]
    for k in need:
        if k not in spec:
            raise PackError(f"{where}: a \"{kind}\" animation needs \"{k}\".")
    extra = set(spec) - set(need) - set(opt) - {"type", "pops", "cuts"}
    if extra:
        raise PackError(f"{where}: \"{kind}\" doesn't use {', '.join(sorted(extra))}.")
    if style != "bold" and (kind in BOLD_ONLY or "who" in spec):
        what = f"a \"{kind}\" animation" if kind in BOLD_ONLY else "\"who\""
        raise PackError(f"{where}: {what} needs \"style\": \"bold\" at the top of story.json.")
    if "cuts" in spec:
        _cuts(spec["cuts"], where)
    if "pops" in spec:
        if style != "bold":
            raise PackError(f"{where}: \"pops\" needs \"style\": \"bold\" at the top of story.json.")
        _pops(spec["pops"], where)
        if spec.get("title") and any(p["kind"] == "day" for p in spec["pops"]):
            raise PackError(f"{where}: \"title\" and a \"day\" text go in the same place; use one of them.")
    if kind == "story":
        _story(spec, where)
    elif kind == "world":
        _world(spec, where)
    elif kind == "film":
        _film(spec, where)
    elif kind in BOLD_ONLY:
        _shot(spec, where)
    if "who" in spec:
        _one_of(spec["who"], WHO, "who", where)
    if spec.get("bg", "sky") not in BGS:
        raise PackError(f"{where}: unknown bg \"{spec['bg']}\" (use {', '.join(BGS)}).")
    if kind == "person" and spec.get("mood", "happy") not in MOODS:
        raise PackError(f"{where}: unknown mood \"{spec['mood']}\" (use {', '.join(MOODS)}).")
    if "icon" in spec:
        _icon(spec["icon"], where)
    if spec.get("carry", "none") != "none":
        _icon(spec["carry"], where)
    if kind == "counter" and not isinstance(spec["value"], (int, float)):
        raise PackError(f"{where}: counter \"value\" must be a number.")
    if kind == "map" and "focus" in spec and not _names(spec["focus"]):
        raise PackError(f"{where}: \"focus\" must be a list of countries or places to frame.")
    if item_keys is None:
        return
    items = parts(spec)
    if count and not count[0] <= len(items) <= count[1]:
        raise PackError(f"{where}: a \"{kind}\" animation takes {count[0]}-{count[1]} items, not {len(items)}.")
    for i, it in enumerate(items, 1):
        if not isinstance(it, dict):
            raise PackError(f"{where}: item {i} must be an object like {{\"label\": ...}}.")
        extra = set(it) - set(item_keys)
        if extra:
            raise PackError(f"{where}: item {i} doesn't use {', '.join(sorted(extra))}.")
        for k in ITEM_NEEDS.get(kind, ()):
            if k not in it:
                raise PackError(f"{where}: item {i} needs \"{k}\".")
        if kind == "map":
            _map_item(it, f"{where} item {i}")
        if "icon" in it:
            _icon(it["icon"], f"{where} item {i}")
        if "color" in it and it["color"] not in COLOR_NAMES:
            raise PackError(f"{where} item {i}: unknown color \"{it['color']}\" (use {', '.join(COLOR_NAMES)}).")
        if "value" in it and kind in ("bars", "pie") and not isinstance(it["value"], (int, float)):
            raise PackError(f"{where} item {i}: \"value\" must be a number.")


def validate_thumbnail(t):
    """Checks story.json "thumbnail": {"text", "highlight", "icon", "mood"} (all optional)."""
    if not isinstance(t, dict):
        raise PackError("story.json \"thumbnail\" must be an object like {\"text\": ..., \"icon\": ...}.")
    extra = set(t) - {"text", "highlight", "icon", "mood"}
    if extra:
        raise PackError(f"Thumbnail doesn't use {', '.join(sorted(extra))} (use text, highlight, icon, mood).")
    if "icon" in t:
        _icon(t["icon"], "Thumbnail")
    if t.get("mood", "happy") not in MOODS:
        raise PackError(f"Thumbnail: unknown mood \"{t['mood']}\" (use {', '.join(MOODS)}).")
