"""The ink look: outlines, handwriting, moods, bubbles and one light in the dark."""
import pytest

pytest.importorskip("cairo")

import cairo  # noqa: E402

from ytvc.anim import ink  # noqa: E402


def canvas(draw, background=None):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, ink.W, ink.H)
    c = cairo.Context(surface)
    if background:
        ink.box(c, 0, 0, ink.W, ink.H, background)
    draw(c)
    surface.flush()
    return bytes(surface.get_data()), surface.get_stride()


def marks(draw):
    data, _ = canvas(draw)
    return sum(1 for a in data[3::4] if a)


def brightness(shot, x, y):
    data, stride = shot
    return sum(data[y * stride + x * 4:][:3])


def test_the_font_comes_with_its_licence():
    folder = ink.HERE
    assert (folder / "PatrickHand-Regular.ttf").is_file()
    assert "SIL Open Font License" in (folder / "PatrickHand-OFL.txt").read_text(encoding="utf-8")


def test_a_line_is_written_letter_by_letter():
    drawn = [marks(lambda c, t=t: ink.writes(c, "So what just happened?", t)) for t in (0, .3, 5, 9)]
    assert drawn[0] == 0 < drawn[1] < drawn[2] == drawn[3]


@pytest.mark.parametrize("words, a", [("", 1), ("hello", 0)])
def test_nothing_to_write_draws_nothing(words, a):
    assert marks(lambda c: ink.hand(c, words, 960, 540, a=a)) == 0


def test_a_bubble_is_there_only_while_it_is_said():
    drawn = [marks(lambda c, t=t: ink.talks(c, t, "Next.", 960, 400, start=1, hold=2)) for t in (.9, 1.5, 3)]
    assert drawn[0] == 0 < drawn[1] and drawn[2] == 0


@pytest.mark.parametrize("mood, inner_is_lower", [("angry", True), ("worried", False)])
def test_eyebrows_show_the_mood(monkeypatch, mood, inner_is_lower):
    lines = []
    monkeypatch.setattr(ink, "noodle", lambda c, a, z, *rest: lines.append((a, z)))
    canvas(lambda c: ink.face_(c, 100, 1.0, mood))
    brows = [(a, z) for a, z in lines if a[1] < -25 and z[1] < -25]
    assert len(brows) == 2
    for a, z in brows:
        inner, outer = sorted((a, z), key=lambda p: abs(p[0]))
        assert (inner[1] > outer[1]) == inner_is_lower


@pytest.mark.parametrize("mood", ["calm", "happy", "sleepy", "asleep", "angry", "worried", "suspicious", "wow"])
def test_people_and_penny_can_show_every_mood(mood):
    assert marks(lambda c: ink.someone(c, 600, 900, 1, 1.4, mood=mood, talk=True, walk=True, tie="#aa3333")) > 1000
    assert marks(lambda c: ink.penny(c, 960, 500, 1, 1.4, mood, run=True)) > 1000


def test_only_the_light_stays_bright_at_night():
    shot = canvas(lambda c: ink.dark(c, ((500, 500, 400, 1, ink.GLOW),)), "#808080")
    assert brightness(shot, 500, 500) > 384 > brightness(shot, 1700, 900)


def test_a_film_needs_only_this_import():
    films = {}
    exec("from ytvc.anim.ink import *", films)
    assert {"sky", "ease", "sin", "penny", "someone", "dark", "corners", "wall", "bolt"} <= set(films)


def test_panels_slide_in_one_after_another():
    red, blue = (lambda c: ink.box(c, -400, -400, 2800, 2000, "#ff0000")), (lambda c: ink.box(c, -400, -400, 2800, 2000, "#0000ff"))
    at = lambda t: canvas(lambda c: ink.panels(c, t, lambda c: ink.box(c, 0, 0, ink.W, ink.H, "#00ff00"), [(1, red), (2, blue)]))  # noqa: E731

    def colour(shot, x):
        data, stride = shot
        return data[500 * stride + x * 4:][:3]
    assert colour(at(.5), 400) == colour(at(.5), 1500) == b"\0\xff\0"
    assert colour(at(1.9), 400) == b"\0\0\xff" and colour(at(1.9), 1500) == b"\0\xff\0"
    assert colour(at(3), 400) == b"\0\0\xff" and colour(at(3), 1500) == b"\xff\0\0"


def test_a_page_is_typed_line_after_line():
    first, both = (canvas(lambda c, t=t: ink.page(c, t, ["Coffee.", "Again?"]))[0] for t in (.25, 5))
    ink_in = lambda data, rows: sum(1 for a in data[rows[0] * ink.W * 4:rows[1] * ink.W * 4:4] if a < 128)  # noqa: E731
    assert ink_in(first, (400, 540)) > 0 == ink_in(first, (560, 700))
    assert ink_in(both, (560, 700)) > 0


@pytest.mark.parametrize("view", ["front", "left", "right", "back"])
def test_people_can_turn(view):
    assert marks(lambda c: ink.someone(c, 600, 900, 1, 1.4, view=view)) > 1000


def test_side_views_mirror_each_other_and_a_back_has_no_face(monkeypatch):
    seen = []
    monkeypatch.setattr(ink, "face_side", lambda c, r, t, q, *rest: seen.append(q))
    monkeypatch.setattr(ink, "face_", lambda *a: seen.append("front"))
    for view in ("left", "right", "back", "front"):
        canvas(lambda c: ink.someone(c, 600, 900, 1, 1.4, view=view))
    assert seen == [-1, 1, "front"]


def test_an_unknown_view_is_an_error():
    with pytest.raises(ValueError, match="left"):
        canvas(lambda c: ink.someone(c, 600, 900, 1, 1.4, view="up"))


def test_the_crowd_walks_in_and_stays_out_of_the_middle():
    before, after = (canvas(lambda c, t=t: ink.gather(c, t, 960, 900, 0, 1.5)) for t in (0, 3))
    assert sum(before[0][3::4]) == 0
    data, stride = after
    assert any(data[3::4]) and not any(data[600 * stride + x * 4 + 3] for x in range(860, 1060))


def test_a_route_and_a_marker_grow():
    for draw in (lambda c, t: ink.route(c, t, [(200, 500), (900, 300), (1600, 700)]), lambda c, t: ink.marker(c, t, 300, 1200, 500)):
        n = [marks(lambda c, t=t: draw(c, t)) for t in (0, .3, 5)]
        assert n[0] == 0 < n[1] < n[2]


def test_a_thought_shows_its_picture_only_inside_the_cloud():
    shot = canvas(lambda c: ink.thought(c, 3, 960, 400, 300, lambda c: ink.box(c, -900, -900, 1800, 1800, "#ff0000")))
    data, stride = shot
    assert data[400 * stride + 960 * 4:][:3] == b"\0\0\xff" and data[1000 * stride + 100 * 4 + 3] == 0
