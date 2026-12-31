"""Scenes drawn by the story's own script ("type": "film"): linked shots that move on the spoken words."""
import importlib
import re
import sys
from functools import lru_cache
from pathlib import Path

from ..errors import PackError
from ..transcript import normalize
from . import light, move


class Moment:
    """What a shot knows about its time: the words of its chapter, and where the scene sits in the film."""

    def __init__(self, words, start):
        self.words, self.start = words, start       # [(one plain word, seconds from the scene's start)], seconds into the film

    def __call__(self, phrase, nth=1):
        """
        When a phrase is spoken, in seconds from the start of the scene; negative if it was before the scene.

        Parameters:
        phrase (str): Words from this chapter, as in the transcript.
        nth (int): Which time it is said, when it is said more than once.

        Raises:
        PackError: When the phrase is not in the chapter.
        """
        return _find(tuple(self.words), phrase, nth)


@lru_cache(maxsize=4096)
def _find(words, phrase, nth):
    want = normalize(phrase).split()
    n = len(want)
    hits = [words[i][1] for i in range(len(words) - n + 1) if [w for w, _ in words[i:i + n]] == want] if n else []
    if len(hits) < nth:
        raise PackError(f"Film: \"{phrase}\" is not spoken in this chapter" + (f" {nth} times." if nth > 1 else "."))
    return hits[nth - 1]


def prepare(spec, folder, words, start, chapter_start, fps):
    """
    The scene's entry with everything a worker needs to draw it.

    Parameters:
    spec (dict): {"type": "film", "file": "Animation/part1.py", "shot": "name"}.
    folder (Path): The story folder; the file must be inside it.
    words (list[Word]): The chapter's transcript.
    start (int): Scene start on the timeline, in frames.
    chapter_start (int): The chapter's first frame.
    fps (int): Frames per second.
    """
    file = (Path(folder) / spec["file"]).resolve()
    if not file.is_relative_to(Path(folder).resolve()):
        raise PackError(f"Film: \"{spec['file']}\" is outside the story folder.")
    if not file.is_file():
        raise PackError(f"Film: no file \"{spec['file']}\" in the story folder.")
    plain = [(p, w.start - (start - chapter_start) / fps) for w in words for p in normalize(w.text).split()]
    shot(str(file), spec["shot"])                     # a mistake in the script should show now, not in a worker
    return dict(spec, _path=str(file), _words=tuple(plain), _start=start / fps)


@lru_cache(maxsize=None)
def shot(path, name):
    """The function that draws a shot, from the story's script."""
    path = Path(path)
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    module = importlib.import_module(path.stem)
    if Path(module.__file__).resolve() != path:
        raise PackError(f"Film: \"{path.name}\" has the same name as another Python module; rename it.")
    draw = getattr(module, name, None)
    if not callable(draw):
        raise PackError(f"Film: {path.name} has no shot \"{name}\".")
    return draw


def repeated(spec, dur):
    """Notes on phrases said more than once whose first time is far from this scene: the shot probably means a later one."""
    said = " ".join(w for w, _ in spec["_words"])
    at = Moment(spec["_words"], 0)
    for phrase in move._phrases(shot(spec["_path"], spec["shot"])):
        plain = normalize(phrase)
        many = len(re.findall(rf"(?<!\S){re.escape(plain)}(?!\S)", said))
        if many > 1 and not -.5 <= at(phrase) <= dur + .5:
            yield f"\"{phrase}\" is said {many} times, and at() takes the first, which is not in this scene: add which time, at(\"{phrase}\", 2)."


def film(c, t, dur, spec, _rev):
    light.reset()
    cut = move.angle(spec, t)
    draw, at = shot(spec["_path"], spec["shot"]), Moment(spec["_words"], spec["_start"])
    if cut:                                                          # another angle: a slow push from where it cuts to
        move.play(c, t, dur, at, draw, [(None, *cut[1:])], None, spec.get("leave"), round(spec["_start"]))
    elif spec.get("camera") is False:
        draw(c, t, dur, at)
    else:
        move.play(c, t, dur, at, draw, spec.get("camera"), spec.get("enter"), spec.get("leave"), round(spec["_start"]))
