"""`ytvc animate`: renders every story.json scene that has an "anim" entry to "Scenes/Scene N.mp4", timed to the voice."""
import subprocess
from multiprocessing import Pool
from pathlib import Path

import cairo
from PIL import Image

from .. import pacing, script as script_mod, story as story_mod
from ..build import load_chapters
from ..errors import PackError
from ..pack import PACK, SCENES as SCENES_DIR, scene_files
from ..pacing import cut_times
from ..timeline import _matches, frames, layout
from . import spec as spec_mod
from . import draw as d
from . import bold, film, maps, move, pops
from .draw import FPS, H, W
from .scenes import SCENES, bg_kind, is_bold

TAIL = 0.4            # extra seconds so a clip never ends before its slot on the timeline
FIRST, SPREAD = 0.3, 0.55   # parts without "at": the first appears at 0.3 s, the rest spread over 55% of the scene
PREVIEWS = "Animation previews"
TRIAL = 6             # rehearsal frames are this many times smaller

PW, PH = 1080, 1920           # portrait Shorts
P_SCALE = PW / W              # the 16:9 scene is drawn the full width of the Short, nothing cut off
P_TOP = 560                   # where its top lands, leaving room for the title above and captions below
BG_SCALE = PH / H              # the background is drawn this much larger to fill the tall frame
GROUND = {"sky": (820, (0.28, 0.58, 0.28)), "city": (900, (0.33, 0.62, 0.32)), "night": (860, (0.11, 0.15, 0.28))}


def _spread(a, b, k, ends=(False, False)):
    """k evenly spaced times between a and b; `ends` says whether a and/or b themselves may be used."""
    slots = k + 1 - sum(ends)
    pts = [a + (b - a) * j / slots for j in range(slots + 1)]
    return pts[(0 if ends[0] else 1):][:k]


def reveals(spec, start, end, words, chapter_start, where):
    """
    When each part of a scene appears, in seconds from the scene's start.

    A part with "at" appears when that phrase is spoken inside the scene. The others keep their order and are
    spread out evenly around the timed ones: before the first timed part from 0.3 s, after the last one up to
    55% of the scene (later if needed, never past its end).

    Parameters:
    spec (dict): The scene's "anim" entry.
    start (int): Scene start on the timeline, in frames.
    end (int): Scene end, in frames.
    words (list[Word]): The chapter's transcript.
    chapter_start (int): The chapter's first frame on the timeline.
    where (str): "Scene N", for messages.

    Returns:
    list[float]: One time per part (see spec.parts), then one per text in "pops".
    """
    if spec["type"] == "map":
        maps.check(spec, where)               # also fetches the map data before the workers need it
    parts = spec_mod.parts(spec)
    dur = (end - start) / FPS

    def spoken(part):
        if "_frame" in part:                                         # a key word from the script, already found
            return (part["_frame"] - start) / FPS
        if not part.get("at"):
            return None
        hits = [chapter_start + frames(words[k].start) for k in _matches(words, part["at"])]
        inside = [f for f in hits if start <= f < end]
        if not inside:
            raise PackError(f"{where}: \"{part['at']}\" is not spoken during this scene.")
        return (inside[0] - start) / FPS
    times = [spoken(part) for part in parts]
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        k = j - i
        before = times[i - 1] if i > 0 else None
        after = times[j] if j < len(times) else None
        if before is None and after is None:
            run = _spread(FIRST, max(FIRST, dur * SPREAD), k, (True, True)) if k > 1 else [FIRST]
        elif before is None:
            run = _spread(min(FIRST, after), after, k, (True, False))
        elif after is None:
            run = _spread(before, min(dur - 0.3, max(before + 0.6 * k, dur * SPREAD)), k, (False, True))
        else:
            run = _spread(before, after, k)
        times[i:j] = run
        i = j
    texts = [spoken(p) for p in spec.get("pops", [])]
    return times + [FIRST if at is None else at for at in texts]


def _scene(c, t, dur, spec, rev, zoom):
    """One frame of a scene at 1920x1080, pushed in by `zoom`, with its texts on top (those don't move)."""
    n = len(spec_mod.parts(spec))
    c.save()
    c.translate(W / 2, H / 2)
    c.scale(zoom, zoom)
    c.translate(-W / 2, -H / 2)
    cut = move.angle(spec, t)
    if cut and spec["type"] != "film":                               # a film's own camera does it, see film.film
        move.look(c, cut[1] * (1 + .02 * (t - cut[0])), *cut[2:])
    SCENES[spec["type"]](c, t, dur, spec, rev[:n])
    c.restore()
    pops.draw(c, t, spec.get("pops", []), rev[n:])


def _push(spec, t, dur):
    """A slow push-in keeps still scenes alive; a film moves its own camera."""
    return 1 if spec["type"] == "film" else 1 + 0.025 * t / max(dur, 0.1)


def ready(spec, folder, words, start, chapter_start):
    """The entry as the drawing workers need it: a film scene gets its script and its spoken words."""
    if spec.get("cuts"):
        spec = dict(spec, _cuts=tuple((t, *cut[1:]) for t, cut in zip(cut_times(spec, words, start, chapter_start), spec["cuts"])))
    return film.prepare(spec, folder, words, start, chapter_start, FPS) if spec["type"] == "film" else spec


