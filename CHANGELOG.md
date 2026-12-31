# Changelog

## 0.36.0 - 2026-12-30

### Changed
- A story folder stays tidy: scene videos and AI pictures are written to `Scenes/`, and the description, music credits and thumbnails to
  `YouTube/`. Scenes in the story folder itself still work, so older stories and packs from the editor need no change.

## 0.35.0 - 2026-12-29

### Added
- Ink look: people seen from the side and from behind, a grey crowd that closes around the hero (`gather`), split screens that slide in (`panels`), typed pages
  (`page`), thought clouds with a picture (`thought`), a highlighter (`marker`), dashed routes on maps (`route`) and bright backgrounds (`bright`).

### Changed
- Preset E mixes day and night pictures and asks for these new views.

## 0.34.1 - 2026-12-29

### Fixed
- Preset E shows its own example of a one-word list.

## 0.34.0 - 2026-12-29

### Added
- Preset E, Ink Explainer: how something works, told as a ride with a small guide.
- `ytvc/anim/ink.py`, the ink look for films: black outlines, one curved shadow, handwriting, speech bubbles, Penny the coin, and dark rooms with one
  glowing light. It uses the Patrick Hand font, which comes with ytvc (SIL Open Font License).

## 0.33.3 - 2026-12-29

### Changed
- Preset D is now called Animated Documentary (it was "best of all"); the letter and its rules stay the same.

## 0.33.2 - 2026-12-29

### Changed
- Preset D makes videos of 11 to 12 minutes.

## 0.33.1 - 2026-12-29

### Changed
- Preset D makes videos of at least 11 minutes.

## 0.33.0 - 2026-12-29

### Added
- Preset D, best of all: the fast opening of B, the calm and funny story of A, and one wide, quiet moment of C in every chapter.

## 0.32.0 - 2026-12-29

### Added
- Presets: `preset: A` in `script.md` brings a whole way of making videos: voice, speed, look, music that fits, and rules for writing and drawing.
  A is calm and funny, B fast and punchy, C a big explainer. Your own `voice:` and `speed:` still win.
- `ytvc presets` lists them, `ytvc presets A` explains one.

## 0.31.0 - 2026-12-29

### Added
- `ytvc script`: finds the places in `script.md` where viewers may leave: no hook, nobody to care about, long explaining, no questions to the
  viewer, long sentences, too much story after the big moment.
- `ytvc rough`: the voice over simple sketches that change about every three seconds, as a Premiere timeline, to judge a story before drawing it.
- Marks in `script.md`: `[pause 2.5]`, `[show: ...]`, `[big moment]`, `*key word*`, and `Name: words` in that character's own voice (`voices:`).
- `"pace": "fast"`: `ytvc animate` and `ytvc build` stop when a picture stays over 6 s, or over 4 s on average. `"hold": true` allows one scene,
  `--slow` allows all. Stories without `"pace"` only get the warnings, as before.
- `"cuts"` jump to other angles inside any animated scene.
- `"key_words": true`: the marked words jump on the screen when they are spoken. New texts `key` and `ask` (a question to the viewer with two answers
  and a bar that runs out).
- `ytvc animate` first draws every frame small and names every scene that fails; `--test` does only that. It also notes `at("...")` phrases that
  probably mean a later time.
- `"level": "auto"` for music, and `"caption_fixes"` for words the transcript writes wrong.
- Shared drawings for films: `kit` (speech bubbles, reactions, papers, doors), `office` (Nora and Ugh) and `medieval` (you, Agata, the town).

### Changed
- `ytvc build` listens to its own mix: it turns all levels down together before anything distorts, and warns when the music is too loud or can't be heard.
- `ytvc draft` starts new stories with `"pace": "fast"`, gives long sentences more pictures, and joins sentences shorter than a second.

### Fixed
- Sounds no longer run past the end of the video.
- `ytvc draft` could write two scenes that start in the same pause, which the build refused.

## 0.30.0 - 2026-12-28

### Added
- `actor` for films: people with joints (`person`) who go from pose to pose by themselves (25 poses), walk, run and tiptoe, sit on furniture, hold
  things, tremble, and show ten moods. Thirteen people with the side faces, noses and coats of the cast, and no shadow on their faces.

