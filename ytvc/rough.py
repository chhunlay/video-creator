"""`ytvc rough`: the whole story as voice and simple sketches, to find out whether it is any good before it is drawn."""
from dataclasses import dataclass
from pathlib import Path

import cairo
from PIL import Image

from . import attention, audio, media, outputs, pacing, script as script_mod, xmeml
from .anim import actor, draw as d, light, parts
from .anim.cast import fill, rgb
from .build import load_chapters
from .draft import CHAPTER_GAP, align
from .timeline import MOTION_CYCLE, _matches, frames
from .transcript import normalize

MOST = 3.2                       # seconds one sketch stays
SILENCE = 1.0                    # a pause this long gets its own sketch
BACKS = (("#4a3f9f", "#ff9a7a"), ("#1f6f9f", "#a8e0d8"), ("#5a2f6b", "#ff8f9f"), ("#0f4f5f", "#ffc97a"), ("#2b2a5a", "#7f8fe0"))
CAST = ("ben", "mara", "omar", "lin", "tom", "ines", "guide", "zoe")          # "you" first, then the others as they come in
MOODS = (("sad", "dead dies died die death lost gone alone cry grave cold last"), ("scared", "kill killed killing afraid fear run scream dying blood danger"),
         ("angry", "angry hate war fight wrong stole"), ("happy", "love happy laugh kind smile home saved gift"), ("worried", "sick wait nobody nothing never dark"))
POSES = (("kneel", "kneel kneels kneeling floor"), ("sit", "sit sits sitting chair table"), ("lie", "lie lies lying sleep sleeps asleep bed dead"),
         ("reach", "knock knocks open opens door reach takes take touch"), ("hold", "hold holds carry carries bring brings blanket gift"),
         ("point", "point points look looks see"), ("up", "shout shouts scream wins jump"), ("head", "cry cries lost sick"), ("wave", "wave waves hello bye"))


@dataclass
class Card:
    start: int                   # frames on the timeline
    end: int
    text: str = ""               # empty for a silence
    show: str = ""
    speaker: str | None = None
    key: str = ""
    before: str = ""             # a silence: the words it follows, so the same people stay in the picture


def cards(sc, chapter_start, chapter_end, transcripts):
    """
    Cuts the voiceover into sketches of about three seconds: at sentences, commas and long silences.

    Parameters:
    sc (Script): The parsed script.
    chapter_start, chapter_end (dict[int, int]): Frames per chapter.
    transcripts (dict[int, tuple[list[Word], list]]): Words and silences per chapter.

    Returns:
    list[Card]: In order, without gaps inside a chapter.
    """
    out = []
    for ch in sc.chapters:
        words, silences = transcripts[ch.n]
        base = chapter_start[ch.n]
        placed = align([x.text for x in ch.lines], words) + [(len(ch.lines), len(words))]
        keys = {_matches(words, w)[n - 1] + i for w, n in ch.keys if len(_matches(words, w)) >= n for i in range(len(normalize(w).split()))}
        mine = [Card(base, base)] if words[0].start >= SILENCE else []
        for (k, a), (_, b) in zip(placed, placed[1:]):
            ends = [i + 1 for i in range(a, b - 1) if words[i].text[-1:] in ".?!"]
            for first, stop in zip([a] + ends, ends + [b]):
                bits = pacing.split(words, first, stop, MOST)
                for i, j in zip(bits, bits[1:] + [stop]):
                    x = ch.lines[k]
                    mine.append(Card(base + (frames(words[i].start) if mine or i else 0), 0, " ".join(w.text for w in words[i:j]), x.show, x.speaker,
                                     " ".join(words[n].text.strip(".,!?;:") for n in range(i, j) if n in keys)))
        for s, e in silences:
            f = base + frames(s + .2)
            if e - s >= SILENCE and any(c.text and c.start < f for c in mine) and any(c.start > f for c in mine):
                before = max((c for c in mine if c.start < f), key=lambda c: c.start)
                mine.append(Card(f, 0, show=before.show, speaker=before.speaker, before=before.text))
        mine.sort(key=lambda c: c.start)
        for x, y in zip(mine, mine[1:]):
            x.end = y.start
        mine[-1].end = chapter_end[ch.n]
        out += [c for c in mine if c.end > c.start]
    for x, y in zip(out, out[1:]):                               # the gap between two chapters belongs to the sketch before it
        x.end = y.start
    return out


def _pick(table, words, other):
    return next((name for name, signs in table if set(signs.split()) & words), other)