def key_words(spec, keys, start, end):
    """
    The entry with the script's *key words* added as texts that react when they are spoken.

    Only for scenes without texts of their own, so nothing on the screen fights for attention.

    Parameters:
    spec (dict): The scene's "anim" entry.
    keys (list[tuple[str, int]]): Words and the frame each is spoken at, from pacing.key_frames().
    start (int): Scene start on the timeline, in frames.
    end (int): Scene end, in frames.
    """
    if spec.get("pops") or spec.get("_style") != "bold":
        return spec
    inside = [(s, f) for s, f in keys if start <= f < end]
    return dict(spec, pops=[{"kind": "key", "text": s, "move": spec_mod.KEY_MOVES[f % 3], "_frame": f} for s, f in inside]) if inside else spec


def _try(job):
    """Draws one frame very small and only says what went wrong, if anything."""
    number, (spec, dur, rev, t) = job
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // TRIAL, H // TRIAL)
    c = cairo.Context(surf)
    c.scale(1 / TRIAL, 1 / TRIAL)
    try:
        _scene(c, t, dur, spec, rev, _push(spec, t, dur))
        surf.flush()
    except Exception as e:                                           # whatever a story's own script does wrong
        return number, t, f"{type(e).__name__}: {e}" if not isinstance(e, PackError) else str(e)
    return None


def rehearse(pool, scenes):
    """
    Draws every frame of every scene small, so that a mistake shows now and not after an hour of rendering.

    Parameters:
    pool (Pool): Drawing workers.
    scenes (list[tuple[int, dict, float, list]]): Scene number, entry from ready(), seconds and reveals.

    Raises:
    PackError: Naming each scene that fails, when, and why.
    """
    jobs = [(n, (spec, dur, rev, f / FPS)) for n, spec, dur, rev in scenes for f in range(round((dur + TAIL) * FPS))]
    bad = {}
    for hit in pool.imap(_try, jobs, chunksize=16):
        if hit:
            bad.setdefault(hit[0], []).append(hit[1:])
    if bad:
        raise PackError("Some frames can't be drawn:\n" + "\n".join(
            f"  Scene {n} at {hits[0][0]:.2f} s ({len(hits)} frame(s)): {hits[0][1]}" for n, hits in bad.items()))


def draw_frame(job):
    """Renders one frame; returns raw BGRA bytes. job = (spec, dur, reveals, t)."""
    spec, dur, rev, t = job
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    z = _push(spec, t, dur)
    _scene(c, t, dur, spec, rev, z)
    surf.flush()
    return bytes(surf.get_data())


def portrait_background(c, t, spec):
    """
    Paints a scene background over the whole 1080x1920 frame.

    The background is drawn larger and moved so its horizon meets the horizon of the scene drawn in the middle
    (people stand on the same hills); below its bottom edge the ground colour carries on to the frame's foot.
    """
    k, kind = BG_SCALE, bg_kind(spec)
    painted = is_bold(spec) and spec["type"] != "map"
    ground, col = bold.ground(dict(spec, _kind=kind)) if painted else GROUND.get(kind, (None, None))
    by = P_TOP + (P_SCALE - k) * ground if ground else (PH - H * k) / 2
    c.save()
    c.translate((PW - W * k) / 2, by)
    c.scale(k, k)
    if painted and spec["type"] in ("story", "world"):
        bold.backdrop(c, t, spec)
    elif painted:
        bold.background(c, t, kind)
    else:
        d.background(c, t, kind)
    c.restore()
    if col:
        bottom = by + H * k
        c.rectangle(0, bottom - 2, PW, PH - bottom + 2)
        d.fill(c, col)


def draw_portrait_frame(job):
    """Renders one 1080x1920 frame of an animated scene for a Short; returns raw BGRA bytes. job as draw_frame."""
    spec, dur, rev, t = job
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH)
    c = cairo.Context(surf)
    if spec["type"] == "film":                                       # the same picture, large and dim, fills the rest
        c.save()
        c.translate((PW - W * BG_SCALE) / 2, 0)
        c.scale(BG_SCALE, BG_SCALE)
        _scene(c, t, dur, spec, rev, 1)
        c.restore()
        c.set_source_rgba(.06, .02, .16, .72)
        c.paint()
    else:
        portrait_background(c, t, spec)
    z = _push(spec, t, dur)
    c.translate(0, P_TOP)
    c.scale(P_SCALE, P_SCALE)
    _scene(c, t, dur, dict(spec, _no_bg=True), rev, z)
    surf.flush()
    return bytes(surf.get_data())


