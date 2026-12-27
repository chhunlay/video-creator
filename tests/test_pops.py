import pytest

pytest.importorskip("cairo")

from PIL import ImageChops  # noqa: E402

from ytvc.anim import pops, render, spec  # noqa: E402
from ytvc.anim.draw import H, W  # noqa: E402
from ytvc.errors import PackError  # noqa: E402
from ytvc.transcript import Word  # noqa: E402

from test_bold import bold, image  # noqa: E402

DAY = {"kind": "day", "text": "Day 3", "sub": "72 hours awake"}
NUMBER = {"kind": "number", "value": 60, "suffix": "%", "sub": "stronger"}
WORD = {"kind": "word", "text": "Microsleep"}
NAME = {"kind": "name", "text": "Randy Gardner", "sub": "17, San Diego, 1963"}
ROOM = {"type": "story", "place": "bedroom", "time": "night", "cast": [{"who": "man"}]}


def frame(items, t, rev=None, **extra):
    s = bold(dict(ROOM, pops=items, **extra) if items else dict(ROOM, **extra))
    return image_at(s, t, rev if rev is not None else [1.0 + 2 * i for i in range(len(items))])


def image_at(s, t, rev):
    from PIL import Image
    return Image.frombuffer("RGBA", (W, H), render.draw_frame((s, 8.0, rev, t)), "raw", "BGRA", 0, 1).convert("RGB")


def changed(items, t, **extra):
    """The box of the bright letters, without the soft shadow behind them; None when there is no text."""
    diff = ImageChops.difference(frame(items, t, **extra), frame([], t, **extra)).convert("L")
    return diff.point(lambda v: 255 * (v > 90)).getbbox()


def check(items, style="bold", **extra):
    spec.validate(dict(ROOM, pops=items, **extra), "Scene 1", style)


@pytest.mark.parametrize("item", [DAY, NUMBER, WORD, NAME])
def test_text_comes_in_on_time_and_leaves_again(item):
    check([item])
    assert changed([item], .9) is None
    assert changed([item], 2.2) is not None
    assert changed([item], 1 + pops.HOLD[item["kind"]] + .1) is None


@pytest.mark.parametrize("item", [DAY, NUMBER, WORD, NAME])
@pytest.mark.parametrize("tired", [0, 1, 2, 3])
def test_text_stays_inside_the_frame_and_off_the_video_length(item, tired):
    x0, y0, x1, y1 = changed([dict(item, tired=tired)], 2.4)
    assert x0 > 20 and y0 > 20 and x1 < W - 20 and y1 < H - 20
    assert not (x1 > W - 260 and y1 > H - 130)


def test_long_text_shrinks_to_fit():
    x0, _, x1, _ = changed([{"kind": "word", "text": "An extraordinarily long phrase indeed"}], 2.4)
    assert x0 > 20 and x1 < W - 20


def test_the_name_card_and_the_day_counter_keep_to_their_corners():
    assert changed([NAME], 2.4)[1] > H * .6 and changed([NAME], 2.4)[0] < W * .2
    assert changed([DAY], 2.4)[3] < H * .4 and changed([DAY], 2.4)[0] < W * .2


def test_a_word_can_go_left_or_right():
    left, right = (changed([dict(WORD, side=s)], 2.4) for s in ("left", "right"))
    assert left[2] < right[0] + 40


def test_the_day_counter_can_go_to_the_right_corner():
    check([dict(DAY, side="right")])
    x0, _, x1, y1 = changed([dict(DAY, side="right")], 2.4)
    assert x0 > W * .6 and x1 < W - 20 and y1 < H * .4


def test_a_new_text_replaces_the_one_before():
    both = frame([WORD, NUMBER], 2.9, rev=[1.0, 2.0])
    assert both.tobytes() == frame([NUMBER], 2.9, rev=[2.0]).tobytes()