## 0.29.0 - 2026-12-28

### Added
- `move` for films: a camera that glides without resting and follows the spoken words, own `camera` stops, and whip moves between shots
  (`enter`, `leave`).
- `move.still` keeps gauges in place, and labels stay whole when the camera comes close.
- Schools of fish far away, sparks in the dark, and large flakes close to the camera.

### Changed
- The submarine and the sea animals breathe, drift, rock and react to the key words.
- Blurred shapes near the camera move more than the scene behind them.

## 0.28.0 - 2026-12-28

### Added
- `light` for films: large coloured lights on the background (`wash`), a bright edge and a shadow side on anything (`lit`), dark blurred
  shapes near the camera (`near`: rocks, kelp, leaves, branches) and soft floating lights (`bokeh`).
- The sea floor has hills and small plants far away.

### Changed
- The sea and the plain film backgrounds mix two or three colours, and the light in the water changes with the depth.
- The submarine and the sea animals catch the light of the scene.

## 0.27.0 - 2026-12-28

### Added
- `film` scenes: every shot is a Python function in the story folder, timed with `at("spoken words")`.
- Drawings for films: `beings` (faces for anything, the Sun, the globe, labels), `tiles` (small isometric worlds) and `sea` (the ocean
  from the surface to the deepest trench, a submarine and the animals that live there).
- `ytvc sounds`: 53 soft sound effects of our own for the library. They need no line in the credits.
- `hush` on a music entry: the music nearly stops at a big moment.

### Changed
- Shorts show a film scene whole, over a large dim copy of itself.

### Fixed
- `ytvc listen` tries again without the script as a hint when whisper crashes on a chapter.
- Things in an `idea` can pop in from nothing without stopping the drawing.

## 0.26.0 - 2026-12-28

### Added
- `world`: people and things together in a place, at a table or standing in it, with a moving camera, near and far layers, a blurred
  background, a window, leaves or a car around the picture, and rain.
- In a `world` people act: head in the hands, chin on a hand, holding things, arms up, seen from behind, a thought bubble, and a mood
  that changes on a spoken phrase.
- Three places: `kitchen`, `parking` (an empty car park, `"cars"` parks one) and `station` (an old gas station).
- Three moving things: bills, jar and calculator.
- `"wheel": false` for a `face` in a car: a passenger.

### Changed
- The guide recommends `world` for most scenes and keeps `face` and `idea` for a few strong moments.

### Fixed
- The fringe of the man, the woman and the girl hid one of their eyebrows from the front.

## 0.25.0 - 2026-12-28

### Added
- A place `suburb`: a new house and an old one side by side, with `"cars"` to park a car in front of each.
- Three people, from the side and the front: `neighbor`, `janitor` and `girl`.
- `"shot": "car"` for a `face`: somebody behind the wheel, at night or (with another `tone`) by day.
- `"holds"`: `coffee`, `souppot` or `broom`.
- 25 moving things for `idea` and `split`: five cars, towtruck, souppot, broom, watch, sneakers, oldshoes, jacket, pinnedcoat, tshirt,
  sofa, mansion, pool, elevator, hospital, woodpile, sprout, newspaper, bathtub, washer, stones.

## 0.24.1 - 2026-12-28

### Changed
- The guide no longer recommends the `eyes` close-up for new stories. Older stories that use it still work.

## 0.24.0 - 2026-12-27

### Added
- Five places from long ago: `savanna`, `cave` (a fire burns in it; `"lights": false` puts it out, `"hands": true` shows painted
  hands), `tundra` (the Ice Age), `village` (the first farmers) and `shore` (an empty beach).
- `"wear": "furs"` for everybody, from the side and the front; people in furs sit on a rock.
- Two people: `neanderthal` and `neanderthalwoman`.
- `"holds": "child"` or `"puppy"`: somebody small on the arm.
- 22 moving things for `idea` and `split`: campfire, handprint, mammoth, sloth, puppy, wolf, antelope, lion, footprints, needle,
  spear, raft, bone, bigbone, dna, mothers, mudhouse, furcoat, bowl, wheel, piano, midnight.

### Fixed
- A number of five digits in `pops` no longer touches the picture beside it.

## 0.23.0 - 2026-12-27

