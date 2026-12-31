"""Presets: a whole way of making videos behind one letter. Each is a JSON file here; a new file is a new preset."""
import json
from dataclasses import dataclass, field
from pathlib import Path

from ..errors import PackError

HERE = Path(__file__).resolve().parent


@dataclass
class Preset:
    letter: str
    name: str
    about: str                       # when to choose it
    example: str                     # the finished video that shows it
    voice: str
    speed: float
    story: dict                      # what `ytvc draft` writes into story.json
    music: list = field(default_factory=list)       # tracks that fit
    writing: list = field(default_factory=list)     # rules for script.md
    pictures: list = field(default_factory=list)    # rules for the scenes


def every():
    return [Preset(f.stem, **json.loads(f.read_text(encoding="utf-8"))) for f in sorted(HERE.glob("*.json"))]


def get(letter):
    """
    Finds a preset by its letter, in upper or lower case.

    Parameters:
    letter (str): What was typed, never used as a file name.

    Returns:
    Preset: The preset.

    Raises:
    PackError: There is no such preset (the message names the ones there are).
    """
    found = {p.letter: p for p in every()}
    try:
        return found[letter.strip().upper()]
    except KeyError:
        raise PackError(f"There is no preset \"{letter.strip()}\": use {', '.join(found)}.") from None


def describe(p):
    """Everything about one preset, to read before writing a script."""
    rows = [f"{p.letter} - {p.name}", p.about, f"Example: {p.example}", f"Voice: {p.voice}, speed {p.speed:g}", f"Music: {', '.join(p.music)}"]
    for title, rules in (("Writing", p.writing), ("Pictures", p.pictures)):
        rows += ["", f"{title}:", *(f"- {r}" for r in rules)]
    return "\n".join(rows)