def test_a_number_counts_up():
    assert frame([NUMBER], 1.35).tobytes() != frame([NUMBER], 2.2).tobytes()
    assert pops.number({"value": 60, "suffix": "%"}, 1) == "60%"
    assert pops.number({"value": 10000}, 1) == "10,000"
    assert pops.number({"value": 4.2, "suffix": "x"}, 1) == "4.2x"
    assert pops.number({"value": 60}, 0) == "0"


def test_tired_text_looks_different_at_every_level():
    assert len({frame([dict(WORD, tired=n)], 2.3).tobytes() for n in range(4)}) == 4


def test_text_appears_when_its_words_are_spoken():
    words = [Word("then", 1.0, 1.2), Word("a", 1.3, 1.4), Word("microsleep", 2.0, 2.6)]
    s = dict(ROOM, pops=[dict(WORD, at="microsleep")])
    assert render.reveals(s, 0, 240, words, 0, "Scene 1") == [2.0]
    assert render.reveals(dict(ROOM, pops=[WORD]), 0, 240, words, 0, "Scene 1") == [render.FIRST]
    with pytest.raises(PackError, match="not spoken"):
        render.reveals(dict(ROOM, pops=[dict(WORD, at="penguin")]), 0, 240, words, 0, "Scene 1")


def test_text_works_on_a_chart_without_moving_its_parts():
    s = {"type": "icons", "items": [{"icon": "clock"}, {"icon": "bed"}]}
    spec.validate(dict(s, pops=[WORD]), "Scene 1", "bold")
    assert render.reveals(dict(s, pops=[WORD]), 0, 240, [], 0, "S")[:2] == render.reveals(s, 0, 240, [], 0, "S")
    assert image_at(bold(dict(s, pops=[WORD])), 7.5, [.3, 1, 2]).tobytes() == image_at(bold(s), 7.5, [.3, 1]).tobytes()


@pytest.mark.parametrize("items, message", [
    ("Day 3", "must be a list"), ([], "1-3"), ([WORD] * 4, "1-3"), ([{"text": "x"}], 'unknown kind'),
    ([{"kind": "shout", "text": "x"}], 'unknown kind "shout"'), ([{"kind": "word"}], 'needs "text"'),
    ([{"kind": "word", "text": "  "}], 'needs "text"'), ([{"kind": "number"}], 'needs "value"'),
    ([{"kind": "number", "value": "60"}], 'needs "value"'), ([{"kind": "number", "value": True}], 'needs "value"'),
    ([dict(WORD, tired=4)], '"tired" must be'), ([dict(WORD, side="up")], 'unknown side "up"'),
    ([dict(WORD, size=4)], "doesn't use size"), ([dict(NAME, side="left")], "doesn't use side"),
    ([dict(DAY, side="center")], 'unknown side "center"'), (["x"], "must be a list"),
])
def test_wrong_text_is_refused_with_a_clear_message(items, message):
    with pytest.raises(PackError, match=message):
        check(items)


def test_text_needs_the_bold_style():
    with pytest.raises(PackError, match='"pops" needs "style": "bold"'):
        spec.validate({"type": "icons", "items": [{"icon": "bed"}], "pops": [WORD]}, "Scene 1")


def test_a_close_up_shows_the_face_larger():
    s = dict(ROOM, view="close")
    spec.validate(s, "Scene 1", "bold")
    assert image(bold(s)).tobytes() != image(bold(ROOM)).tobytes()


@pytest.mark.parametrize("extra, message", [
    ({"view": "far"}, 'unknown view "far"'), ({"view": "close", "cast": []}, "needs somebody"),
    ({"view": "close", "cast": [{"who": "man", "say": "Hi"}]}, "no speech bubble"),
    ({"view": "close", "cast": [{"who": "man", "do": "walk"}]}, "can't walk"),
])
def test_a_wrong_close_up_is_refused(extra, message):
    with pytest.raises(PackError, match=message):
        spec.validate(dict(ROOM, **extra), "Scene 1", "bold")