### Added
- Three skies for `story` scenes: `dark` (no Sun and no Moon, thousands of stars), `frozen` (the same under snow and ice) and
  `dim` (a weak Sun behind ash).
- `"lights": false`: a power cut in home, bedroom or street.
- Two places: `oldcity` and `valley`. The seabed can be `dark`: hot springs and tube worms, no light from above.
- Two people from history, from the side and the front: `scholar` and `lady`.
- 20 moving things for `idea` and `split`: bigsun, blacksun, orbit, earth, iceworld, jupiter, bee, rooster, sandwich, tomato, soup,
  snowflake, wheat, snowwheat, cablecar, mirrors, volcano, worms, monster, breakfast.

### Fixed
- `ytvc check` failed on a scene shorter than a second.

## 0.22.0 - 2026-12-27

### Added
- Four camera shots for the bold style: `face` (a person looks at the viewer: head and shoulders, only the eyes, in bed from
  above, or a burst of shock), `idea` (one glowing thing on a dark ground), `split` (two or three slanted panels) and `alone`
  (somebody small in a circle of light, with or without eyes in the dark).
- All seven people have a face from the front, with eight moods, blinking, and `tired` 0 to 3.
- 17 moving things for `idea` and `split`: brain, alarm, cells, hourglass, coffee, drink, keys, coat, dolphin, bird, penguin,
  virus, photos, maze, wash, trophy, ball. Every icon works too.
- `face` and `idea` move aside for a number or word in `pops`.

## 0.21.0 - 2026-12-27

### Changed
- `pops` are calmer: a day is a small ribbon at the top, words and names are plain tags, and nothing bounces or moves
  once it is in.

### Removed
- `tired` and the corner position of the day for `pops` (people keep `tired`).

## 0.20.0 - 2026-12-27

### Added
- `pops`: short texts over any bold scene that come in when their words are spoken: a day counter, a number that counts
  up, a word and a name card. `tired` (0 to 3) makes the letters tremble, blur and sag.
- `"view": "close"` for `story` scenes: a close-up of the first person's face.

## 0.19.0 - 2026-12-27

