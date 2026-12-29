import pytest

from ytvc import script
from ytvc.errors import PackError

TEXT = """---
title: The Churning of the Ocean of Milk
voice: bm_fable
speed: 1.0
---
# Chapter 1: The Gods Grow Weak
Long ago, the gods had grown weak.
They needed amrita.

So they made a deal.

# Chapter 2: A Dangerous Deal
The demons agreed.
"""


def test_front_matter_chapters_and_paragraphs(tmp_path):
    p = tmp_path / "script.md"
    p.write_text(TEXT)
    s = script.parse(p)
    assert (s.title, s.voice, s.speed) == ("The Churning of the Ocean of Milk", "bm_fable", 1.0)
    assert [(c.n, c.title) for c in s.chapters] == [(1, "The Gods Grow Weak"), (2, "A Dangerous Deal")]
    assert s.chapters[0].paragraphs == ["Long ago, the gods had grown weak. They needed amrita.",
                                        "So they made a deal."]


def test_defaults_without_front_matter(tmp_path):
    folder = tmp_path / "05. Icarus"
    folder.mkdir()
    (folder / "script.md").write_text("# Chapter 1: Wings\nHe flew.\n")
    s = script.parse(folder / "script.md")
    assert (s.title, s.voice, s.speed) == ("Icarus", "bm_george", 0.95)


def test_script_without_chapters_is_an_error(tmp_path):
    (tmp_path / "script.md").write_text("Just some text.\n")
    with pytest.raises(PackError, match="Chapter"):
        script.parse(tmp_path / "script.md")


def test_ampersand_in_title_is_an_error(tmp_path):
    (tmp_path / "script.md").write_text("---\ntitle: Gods & Demons\n---\n# Chapter 1: A\nB.\n")
    with pytest.raises(PackError, match="&"):
        script.parse(tmp_path / "script.md")


MARKED = """---
title: Two Knocks
voices: Agata = bf_emma 1.05, Doctor = bm_george
---
# Chapter 1: Night
[pause 1.5]

[show: you kneel at the wall]
Tonight, you knock. [pause 2.5] *Nothing.*

Agata: Are you *there*?

Remember this: you knock *again*, and you *knock*.

[big moment]
One knock.
"""


def marked(tmp_path, text=MARKED):
    (tmp_path / "script.md").write_text(text)
    return script.parse(tmp_path / "script.md")


def test_marks_never_reach_the_spoken_text(tmp_path):
    ch = marked(tmp_path).chapters[0]
    assert ch.paragraphs == ["Tonight, you knock. Nothing.", "Are you there?",
                             "Remember this: you knock again, and you knock.", "One knock."]


def test_lines_carry_speaker_pause_picture_and_big_moment(tmp_path):
    ch = marked(tmp_path).chapters[0]
    assert ch.lead == 1.5
    assert [(x.text, x.speaker, x.pause) for x in ch.lines] == [
        ("Tonight, you knock.", None, 2.5), ("Nothing.", None, None), ("Are you there?", "Agata", None),
        ("Remember this: you knock again, and you knock.", None, None), ("One knock.", None, None)]
    assert ch.lines[0].show == "you kneel at the wall" and ch.lines[4].big


def test_key_words_know_which_time_the_word_is_said(tmp_path):
    assert marked(tmp_path).chapters[0].keys == [("Nothing", 1), ("there", 1), ("again", 1), ("knock", 3)]


def test_voices_of_the_characters(tmp_path):
    assert marked(tmp_path).voices == {"Agata": ("bf_emma", 1.05), "Doctor": ("bm_george", 0.95)}


@pytest.mark.parametrize("line, message", [("Hi. [puase 2]", "puase"), ("Hi. [pause soon]", "seconds"), ("Hi. [pause 60]", "seconds"),
                                           ("Hi. [pause nan]", "seconds")])
def test_a_mistyped_mark_is_named_instead_of_spoken(tmp_path, line, message):
    with pytest.raises(PackError, match=message):
        marked(tmp_path, f"# Chapter 1: A\n{line}\n")


def test_a_chapter_with_only_marks_has_no_text(tmp_path):
    with pytest.raises(PackError, match="no text"):
        marked(tmp_path, "# Chapter 1: A\n[pause 2]\n")


def test_a_bad_voice_list_is_explained(tmp_path):
    with pytest.raises(PackError, match="voices"):
        marked(tmp_path, "---\nvoices: Agata bf_emma\n---\n# Chapter 1: A\nHi.\n")
