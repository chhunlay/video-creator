"""script.md: the narration Claude writes, split into chapters and paragraphs."""
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import presets
from .errors import PackError
from .transcript import normalize

DEFAULT_VOICE = "bm_george"
DEFAULT_SPEED = 0.95
MAX_PAUSE = 20.0                 # seconds
MARK = re.compile(r"\[([^\]]*)\]")
KEY = re.compile(r"\*([^*\n]+)\*")


@dataclass
class Line:
    """Words said in one breath by one voice, and what the script asks for around them."""
    text: str
    speaker: str | None = None       # a name from "voices"; None is the narrator
    pause: float | None = None       # seconds of silence after it; None is the normal gap
    show: str = ""                   # what the picture shows, from [show: ...]
    big: bool = False                # the story's big moment, from [big moment]


@dataclass
class Chapter:
    n: int
    title: str
    paragraphs: list[str] = field(default_factory=list)      # only what is said, without any marks
    lines: list[Line] = field(default_factory=list)          # the same words, cut at pauses and voices
    keys: list[tuple[str, int]] = field(default_factory=list)   # *marked* words, and which time in the chapter they are said
    lead: float = 0.0                                        # silence before the first word

    @property
    def text(self):
        return "\n\n".join(self.paragraphs)


@dataclass
class Script:
    title: str
    voice: str
    speed: float
    chapters: list[Chapter]
    voices: dict[str, tuple[str, float]] = field(default_factory=dict)   # character -> (voice, speed)
    preset: str | None = None        # the letter of a preset, see presets


def _voices(text, speed):
    """"Agata = bf_emma 1.05, Doctor = bm_george" as {name: (voice, speed)}; without a number the narrator's speed."""
    out = {}
    for part in filter(str.strip, text.split(",")):
        m = re.fullmatch(r"\s*([^=:]+?)\s*=\s*(\w+)(?:\s+(\d+(?:\.\d+)?))?\s*", part)
        if not m:
            raise PackError(f"script.md: write voices like \"Agata = bf_emma 1.05\", not \"{part.strip()}\".")
        out[m[1]] = (m[2], float(m[3]) if m[3] else speed)
    return out


def _seconds(text):
    if not re.fullmatch(r"\d+(\.\d+)?", text) or float(text) > MAX_PAUSE:
        raise PackError(f"script.md: [pause {text}] needs a number of seconds up to {MAX_PAUSE:g}, like [pause 2.5].")
    return float(text)


def _nth(text, phrase):
    """How many times the phrase has been said when the text ends with it."""
    said, want = normalize(text).split(), normalize(phrase).split()
    return sum(said[i:i + len(want)] == want for i in range(len(said) - len(want) + 1))


def _chapter(n, title, body, voices):
    """
    Takes the marks out of a chapter and keeps what they ask for.

    [pause 2.5], [show: what we see], [big moment], *key word*, and "Name: words" for a name in `voices`. An unknown
    mark is an error, because the voice would read it aloud.
    """
    ch = Chapter(n, title)
    show, big, spoken = "", False, ""
    for raw in re.split(r"\n\s*\n", body.strip()):
        speaker, first = None, len(ch.lines)
        for i, piece in enumerate(MARK.split(raw)):
            piece = " ".join(piece.split())
            if i % 2:
                kind, _, rest = piece.partition(" ")
                if kind.lower() == "pause":
                    if ch.lines:
                        ch.lines[-1].pause = (ch.lines[-1].pause or 0) + _seconds(rest)
                    else:
                        ch.lead += _seconds(rest)
                elif piece.lower().startswith("show:"):
                    show = piece[5:].strip()
                elif piece.lower() == "big moment":
                    big = True
                else:
                    raise PackError(f"script.md: unknown mark [{piece}] (use [pause 2], [show: ...] or [big moment]).")
                continue
            name, colon, rest = piece.partition(":")
            if colon and name.strip() in voices:
                speaker, piece = name.strip(), rest.strip()
            if not piece:
                continue
            for m in KEY.finditer(piece):
                word = m[1].strip(" .,!?;:\"'“”")
                if word:
                    ch.keys.append((word, _nth(spoken + " " + piece[:m.end()].replace("*", ""), word)))
            piece = KEY.sub(r"\1", piece)
            spoken += " " + piece
            ch.lines.append(Line(piece, speaker, show=show, big=big))
            show, big = "", False
        if len(ch.lines) > first:
            ch.paragraphs.append(" ".join(x.text for x in ch.lines[first:]))
    return ch


def parse(path):
    """
    Reads script.md: optional `---` front matter (title, preset, voice, speed, voices), then `# Chapter N: Title` sections.
    Marks inside a chapter are explained in _chapter().

    Parameters:
    path (Path): The script.md file.

    Returns:
    Script: Title, voice settings and chapters with their paragraphs.

    Raises:
    PackError: Missing file, no chapters, an empty chapter or "&" in the title, an unknown preset.
    """
    path = Path(path)
    if not path.exists():
        raise PackError(f"No script.md in {path.parent.name}.")
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    meta = {}
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        text = text[m.end():]
    title = meta.get("title") or re.sub(r"^\d+\.\s*", "", path.parent.name)
    if "&" in title:
        raise PackError("The title can't contain \"&\" (Premiere import breaks): write \"and\".")
    preset = presets.get(meta["preset"]) if "preset" in meta else None
    try:
        speed = float(meta.get("speed", preset.speed if preset else DEFAULT_SPEED))
    except ValueError:
        raise PackError(f"script.md: speed must be a number, not \"{meta['speed']}\".") from None
    voices = _voices(meta.get("voices", ""), speed)

    chapters = []
    for head, body in re.findall(r"^#\s*Chapter\s*(\d+[^\n]*)\n(.*?)(?=^#\s*Chapter|\Z)", text, re.S | re.M | re.I):
        hm = re.match(r"(\d+)\s*[:.\-–]?\s*(.*)", head.strip())
        ch = _chapter(int(hm.group(1)), hm.group(2).strip(), body, voices)
        if not ch.lines:
            raise PackError(f"script.md: Chapter {ch.n} has no text.")
        chapters.append(ch)
    if not chapters:
        raise PackError("script.md has no chapters: start each one with a line like \"# Chapter 1: Title\".")
    voice = meta.get("voice", preset.voice if preset else DEFAULT_VOICE)
    return Script(title, voice, speed, chapters, voices, preset.letter if preset else None)