### Added
- Five more places for `story` scenes: bedroom, lab (sleep lab), studio (a radio booth of glass in a big city), ice
  (Antarctica with penguins that nod off) and mind (inside somebody's head).
- `"time": "aurora"` also works in the bedroom and on the ice.

## 0.18.0 - 2026-12-27

### Added
- Three more people for `story` and `person` scenes: teen, host (suit and tie) and scientist (white coat, glasses).
- `tired` (0 to 3) for the people of a `story` scene: heavy eyes, pale skin, messy hair and a hanging head.
- Icons: microphone, clipboard.

## 0.17.0 - 2026-12-27

### Added
- `"time": "aurora"` for `story` scenes outdoors and at home: a night sky with moving curtains of light.
- Icons: train, sun, telegraph, hook, drive.

## 0.16.0 - 2026-12-27

### Added
- `wear` for the people of a `story` scene: another colour for their clothes, so one figure can play several people.

### Fixed
- One-line speech bubbles no longer touch the heading of a `story` scene.

## 0.15.0 - 2026-12-27

### Added
- Bold maps: sea with shallow coasts, countries that rise off the land, solid pins, and lights that keep running along
  a route after it arrives, by day, at sunset or at night (`bg`).
- Bold icons, discs, bars, pies, comparison cards, counters, timelines, headings and title cards with light and depth.

### Changed
- Maps in the bold style start in the sunset look instead of the classic dark one.

## 0.14.0 - 2026-12-27

### Added
- `"style": "bold"`: a second look for every animation, with layered hills, light and shadow. Stories without it
  are drawn exactly as before.
- `story` scenes (bold style): a man, woman, child and elder who walk, talk, sit, point and wave in eight places, by
  day, at sunset and at night, with moods, things in their hands and speech bubbles timed to the voice.

## 0.13.3 - 2026-12-27

### Fixed
- Stopping `ytvc check` while it copied a scene left a cut-off video in `Pack Media` that later runs kept.

## 0.13.2 - 2026-12-27

### Fixed
- The `sad` and `angry` faces had each other's eyebrows.

## 0.13.1 - 2026-12-27

### Fixed
- Words the transcriber invents (a repeated last line, a stray word) no longer reach the captions of a story spoken
  from `script.md`.

## 0.13.0 - 2026-12-27

### Added
- 13 icons: candle, lamp, ship, letter, radio, tv, bell, bed, laptop, robot, hammer, moon, tap.
- `"off": true` on an `icons` item crosses it out; `"carry"` on a `flow` picks what travels along it, or `none`.
- Map routes can bend through unnamed `{"lat", "lon"}` points, e.g. to sail around a continent.

### Changed
- An `icons` scene with one item draws it larger.

### Fixed
- Word times could be up to a second early, so some cuts came before the previous sentence was over. Transcripts now
  use whisper's precise timing. Older stories keep their transcripts; `ytvc listen --force` re-times them.
- The transcriber sometimes left all punctuation out of a chapter.

## 0.12.0 - 2026-12-27

### Added
- Animated maps: a `"map"` scene for `ytvc animate` with countries whose borders draw in and fill, places marked by
  pins, and routes that travel between stops with an optional icon. The map frames its items by itself (also across the
  Pacific), keeps labels apart, follows the voice with `"at"`, has a night look, and fills the tall frame in Shorts.
- Map data from Natural Earth (public domain, today's borders), downloaded once and checked.

## 0.11.0 - 2026-12-27

### Added
- `ytvc review`: writes and opens `Review.html`, an offline page with every scene's picture, sentence, length, labels
  and sounds, a play button for its part of the voiceover, a strip that shows the pacing, and a filter for flagged
  scenes. It flags missing or unreadable pictures, videos that are too short, scenes held too long and the pacing
  warnings, and works before the pictures exist.

## 0.10.0 - 2026-12-27

### Added
- Music ducks: it stays at its `level` under the voice and rises in pauses, between chapters and after the last
  word. `"lift"` on a story.json music entry sets how much (dB, default 6, 0 = flat as before).
- `ytvc build` warns about pacing: scenes held over 10 s, fewer than 3 scenes in the first 15 s, and the same
  picture movement three times in a row.

### Changed
- Every chapter's voiceover plays at the same loudness: -16 LUFS, or the loudest level all chapters can reach with
  peaks at -1 dB. The level is set on the timeline clip; the voice files are not changed. Free-voice stories come
  out about 3-5 dB louder.
- Shorts use the same voice level and ducking as the long video.

## 0.9.0 - 2026-12-15

### Changed
- Shorts are true portrait videos: each scene is one finished 1080x1920 clip with the title and captions burned
  in. Animated scenes are drawn natively for the tall frame, the background filling it (sky above, ground
  below) and the scene the full width with nothing cut off. Pictures and videos sit the full width over a
  blurred copy of themselves (they used to be cropped at the sides).

### Fixed
- Premiere garbled the Short's tall transparent title-and-captions clip into streaks: there is no such clip now.
- Captions ran across sentences ("in Germany in") when the transcript had no punctuation: they now take the
  punctuation of script.md.

## 0.8.1 - 2026-12-15

### Fixed
- Animated scene labels that need more lines than they have room for now get smaller text instead of losing
  their last words ("Keeps the economy moving" showed as "Keeps the economy").

## 0.8.0 - 2026-12-15

### Added
- `ytvc imagine`: free AI pictures made on the Mac with FLUX.1 schnell (Apache-2.0, 4-bit, via mflux) for scenes
  with an `"ai"` prompt in story.json, saved as full-HD `Scene N.jpg`. A story-wide `"ai_style"` is added to every
  prompt; seeds make pictures repeatable and every prompt is logged in `Pack Media/AI pictures.txt`.
- story.json checks `"ai"` entries and refuses a scene with both `"anim"` and `"ai"`.

### Known issues
- Not yet tried with the real model: the 9.6 GB download stalled on this connection, so only the fake-engine
  tests ran. Speed and picture quality are still to be checked.

## 0.7.0 - 2026-12-15

### Added
- `ytvc short`: vertical 1080x1920 Shorts cut from the long video between two phrases (story.json `"shorts"`),
  each as its own Premiere timeline: the scene centred over a blurred copy of itself, the title on top,
  big word-by-word captions with the spoken word in gold, plus the chapter's music and the sound effects in the cut.
- `ytvc thumbnail`: three 1280x720 thumbnail designs (big icon, surprised character, dark glow) with bold
  outlined text and highlighted words, from story.json `"thumbnail"` or the title.

## 0.6.0 - 2026-12-15

### Added
- `ytvc animate`: scenes with an `"anim"` entry in story.json are drawn as flat-vector animations and saved as
  `Scene N.mp4`, each exactly as long as its place on the timeline. Ten scene types (title, icons, flow, compare,
  bars, counter, person, pie, timeline, place), 36 icons and four backgrounds.
- Parts of a scene can appear on a spoken phrase (`"at"`); the rest keep their order and spread out around them.
- `ytvc animate --preview` writes still previews for checking; an existing scene video is never replaced.
- story.json checks every `"anim"` entry and names the scene and the problem (unknown icon, missing value ...).

## 0.5.2 - 2026-12-13

### Fixed
- `ytvc draft` finds each sentence of the script in the voiceover instead of relying on the transcript's
  punctuation, so a chapter the transcriber wrote without any full stops no longer becomes one long scene,
  and numbers spoken as words ("one thousand dollars" heard as "$1,000") still line up.
- A list graphic with a long title keeps a margin from the right edge.

## 0.5.1 - 2026-12-13

### Fixed
- `ytvc voice` no longer replaces a voiceover that earlier timelines use: a changed voice, speed or text is
  saved as the next take (`Chapter 1 - take 2.wav`) and new builds use the newest take.

## 0.5.0 - 2026-12-13

### Changed
- New clean cinematic graphics: white text with a soft shadow and gold accents instead of dark pills and cards.
  A soft blurred glow behind the text keeps it readable on light pictures; stat cards gently darken the picture.
  The number plate keeps its plate look, with the new style for its reveal line.
- `ytvc draft` no longer adds an end screen, and the video ends 4 s after the voice (was 14 s).
  An end screen can still be added with `{"type": "end"}` in story.json.

## 0.4.0 - 2026-12-13

### Added
- `ytvc voice`: speaks `script.md` chapter by chapter with **Kokoro**, a free voice that runs on the Mac
  (commercial use allowed), writes `Chapter N.wav` and transcribes it. Only new or changed chapters are re-made.
- `script.md`: the narration in chapters (`# Chapter 1: Title`) with optional title, voice and speed.
- `ytvc draft`: a first `story.json` with one scene per sentence and a `Shot list.txt` saying what each scene
  must show.
- `ytvc build --placeholders`: a numbered card with the spoken words stands in for each scene that has no
  picture yet, so the timing can be reviewed in Premiere before the pictures exist.

### Fixed
- `ytvc check` no longer stops when the voiceovers were made by `ytvc voice` (already in `Pack Media`).

## 0.3.0 - 2026-12-13

### Added
- Special graphics in the WWI style: `list` (rows appear as the voice names them), `plate` (number plate with a
  second line revealed on its phrase), `end` (end screen with Watch Next box, channel circle and Subscribe button,
  over the last 5–20 s) and a `kicker` line for `stat` cards ("THE ULTIMATUM / 48 HOURS").
- Specials share their own video track (K01, K02 ...), the end screen gets the top track (`GFX 99 - End Screen`).

### Changed
- Graphics render faster: identical held frames are encoded once.

## 0.2.0 - 2026-12-13

### Added
- Music credits take each track's artist from the library's `catalog.json` (or the file's tags), so story.json
  no longer needs an artist and non-Kevin MacLeod tracks are credited correctly; unknown artists are warned about.
- README section on the shared music and sound library.

## 0.1.0 - 2026-12-13

### Added
- `ytvc check`: copies a story pack into `Pack Media/` with clean names, one picture size, Premiere-safe videos,
  skips character sheets/covers and writes a contact sheet.
- `ytvc listen`: whisper word timings and voice pauses per chapter, plus a readable sentence list.
- `ytvc build`: `story.json` → next `<title> vN.xml` with cuts on voice pauses, zooms/pans, date/name/stat
  graphics, music per chapter, sound effects, changes list, credits, captions and YouTube description.
- `ytvc feedback`: newest Claude Updater markers and hand edits as a readable list.
- Design spec and implementation plan in `docs/superpowers/`.
