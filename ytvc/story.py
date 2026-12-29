"""story.json: the edit decisions Claude writes for one video (scenes per sentence, labels, sounds, music)."""
import json
from dataclasses import dataclass, field
from pathlib import Path

from .anim import spec as anim_spec
from .errors import PackError

MAX_LIFT = 12                    # dB
LABEL_TYPES = ("date", "name", "stat", "list", "plate", "end")
MOTIONS = ("zoom_in", "pan_right", "zoom_out", "pan_left", "still")


@dataclass
class Chapter:
    n: int
    title: str = ""


@dataclass
class SceneRef:
    scene: int
    chapter: int
    phrase: str
    motion: str | None = None
    anim: dict | None = None         # drawn by `ytvc animate` (see ytvc/anim/spec.py)
    hold: bool = False               # long on purpose, for "pace": "fast"
    ai: dict | str | None = None     # AI picture prompt for `ytvc imagine`: "text" or {"prompt", "seed"}


@dataclass
class Label:
    type: str
    text: str = ""
    chapter: int | None = None       # not used by "end" (it sits at the very end)
    at: str | None = None
    sub: str = ""
    dur: float = 4.0
    offset: float = 0.0
    nth: int | None = None
    kicker: str = ""                 # stat: small line above the big text
    items: list = field(default_factory=list)   # list: [{"date", "text", "at" | "delay"}]
    reveal: str = ""                 # plate: second line that appears later
    reveal_sub: str = ""
    reveal_at: str | None = None


@dataclass
class Sfx:
    name: str
    chapter: int
    at: str
    level: float = 0.5
    offset: float = 0.0
    dur: float | None = None
    nth: int | None = None


@dataclass
class Music:
    track: str
    chapters: list[int]
    level: float | str = 0.08   # under the voice; "auto" measures the track (audio.set_levels)
    lift: float = 6.0           # dB louder in pauses, 0 = always at `level`
    hush: list = field(default_factory=list)   # [{"chapter", "at", "dur", "nth"}]: the music nearly stops on these words
    artist: str | None = None   # None: taken from the library catalog or the file's tags


@dataclass
class Short:
    title: str                       # shown at the top of the Short and used in its file name
    chapter: int
    start: str                       # story.json "from": first words of the Short
    end: str                         # story.json "to": last words of the Short
    music: bool = True               # use the chapter's music bed
    changes: list = field(default_factory=list)


@dataclass
class Story:
    title: str
    chapters: list[Chapter]
    scenes: list[SceneRef]
    labels: list[Label] = field(default_factory=list)
    sfx: list[Sfx] = field(default_factory=list)
    music: list[Music] = field(default_factory=list)
    chapter_gap: float = 0.0
    end_hold: float = 14.0
    changes: list[str] = field(default_factory=list)
    shorts: list[Short] = field(default_factory=list)
    thumbnail: dict | None = None    # {"text", "highlight", "icon", "mood"} for `ytvc thumbnail`
    style: str = "classic"           # how animations are drawn (anim_spec.STYLES)
    pace: str = "free"               # "fast": the build stops when pictures stay too long (pacing.require)
    key_words: bool = False          # the *marked* words of script.md jump on the screen when they are spoken
    caption_fixes: dict = field(default_factory=dict)    # wrong word in the transcript -> how it is written
    ai_style: str | None = None      # style words added to every AI picture prompt


def _make(cls, raw, where):
    try:
        return cls(**raw)
    except TypeError as e:
        raise PackError(f"story.json {where}: {e}") from None


def _check_ai(sc):
    where = f"Scene {sc.scene}"
    if sc.anim is not None:
        raise PackError(f"{where}: give it \"anim\" or \"ai\", not both.")
    ai = sc.ai
    if isinstance(ai, dict):
        extra = set(ai) - {"prompt", "seed"}
        if extra:
            raise PackError(f"{where}: \"ai\" doesn't use {', '.join(sorted(extra))} (use prompt, seed).")
        if not isinstance(ai.get("seed", 0), int):
            raise PackError(f"{where}: \"ai\" seed must be a whole number.")
        ai = ai.get("prompt")
    if not isinstance(ai, str) or not ai.strip():
        raise PackError(f"{where}: \"ai\" needs a prompt (what the picture shows).")


def _short(raw, i):
    raw = dict(raw)
    for key in ("from", "to"):
        if key not in raw:
            raise PackError(f"story.json short {i} needs \"{key}\" (its first and last spoken words).")
    raw["start"], raw["end"] = raw.pop("from"), raw.pop("to")
    sh = _make(Short, raw, f"short {i}")
    if "&" in sh.title:
        raise PackError(f"Short {i} title can't contain \"&\" (Premiere import breaks): write \"and\".")
    return sh