def render_portrait(pool, spec, dur, rev, t0, n, overlay, offset, out):
    """
    Encodes n portrait frames of an animated scene, from t0 seconds into it, with the Short's title and captions
    (`overlay`, read from `offset` seconds) burned in: H.264 1080x1920 30 fps with a silent stereo track.
    """
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{PW}x{PH}", "-r", str(FPS),
           "-i", "-", "-ss", f"{offset:.4f}", "-i", str(overlay), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
           "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
           "-frames:v", str(n), "-t", f"{n / FPS:.4f}", "-c:v", "libx264", "-profile:v", "high", "-crf", "17",
           "-r", str(FPS), "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for data in pool.imap(draw_portrait_frame, [(spec, dur, rev, t0 + f / FPS) for f in range(n)], chunksize=4):
            proc.stdin.write(data)
    except BrokenPipeError:
        pass
    proc.stdin.close()
    if proc.wait():
        raise PackError(f"ffmpeg could not write {out.name}")


def _image(data):
    return Image.frombuffer("RGBA", (W, H), data, "raw", "BGRA", 0, 1).convert("RGB")


def render_video(pool, spec, dur, rev, out):
    """Encodes the scene to `out` (H.264 1920x1080 30 fps with a silent stereo track, like the other scenes)."""
    n = int(round((dur + TAIL) * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p", "-crf", "17",
           "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out)]
    tmp = out.with_name(out.stem + " (rendering).mp4")
    cmd[-1] = str(tmp)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for data in pool.imap(draw_frame, [(spec, dur, rev, f / FPS) for f in range(n)], chunksize=4):
            proc.stdin.write(data)
    except BaseException:                                            # e.g. a film shot that fails, or Ctrl+C: no half file may stay
        proc.kill()
        proc.wait()
        tmp.unlink(missing_ok=True)
        raise
    proc.stdin.close()
    if proc.wait():
        tmp.unlink(missing_ok=True)
        raise PackError(f"ffmpeg could not write {out.name}")
    tmp.rename(out)


def render_preview(pool, spec, dur, rev, out):
    """Three stills (30%, 60% and 95% through the scene) side by side, for checking without a video."""
    shots = pool.map(draw_frame, [(spec, dur, rev, dur * k) for k in (0.3, 0.6, 0.95)])
    sheet = Image.new("RGB", (W * 3 // 2, H // 2))
    for i, data in enumerate(shots):
        sheet.paste(_image(data).resize((W // 2, H // 2)), (i * W // 2, 0))
    sheet.save(out, quality=88)


def animate(folder, preview=False, only=None, log=print, test=False, slow=False):
    """
    Renders the animated scenes of a story.

    Videos are written as "Scenes/Scene N.mp4" (then `ytvc check` takes them in like any scene). A scene that
    already has a file is skipped, never replaced: Premiere may be using it.

    Parameters:
    folder (Path): The story folder (story.json, voiced and transcribed chapters in Pack Media).
    preview (bool): Write still previews to "Pack Media/Animation previews" instead of videos.
    only (set[int] | None): Scene numbers to do; None does all animated scenes.
    log (callable): Progress output.
    test (bool): Only draw every frame once, small, and write nothing.
    slow (bool): Allow scenes that are too long for the story's "pace".

    Returns:
    tuple[list[Path], list[int]]: Files written, and scene numbers skipped because a file already exists.
    """
    folder = Path(folder)
    st = story_mod.load(folder / "story.json")
    todo = [sc for sc in st.scenes if sc.anim and (not only or sc.scene in only)]
    if not todo:
        raise PackError("No scene has an \"anim\" entry" + (f" among {sorted(only)}" if only else "") + ".")
    _, ch_frames, transcripts = load_chapters(folder, [c.n for c in st.chapters])
    lay = layout(st, transcripts, ch_frames)
    if not preview:
        pacing.require(st, lay, transcripts, slow)
    placed = {p.item.scene: p for p in lay.scenes}
    keys = pacing.key_frames(script_mod.parse(folder / "script.md"), lay, transcripts, log) if st.key_words else []
    existing = scene_files(folder)
    out_dir = folder / PACK / PREVIEWS
    written, skipped = [], []
    jobs = []
    for sc in todo:
        if not preview and not test and sc.scene in existing:
            skipped.append(sc.scene)
            continue
        p, words, first = placed[sc.scene], transcripts[sc.chapter][0], lay.chapter_start[sc.chapter]
        anim = key_words(sc.anim, keys, p.start, p.end)
        dur, rev = (p.end - p.start) / FPS, reveals(anim, p.start, p.end, words, first, f"Scene {sc.scene}")
        spec = ready(anim, folder, words, p.start, first)
        if spec["type"] == "film":
            for note in film.repeated(spec, dur):
                log(f"  ! Scene {sc.scene}: {note}")
        jobs.append((sc.scene, spec, dur, rev))
    with Pool() as pool:
        if not preview and jobs:
            log(f"Testing every frame of {len(jobs)} scene(s)...")
            rehearse(pool, jobs)
        for n, spec, dur, rev in [] if test else jobs:
            if preview:
                out_dir.mkdir(parents=True, exist_ok=True)
                out = out_dir / f"Scene {n:03d}.jpg"
                render_preview(pool, spec, dur, rev, out)
            else:
                out = folder / SCENES_DIR / f"Scene {n}.mp4"
                out.parent.mkdir(exist_ok=True)
                log(f"Scene {n}: {spec['type']}, {dur:.1f} s")
                render_video(pool, spec, dur, rev, out)
            written.append(out)
    return written, skipped
