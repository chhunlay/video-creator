"""Music beds per chapter, sound effects on key words, and motion for the scene pictures."""
import math
from concurrent.futures import ThreadPoolExecutor

from . import media
from .xmeml import Clip

FADE = 45            # 1.5 s music fade in/out
SFX_TAIL = 9         # fade a trimmed sound over its last 0.3 s
COVER = 1.10         # pictures overscan so pans never show an edge
ZOOM = 1.08
PAN = 0.025
VOICE_LUFS, VOICE_PEAK = -16.0, -1.0     # voice target, and the true peak it may never pass
MAX_GAIN_DB = 11.9                       # Premiere's level parameter stops at 3.98 (+12 dB)
MUSIC_UNDER = 14.0                       # dB between the voice and music with "level": "auto"
MIN_PAUSE = 18                           # 0.6 s: shorter pauses don't move the music
HUSHED = 0.05                            # what is left of the music in a hush
RISE, FALL = 15, 9                       # frames the music takes to come up after, and go down before, the voice


def lanes(clips):
    """Stack clips onto as few tracks as possible with no overlap inside a track (greedy, by start)."""
    out = []
    for c in sorted(clips, key=lambda c: (c.start, c.end)):
        for lane in out:
            if lane[-1].end <= c.start:
                lane.append(c)
                break
        else:
            out.append([c])
    return out


def voice_gains(measured):
    """
    Gain per chapter that brings every voiceover to the same loudness.

    The shared target is VOICE_LUFS, or the loudest level every chapter can reach without clipping.

    Parameters:
    measured (dict[int, tuple[float, float] | None]): media.loudness() per chapter.

    Returns:
    dict[int, float]: Linear gain per chapter (1.0 for a silent one).
    """
    heard = {n: m for n, m in measured.items() if m}
    target = min([VOICE_LUFS] + [lufs + min(MAX_GAIN_DB, VOICE_PEAK - peak) for lufs, peak in heard.values()])
    return {n: 10 ** ((target - heard[n][0]) / 20) if n in heard else 1.0 for n in measured}


def measure_voice(files):
    """voice_gains() for the chapter files ({number: path}), measured side by side."""
    with ThreadPoolExecutor(4) as pool:
        return voice_gains(dict(zip(files, pool.map(media.loudness, files.values()))))


def set_levels(story, layout, find, voice_lufs):
    """
    Gives every music entry with "level": "auto" the level that puts it MUSIC_UNDER the voice.

    Only the part of the track that will play is measured: a slow beginning is often much quieter than the rest.

    Parameters:
    story (Story): Changed in place.
    layout (Layout): Placed timeline.
    find (callable): track name -> (Path, frames).
    voice_lufs (float | None): Loudness of the voice on the timeline, None when it is silent.
    """
    for m in story.music:
        if m.level != "auto":
            continue
        path, length = find(m.track)
        plays = layout.chapter_end[max(m.chapters)] - layout.chapter_start[min(m.chapters)]
        heard = media.loudness(path, min(length, plays) / media.FPS)
        gain = VOICE_LUFS if voice_lufs is None else voice_lufs
        m.level = round(min(3.9 / 10 ** (m.lift / 20), 10 ** ((gain - MUSIC_UNDER - heard[0]) / 20)), 4) if heard else 0.0


def voice_level(files, gains):
    """How loud the voice is on the timeline in LUFS, or None when every chapter is silent."""
    heard = [m[0] + 20 * math.log10(gains[n]) for n, f in files.items() if (m := media.loudness(f))]
    return sum(heard) / len(heard) if heard else None


def speech(layout, transcripts):
    """
    Where the voice is talking on the timeline, with pauses under MIN_PAUSE counted as talking.

    Parameters:
    layout (Layout): Placed timeline.
    transcripts (dict[int, tuple[list, list]]): Words and silences (seconds) per chapter.

    Returns:
    list[tuple[int, int]]: Start and end frames, in order.
    """
    talk = []
    for n in sorted(layout.chapter_start):
        start, end = layout.chapter_start[n], layout.chapter_end[n]
        t = start
        for a, b in sorted(transcripts[n][1]) + [(None, None)]:
            stop = end if a is None else min(end, start + round(a * media.FPS))
            if stop > t:
                if talk and t - talk[-1][1] < MIN_PAUSE:
                    talk[-1] = (talk[-1][0], stop)
                else:
                    talk.append((t, stop))
            if b is not None:
                t = max(t, start + round(b * media.FPS))
    return talk


def _duck_points(talk, top):
    """(frame, gain) corners: 1.0 while the voice talks, up to `top` between; a short pause only gets part way."""
    if not talk:
        return [(0, 1.0)]
    points = [(talk[0][0] - FALL, top), (talk[0][0], 1.0)]
    for (_, end), (start, _) in zip(talk, talk[1:]):
        part = min(1.0, (start - end) / (RISE + FALL))
        peak = 1 + (top - 1) * part
        points += [(end, 1.0), (end + round(RISE * part), peak), (start - round(FALL * part), peak), (start, 1.0)]
    return points + [(talk[-1][1], 1.0), (talk[-1][1] + RISE, top)]


