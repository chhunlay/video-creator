"""Pacing check: scenes held too long, a slow opening, the same picture movement over and over."""
from .errors import PackError
from .media import FPS

MAX_SCENE = 10.0                 # seconds one picture can hold attention
OPENING, OPENING_SCENES = 15.0, 3
SAME_MOTION = 3
FAST, FAST_AVERAGE = 6.0, 4.0    # "pace": "fast": the longest one angle may stay, and the most they may be on average


def long_scenes(layout, transcripts=None):
    """
    (scene, seconds) for pictures held over MAX_SCENE; the quiet hold after the last word doesn't count.

    With the transcripts, a jump to another angle ("cuts") counts as a new picture.
    """
    held = [(p, sec) for p, _, sec in angles(layout, transcripts)] if transcripts else [
        (p, (min(p.end, layout.voice_end) - p.start) / FPS) for p in layout.scenes]
    return [(p, sec) for p, sec in held if sec > MAX_SCENE]


def cut_times(spec, words, start, chapter_start):
    """
    When a scene jumps to each of its "cuts", in seconds from its start.

    Words are looked up from the scene's start on, so a phrase that was said before is no problem.
    """
    from .timeline import find_phrase
    begin, times = (start - chapter_start) / FPS, []
    first = next((i for i, w in enumerate(words) if w.start >= begin - .05), len(words))
    for cut in spec.get("cuts", []):
        t = cut[0] if not isinstance(cut[0], str) else words[find_phrase(words, cut[0], first)].start - begin
        if times and t <= times[-1]:
            raise PackError(f"The cut at \"{cut[0]}\" comes before the cut above it: check the order of \"cuts\".")
        times.append(float(t))
    return times


def split(words, first, stop, most):
    """
    Where to cut a run of words so that no part lasts longer than about `most` seconds.

    Parameters:
    words (list[Word]): The chapter's words.
    first, stop (int): The run is words[first:stop].

    Returns:
    list[int]: The first word of every part, after a comma or a pause where there is one near.
    """
    end = words[stop].start if stop < len(words) else words[stop - 1].end
    length = end - words[first].start
    n = -(-length // most)
    out = [first]
    for k in range(1, int(n)):
        want = words[first].start + length * k / n

        def cost(i):
            rest = words[i - 1].text[-1:] in ",;:.?!" or words[i].start - words[i - 1].end > .2
            return abs(words[i].start - want) - (most / 4 if rest else 0)
        near = [i for i in range(out[-1] + 1, stop) if words[i].start - words[out[-1]].start >= .8]
        if near:
            out.append(min(near, key=cost))
    return out


def angles(layout, transcripts):
    """(scene, first frame, seconds) for every picture the viewer sees: scenes, cut where they jump to another angle."""
    out = []
    for p in layout.scenes:
        end, ch = min(p.end, layout.voice_end), p.item.chapter
        at = [p.start]
        if p.item.anim and p.item.anim.get("cuts"):
            try:
                at += [p.start + round(t * FPS) for t in cut_times(p.item.anim, transcripts[ch][0], p.start, layout.chapter_start[ch])]
            except PackError as e:
                raise PackError(f"Scene {p.item.scene}: {e}") from None
            if at[-1] >= p.end:
                raise PackError(f"Scene {p.item.scene}: a cut comes after the scene is over; check \"cuts\".")
        out += [(p, a, (b - a) / FPS) for a, b in zip(at, at[1:] + [end]) if b > a]
    return out


def require(st, layout, transcripts, slow=False):
    """
    Stops a story with "pace": "fast" that would be slow to watch; other stories only get the warnings of check().

    Parameters:
    st (Story): Parsed story.json; a scene with "hold": true may be long on purpose.
    slow (bool): Let it through anyway.

    Raises:
    PackError: Naming every angle over FAST seconds, or an average over FAST_AVERAGE.
    """
    if st.pace != "fast" or slow:
        return
    seen = [(p, a, sec) for p, a, sec in angles(layout, transcripts) if not p.item.hold]
    long = [f"scene {p.item.scene} at {_clock(a)} ({sec:.1f} s)" for p, a, sec in seen if sec > FAST]
    mean = sum(sec for *_, sec in seen) / max(1, len(seen))
    if long:
        raise PackError(f"Too slow: {len(long)} picture(s) stay longer than {FAST:g} s: {', '.join(long)}. Split the scene, add \"cuts\", "
                        "or give it \"hold\": true when the stillness is on purpose. (--slow goes on anyway.)")
    if mean > FAST_AVERAGE:
        raise PackError(f"Too slow: a picture stays {mean:.1f} s on average; aim for about 3 s, and at most {FAST_AVERAGE:g} s. "
                        "Add \"cuts\" or scenes. (--slow goes on anyway.)")


def key_frames(sc, layout, transcripts, log=print):
    """
    The script's *key words* with the frame each is spoken at.

    A word that the transcript writes in another way ("twelve" as "12") is left out, with a note.
    """
    from .timeline import _matches
    out = []
    for ch in sc.chapters:
        for word, nth in ch.keys if ch.n in transcripts else []:
            words = transcripts[ch.n][0]
            hits = _matches(words, word)
            if len(hits) < nth:
                log(f"  ! Chapter {ch.n}: key word \"{word}\" was not found in the voiceover, so it won't show.")
                continue
            out.append((word, layout.chapter_start[ch.n] + round(words[hits[nth - 1]].start * FPS)))
    return sorted(out, key=lambda x: x[1])


def _clock(frame):
    return f"{frame // FPS // 60}:{frame // FPS % 60:02d}"


def opening(layout):
    """A warning when the first seconds have too few scenes; a very short video is not judged."""
    n = sum(p.start < OPENING * FPS for p in layout.scenes)
    if layout.voice_end < OPENING * FPS or n >= OPENING_SCENES:
        return []
    return [f"Pacing: only {n} scene(s) in the first {OPENING:g} s, when most viewers decide to stay. "
            f"Aim for {OPENING_SCENES} or more."]


def repeats(layout, stills):
    """A warning per run of SAME_MOTION or more pictures in a row with the same movement."""
    out, run = [], []
    for i, p in enumerate(layout.scenes + [None], 1):
        moving = p is not None and i in stills and p.motion != "still"
        if run and (not moving or p.motion != run[0].motion):
            if len(run) >= SAME_MOTION:
                out.append(f"Pacing: scenes {run[0].item.scene}-{run[-1].item.scene} all use {run[0].motion}. "
                           "Change one \"motion\".")
            run = []
        if moving:
            run.append(p)
    return out


def check(layout, stills, transcripts=None):
    """
    Plain-language pacing warnings for a placed timeline.

    Parameters:
    layout (Layout): Placed timeline.
    stills (set[int]): Indexes from 1 (order on the timeline) of the scenes that are pictures; only they get a movement.
    transcripts (dict): Words and silences per chapter, to know the scenes' own cuts.

    Returns:
    list[str]: Warnings, empty when the pacing is fine.
    """
    held = [f"scene {p.item.scene} at {_clock(p.start)} ({sec:.1f} s)"
            for p, sec in long_scenes(layout, transcripts)]
    long = [f"Pacing: held longer than {MAX_SCENE:g} s: {', '.join(held)}. Split it or add a picture."] if held else []
    return long + opening(layout) + repeats(layout, stills)
