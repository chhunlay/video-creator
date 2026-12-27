import json
import re
import subprocess

import pytest
from PIL import Image

from ytvc import cli, review, transcript
from ytvc.errors import PackError
from ytvc.transcript import Word


def tone(path, secs):
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"sine=d={secs}", "-ar", "48000", "-ac", "2",
                    str(path)], check=True)


@pytest.fixture
def folder(tmp_path):
    folder = tmp_path / "Story"
    pack = folder / "Pack Media"
    (pack / "Transcript").mkdir(parents=True)
    tone(pack / "Chapter 1.wav", 4)
    for n in (1, 2):
        Image.new("RGB", (1376, 768), "gray").save(pack / f"Scene {n:03d}.jpg")
    words = [Word(t, i * 0.5, i * 0.5 + 0.4) for i, t in enumerate("A man fell into the river.".split())]
    transcript.save(pack / "Transcript" / "Chapter 1.json", words, [(0.9, 1.0)])
    write(folder, scenes=[{"scene": 1, "chapter": 1, "from": "start"}, {"scene": 2, "chapter": 1, "from": "fell"}])
    return folder


def write(folder, **over):
    raw = {"title": "Test Story", "chapters": [{"n": 1, "title": "The Fall"}], "end_hold": 1,
           "labels": [{"type": "name", "text": "The Man", "chapter": 1, "at": "a man", "dur": 1}],
           "sfx": [{"name": "Splash", "chapter": 1, "at": "river"}],
           "music": [{"track": "Calm", "chapters": [1]}]} | over
    if "scenes" not in raw:
        raw["scenes"] = json.loads((folder / "story.json").read_text())["scenes"]
    (folder / "story.json").write_text(json.dumps(raw))


def cards(page):
    return re.findall(r'<article.*?</article>', page, re.S)


def test_every_scene_shows_its_sentence_length_labels_and_sounds(folder):
    out, problems = review.make(folder)
    assert out == folder / "Review.html" and problems == 0
    one, two = cards(out.read_text())
    assert "Scene 1" in one and "A man" in one and "The Man" in one and "0.9 s" in one and "Splash" not in one
    assert "Scene 2" in two and "fell into the river." in two and "Splash" in two and "The Man" not in two
    assert all('src="data:image/jpeg;base64,' in c for c in (one, two))


def test_play_button_covers_the_scene_inside_its_chapter(folder):
    one, two = cards(review.make(folder)[0].read_text())
    assert 'data-from="0.000" data-to="0.933"' in one
    assert 'data-from="0.933"' in two


def test_newest_voice_take_is_linked_relative_to_the_story(folder):
    tone(folder / "Pack Media" / "Chapter 1 - take 2.wav", 4)
    assert 'src="Pack%20Media/Chapter%201%20-%20take%202.wav"' in review.make(folder)[0].read_text()


def test_text_from_the_story_is_escaped(folder):
    write(folder, title="<img src=x onerror=alert(1)>", chapters=[{"n": 1, "title": "<b>Fall</b>"}],
          labels=[{"type": "name", "text": "\"><script>bad()</script>", "chapter": 1, "at": "a man", "dur": 1}])
    page = review.make(folder)[0].read_text()
    assert "<img src=x" not in page and "<b>Fall" not in page and "<script>bad" not in page
    assert "&lt;b&gt;Fall" in page


def test_missing_picture_is_flagged_and_shows_what_was_planned(folder):
    (folder / "Pack Media" / "Scene 002.jpg").unlink()
    write(folder, scenes=[{"scene": 1, "chapter": 1, "from": "start"},
                          {"scene": 2, "chapter": 1, "from": "fell", "ai": "a wide river at dawn"}])
    out, problems = review.make(folder)
    two = cards(out.read_text())[1]
    assert problems == 1 and "No picture yet" in two and "a wide river at dawn" in two and "flagged" in two


def test_unreadable_picture_is_flagged(folder):
    (folder / "Pack Media" / "Scene 001.jpg").write_bytes(b"not a picture")
    out, problems = review.make(folder)
    assert problems == 1 and "can't be opened" in cards(out.read_text())[0].replace("&#x27;", "'")


def test_video_scene_gets_a_frame_and_a_short_one_is_flagged(folder):
    pack = folder / "Pack Media"
    (pack / "Scene 002.jpg").unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=320x180:d=1:r=30",
                    str(pack / "Scene 002.mp4")], check=True)
    out, problems = review.make(folder)
    two = cards(out.read_text())[1]
    assert "data:image/jpeg;base64," in two and "video" in two
    assert problems == 1 and "a gap will show" in two


def test_long_scene_is_flagged_on_its_card(folder):
    tone(folder / "Pack Media" / "Chapter 1 - take 2.wav", 16)
    out, problems = review.make(folder)
    page = out.read_text()
    assert "held longer than 10 s" in cards(page)[1].lower() and "first 15 s" in page
    assert problems == 2


def test_only_the_page_is_written_and_a_second_run_replaces_it(folder):
    before = {f: f.stat().st_mtime_ns for f in folder.rglob("*") if f.is_file()}
    review.make(folder)
    review.make(folder)
    after = {f: f.stat().st_mtime_ns for f in folder.rglob("*") if f.is_file()}
    assert set(after) - set(before) == {folder / "Review.html"}
    assert all(after[f] == t for f, t in before.items())


def test_without_a_pack_the_error_says_what_to_run(tmp_path):
    with pytest.raises(PackError, match="ytvc check"):
        review.make(tmp_path)


def test_command_opens_the_page_unless_told_not_to(folder, monkeypatch, capsys):
    opened = []
    monkeypatch.setattr(cli.webbrowser, "open", opened.append)
    assert cli.main(["review", str(folder), "--no-open"]) == 0 and opened == []
    assert cli.main(["review", str(folder)]) == 0
    assert opened == [(folder.resolve() / "Review.html").as_uri()]
    assert "Review.html" in capsys.readouterr().out


def test_words_split_at_the_scene_phrase_even_when_word_times_are_late(folder):
    """Whisper can time a sentence's last word after the pause the cut sits in."""
    words = [Word("You", 0, .4), Word("walked", .5, .9), Word("out.", 1.3, 1.6), Word("So", 1.6, 1.8), Word("where?", 1.8, 2.2)]
    transcript.save(folder / "Pack Media" / "Transcript" / "Chapter 1.json", words, [(1.0, 1.5)])
    write(folder, labels=[], sfx=[], scenes=[{"scene": 1, "chapter": 1, "from": "start"},
                                             {"scene": 2, "chapter": 1, "from": "so where"}])
    one, two = cards(review.make(folder)[0].read_text())
    assert '<p class="said">You walked out.</p>' in one and '<p class="said">So where?</p>' in two
