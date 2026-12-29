"""Presets: a letter in script.md that brings a whole way of making videos."""
import json
import wave

import pytest

from ytvc import cli, draft, presets, script, story
from ytvc.errors import PackError

TEXT = "---\ntitle: Test\n{}---\n# Chapter 1: One\nHello there. This is a story.\n"


def write(folder, front):
    (folder / "script.md").write_text(TEXT.format(front))
    return folder / "script.md"


def test_every_preset_is_complete_and_usable(tmp_path):
    found = presets.every()
    assert [p.letter for p in found] == ["A", "B", "C", "D", "E"]
    for p in found:
        assert p.name and p.about and p.example and p.writing and p.pictures and p.music
        assert .5 <= p.speed <= 2 and p.voice[2] == "_"
        assert not {"title", "scenes", "chapters"} & set(p.story)
        f = tmp_path / f"{p.letter}.json"
        f.write_text(json.dumps({"title": "T", "chapters": [], "scenes": [], **p.story}))
        assert story.load(f).style == p.story["style"]


def test_no_preset_uses_the_track_the_user_never_wants():
    assert all("Dreamer" not in p.music for p in presets.every())


def test_letter_brings_voice_and_speed(tmp_path):
    a = presets.get("A")
    for front in ("preset: A\n", "preset: a\n", "preset:  A  \n"):
        sc = script.parse(write(tmp_path, front))
        assert (sc.voice, sc.speed, sc.preset) == (a.voice, a.speed, "A")


def test_own_values_win_over_the_preset(tmp_path):
    sc = script.parse(write(tmp_path, "preset: A\nvoice: bf_emma\nspeed: 1.1\n"))
    assert (sc.voice, sc.speed) == ("bf_emma", 1.1)


def test_character_voices_take_the_speed_of_the_preset(tmp_path):
    sc = script.parse(write(tmp_path, "preset: B\nvoices: Victor = bm_george\n"))
    assert sc.voices["Victor"] == ("bm_george", presets.get("B").speed)


def test_without_a_preset_nothing_changes(tmp_path):
    sc = script.parse(write(tmp_path, ""))
    assert (sc.voice, sc.speed, sc.preset) == (script.DEFAULT_VOICE, script.DEFAULT_SPEED, None)


@pytest.mark.parametrize("letter", ["Z", "", "../A", "A.json"])
def test_unknown_preset_names_the_ones_there_are(tmp_path, letter):
    with pytest.raises(PackError, match="A, B, C"):
        script.parse(write(tmp_path, f"preset: {letter}\n"))


def drafted(folder, front):
    write(folder, front)
    t = folder / "Pack Media" / "Transcript"
    t.mkdir(parents=True)
    words = [{"text": w, "start": i * .5, "end": i * .5 + .4} for i, w in enumerate("Hello there. This is a story.".split())]
    (t / "Chapter 1.json").write_text(json.dumps({"words": words, "silences": []}))
    with wave.open(str(folder / "Pack Media" / "Chapter 1.wav"), "wb") as f:
        f.setparams((1, 2, 48000, 0, "NONE", ""))
        f.writeframes(b"\0\0" * 48000 * 4)
    return json.loads(draft.draft(folder, log=lambda *a: None).read_text())


def test_draft_takes_the_look_of_the_preset(tmp_path):
    raw = drafted(tmp_path, "preset: A\n")
    for key, value in presets.get("A").story.items():
        assert raw[key] == value


def test_the_mix_has_a_faster_voice_for_the_opening(tmp_path):
    sc = script.parse(write(tmp_path, "preset: D\nvoices: Hook = am_michael 1.2\n"))
    assert sc.voices["Hook"][0] == sc.voice and sc.voices["Hook"][1] > sc.speed
    assert any("Hook = am_michael 1.2" in rule for rule in presets.get("D").writing)


def test_draft_without_a_preset_stays_fast(tmp_path):
    raw = drafted(tmp_path, "")
    assert raw["pace"] == "fast" and raw["end_hold"] == draft.END_HOLD


def test_command_lists_all_or_explains_one(capsys):
    assert cli.main(["presets"]) == 0
    out = capsys.readouterr().out
    assert all(p.name in out for p in presets.every())
    assert cli.main(["presets", "a"]) == 0
    out = capsys.readouterr().out
    assert presets.get("A").writing[0] in out and presets.get("B").name not in out
    assert cli.main(["presets", "Q"]) == 1
    assert "A, B, C" in capsys.readouterr().err
