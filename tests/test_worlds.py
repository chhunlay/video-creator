import pytest

pytest.importorskip("cairo")

from ytvc.anim import faces, render, spec, things, worlds  # noqa: E402
from ytvc.errors import PackError  # noqa: E402

from test_bold import bold, image  # noqa: E402

ROOM = {"type": "world", "view": "table", "place": "kitchen", "time": "day"}
STREET = {"type": "world", "place": "suburb", "time": "day"}


def draw(s, t=2.0):
    spec.validate(s, "Scene 1", "bold")
    return image(bold(s), t).convert("RGB")


@pytest.mark.parametrize("place", ("kitchen", "parking", "station"))
@pytest.mark.parametrize("time", spec.TIMES)
def test_the_new_places_can_be_drawn(place, time):
    draw({"type": "world", "place": place, "time": time})
    draw({"type": "story", "place": place, "time": time})


@pytest.mark.parametrize("who", spec.WHO)
def test_everybody_can_sit_at_a_table_and_turn_their_back(who):
    empty = draw(STREET).tobytes()
    draw(dict(ROOM, cast=[{"who": who}]))
    assert draw(dict(STREET, cast=[{"who": who, "back": True}])).tobytes() != empty


def test_every_arm_pose_is_different():
    seen = {draw(dict(ROOM, cast=[{"who": "man", "do": do}])).tobytes() for do in spec.SITTING}
    assert len(seen) == len(spec.SITTING)


@pytest.mark.parametrize("extra", [{"move": m} for m in spec.CAMERA if m != "push"] + [{"frame": f} for f in spec.FRAMES] + [
    {"rain": True}, {"zoom": 2, "focus": [27, 70]}, {"things": [{"thing": "jar"}]}, {"cars": ["red", None]},
    {"cast": [{"who": "man", "thinks": "redcar"}]}])
def test_each_option_changes_the_picture(extra):
    assert draw(STREET, 2.0).tobytes() != draw(dict(STREET, **extra), 2.0).tobytes()


@pytest.mark.parametrize("name", things.THINGS)
def test_a_thing_stands_on_the_table(name):
    assert .2 < worlds.foot(name) < 2


def test_a_mood_changes_when_the_words_are_spoken():
    m = {"who": "man", "mood": "sad", "then": "happy", "at": "laughs"}
    assert worlds._mood(m, 1.0, 2.0)[0] == "sad"
    assert worlds._mood(m, 2.5, 2.0)[0] == "happy"
    assert spec.parts(dict(ROOM, cast=[m], things=[{"thing": "jar"}])) == [m]


def test_a_thing_with_words_waits_for_them():
    s = dict(ROOM, things=[{"thing": "jar", "at": "money"}])
    spec.validate(s, "Scene 1", "bold")
    assert image(bold(s), .1).tobytes() == image(bold(ROOM), .1).tobytes()
    assert image(bold(s), 2.0).tobytes() != image(bold(ROOM), 2.0).tobytes()


def test_the_hairline_leaves_both_brows_free():
    """The fringe used to hide one brow of the man, the woman and the girl."""
    import cairo
    from ytvc.anim.cast import PEOPLE
    for who in ("man", "woman", "girl"):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 400, 400)
        faces.head(cairo.Context(surf), 200, 200, 1, who)
        surf.flush()
        x, y = 200 - 50, 200 - 74                                # just above the middle of the brow on the left
        b, g, r, _ = bytes(surf.get_data())[(y * 400 + x) * 4:][:4]
        hair = [int(PEOPLE[who]["hair"][0][i:i + 2], 16) for i in (1, 3, 5)]
        assert sum(abs(a - v) for a, v in zip((r, g, b), hair)) > 90, who


@pytest.mark.parametrize("bad, words", [
    ({"view": "sofa"}, "view"), ({"move": "spin"}, "move"), ({"zoom": 9}, "zoom"), ({"zoom": True}, "zoom"), ({"focus": [1]}, "focus"),
    ({"focus": ["a", 2]}, "focus"), ({"rain": "yes"}, "rain"), ({"frame": "door"}, "frame"), ({"things": {}}, "things"),
    ({"things": [{"thing": "ufo"}]}, "ufo"), ({"things": [{"x": 5}]}, "needs"), ({"things": [{"thing": "jar", "x": 150}]}, "x"),
    ({"things": [{"thing": "jar"}] * 7}, "at most 6"), ({"cast": [{"who": "man"}] * 5}, "at most 4"),
    ({"cast": [{"who": "man", "do": "cheeks"}]}, "do"), ({"cast": [{"who": "man", "then": "happy"}]}, "go together"),
    ({"cast": [{"who": "man", "back": 1}]}, "back"), ({"cast": [{"who": "man", "say": "Hi"}]}, "say"), ({"cars": ["pink", None]}, "cars")])
def test_mistakes_are_explained(bad, words):
    with pytest.raises(PackError, match=words):
        spec.validate(dict(STREET, **bad), "Scene 1", "bold")


def test_a_world_needs_the_bold_style():
    with pytest.raises(PackError, match="bold"):
        spec.validate(STREET, "Scene 1", "classic")


def test_a_passenger_has_no_wheel():
    seat = {"type": "face", "who": "girl", "shot": "car"}
    assert draw(seat).tobytes() != draw(dict(seat, wheel=False)).tobytes()
    with pytest.raises(PackError, match="wheel"):
        spec.validate({"type": "face", "who": "girl", "wheel": False}, "Scene 1", "bold")


@pytest.mark.parametrize("s", [ROOM, dict(STREET, frame="window", rain=True)])
def test_a_world_fits_a_short(s):
    image(bold(dict(s, cast=[{"who": "man"}])), size=(render.PW, render.PH), draw=render.draw_portrait_frame)
