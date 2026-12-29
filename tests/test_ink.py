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