def load(path):
    """
    Reads and checks story.json.

    Parameters:
    path (Path): The story.json file.

    Returns:
    Story: The parsed story.

    Raises:
    PackError: When the file is missing or a value is wrong (the message names the entry).
    """
    path = Path(path)
    if not path.exists():
        raise PackError(f"No story.json in {path.parent.name}: Claude writes it after `ytvc listen`.")
    try:
        raw = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise PackError(f"story.json is not valid JSON (line {e.lineno}): {e.msg}") from None
    for key in ("title", "chapters", "scenes"):
        if key not in raw:
            raise PackError(f"story.json needs \"{key}\"")
    scenes = []
    for i, s in enumerate(raw["scenes"], 1):
        s = dict(s)
        s["phrase"] = s.pop("from", "start")
        scenes.append(_make(SceneRef, s, f"scene entry {i}"))
    st = Story(
        title=raw["title"],
        chapters=[_make(Chapter, c, "chapter") for c in raw["chapters"]],
        scenes=scenes,
        labels=[_make(Label, x, f"label {i}") for i, x in enumerate(raw.get("labels", []), 1)],
        sfx=[_make(Sfx, x, f"sfx {i}") for i, x in enumerate(raw.get("sfx", []), 1)],
        music=[_make(Music, x, f"music {i}") for i, x in enumerate(raw.get("music", []), 1)],
        chapter_gap=float(raw.get("chapter_gap", 0)),
        end_hold=float(raw.get("end_hold", 14)),
        changes=list(raw.get("changes", [])),
        shorts=[_short(x, i) for i, x in enumerate(raw.get("shorts", []), 1)],
        thumbnail=raw.get("thumbnail"),
        ai_style=raw.get("ai_style"),
        style=raw.get("style", "classic"),
        pace=raw.get("pace", "free"),
        key_words=raw.get("key_words", False),
        caption_fixes=raw.get("caption_fixes", {}),
    )
    if "&" in st.title:
        raise PackError("The title can't contain \"&\" (Premiere import breaks): write \"and\".")
    if st.style not in anim_spec.STYLES:
        raise PackError(f"story.json: unknown style \"{st.style}\" (use {', '.join(anim_spec.STYLES)}).")
    if st.pace not in ("free", "fast"):
        raise PackError(f"story.json: \"pace\" must be \"fast\" or \"free\", not \"{st.pace}\".")
    if st.key_words not in (True, False) or (st.key_words and st.style != "bold"):
        raise PackError("story.json: \"key_words\" is true or false, and needs \"style\": \"bold\".")
    if not isinstance(st.caption_fixes, dict) or not all(isinstance(x, str) and x.strip() for kv in st.caption_fixes.items() for x in kv):
        raise PackError("story.json: \"caption_fixes\" must be like {\"Biccaxio\": \"Boccaccio\"}.")
    for lb in st.labels:
        if lb.type not in LABEL_TYPES:
            raise PackError(f"Unknown label type \"{lb.type}\" for \"{lb.text}\" (use {', '.join(LABEL_TYPES)}).")
        if lb.type == "end":
            lb.text = lb.text or "THANKS FOR WATCHING"
            lb.dur = lb.dur if lb.dur != 4.0 else 12.0
            if not 5 <= lb.dur <= 20:
                raise PackError("End screen \"dur\" must be 5-20 s (YouTube's end screen limits).")
            continue
        if lb.chapter is None or not lb.at:
            raise PackError(f"Label \"{lb.text}\" needs \"chapter\" and \"at\".")
        if lb.type == "list" and not lb.items:
            raise PackError(f"List \"{lb.text}\" needs \"items\".")
        for it in lb.items:
            if not isinstance(it, dict) or "text" not in it:
                raise PackError(f"List \"{lb.text}\": every item needs \"text\" (and \"date\", \"at\" or \"delay\").")
    for m in st.music:
        if m.level != "auto" and (isinstance(m.level, bool) or not isinstance(m.level, (int, float)) or not 0 <= m.level <= 4):
            raise PackError(f"Music \"{m.track}\": \"level\" must be \"auto\" or a number up to 4.")
        if isinstance(m.lift, bool) or not isinstance(m.lift, (int, float)) or not 0 <= m.lift <= MAX_LIFT:
            raise PackError(f"Music \"{m.track}\": \"lift\" must be 0-{MAX_LIFT} (dB louder in pauses, 0 = off).")
        for h in m.hush if isinstance(m.hush, list) else [None]:
            if (not isinstance(h, dict) or set(h) - {"chapter", "at", "dur", "nth"} or not isinstance(h.get("at"), str)
                    or h.get("chapter") not in m.chapters or not isinstance(h.get("dur", 2), (int, float)) or not 0 < h.get("dur", 2) <= 30):
                raise PackError(f"Music \"{m.track}\": every \"hush\" needs \"at\" (spoken words), one of its own chapters, "
                                "and a \"dur\" up to 30 seconds.")
    for sc in st.scenes:
        if sc.motion and sc.motion not in MOTIONS:
            raise PackError(f"Scene {sc.scene}: unknown motion \"{sc.motion}\" (use {', '.join(MOTIONS)}).")
        if sc.anim is not None:
            anim_spec.validate(sc.anim, f"Scene {sc.scene}", st.style)
            if st.style != "classic":
                sc.anim = dict(sc.anim, _style=st.style)       # travels with the scene to the renderer
        if sc.ai is not None:
            _check_ai(sc)
    if st.thumbnail is not None:
        anim_spec.validate_thumbnail(st.thumbnail)
    chapters = {c.n for c in st.chapters}
    for i, sh in enumerate(st.shorts, 1):
        if sh.chapter not in chapters:
            raise PackError(f"Short {i}: chapter {sh.chapter} is not in story.json \"chapters\".")
    return st