def _at(points, t):
    """Value at frame t on straight lines between points, flat outside them."""
    if t <= points[0][0]:
        return points[0][1]
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            return v1 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return points[-1][1]


def hush_points(m, layout, transcripts):
    """(frame, gain) corners of a music entry's hushes: down in 0.4 s, back up in 1.5 s; empty without hushes."""
    from .timeline import find_unique
    spans = []
    for h in getattr(m, "hush", []):
        words = transcripts[h["chapter"]][0]
        i = find_unique(words, h["at"], h.get("nth"), f"Music \"{m.track}\" hush")
        a = layout.chapter_start[h["chapter"]] + round(words[i].start * media.FPS)
        b = a + round(h.get("dur", 2) * media.FPS)
        if spans and a - 12 <= spans[-1][1] + 45:            # two close together are one long one
            spans[-1] = (spans[-1][0], max(b, spans[-1][1]))
        else:
            spans.append((a, b))
    return [p for a, b in spans for p in ((a - 12, 1.0), (a, HUSHED), (b, HUSHED), (b + 45, 1.0))]


def music_keys(m, talk, start, end, piece_start, piece_end, hush=()):
    """
    Level keyframes for one piece of a music bed: `level` under the voice, `lift` dB louder in the pauses,
    faded at the two ends of the whole bed.

    Parameters:
    m (Music): The story.json music entry.
    talk (list[tuple[int, int]]): Frames where the voice talks, from speech().
    start (int): First frame of the bed.
    end (int): Last frame of the bed.
    piece_start (int): First frame of this piece (a short track repeats as several pieces).
    piece_end (int): Last frame of this piece.
    hush (list[tuple[int, float]]): Corners from hush_points().

    Returns:
    list[tuple[int, float]]: (frames from the piece's start, level).
    """
    duck = _duck_points(talk, 10 ** (m.lift / 20))
    fade = min(FADE, (end - start) // 2)
    hush = list(hush) or [(start, 1.0)]
    corners = {piece_start, piece_end, start + fade, end - fade} | {t for t, _ in duck} | {t for t, _ in hush}
    return [(t - piece_start, m.level * _at(duck, t) * _at(hush, t) * _at([(start, 0.0), (start + fade, 1.0), (end - fade, 1.0),
                                                            (end, 0.0)], t))
            for t in sorted(corners) if piece_start <= t <= piece_end]


def music_clips(story, layout, find, talk=(), transcripts=None):
    """
    One music bed per story.json music entry, covering its chapters; repeats the track if it is short.

    The entry that covers the last chapter also covers the end hold. Entries alternate between two lanes.

    Parameters:
    story (Story): Parsed story.json.
    layout (Layout): Placed timeline.
    find (callable): track name -> (Path, frames).
    talk (list[tuple[int, int]]): Frames where the voice talks, from speech(); empty keeps the music level.
    transcripts (dict): Words and silences per chapter, needed for "hush".

    Returns:
    list[list[Clip]]: Two music lanes.
    """
    last_chapter = max(layout.chapter_start)
    lanes_ = [[], []]
    for k, m in enumerate(story.music):
        s = layout.chapter_start[min(m.chapters)]
        e = layout.total if last_chapter in m.chapters else layout.chapter_end[max(m.chapters)]
        path, length = find(m.track)
        hush = hush_points(m, layout, transcripts) if transcripts else ()
        t = s
        while t < e:
            piece = Clip(f"{m.track} - {m.artist}", path, t, min(e, t + length), level=m.level)
            piece.level_keys = music_keys(m, talk, s, e, piece.start, piece.end, hush)
            lanes_[k % 2].append(piece)
            t = piece.end
    return lanes_


def sfx_clips(layout, find):
    """Sound effects on their words; `dur`, or the end of the video, trims a long sound with a short fade at the cut."""
    clips = []
    for p in layout.sfx:
        path, length = find(p.item.name)
        end = min(p.end, p.start + length) if p.end else p.start + length
        end = max(p.start + 1, min(end, layout.total))
        c = Clip(p.item.name, path, p.start, end, level=p.item.level)
        if end - p.start < length:
            c.level_keys = [(0, p.item.level), (max(0, end - p.start - SFX_TAIL), p.item.level),
                            (end - p.start, 0.0)]
        clips.append(c)
    return clips


def motion(kind, width, height, cover=COVER):
    """Basic Motion values (Premiere scale %, centre offset) for one picture so it covers 1920x1080 and moves."""
    base = max(1920 / width, 1080 / height) * 100 * cover
    if kind == "zoom_in":
        return {"scale": (base, base * ZOOM), "center": ((0, 0), (0, 0))}
    if kind == "zoom_out":
        return {"scale": (base * ZOOM, base), "center": ((0, 0), (0, 0))}
    if kind == "pan_right":
        return {"scale": (base, base), "center": ((PAN, 0), (-PAN, 0))}
    if kind == "pan_left":
        return {"scale": (base, base), "center": ((-PAN, 0), (PAN, 0))}
    return {"scale": (base, base), "center": ((0, 0), (0, 0))}