def _people(card, known, cast):
    """Who is in the sketch: the speaker, "you", or the names that are said; nobody on a card of plain facts."""
    words = normalize(f"{card.show} {card.text or card.before}").split()
    who = ([card.speaker.lower()] if card.speaker else []) + ["you"] * bool(attention.VIEWER & set(words)) + [w for w in words if w in known]
    who = list(dict.fromkeys(who))[:2]
    for name in who:
        cast.setdefault(name, CAST[len(cast) % len(CAST)])
    return who


def draw(card, i, known, cast):
    """One sketch as a picture: people from the cast with a pose and a mood guessed from the words, what the scene will show, and the words."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, d.W, d.H)
    c = cairo.Context(surf)
    light.reset()
    top, low = BACKS[i % len(BACKS)] if card.text else ("#07031c", "#2b2a5a")
    g = cairo.LinearGradient(0, 0, 0, d.H)
    g.add_color_stop_rgb(0, *rgb(top))
    g.add_color_stop_rgb(1, *rgb(low))
    c.set_source(g)
    c.paint()
    c.rectangle(0, 800, d.W, 280)
    fill(c, "#120830", .35)
    words = set(normalize(f"{card.show} {card.text}").split())
    people = _people(card, known, cast)
    close = i % 3 == 1                                               # another distance every time, as the finished film will have
    mood = _pick(MOODS, words, "worried" if "?" in card.text or not card.text else "calm")
    for k, who in enumerate(people):
        x = d.W / 2 + (0 if len(people) == 1 else (-1, 1)[k] * 330) + (0 if card.key or len(people) == 2 else (-160, 0, 160)[i % 3])
        pose = _pick(POSES, words, "stand") if k == 0 else "stand"
        actor.person(c, x, 1250 if close else 850, 1.75 if close else 1.05, cast[who], i * .7 + .5, pose, mood, left=k == 1,
                     talk=bool(card.speaker and card.text) and k == 0)
    if card.show:
        d.text(c, f"PICTURE: {card.show}", d.W / 2, 70, 40, col=rgb("#fff0d8"), max_w=1700)
    if card.key:
        parts.big_text(c, card.key, d.W / 2, 185 if people else 480, d.fit_size(card.key, 150 if people else 200, 1500, "ExtraBold"), face="#ffd45c")
    c.rectangle(0, 905, d.W, 175)
    fill(c, "#120830", .78)
    text = (f"{card.speaker}: " if card.speaker else "") + card.text if card.text else "( silence )"
    lines = d.wrap(text, 50, 1700)[:2]
    for k, line in enumerate(lines):
        d.text(c, line, d.W / 2, 992 + (k - (len(lines) - 1) / 2) * 66, 50, col=(1, 1, 1))
    surf.flush()
    return Image.frombuffer("RGBA", (d.W, d.H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")


def make(folder, log=print):
    """
    Writes the next "<title> Rough vN.xml": every chapter's voice over sketches that change about every three seconds.

    Parameters:
    folder (Path): The story folder, with script.md and the voice made from it.
    log (callable): Progress output.

    Returns:
    tuple[Path, int]: The timeline and the number of sketches.
    """
    folder = Path(folder)
    sc = script_mod.parse(folder / "script.md")
    files, length, transcripts = load_chapters(folder, [ch.n for ch in sc.chapters])
    start, t = {}, 0
    for n in sorted(length):
        start[n] = t
        t += length[n] + frames(CHAPTER_GAP)
    end = {n: start[n] + length[n] for n in length}
    total = max(end.values())
    todo = cards(sc, start, end, transcripts)

    title = f"{sc.title} Rough"
    name = f"{title} v{outputs.next_version(folder, title)}"
    out = folder / name
    out.mkdir()
    known, cast, clips = attention.names(attention.timed(sc)) | {n.lower() for n in sc.voices}, {"you": CAST[0]}, []
    for i, card in enumerate(todo):
        f = out / f"Sketch {i + 1:03d}.jpg"
        draw(card, i, known, cast).save(f, quality=88)
        clip = xmeml.Clip(f.stem, f, card.start, card.end)
        clip.motion = audio.motion(MOTION_CYCLE[i % len(MOTION_CYCLE)], d.W, d.H)
        clips.append(clip)
    gains = audio.measure_voice(files)
    voice = [xmeml.Clip(f"Chapter {n}", files[n], start[n], end[n], level=gains[n]) for n in sorted(files)]
    xml = xmeml.write(folder / f"{name}.xml", name, total, [clips], [voice])
    (folder / f"{name}.changes.txt").write_text(outputs.changes_txt(
        [f"Rough version: the voice with {len(todo)} simple sketches, {total / media.FPS / 60:.1f} minutes", "No drawings, sounds or music yet: only judge the story"]))
    log(f"{len(todo)} sketches in \"{out.name}\"")
    return xml, len(todo)
