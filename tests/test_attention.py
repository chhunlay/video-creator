"""The script check: signs that viewers will leave, found before anything is recorded."""
import pytest

from ytvc import attention, script

FACTS = "The harbor was built from grey stone. " * 12


def problems(tmp_path, body, meta=""):
    (tmp_path / "script.md").write_text(f"---\ntitle: T\nspeed: 1\n{meta}---\n# Chapter 1: A\n{body}\n")
    return attention.check(script.parse(tmp_path / "script.md"))


def test_a_story_that_starts_in_trouble_has_no_warnings(tmp_path):
    assert problems(tmp_path, "Two knocks. That means she's alive.\n\nEvery night, you knock on the wall.") == []


def test_no_hook(tmp_path):
    out = problems(tmp_path, "The town was by the sea. It had a market. You lived there.")
    assert len(out) == 1 and "No hook" in out[0] and "The town was by the sea." in out[0]


@pytest.mark.parametrize("start", ("Would you open the door?", "Nobody opens a door."))
def test_a_question_or_something_at_stake_is_a_hook(tmp_path, start):
    assert not any("hook" in p for p in problems(tmp_path, start + " You wait."))


def test_nobody_to_care_about(tmp_path):
    assert any("Nobody to care about" in p for p in problems(tmp_path, "Something was wrong. " + FACTS))


def test_long_explaining_is_timed_and_quoted(tmp_path):
    out = problems(tmp_path, "You are dying.\n\n" + FACTS + "\n\nYou run.")
    assert len(out) == 1 and out[0].startswith("0:01") and "explaining" in out[0] and "The harbor was built" in out[0]


def test_a_name_counts_as_a_person_only_when_it_comes_back(tmp_path):
    said = "Then Agata waits. Now Agata knocks. Here is Agata again."
    assert attention.names(attention.timed(_parse(tmp_path, said))) == {"agata"}
    assert attention.names(attention.timed(_parse(tmp_path, "He went to Messina."))) == set()


def _parse(tmp_path, body):
    (tmp_path / "script.md").write_text(f"# Chapter 1: A\n{body}\n")
    return script.parse(tmp_path / "script.md")


def test_a_long_story_that_never_turns_to_the_viewer(tmp_path):
    tale = "Agata was afraid. Then Agata ran. She hid from Agata's brother. " * 18
    out = problems(tmp_path, tale)
    assert any("without talking to the viewer" in p for p in out)
    assert any("No silence" in p for p in out) and any("No key words" in p for p in out)


def test_too_much_story_after_the_big_moment(tmp_path):
    out = problems(tmp_path, "You are *dying*. [pause 2]\n\n[big moment]\nYou open the door.\n\n" + "You walk on. " * 60)
    assert any("after the big moment" in p for p in out)
    assert not any("after the big moment" in p for p in problems(tmp_path, "You walk. " * 60 + "\n\n[big moment]\nYou die."))


def test_a_long_sentence(tmp_path):
    assert any("30 words" in p for p in problems(tmp_path, "You die. " + "you " * 29 + "run."))


def test_pauses_and_the_speed_of_the_voice_count_in_the_time(tmp_path):
    a = attention.timed(_parse(tmp_path, "Hi there. [pause 5] You run."))
    assert a[1].start == pytest.approx(2 / (attention.WORDS_PER_SECOND * .95) + 5)
