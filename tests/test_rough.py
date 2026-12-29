"""The rough version (voice and sketches), the shared drawings for films, and the new commands."""
import subprocess
import xml.etree.ElementTree as ET

import pytest

pytest.importorskip("cairo")

import cairo  # noqa: E402

from ytvc import cli, pacing, rough, script, transcript, voice  # noqa: E402
from ytvc.anim import kit, medieval, office  # noqa: E402
from ytvc.errors import PackError  # noqa: E402
from ytvc.transcript import Word  # noqa: E402

TEXT = """---
title: Two Knocks
voices: Agata = bf_emma
---
# Chapter 1: Night
[show: you kneel at the wall]
Two knocks. [pause 2] *Nothing.*

Agata: Are you there, my friend, or are you as dead as all the others are?
"""
SAID = "Two knocks. Nothing. Are you there, my friend, or are you as dead as all the others are?".split()


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "script.md").write_text(TEXT)
    pack = tmp_path / "Pack Media"
    (pack / "Transcript").mkdir(parents=True)
    (pack / "Script").mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=12", "-ar", "48000", "-ac", "2", str(pack / "Chapter 1.wav")], check=True)
    t, words = 0.0, []
    for i, w in enumerate(SAID):
        t += 2.0 if i == 2 else 0
        words.append(Word(w, t, t + .4))
        t += .5
    transcript.save(pack / "Transcript" / "Chapter 1.json", words, [(.9, 3.0)])
    sc = script.parse(tmp_path / "script.md")
    (pack / "Script" / "Chapter 1.txt").write_text(voice._signature(sc.chapters[0], sc))
    return tmp_path


def of(folder):
    return rough.cards(script.parse(folder / "script.md"), {1: 0}, {1: 360}, {1: transcript.load(folder / "Pack Media/Transcript/Chapter 1.json")})


def test_the_sketches_follow_the_voice_without_gaps(folder):
    out = of(folder)
    assert out[0].start == 0 and out[-1].end == 360 and all(a.end == b.start for a, b in zip(out, out[1:]))
    assert " ".join(c.text for c in out if c.text) == " ".join(SAID)
    assert all((c.end - c.start) / 30 <= rough.MOST + 1 for c in out)


def test_a_long_silence_gets_its_own_sketch_and_notes_stay_with_their_line(folder):
    out = of(folder)
    assert [c.text for c in out][:3] == ["Two knocks.", "", "Nothing."]
    assert out[0].show == out[1].show == "you kneel at the wall" and out[2].show == ""
    assert out[1].before == "Two knocks."
    assert out[2].key == "Nothing" and {c.speaker for c in out[3:]} == {"Agata"}


def test_the_command_makes_a_new_timeline_every_time(folder, capsys):
    assert cli.main(["rough", str(folder)]) == 0 and cli.main(["rough", str(folder)]) == 0
    root = ET.parse(folder / "Two Knocks Rough v2.xml").getroot()
    assert root.findtext("sequence/name") == "Two Knocks Rough v2" and (folder / "Two Knocks Rough v1.xml").exists()
    names = [c.findtext("name") for c in root.iter("clipitem")]
    assert names[0] == "Sketch 001" and names[-1] == "Chapter 1"
    assert (folder / "Two Knocks Rough v2.changes.txt").read_text().startswith("- Rough version")
    assert "Done: Two Knocks Rough v2.xml" in capsys.readouterr().out


def test_the_script_command_works_without_a_voice(tmp_path, capsys):
    (tmp_path / "script.md").write_text("# Chapter 1: A\nThe town was big.\n")
    assert cli.main(["script", str(tmp_path)]) == 0
    assert "No hook" in capsys.readouterr().out
    (tmp_path / "script.md").unlink()
    assert cli.main(["script", str(tmp_path)]) == 1


def test_split_cuts_at_commas_and_never_makes_tiny_parts():
    words = [Word(w, i * .5, i * .5 + .5) for i, w in enumerate("you take the blanket, and you open the big old door".split())]
    assert pacing.split(words, 0, len(words), 3) == [0, 4]
    assert pacing.split(words, 0, 3, 3) == [0] and pacing.split(words[:1], 0, 1, 3) == [0]


@pytest.fixture
def c():
    c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 192, 108))
    c.scale(.1, .1)
    return c


@pytest.mark.parametrize("kind", kit.REACTIONS)
def test_reactions_and_bubbles_can_be_drawn_at_every_moment(c, kind):
    for f in range(60):
        kit.react(c, kind, 900, 300, f / 30, .2)
        kit.line(c, f / 30, "Hello?", 900, 300, .2, 1)


def test_an_unknown_reaction_is_named(c):
    with pytest.raises(ValueError, match="sneeze"):
        kit.react(c, "sneeze", 0, 0, 1, 0)


def test_the_shared_people_and_places_can_be_drawn(c):
    for f in range(0, 60, 7):
        t = f / 30
        medieval.room(c, t, "night")
        medieval.street(c, t)
        medieval.harbor(c, t)
        medieval.folk(c, 500, 850, 1, "agata", t, "reach", "worried")
        office.ugh(c, 900, 850, .8, t)


def test_pack_error_is_what_users_see(folder):
    (folder / "Pack Media/Transcript/Chapter 1.json").unlink()
    with pytest.raises(PackError, match="transcript"):
        rough.make(folder)
