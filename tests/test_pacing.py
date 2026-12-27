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
