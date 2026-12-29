from types import SimpleNamespace

from ytvc import pacing
from ytvc.timeline import Layout, Placed


def lay(*lengths, motions=None, hold=0):
    """A one-chapter layout with scenes of these lengths in seconds."""
    motions = motions or ["zoom_in", "pan_right", "zoom_out", "pan_left"] * len(lengths)
    placed, t = [], 0
    for i, (sec, m) in enumerate(zip(lengths, motions), 1):
        placed.append(Placed(SimpleNamespace(scene=i), t, t + round(sec * 30), m))
        t = placed[-1].end
    placed[-1].end += hold * 30
    return Layout({1: 0}, {1: t}, t, t + hold * 30, placed, [], [])


def test_good_pacing_has_no_warnings():
    assert pacing.check(lay(3, 4, 5, 6, 5), {1, 2, 3, 4, 5}) == []


def test_long_scenes_are_named_with_time_and_length():
    out = pacing.check(lay(4, 4, 4, 12.5), {1, 2, 3, 4})
    assert out == ["Pacing: held longer than 10 s: scene 4 at 0:12 (12.5 s). Split it or add a picture."]


def test_end_hold_does_not_count_as_a_long_scene():
    assert pacing.check(lay(4, 4, 4, 6, hold=14), {1, 2, 3, 4}) == []


def test_slow_opening():
    out = pacing.check(lay(8, 9, 5), {1, 2, 3})
    assert len(out) == 1 and "first 15 s" in out[0] and "2 scene(s)" in out[0]


def test_opening_is_not_judged_on_a_very_short_video():
    assert pacing.check(lay(5, 5), {1, 2}) == []


def test_same_movement_three_times_in_a_row():
    out = pacing.check(lay(5, 5, 5, 5, 5, motions=["zoom_in", "pan_left", "pan_left", "pan_left", "zoom_in"]),
                       {1, 2, 3, 4, 5})
    assert out == ["Pacing: scenes 2-4 all use pan_left. Change one \"motion\"."]


def test_videos_break_a_run_and_still_is_not_a_movement():
    same = ["zoom_in"] * 4
    assert pacing.check(lay(5, 5, 5, 5, motions=same), {1, 2, 4}) == []
    assert pacing.check(lay(5, 5, 5, 5, motions=["still"] * 4), {1, 2, 3, 4}) == []


# ---- "pace": "fast", cuts and key words
import pytest  # noqa: E402

from ytvc.errors import PackError  # noqa: E402
from ytvc.transcript import Word  # noqa: E402

FAST = SimpleNamespace(pace="fast")


def story_lay(*lengths, anims=None):
    x = lay(*lengths)
    for i, p in enumerate(x.scenes):
        p.item.chapter, p.item.hold, p.item.anim = 1, False, (anims or {}).get(i + 1)
    return x


WORDS = {1: ([Word(w, float(i), i + .9) for i, w in enumerate("you knock and wait and you knock again now".split())], [])}


def test_a_fast_story_stops_on_a_long_scene_and_other_stories_do_not():
    x = story_lay(3, 7, 3)
    with pytest.raises(PackError, match=r"scene 2 at 0:03 \(7.0 s\)"):
        pacing.require(FAST, x, WORDS)
    pacing.require(SimpleNamespace(pace="free"), x, WORDS)
    pacing.require(FAST, x, WORDS, slow=True)


def test_a_fast_story_stops_when_everything_is_a_little_slow():
    with pytest.raises(PackError, match="5.0 s on average"):
        pacing.require(FAST, story_lay(5, 5, 5), WORDS)


def test_a_scene_that_is_held_on_purpose_does_not_count():
    x = story_lay(3, 9, 3)
    x.scenes[1].item.hold = True
    pacing.require(FAST, x, WORDS)


def test_cuts_count_as_new_pictures():
    x = story_lay(9, anims={1: {"type": "face", "cuts": [["wait", 2, 900, 500], [6, 1.5, 300, 500]]}})
    pacing.require(FAST, x, WORDS)
    assert [round(s, 1) for *_, s in pacing.angles(x, WORDS)] == [3, 3, 3]


def test_a_cut_finds_its_words_inside_the_scene_not_before_it():
    assert pacing.cut_times({"cuts": [["you knock", 2, 1, 1]]}, WORDS[1][0], 90, 0) == [2.0]


@pytest.mark.parametrize("cuts, message", (([["again", 2, 1, 1], ["wait", 2, 1, 1]], "order"), ([["purple", 2, 1, 1]], "purple"),
                                           ([[60, 2, 1, 1]], "over")))
def test_wrong_cuts_name_the_scene(cuts, message):
    with pytest.raises(PackError, match=message) as e:
        pacing.angles(story_lay(9, anims={1: {"type": "face", "cuts": cuts}}), WORDS)
    assert "Scene 1" in str(e.value)


def test_key_words_are_found_the_right_time_and_a_missing_one_is_told():
    said = []
    sc = SimpleNamespace(chapters=[SimpleNamespace(n=1, keys=[("knock", 2), ("twelve", 1)]), SimpleNamespace(n=2, keys=[("x", 1)])])
    assert pacing.key_frames(sc, story_lay(9), WORDS, said.append) == [("knock", 180)]
    assert len(said) == 1 and "twelve" in said[0]
