"""`ytvc script`: finds the places in script.md where viewers usually leave, before anything is recorded or drawn."""
import re
from dataclasses import dataclass
from pathlib import Path

from . import script as script_mod
from .transcript import normalize

WORDS_PER_SECOND = 3.15          # the free voice at speed 1, measured on three finished films
GAP = 0.45                       # quiet between paragraphs
HOOK = 5.0                       # seconds: by then something must be at stake
CARE = 30.0                      # by then there must be somebody to care about
EXPLAINING = 15.0                # longest stretch of facts without a person
SILENT = 60.0                    # longest stretch that never turns to the viewer
AFTER = 45.0                     # the story after the big moment
LONG_SENTENCE = 24               # words
SHORT_VIDEO = 60.0               # a shorter video isn't judged on questions, silences and marks

STAKES = set("""alive dead death die dies died dying kill kills killed killing murder poison trapped escape survive survived blood
buried burn burned burning drown drowned drowning steal stole stolen secret secrets lie lied lies wrong never nobody nothing missing
vanished disappeared gone lost last mistake cursed curse war attack attacked bomb crash crashed prison fear afraid danger dangerous
warning warned wake woke late alone banned forbidden impossible strange screamed scream run hide hiding betrayed doomed fatal
bankrupt broke fired""".split())
PEOPLE = set("""you your yours i me my we us our he him his she her hers they them their who man woman boy girl child baby mother father
son daughter brother sister friend husband wife king queen""".split())
VIEWER = set("you your yours yourself".split())


@dataclass
class Sentence:
    text: str
    chapter: int
    start: float                 # seconds into the video, about
    end: float
    spoken: bool = False         # said by a character, not the narrator
    big: bool = False

    @property
    def words(self):
        return normalize(self.text).split()


def _clock(sec):
    return f"{int(sec // 60)}:{int(sec % 60):02d}"


def timed(sc):
    """The script's sentences with the time each is roughly said, from its number of words and its written pauses."""
    out, t = [], 0.0
    for ch in sc.chapters:
        t += ch.lead
        for x in ch.lines:
            speed = sc.voices.get(x.speaker, (sc.voice, sc.speed))[1]
            big = x.big
            for text in filter(None, (s.strip() for s in re.split(r"(?<=[.?!])[\"”]?\s+", x.text))):
                end = t + len(normalize(text).split()) / (WORDS_PER_SECOND * speed)
                out.append(Sentence(text, ch.n, t, end, x.speaker is not None, big))
                t, big = end, False
            t += x.pause if x.pause is not None else GAP
    return out


def names(sentences):
    """Names in the script: words with a capital inside a sentence, said at least three times."""
    inside, every = set(), {}
    for s in sentences:
        plain = re.findall(r"[^\W\d_]+", s.text)
        for i, w in enumerate(plain):
            every[w] = every.get(w, 0) + 1
            if i and w[0].isupper() and len(w) > 1:
                inside.add(w)
    return {w.lower() for w in inside if every[w] >= 3} - PEOPLE


def _runs(sentences, good):
    """(first, last) of every run of sentences for which `good` is false."""
    run = []
    for s in sentences:
        if good(s):
            if run:
                yield run[0], run[-1]
            run = []
        else:
            run.append(s)
    if run:
        yield run[0], run[-1]


def _quote(text, most=9):
    words = text.split()
    return f"\"{' '.join(words[:most])}{'...' if len(words) > most else ''}\""


def check(sc):
    """
    Plain-language warnings about a script.

    These are signs of a boring stretch, not proof: a script without warnings can still be dull, and only
    somebody who watches the rough version can tell.

    Parameters:
    sc (Script): From script.parse().

    Returns:
    list[str]: Warnings in the order of the video, each with its time; empty when nothing stands out.
    """
    every = timed(sc)
    total, known, out = every[-1].end, names(every), []
    people = PEOPLE | known

    first = [s for s in every if s.start < HOOK]
    if not any("?" in s.text or STAKES & set(s.words) for s in first):
        out.append(f"0:00 No hook: nothing in the first {HOOK:g} s asks a question or puts something at stake ({_quote(first[0].text)}). "
                   "Start in the middle of the trouble.")
    if not any(s.spoken or people & set(s.words) for s in every if s.start < CARE):
        out.append(f"0:00 Nobody to care about in the first {CARE:g} s. Say \"you\", or give somebody a name.")
    elif total > SHORT_VIDEO and not known and not sc.voices and sum(bool(VIEWER & set(s.words)) for s in every) < 3:
        out.append("0:00 Nobody comes back: no person is named three times. Follow one person through the whole story.")

    later = []
    for a, b in _runs(every, lambda s: s.spoken or "?" in s.text or people & set(s.words)):
        if b.end - a.start > EXPLAINING:
            later.append((a.start, f"{b.end - a.start:.0f} s of explaining with no person in it (from {_quote(a.text)}). "
                                   "Show it happening to somebody, or cut it."))
    if total > SHORT_VIDEO:
        for a, b in _runs(every, lambda s: "?" in s.text or VIEWER & set(s.words)):
            if b.end - a.start > SILENT:
                later.append((a.start, f"{b.end - a.start:.0f} s without talking to the viewer. Ask what they would do, or let them guess."))
    for s in every:
        if len(s.words) > LONG_SENTENCE:
            later.append((s.start, f"A sentence of {len(s.words)} words ({_quote(s.text)}). Cut it in two."))
    big = next((s for s in every if s.big), None)
    if big and total - big.end > AFTER:
        later.append((big.end, f"The story goes on for {total - big.end:.0f} s after the big moment. Stop within {AFTER:g} s."))
    out += [f"{_clock(t)} {text}" for t, text in sorted(later, key=lambda x: x[0])]

    if total > SHORT_VIDEO:
        lines = [x for ch in sc.chapters for x in ch.lines]
        if total > 2 * SHORT_VIDEO and not big:
            out.append("No [big moment] is marked, so the ending can't be judged. Put it before the line everything leads to.")
        if not any((x.pause or 0) >= 1 for x in lines):
            out.append("No silence anywhere. Put [pause 2] after a line that should sink in.")
        if not any(ch.keys for ch in sc.chapters):
            out.append("No key words are marked. Put *stars* around one word every few sentences: they jump on the screen when they are spoken.")
    return out


def report(folder):
    """The length of a story's script in seconds (about) and its warnings."""
    sc = script_mod.parse(Path(folder) / "script.md")
    return timed(sc)[-1].end, check(sc)
