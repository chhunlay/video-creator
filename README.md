<div align="center">

# YouTube Video Creator

**Turns a script or a story pack into a voiced, animated or AI-illustrated Premiere Pro timeline, plus Shorts and thumbnails.**

[![Version](https://img.shields.io/github/v/tag/chhunlay/video-creator?label=version&color=blue)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-8.0-007808?logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![pycairo](https://img.shields.io/badge/pycairo-1.29-FFD43B?logo=python&logoColor=white)](https://pycairo.readthedocs.io/)
[![Premiere Pro](https://img.shields.io/badge/Premiere%20Pro-2024-9999FF?logo=adobepremierepro&logoColor=white)](https://www.adobe.com/products/premiere.html)

[Setup](#setup) · [Features](#features) · [Making a video](#making-a-video) · [story.json](#storyjson) · [Animated scenes](#animated-scenes) · [Shorts and thumbnails](#shorts-and-thumbnails) · [AI pictures](#ai-pictures) · [Changelog](CHANGELOG.md)

</div>

## Features

- **Presets**: `preset: A` in `script.md` brings a voice, speed, look and rules in one go; `ytvc presets` lists them ([Presets](#presets)).
- **`ytvc script`**: finds the places in `script.md` where viewers may leave (no hook, nobody to care about, long explaining, no questions).
- **`ytvc rough`**: the voice over simple sketches as a Premiere timeline, to judge the story before anything is drawn.
- **`ytvc voice`**: speaks `script.md` with a free voice that runs on the Mac (Kokoro), with exact silences and a voice for every character,
  and transcribes it.
- **`ytvc draft`**: a first `story.json` (a new picture at least every few seconds) and a `Shot list.txt` for the pictures.
- **`ytvc animate`**: draws the scenes that have an `"anim"` entry as flat-vector animations timed to the voice
  (titles, icon rows, flows, comparisons, bar and pie charts, counters, a talking character, timelines, places, maps).
- **`ytvc imagine`**: free AI pictures made on the Mac (FLUX.1 schnell) for scenes with an `"ai"` prompt.
- **`ytvc check`**: copies the pack into `Pack Media/` with clean names (`Scene 001.jpg`, `Chapter 1.mp3`),
  gives every picture the same size, re-encodes videos so Premiere imports them, skips character sheets and
  covers, and writes a numbered **contact sheet** for the visual check.
- **`ytvc listen`**: whisper word timings + the pauses in each voiceover (`Pack Media/Transcript/`).
- **`ytvc review`**: one page (`Review.html`) with every scene's picture, sentence, length, labels and sounds, a play
  button for its voice, and its problems flagged, to check the story before opening Premiere.
- **`ytvc build`**: from `story.json` writes the next `<title> vN.xml` (never overwrites), with
  - scene cuts snapped to pauses in the voice, slow zooms and pans on every picture,
  - date lines, name cards, stat cards, timed lists, number plates and an optional end screen in a clean cinematic style
    (Inter, white text with a soft shadow, gold accents)
    as transparent QuickTime Animation clips in `GFX vN/`,
  - every chapter's voice at the same loudness, as loud as it can go without clipping,
  - music per chapter with fades, kept low under the voice and rising in the pauses, sound effects on their words,
  - a mix that is checked: nothing distorts, and the music can be heard under the voice,
  - a stop on slow scenes for stories with `"pace": "fast"`,
  - pacing warnings: scenes held over 10 s, fewer than 3 scenes in the first 15 s, the same movement 3 times in a row,
  - `vN.changes.txt`, captions (`Captions/<title> vN.srt`), and in `YouTube/` the music credits and a description
    with chapter timestamps,
  - with `--placeholders`, numbered cards for scenes that have no picture yet.
- **`ytvc short`**: vertical 1080x1920 Shorts cut from the long video by phrase, as their own timelines
  (animations drawn for the tall frame, a title on top and word-by-word captions burned in).
- **`ytvc thumbnail`**: three 1280x720 thumbnail designs to choose from.
- **`ytvc sounds`**: writes 53 soft sound effects of our own (free to use, no credit needed) into the library's `SFX/`; files that
  are already there are kept.
- **`ytvc feedback`**: the newest markers / hand edits sent from the Claude Updater panel, as a short list.

Tested by rebuilding *The Wrong Turn That Started WWI*: all 83 cuts within 0.3 s of the hand-finished v2, in 10 s.

## Setup

```bash
brew install ffmpeg whisper-cpp
python3 -m venv .venv && .venv/bin/pip install -e '.[dev,voice,anim,ai]'
.venv/bin/pytest            # 998 tests
```

The Inter font downloads into `fonts/` on the first build, the Kokoro voice model (~340 MB) into
`~/Library/Application Support/ytvc/kokoro/` on the first `ytvc voice`. The whisper model is read from
`~/Library/Application Support/ClaudeUpdater/models/ggml-large-v3-turbo.bin` (`--model` to change).
Shared music and sound effects live in `~/Documents/Youtube/Library/` (`--library` to change):

```
Library/
  Music/         Kevin MacLeod tracks (+ Forest Lullabye by Asher Fulero)
  SFX/           sound effects and ambiences (story.json "sfx" names = file names)
  Meme SFX/      meme sounds for trip edits (not licensable by a credit)
  catalog.json   per track: artist, feel, notes (e.g. "rejected as not chill")
```

The tracks a video uses are copied into its `Pack Media/`. A music track's artist for the credits comes from
story.json, else `catalog.json`, else the file's own tags; an unknown artist is reported as a warning.

## Making a video

### From a script (free voice)

1. Claude writes `<folder>/script.md`:

   ```markdown
   ---
   title: The Churning of the Ocean of Milk
   voice: bm_george      # also bm_fable, am_michael, am_fenrir, af_heart, bf_emma
   speed: 0.95
   ---
   # Chapter 1: The Gods Grow Weak
   Long ago, the gods had grown weak. ...

   Next paragraph (a short pause is left between paragraphs) ...
   ```
   Marks in the text (never spoken; see [Script marks](#script-marks)) add silences, voices and key words.
2. `ytvc script "<folder>"`, then `ytvc rough "<folder>"`: watch `<title> Rough vN` in Premiere once without stopping. Where it is boring, change
   the script and make it again. Only go on when the story works.
3. `ytvc voice "<folder>"` (already done by `ytvc rough`): the chapter voiceovers and their transcripts (about 15 s for a minute of speech).
   Write years as words ("eighteen twenty five"): the voice reads "1825." as a plain number.
   Changing the voice, speed or text later makes a new take (`Chapter 1 - take 2.wav`); old takes stay untouched.
4. `ytvc draft "<folder>"`: `story.json` + `Shot list.txt`; Claude adds labels, sounds and music.
5. Animated video: Claude gives scenes an `"anim"` entry ([Animated scenes](#animated-scenes)), checks
   `ytvc animate --preview` (stills in `Pack Media/Animation previews/`), then `ytvc animate` writes `Scenes/Scene N.mp4`.
6. AI pictures: Claude gives scenes an `"ai"` prompt ([AI pictures](#ai-pictures)), then `ytvc imagine "<folder>"`.
   Own pictures: `ytvc build --placeholders "<folder>"` reviews the timing before they exist; save them as
   `Scene 1.jpg` ... in the folder.
7. `ytvc check "<folder>"`, `ytvc review "<folder>"` ([Review page](#review-page)), then `ytvc build "<folder>"`.
8. Optional: `ytvc short "<folder>"` and `ytvc thumbnail "<folder>"` ([Shorts and thumbnails](#shorts-and-thumbnails)).

### Presets

A preset is a whole way of making videos behind one letter. Put `preset: A` at the top of `script.md`:

```markdown
---
title: The Boy Who Did the Math
preset: A
---
```

| Preset | For | Voice | Pictures |
|---|---|---|---|
| **A - Calm and funny** | a true story about one person, 5-8 minutes | `am_michael` 0.9 | about every 4 s |
| **B - Fast and punchy** | a trick, a crime or a crazy fact, up to 4 minutes | `am_fenrir` 1.2 | about every 2 s |
| **C - Big explainer** | one big question, 10-15 minutes | `am_michael` 0.95 | long shots that change inside |
| **D - Animated Documentary** | a true story with the best of A, B and C: fast opening, calm story, one wide moment a chapter, 11-12 minutes | `am_michael` 0.93, opening 1.2 | 2 s, then 4 s, wide shots 8-12 s |
| **E - Ink Explainer** | how something works, told as a ride with a small guide, 8-12 minutes | `am_michael` 0.92 | about every 3 s, ink outlines, day and night, split screens |

- The preset sets the voice and speed, and `ytvc draft` writes its look into `story.json`. Your own `voice:` or `speed:` in `script.md` wins.
- `ytvc presets` lists them; `ytvc presets A` shows the writing and picture rules, the music that fits and the example video. Claude reads
  these before writing the script: the rules are advice, only the settings are applied by the tool.
- A new preset is a new file such as `ytvc/presets/F.json` with the same keys as `A.json`, plus its letter in `tests/test_presets.py`.

### Script marks

```markdown
---
title: Two Knocks
voice: am_michael
voices: Agata = bf_emma 0.95, Doctor = bm_george
---
# Chapter 1: Night
[show: you knock and wait]
Tonight, you knock. [pause 2.5] *Nothing.*

Agata: I'm still here.

[big moment]
And you open the door. What would *you* do?
```

| Mark | What it does |
|---|---|
| `[pause 2.5]` | exactly this much silence, up to 20 s |
| `Agata: words` | said by the voice given to that name in `voices` (the number is its speed) |
| `[show: ...]` | what the picture shows, written on the sketches of `ytvc rough` until the next line |
| `*word*` | a key word: with `"key_words": true` it jumps on the screen when it is spoken |
| `[big moment]` | goes before the line everything leads to, so `ytvc script` can judge the ending |

`ytvc script` finds signs of boredom, not boredom itself: a script without warnings can still be dull. The rough version is the real test.

### From a story pack (your own voiceovers)

1. Save the pack in a story folder, e.g. `~/Documents/Youtube/05. <Story>/`.
2. `ytvc check "<folder>"`: Claude looks at `Pack Media/Contact sheet.jpg` for bad pictures.
3. `ytvc listen "<folder>"`: Claude reads `Pack Media/Transcript/Chapter N.txt`.
4. Claude writes `<folder>/story.json`; check it with `ytvc review "<folder>"`, then `ytvc build "<folder>"`.
5. In Premiere: *Window → Extensions → Claude Updater*, choose the story folder, tick the new version, **Load latest**.
6. Feedback: add markers, click **Send feedback**, then `ytvc feedback "<folder>"`; Claude edits `story.json`,
   writes the `changes` list and builds again (v2, v3 ...).

## Review page

`ytvc review "<folder>"` writes `Review.html` in the story folder and opens it (`--no-open` only writes it). It works
offline and each run replaces it; it never touches a timeline.

- The strip at the top shows every scene as wide as it is long; click one to jump to it.
- **Play** on a scene plays only that scene's voice. The page plays the voiceovers from `Pack Media/`, so keep it in
  the story folder.
- Flagged: missing or unreadable pictures, videos shorter than their place, scenes held over 10 s, plus the pacing
  warnings of `ytvc build`. A missing picture doesn't stop the page, so it also works before the pictures exist.

## story.json

```json
{
  "title": "The Wrong Turn That Started WWI",
  "chapters": [{"n": 1, "title": "One Wrong Turn"}],
  "chapter_gap": 1.0,
  "end_hold": 14,
  "scenes": [
    {"scene": 1, "chapter": 1, "from": "start"},
    {"scene": 2, "chapter": 1, "from": "a driver in a strange", "motion": "pan_right"}
  ],
  "labels": [
    {"type": "date", "text": "SARAJEVO · 28 JUNE 1914", "chapter": 1, "at": "On a sunny Sunday", "dur": 4},
    {"type": "name", "text": "Gavrilo Princip", "sub": "A 19-year-old student", "chapter": 3, "at": "Princip was", "dur": 4},
    {"type": "stat", "text": "≈ 9,000,000", "sub": "SOLDIERS KILLED", "chapter": 5, "at": "nine million", "dur": 4},
    {"type": "stat", "kicker": "The Ultimatum", "text": "48 HOURS", "sub": "To accept every demand",
     "chapter": 4, "at": "Serbia had 48 hours", "dur": 4},
    {"type": "list", "text": "Declarations of War", "chapter": 4, "at": "exactly one month after", "dur": 35.5,
     "items": [{"date": "28 JUL", "text": "Austria-Hungary → Serbia", "at": "declared war on Serbia"},
               {"date": "1 AUG", "text": "Germany → Russia", "at": "Germany declared war on Russia"}]},
    {"type": "plate", "text": "A III 118", "chapter": 5, "at": "It read", "dur": 9.8,
     "reveal": "ARMISTICE · 11 · 11 · 18", "reveal_sub": "The day the war would end",
     "reveal_at": "Some read it as Armistice"},
    {"type": "end", "dur": 12}
  ],
  "sfx": [{"name": "Brake Squeal", "chapter": 1, "at": "He braked", "level": 0.45, "dur": 2.7}],
  "music": [{"track": "Lightless Dawn", "chapters": [1], "level": 0.08}],
  "changes": ["First cut: 83 scenes synced to the 5 voiceovers"]
}
```

- `from` / `at` are words from the voiceover (case and punctuation don't matter). A scene's phrase is searched
  after the previous scene's; a label's or sound's phrase must appear once in its chapter, or add `"nth": 2`.
- Graphics: `date` (top-left line), `name` (bottom-left name with a gold line), `stat` (centre card, optional `kicker` line above),
  `list` (right-side card whose rows appear on their own phrase, or `"delay"` seconds after the card),
  `plate` (number plate whose `reveal` line appears on `reveal_at`), `end` (optional end screen, not added by `ytvc draft`, over the last `dur`
  seconds, 5–20 s, default 12; optional `text` and `sub` replace "THANKS FOR WATCHING" / "WATCH NEXT").
  Place the YouTube end-screen video and subscribe elements over its box and circle in YouTube Studio.
- Music `level` is its level under the voice (1.0 = the file's own level). `lift` is how many dB louder it gets in
  pauses of 0.6 s or more, between chapters and after the last word: 0–12, default 6, 0 keeps it flat.
- `offset` (seconds) nudges a label or sound; `motion` is `zoom_in`, `zoom_out`, `pan_left`, `pan_right` or `still`.
- Reuse a picture as a stand-in by listing its scene number again.

- `"pace": "fast"` stops `ytvc animate` and `ytvc build` when a picture stays over 6 s, or over 4 s on average (aim for 3). Split the scene, give it
  `"cuts"`, or allow it with `"hold": true` on the scene; `--slow` allows everything once.
- `"key_words": true` (bold style) shows the script's `*key words*` on animated scenes that have no `"pops"` of their own.
- Music `"level": "auto"` measures the part of the track that plays and puts it 14 dB under the voice.
- `"caption_fixes": {"Biccaxio": "Boccaccio"}` corrects the captions.
- `hush` on a music entry lets the music nearly stop at a big moment:
  `"hush": [{"chapter": 1, "at": "the lights go out", "dur": 5}]` (`dur` in seconds; `nth` as above).

## Animated scenes

Any animated scene can jump to other angles, and be tested before it is rendered:

```json
{"type": "alone", "who": "man", "cuts": [["nobody opens", 2.2, 960, 420], [4.5, 1.4, 500, 600]]}
```

- A cut is `[words or seconds, zoom 1-4, x, y]`: from there on the picture looks at x, y. Each one counts as a new picture for `"pace"`.
- `ytvc animate` first draws every frame small, so a mistake shows before the rendering starts; `--test` stops after that.
- Two texts for `"pops"` (bold style) talk to the viewer: `{"kind": "key", "text": "Nothing", "at": "nothing", "move": "slam"}` (also `drop`, `shake`,
  `whisper`) and `{"kind": "ask", "text": "What would you do?", "options": ["Stay inside", "Open the door"]}`, with a bar that runs out in 4 s.

Add `"anim"` to a scene in story.json and `ytvc animate "<folder>"` renders it to `Scenes/Scene N.mp4` (1920x1080, 30 fps),
exactly as long as the scene's slot. A scene that already has a file is skipped, never replaced
(give the scene a new number to redo it). `--preview` writes stills instead, `--only 4 7` limits the scenes.

```json
{"scene": 4, "chapter": 1, "from": "Your money goes from",
 "anim": {"type": "flow", "items": [{"icon": "person", "label": "You", "at": "from you"},
                                    {"icon": "bank", "label": "The bank", "at": "to the bank"},
                                    {"icon": "house", "label": "A home buyer"}]}}
```

| type | needs | also takes |
|---|---|---|
| `title` | `text` | `sub` |
| `icons` | `items` (1–5): `icon`, `label`, `"off": true` crosses it out ("no phone") | `title` |
| `flow` | `items` (2–5): `icon`, `label`; arrows grow between them, then a coin travels along | `title`, `carry` (another icon instead of the coin, or `none`) |
| `compare` | `left`, `right`: `label`, `icon`, `value` (the right side appears second, with "VS") | `title` |
| `bars` | `items` (1–6): `label`, `value` (number), `color` | `title`, `prefix`, `suffix` |
| `counter` | `value` (counts up) | `from`, `prefix`, `suffix`, `label`, `icon`, `decimals` |
| `person` | – (a character; `say` puts text in a speech bubble, `icon` alone a thought bubble) | `say`, `mood`, `icon`, `title` |
| `pie` | `items` (2–6): `label`, `value`, `color` | `title` |
| `timeline` | `items` (2–6): `date`, `label`, `icon` | `title` |
| `place` | `icon` (shown big, people walk past) | `title` |
| `map` | `items` (1–8): countries, places and routes ([Maps](#maps)) | `title`, `focus` |

- Every type takes `bg`: `sky`, `plain`, `city` or `night` (defaults: title/person `sky`, place `city`, others `plain`).
- An item's `at` makes it appear when that phrase is spoken in the scene; items without `at` keep their order and
  are spread out around the timed ones. `person` takes `at` for its bubble.
- `mood`: happy, sad, think, surprised, angry. `color`: blue, red, green, yellow, purple, orange, navy, grey.
- Icons: coin, cash, bank, house, car, shop, card, phone, person, people, chart_up, chart_down, clock, piggy, gold,
  shield, lock, question, idea, globe, factory, briefcase, school, heart, warning, check, cross, cart, gift, plane,
  document, calendar, percent, fire, tree, star, candle, lamp, ship, letter, radio, tv, bell, bed, laptop, robot,
  hammer, moon, tap, train, sun, telegraph, hook, drive, microphone, clipboard.

### Bold style

`"style": "bold"` at the top of story.json (next to `title`) draws every animation with rich colours, layered moving
hills, light and shadow. Without it a story keeps the classic look. It also adds people who act out a scene:

```json
{"type": "story", "place": "home", "time": "night", "cast": [
  {"who": "man", "do": "talk", "mood": "surprised", "say": "Who is that?", "at": "at the door"},
  {"who": "elder", "do": "walk", "holds": "radio"}]}
```

- `place`: home, street, shop, office, countryside, ocean (a pier), seabed (with the internet cable), space, bedroom, lab, studio (a glass
  radio booth), ice (penguins), mind (inside a head),
  oldcity (domes behind a wall), valley (a Norwegian town; by day mirrors on the mountain light its square),
  savanna, cave (with a fire), tundra (the Ice Age, with mammoths), village (the first farmers), shore (an empty beach), suburb (a new house
  and an old one; `"cars": ["red", "green"]` parks a car in front of each: red, green, yellow, blue, white or null), kitchen, parking
  (an empty car park; the first of `"cars"` stands in it), station (an old gas station).
  `time`: day, sunset (default) or night; home, bedroom, street, countryside, ocean,
  ice, oldcity and valley also have `aurora`, `dark` (no Sun and no Moon), `frozen` (the same under snow and ice) and `dim`
  (a weak Sun behind ash); seabed has `dark` too (hot springs and tube worms).
- `"lights": false` in home, bedroom or street is a power cut, and in a cave the fire is out. `"hands": true` in a cave shows
  the painted hands on its wall. `title` is optional.
- `cast`: up to 3 people, left to right. `who`: man, woman, child, elder, teen, host (suit and
  tie), scientist, scholar (a robe, long ago), lady (a dress of 1816), neanderthal, neanderthalwoman, neighbor (knitted hat, old jacket), janitor, girl. `do`: stand, walk, talk, sit, point, wave.
  `mood` as below, `holds` any icon, `coffee`, `souppot`, `broom`, or `child` or `puppy` on the arm, `say` a speech bubble (`at`: the phrase that brings it up), `face`: left or right,
  `wear` another colour for the clothes (as item colours: blue, red, green …) or `furs` (skins of the Ice Age), so one figure can play several people,
  `tired` 0 to 3: heavy eyes, pale skin, messy hair (3 is worst).
- When everybody walks the same way outdoors the camera follows them; otherwise a walker comes in and stops.
- The `person` type takes `who` too.
- `"view": "close"` shows the face of the first person in `cast` (no walking and no speech bubble).
- `pops`: 1-3 short texts over any bold scene, one at a time, each `at` the phrase that brings it in:

  ```json
  "pops": [{"kind": "day", "text": "Day 3", "sub": "72 hours awake", "at": "day three"},
           {"kind": "number", "value": 60, "suffix": "%", "sub": "stronger", "at": "60%"},
           {"kind": "word", "text": "Microsleep", "side": "left", "at": "micro-sleep"},
           {"kind": "name", "text": "Randy Gardner", "sub": "17, San Diego, 1963", "at": "Randy Gardner"}]
  ```

  A day is a ribbon at the top (so not together with `title`), a word a tag, a name a tag at the bottom left. `side` (number
  and word): left, right or center. `at` must be spelled as in `Pack Media/Transcript`.
- Icons, charts, cards and titles get light and depth. On maps, countries rise off the land and lights run along the
  routes; `bg` picks the time: `sky` day, `plain` sunset (default), `night` night.

### Shots

Bold style only. Build most scenes as a `world`: people and things together in a place. A `face` or an `idea` on its empty ground is
for a few strong moments (aim for under 1 in 10 and 1 in 8 scenes): used again and again they look the same.
The `eyes` shot (the eyes fill the screen) is kept for older stories; leave it out of new ones.

```json
{"type": "world", "view": "table", "place": "kitchen", "time": "night",
 "cast": [{"who": "man", "x": 35, "do": "cheeks", "mood": "sad", "then": "happy", "at": "laughs"}], "things": [{"thing": "bills", "x": 70}]}
{"type": "world", "place": "suburb", "time": "day", "cars": ["red", "green"], "frame": "window", "cast": [{"who": "woman", "back": true, "x": 30}]}
{"type": "face", "who": "man", "mood": "worried", "tired": 2, "shot": "bust"}
{"type": "idea", "thing": "hourglass", "label": "The sand keeps falling", "tone": "blue"}
{"type": "split", "items": [{"thing": "coffee", "label": "Coffee"}, {"who": "man", "mood": "angry", "label": "Anger", "at": "angry"}]}
{"type": "alone", "who": "man", "tired": 3, "eyes": true}
```

| type | needs | also takes |
|---|---|---|
| `world` | `place` (as in `story`) | `time`, `view`, `move`, `zoom`, `focus`, `frame`, `rain`, `lights`, `cars`, `things`, `cast`, `title`: see below |
| `face` | `who` (looks at the viewer) | `shot`: bust (default), eyes, bed (from above), burst (shock), car (behind the wheel: at night, or by day with another `tone`; `"wheel": false` for a passenger); `mood`, `tired`, `look` and `side` (left or right), `wear`, `tone`, `clock` ("3:47", in bed), `title` |
| `idea` | `thing`: one glowing thing on a dark ground | `label`, `tone`, `title` |
| `split` | `items` (2-3): a `thing` or a `who` (with `mood`, `tired`, `wear`), `label`, `tone`, `at` | `title` |
| `alone` | `who`: somebody small in a circle of light | `eyes` (`true`: eyes in the dark), `mood`, `tired`, `do`, `holds`, `wear`, `title` |

- A `world` is filmed by a camera with near and far layers:
  - `view`: `wide` (default) stands people in the place; `table` seats them at a table, from the front, with the place out of focus.
  - `move`: push (default), pull, left, right or still. `zoom` (1 to 3) and `focus` ([across, down] in %) go closer to a part.
  - `frame`: something close to the camera: `window` (we look out of it), `leaves`, `car` (we sit in it). `rain`: true.
  - `things` (up to 6): `thing`, `x` (0-100 across), `size` (default 130), `at` (pops up on that phrase), `y` (0-100: floats there; without
    it, it stands on the table or the ground).
  - `cast` (up to 4): `who`, `x`, `size` (%), `mood`, `tired`, `wear`, `holds`, `thinks` (a thing in a thought bubble), `back` (true: close to
    the camera, seen from behind), `then` with `at` (another mood from that phrase on). At a table `do` is rest, cheeks (head in the hands),
    chin, hold (`holds` in both hands) or up (hurray), and `look` is left, right or down. In a wide view `do` is as in `story` and `turn`
    is left or right.
  - With `pops` on the right, keep people and things on the left (`x` under 50).
- `mood` in `face` and `split` can also be calm, worried or asleep. `tone` is the colour of the ground (as item colours).
- `thing`: any icon, or brain, alarm, cells, hourglass, coffee, drink, keys, coat, dolphin, bird, penguin, virus, photos, maze, wash, trophy, ball,
  bigsun, blacksun, orbit (the Earth's string is cut), earth, iceworld, jupiter, bee, rooster, sandwich, tomato, soup, snowflake, wheat,
  snowwheat, cablecar, mirrors, volcano, worms, monster, breakfast, campfire, handprint, mammoth, sloth, puppy, wolf, antelope, lion,
  footprints, needle, spear, raft, bone (tiny, next to a finger), bigbone, dna, mothers (a line of them), mudhouse, furcoat, bowl,
  wheel, piano, midnight, redcar, greencar, yellowcar, bluecar, whitecar, towtruck, souppot, broom, watch, sneakers, oldshoes,
  jacket, pinnedcoat, tshirt, sofa, mansion, pool, elevator, hospital, woodpile, sprout, newspaper, bathtub, washer, stones, bills, jar (fills with coins),
  calculator.
- With a number or word in `pops`, `face` and `idea` move aside to make room for it (only `eyes` always fill the frame).

### Films

Bold style only. For a film with its own drawings, write each shot as a Python function in the story folder and name it in the scene:

```json
{"scene": 1, "chapter": 1, "from": "start", "anim": {"type": "film", "file": "Animation/part1.py", "shot": "sinking"}}
```

```python
from ytvc.anim import beings as b, sea

def sinking(c, t, dur, at):
    """Our submarine goes down, and a fish says hello."""
    sea.sea(c, t, depth=200 + 40 * t)
    sea.sub(c, 960, 540, 1.0, t, "worried" if t < at("a small fish") else "happy")
    sea.fish(c, 1400, 500, b.pop(t, at("a small fish")), t, "orange", left=True)
```

- `c` is a pycairo context of 1920x1080, `t` the seconds since the scene began and `dur` its length. `at("words")` is when those words
  are spoken, in seconds from the start of the scene (`at("words", 2)`: the second time in the chapter); words that are not spoken stop the build
  with a clear message. `at.start` is where the scene starts in the film.
- Ready to draw with: `beings` (faces, the Sun, the globe, labels, easing), `tiles` (small isometric worlds, houses, trees) and `sea`
  (the ocean at any depth, a submarine, fish, a whale, an anglerfish, amphipods, tube worms, a diver, the Titanic and more).
- `light` gives depth: `light.near(c, t, "rocks")` puts dark blurred shapes at the corners (also `kelp`, `leaves`, `branches`),
  `light.bokeh(c, t)` lets soft lights float in front, `light.wash(c, (x, y, radius, colour, strength))` colours the background, and
  `light.lit(c, draw)` gives what `draw(c)` paints a bright edge and a shadow side. The sea, its animals and `beings.ground` use it by themselves.
- `from ytvc.anim.kit import *` brings the shared helpers: `line(c, t, "Hello?", x, y, start)` is a speech bubble that comes and goes, `react(c, "shock", x, y, t, start)`
  a comic sign over a head (`sweat`, `question`, `idea`, `angry`, `love`, `dots`). `office` (Nora and Ugh) and `medieval` (you, Agata, the rooms, the
  harbour, the flea) add people and places.
- `from ytvc.anim.ink import *` brings all of that plus the ink look of preset E: `someone(...)` and `penny(...)` are the characters, `talks(...)` a bubble,
  `writes(...)` a line that writes itself, and `dark(c, ((x, y, radius, strength, colour),))` makes night with lights that glow.
  `someone(..., view="left")` turns a person (`right`, `back`), `gather(...)` lets a grey crowd close around the hero, `panels(...)` is a split screen
  that slides in, `page(...)` types lines on an empty page, `thought(...)` is a cloud with a picture, `marker(...)` a highlighter, `route(...)` a dashed
  line on a map and `bright(...)` a flat daytime background.
- The camera moves by itself: it glides without resting and turns to a new place when the words in the shot's own `at("...")` are spoken.
  Lead it yourself with `"camera": [[null, 1.4, 500, 600], ["so heavy", 1.1, 960, 540]]` (from these words on: zoom 1-6, looking at x, y), or stop it with
  `"camera": false`. `"enter"` and `"leave"` (`down`, `up`, `right`, `left`) whip from one shot into the next; give both shots the same way.
- `with move.still(c):` keeps a gauge or counter in its place on the screen, and labels move aside by themselves so the camera never cuts them.
  The sea animals breathe, drift and react to the words; `move.body(c, x, y, t)` does the same for whatever you draw next.
- The file must be inside the story folder. It is a program and runs with your rights: only animate story folders you trust.

### Maps

```json
{"type": "map", "title": "June 1914", "items": [
  {"country": ["Austria", "Hungary"], "label": "Austria-Hungary", "color": "red", "at": "the empire"},
  {"country": "Serbia", "at": "Serbia"},
  {"route": ["Vienna", "Sarajevo"], "icon": "car", "at": "travelled"},
  {"place": "Sarajevo", "at": "Sarajevo"}]}
```

- Each item is one of:
  - `country`: its border draws in, then it fills. A list of countries shows as one, with one label.
  - `place`: a pin drops on a city or country.
  - `route`: a line travels through 2–8 stops, with an optional `icon` riding along.
- The map frames all items by itself; `"focus": ["Portugal", "Turkey"]` frames something else. `"bg": "night"` is a dark map.
- Names are the everyday English ones; a wrong name is refused with a suggestion. When several cities share a name the
  biggest is used, or say which: `"Birmingham, Alabama"`. For old or small places give coordinates, also as a route
  stop: `{"place": "Constantinople", "lat": 41.0, "lon": 28.9}`.
- A route stop with only `lat` and `lon` has no dot or label: it bends the route, e.g. to sail around Africa.
- **Borders are today's**, drawn as they are controlled in practice, which can differ from a country's own claims.
  There are no historical borders: a list of modern countries only approximates an old empire.
- The data is [Natural Earth](https://www.naturalearthdata.com/) (public domain, no credit needed), 8 MB downloaded
  once into `~/Library/Application Support/ytvc/maps/`.

## Shorts and thumbnails

```json
"shorts": [{"title": "How banks make money in 15 seconds", "chapter": 1,
            "from": "Your money goes from", "to": "billions every year"}],
"thumbnail": {"text": "Banks use your money", "highlight": "your money", "icon": "bank", "mood": "surprised"}
```

- `ytvc short "<folder>"` builds every Short (`--only 2` for one) as `<title> Short N vK.xml`, 1080x1920, 30 fps:
  the voice from the first word of `from` to the last word of `to` (cut on the pause before), the same scenes,
  the chapter's music (`"music": false` to leave it out) and the sound effects inside the cut. Each scene is one
  finished portrait clip with `title` and captions (the spoken word in gold) burned in: animated scenes are drawn
  natively for the tall frame (sky above, ground below); pictures and videos sit the full width over a blurred
  copy of themselves. Captions break at the punctuation of `script.md` when the story has one.
  Its files go in `Shorts/<title> Short N vK/`; a description with `#Shorts` and credits is written in `YouTube/`.
  A Short can be up to 180 s (a warning above 60 s); every scene in it needs its picture or animation.
- `ytvc thumbnail "<folder>"` writes `YouTube/Thumbnails/<title> thumbnail vN A/B/C.jpg`: A big icon on a blue burst,
  B the surprised character with an arrow to the icon, C a glowing icon on dark. `text` defaults to the title,
  `highlight` (yellow words) to its last word, `icon` to the first icon of the animations, `mood` to surprised.
  Each run makes a new set N, earlier sets stay.

## AI pictures

```json
"ai_style": "cinematic digital painting, warm light, rich detail, no text",
"scenes": [
  {"scene": 3, "chapter": 1, "from": "In 1650", "ai": "a goldsmith in a candle-lit London shop handing a paper receipt to a merchant"},
  {"scene": 4, "chapter": 1, "from": "Soon the receipts", "ai": {"prompt": "merchants trading paper notes in a busy market", "seed": 7}}
]
```

- `ytvc imagine "<folder>"` (`--only 3 4`) makes `Scenes/Scene N.jpg` (1920x1080) for every scene with `"ai"`, on this Mac,
  free: [FLUX.1 schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) (Apache-2.0, fine for YouTube),
  4-bit copy, 9.6 GB downloaded once into `~/.cache/huggingface` (a stopped download resumes:
  `.venv/bin/hf download dhairyashil/FLUX.1-schnell-mflux-4bit`).
- `ai_style` is added to every prompt (default: cinematic digital painting, no text). The seed defaults to the
  scene number; the same prompt and seed give the same picture. Every picture is noted with its seed and prompt in
  `Pack Media/AI pictures.txt`.
- A scene that already has a file is skipped, never replaced; give the scene a new number to redo it.
  A scene takes `"anim"` or `"ai"`, not both. `ytvc build` moves the pictures with slow zooms and pans.
- Describe a recurring person the same way in every prompt (age, hair, clothes); AI pictures can't keep a face
  exactly the same from scene to scene.

## Project layout

```
ytvc/pack.py        check: names, sizes, videos, contact sheet
ytvc/transcript.py  listen: whisper words + silencedetect pauses
ytvc/story.py       story.json loader
ytvc/timeline.py    phrases -> frames, cuts on pauses
ytvc/gfx.py         date / name / stat / list / plate / end graphics (qtrle argb)
ytvc/audio.py       voice loudness, music beds that duck, sound lanes, picture motion
ytvc/pacing.py      pacing rules, cuts inside scenes, key words
ytvc/script.py      script.md and its marks
ytvc/presets/       the presets, one JSON file each
ytvc/attention.py   script: where viewers may leave
ytvc/rough.py       rough: voice and sketches
ytvc/mix.py         listens to the finished mix
ytvc/xmeml.py       FCP7 XML writer
ytvc/outputs.py     changes, captions, description, credits, version number
ytvc/feedback.py    Claude Updater panel feedback
ytvc/build.py       build command
ytvc/review.py      Review.html, the page to check before Premiere
ytvc/anim/          animate: spec checks, drawing kit, icons, scene types, maps, renderer; thumb.py thumbnails;
                    film.py own shots, with beings.py, actor.py, tiles.py, sea.py, light.py and move.py to draw them;
                    kit.py, office.py, medieval.py shared people, places and helpers; ink.py the ink look of preset E
ytvc/sounds.py      our own soft sound effects
ytvc/short.py       vertical Shorts cut from the long video
ytvc/imagine.py     AI pictures (FLUX.1 schnell via mflux)
docs/superpowers/   design spec and implementation plan
```
