"""`ytvc review`: one offline page with every scene, its sentence and its problems, to check before Premiere."""
import base64
import hashlib
import io
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from urllib.parse import quote

from PIL import Image

from . import media, pacing, story as story_mod
from .build import gap_warning, load_chapters, scene_file
from .errors import PackError
from .media import FPS
from .pack import PACK
from .short import punctuate
from .timeline import Placed, layout

PAGE = "Review.html"
THUMB = (480, 270)
PREVIEWS = "Animation previews"


@dataclass
class Card:
    placed: Placed
    text: str
    kind: str = "picture"            # picture, video or missing
    thumb: str | None = None         # data: URI
    info: dict | None = None
    problems: list[str] = field(default_factory=list)


def _data_uri(im):
    im = im.convert("RGB")
    im.thumbnail(THUMB)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _video_frame(path, sec):
    with tempfile.TemporaryDirectory() as tmp:
        shot = Path(tmp) / "frame.jpg"
        media.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sec:.3f}", "-i", str(path), "-frames:v", "1", str(shot)])
        with Image.open(shot) as im:
            return _data_uri(im)


def _card(pack_dir, p, text):
    """
    One scene's picture and its own problems.

    A video is shown 80% through, when an animation has all its parts on screen. An animation that isn't rendered
    yet shows the last of its three `ytvc animate --preview` stills.
    """
    card = Card(p, text)
    try:
        f = scene_file(pack_dir, p.item.scene)
    except PackError:
        card.kind = "missing"
        card.problems.append("Not animated yet" if p.item.anim else "No picture yet")
        preview = pack_dir / PREVIEWS / f"Scene {p.item.scene:03d}.jpg"
        if p.item.anim and preview.exists():
            with Image.open(preview) as im:
                card.thumb = _data_uri(im.crop((im.width * 2 // 3, 0, im.width, im.height)))
        return card
    try:
        card.info = media.probe(f)
        if card.info["frames"] is None:
            with Image.open(f) as im:
                card.thumb = _data_uri(im)
        else:
            card.kind = "video"
            card.thumb = _video_frame(f, 0.8 * min(card.info["frames"], p.end - p.start) / FPS)
    except (OSError, PackError):
        card.problems.append(f"{f.name} can't be opened")
        return card
    gap = gap_warning(p, card.info)
    if gap:
        card.problems.append(gap)
    return card


def make(folder):
    """
    Writes Review.html in the story folder, replacing the last one.

    Unlike `ytvc build`, a missing or broken picture doesn't stop it: the scene is flagged on the page.

    Parameters:
    folder (Path): The story folder (story.json, voiced and transcribed chapters in Pack Media).

    Returns:
    tuple[Path, int]: The page and the number of problems on it.
    """
    folder = Path(folder)
    pack_dir = folder / PACK
    if not pack_dir.exists():
        raise PackError(f"No \"{PACK}\" folder yet: run `ytvc check` first.")
    st = story_mod.load(folder / "story.json")
    files, ch_frames, transcripts = load_chapters(folder, [c.n for c in st.chapters])
    lay = layout(st, transcripts, ch_frames)
    words = {n: punctuate(transcripts[n][0], folder / "script.md", n) for n in transcripts}

    def card(p, after):
        # split at the scenes' phrases: the transcript can time a sentence's last word after the cut
        ch = p.item.chapter
        stop = after.word if after and after.item.chapter == ch else None
        return _card(pack_dir, p, " ".join(w.text for w in words[ch][p.word:stop]))

    with ThreadPoolExecutor(4) as pool:
        cards = list(pool.map(card, lay.scenes, lay.scenes[1:] + [None]))
    held = {id(p): sec for p, sec in pacing.long_scenes(lay, transcripts)}
    for c in cards:
        if id(c.placed) in held:
            c.problems.append(f"Held longer than {pacing.MAX_SCENE:g} s")
    stills = {i for i, c in enumerate(cards, 1) if c.kind != "video" and not c.placed.item.anim}
    general = pacing.opening(lay) + pacing.repeats(lay, stills)

    out = folder / PAGE
    out.write_text(_page(st, lay, cards, files, general), encoding="utf-8")
    return out, len(general) + sum(len(c.problems) for c in cards)


# ------------------------------------------------------------------ HTML
def _clock(frames):
    return f"{frames // FPS // 60}:{frames // FPS % 60:02d}"


def _planned(item):
    if item.anim:
        return f"Animation: {item.anim['type']}"
    if item.ai:
        return "AI picture: " + (item.ai["prompt"] if isinstance(item.ai, dict) else item.ai)
    return ""


def _card_html(i, c, lay):
    p, item = c.placed, c.placed.item
    start = lay.chapter_start[item.chapter]
    name = f"Scene {item.scene}"
    if c.thumb:
        pic = f'<img src="{c.thumb}" alt="{name}" width="480" height="270">'
    else:
        pic = f'<div class="empty">{escape(c.problems[0])}</div>'
    how = {"video": "video", "missing": "missing"}.get(c.kind, p.motion.replace("_", " "))
    facts = [_planned(item)]
    facts += [f"{x.item.type.capitalize()} text: {x.item.text} ({_clock(x.start)})"
              for x in lay.labels if p.start <= x.start < p.end]
    facts += [f"Sound: {x.item.name} ({_clock(x.start)})" for x in lay.sfx if p.start <= x.start < p.end]
    return (f'<article id="s{i}" class="{"flagged" if c.problems else ""}" data-chapter="{item.chapter}" '
            f'data-from="{(p.start - start) / FPS:.3f}" data-to="{(p.end - start) / FPS:.3f}">{pic}'
            f'<div class="body"><header><h3>{name}</h3><span>{_clock(p.start)} · {(p.end - p.start) / FPS:.1f} s · '
            f'{escape(how)}</span><button type="button" aria-label="Play {name}">Play</button></header>'
            + "".join(f'<p class="problem">{escape(x)}</p>' for x in c.problems)
            + f'<p class="said">{escape(c.text) or "<em>No words in this scene</em>"}</p>'
            + "".join(f'<p class="fact">{escape(x)}</p>' for x in facts if x) + "</div></article>")


def _page(st, lay, cards, files, general):
    numbered = list(enumerate(cards, 1))
    strip = "".join(f'<a href="#s{i}" tabindex="-1" class="{"flagged" if c.problems else ""}" '
                    f'style="flex-grow:{c.placed.end - c.placed.start}" '
                    f'title="Scene {c.placed.item.scene}: {(c.placed.end - c.placed.start) / FPS:.1f} s"></a>'
                    for i, c in numbered)
    chapters = ""
    for ch in st.chapters:
        music = ", ".join(m.track for m in st.music if ch.n in m.chapters)
        src = quote(f"{PACK}/{files[ch.n].name}")
        chapters += (f'<section><h2>Chapter {ch.n}{": " + escape(ch.title) if ch.title else ""}</h2>'
                     f'<p class="fact">Starts at {_clock(lay.chapter_start[ch.n])}'
                     f'{" · Music: " + escape(music) if music else " · No music"}</p>'
                     f'<audio controls preload="metadata" src="{src}" data-chapter="{ch.n}" '
                     f'aria-label="Chapter {ch.n} voiceover"></audio><div class="grid">'
                     + "".join(_card_html(i, c, lay) for i, c in numbered if c.placed.item.chapter == ch.n)
                     + "</div></section>")
    flagged = sum(bool(c.problems) for c in cards)
    kinds = Counter(c.kind for c in cards)
    summary = " · ".join([_clock(lay.total), f"{len(cards)} scenes"]
                         + [f"{kinds[k]} {k}{'s' if k != 'missing' and kinds[k] > 1 else ''}"
                            for k in ("picture", "video", "missing") if kinds[k]])
    notes = "".join(f'<li>{escape(x)}</li>' for x in general)
    if not notes and not flagged:
        notes = "<li>No problems found. Still look at every picture: this page can't judge what a picture shows.</li>"
    elif flagged:
        notes = f"<li>{flagged} scene(s) flagged below.</li>" + notes
    # the page only needs its own inline script and the voice files, so everything else is refused
    csp = ("default-src 'none'; img-src data:; media-src 'self' file:; style-src 'unsafe-inline'; script-src 'sha256-"
           + base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode() + "'")
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{csp}">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Review: {escape(st.title)}</title><style>{STYLE}</style></head><body><main>'
            f'<h1>{escape(st.title)}</h1><p class="fact">{summary}</p>'
            f'<div class="strip" aria-hidden="true">{strip}</div><ul class="notes">{notes}</ul>'
            f'<label class="filter"><input type="checkbox" id="only"> Show only flagged scenes</label>'
            f'{chapters}</main><script>{SCRIPT}</script></body></html>\n')


STYLE = """
:root{color-scheme:light dark;--bg:#f6f6f4;--card:#fff;--ink:#1c1d20;--soft:#5b5e66;--line:#d9d9d4;--bad:#a3281a;
--bar:#8a93a3;--on:#1f5fbf}
@media(prefers-color-scheme:dark){:root{--bg:#17181b;--card:#212327;--ink:#eeeef0;--soft:#a9adb7;--line:#383b41;
--bad:#ff9384;--bar:#6b7382;--on:#7fb0ff}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,system-ui,sans-serif}
main{max-width:1400px;margin:0 auto;padding:24px 16px 64px}
h1{margin:0;font-size:28px;line-height:1.2}h2{margin:40px 0 0;font-size:21px}h3{margin:0;font-size:16px}
h1,h2,p{overflow-wrap:anywhere}
.fact{margin:4px 0;color:var(--soft);font-size:14px}
.strip{display:flex;gap:2px;height:28px;margin:16px 0}
.strip a{flex-basis:0;min-width:1px;background:var(--bar);border-radius:2px}
.strip a.flagged{background:var(--bad)}.strip a:hover{background:var(--on)}
.notes{margin:0 0 12px;padding-left:20px}.filter{display:inline-block;padding:8px 0}
audio{width:100%;max-width:480px;margin:8px 0 16px;display:block}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:16px}
article{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;scroll-margin:16px}
article.flagged{border-color:var(--bad)}article.playing{outline:3px solid var(--on)}
article img,.empty{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#000}
.empty{display:grid;place-items:center;background:var(--line);color:var(--ink)}
.body{padding:12px}.body header{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px}
.body header span{color:var(--soft);font-size:14px;flex:1;font-variant-numeric:tabular-nums}
button{font:inherit;font-size:14px;min-height:36px;padding:4px 14px;border:1px solid var(--line);border-radius:6px;
background:var(--bg);color:var(--ink);cursor:pointer}
:focus-visible{outline:3px solid var(--on);outline-offset:2px}
.said{margin:8px 0}.problem{margin:8px 0;color:var(--bad);font-weight:600}
body.only article:not(.flagged),body.only section:not(:has(.flagged)){display:none}
"""

SCRIPT = """
const players = [...document.querySelectorAll('audio')];
const cards = [...document.querySelectorAll('article')];
let stopAt = null;
const mark = card => cards.forEach(c => {
  const on = c === card;
  c.classList.toggle('playing', on);
  c.querySelector('button').textContent = on ? 'Stop' : 'Play';
});
cards.forEach(card => card.querySelector('button').addEventListener('click', () => {
  const player = players.find(p => p.dataset.chapter === card.dataset.chapter);
  if (card.classList.contains('playing')) { player.pause(); return; }
  players.forEach(p => p !== player && p.pause());
  stopAt = Number(card.dataset.to);
  player.currentTime = Number(card.dataset.from);
  player.play().catch(() => { card.querySelector('button').textContent = 'No sound file'; });
}));
players.forEach(player => {
  player.addEventListener('play', () => players.forEach(p => p !== player && p.pause()));
  player.addEventListener('timeupdate', () => {
    if (player.paused) return;
    if (stopAt !== null && player.currentTime >= stopAt) { player.pause(); return; }
    mark(cards.find(c => c.dataset.chapter === player.dataset.chapter &&
      player.currentTime >= Number(c.dataset.from) && player.currentTime < Number(c.dataset.to)));
  });
  player.addEventListener('pause', () => { stopAt = null; if (players.every(p => p.paused)) mark(null); });
});
document.getElementById('only').addEventListener('change', e => document.body.classList.toggle('only', e.target.checked));
"""
