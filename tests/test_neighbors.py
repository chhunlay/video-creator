import pytest

pytest.importorskip("cairo")

from ytvc.anim import spec, things  # noqa: E402
from ytvc.errors import PackError  # noqa: E402

from test_bold import bold, image  # noqa: E402

NEW = {"redcar", "greencar", "yellowcar", "bluecar", "towtruck", "souppot", "broom", "watch", "sneakers", "oldshoes", "jacket", "tshirt",
       "sofa", "mansion", "sprout", "newspaper", "bathtub", "washer", "stones"}
STREET = {"type": "story", "place": "suburb", "time": "day"}


def draw(s, t=2.0):
    spec.validate(s, "Scene 1", "bold")
    return image(bold(s), t).convert("RGB")


def near(im, box, want, off=30):
    return sum(all(abs(a - b) < off for a, b in zip(p, want)) for p in im.crop(box).get_flattened_data())


def test_the_new_things_and_people_are_there():
    assert NEW <= set(things.THINGS)
    assert {"neighbor", "janitor", "girl"} <= set(spec.WHO)


def test_the_cars_stand_in_front_of_their_houses():
    empty, both = draw(STREET), draw(dict(STREET, cars=["red", "green"]))
    left, right = (100, 640, 900, 930), (1020, 640, 1820, 930)
    red, green = (0xE2, 0x3D, 0x46), (0x5F, 0x9A, 0x62)
    assert near(both, left, red) > 5000 > near(empty, left, red)
    assert near(both, right, green) > 5000 > near(empty, right, green)
    gone = draw(dict(STREET, cars=[None, "green"]))
    assert near(gone, left, red) < 5000 < near(gone, right, green)


@pytest.mark.parametrize("bad", ["red", ["red"], ["pink", "green"], [1, 2], ["red", "green", "blue"]])
def test_wrong_cars_are_refused(bad):
    with pytest.raises(PackError, match="cars"):
        draw(dict(STREET, cars=bad))


def test_cars_only_park_in_the_suburb():
    with pytest.raises(PackError, match="cars"):
        draw({"type": "story", "place": "home", "cars": ["red", "green"]})


def test_somebody_can_sit_behind_the_wheel():
    face = {"type": "face", "who": "man", "mood": "sad"}
    assert draw(dict(face, shot="car")).tobytes() != draw(face).tobytes()


@pytest.mark.parametrize("held", spec.HELD)
def test_a_thing_from_daily_life_can_be_held(held):
    s = {"type": "story", "place": "home", "cast": [{"who": "neighbor"}]}
    assert draw(s).tobytes() != draw(dict(s, cast=[{"who": "neighbor", "holds": held}])).tobytes()


def test_a_parked_old_car_does_not_smoke():
    parked = dict(STREET, cars=[None, "green"])
    behind = (890, 740, 980, 870)
    assert draw(parked).crop(behind).tobytes() == draw(dict(STREET, cars=[None, "blue"])).crop(behind).tobytes()


def test_no_thing_replaces_an_older_one():
    import collections
    import re
    from pathlib import Path
    drawn = re.findall(r"^def (\w+)\(", Path(things.__file__).read_text(), re.M)
    assert [n for n, k in collections.Counter(drawn).items() if k > 1] == []
    assert len(set(spec.THINGS)) == len(spec.THINGS)


def test_the_places_of_the_two_rich_men_are_there():
    assert {"whitecar", "pool", "elevator", "hospital", "woodpile", "pinnedcoat"} <= set(things.THINGS)
    assert draw(dict(STREET, cars=["white", None])).tobytes() != draw(STREET).tobytes()


def test_sam_keeps_the_hair_in_bed(monkeypatch):
    from ytvc.anim import faces
    bed = {"type": "face", "who": "neighbor", "mood": "asleep", "shot": "bed"}
    hair, box = (0x3A, 0x20, 0x30), (860, 60, 1060, 330)          # the top of the head only, not the curls at the sides
    drawn = near(draw(bed), box, hair, 24)
    monkeypatch.setattr(faces, "_hair_top", lambda *a, **k: None)
    assert drawn > near(draw(bed), box, hair, 24) + 3000


def test_a_parked_car_by_day_has_no_lit_windows_behind_it():
    car = {"type": "face", "who": "man", "shot": "car"}

    def window_edge(im):                                          # inside a window against the wall just beside it
        a, b = im.getpixel((340, 270)), im.getpixel((340, 235))
        return max(abs(x - y) for x, y in zip(a, b))
    assert window_edge(draw(car)) > 40 > window_edge(draw(dict(car, tone="blue")))
