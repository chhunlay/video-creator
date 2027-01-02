# Keep watching: design

**Problem.** Story 22 was well drawn and boring. Pictures stayed 8 s on average, the script explained for long stretches, and nobody saw that
before eleven minutes had been drawn. The build warned about pacing, and the warning was ignored.

**Decisions**

1. *Judge the story before drawing.* `ytvc script` looks for signs of boredom in seconds; `ytvc rough` lets a person watch the story with sketches.
   The check only reports: rules can't tell whether a story is good, so it never stops anything.
2. *One file for how it sounds.* Silences, voices and key words are marks in `script.md`, because the writer decides them. An unknown mark is an error:
   the voice would read it aloud. A script without marks gives the same voice signature as before, so old voiceovers stay valid. 
3. *Pacing can stop the build, but only by choice.* `"pace": "fast"` is written into new stories by `ytvc draft`; old stories build as they did.
   A cut to another angle counts as a new picture. The limits (6 s, 4 s on average) come from two popular videos that cut every 2.4 and 3.3 s.
4. *Test small, then render.* Every frame is drawn at a sixth of its size first. A scene that fails at one frame used to show after an hour.
5. *Listen before Premiere does.* The mix is added up with numpy; when it would pass -1 dB, all levels go down by the same amount, so the balance stays.
6. *Shared drawings live in the package* (`kit`, `office`, `medieval`). Finished stories keep their own copies, so they never change by themselves. 
 