import pytest

pytest.importorskip("cairo")

from ytvc.anim import bold as places, spec, things  # noqa: E402
from ytvc.errors import PackError  # noqa: E402

from test_bold import bold, image  # noqa: E402

NEW = {"campfire", "handprint", "mammoth", "sloth", "puppy", "wolf", "antelope", "lion", "footprints", "needle", "spear", "raft", "bone",
       "dna", "mothers", "mudhouse", "furcoat", "bowl", "bigbone", "wheel", "piano", "midnight"}


def draw(s, t=2.0):
    spec.validate(s, "Scene 1", "bold")
    return image(bold(s), t).convert("RGB")


def near(im, box, want, off=40):
    return sum(all(abs(a - b) < off for a, b in zip(p, want)) for p in im.crop(box).get_flattened_data())


@pytest.mark.parametrize("who", spec.WHO)
def test_everybody_can_wear_furs_from_the_side_and_the_front(who):
    side = {"type": "story", "place": "street", "cast": [{"who": who}]}
    furs = {"type": "story", "place": "street", "cast": [{"who": who, "wear": "furs"}]}
    if who.startswith("neanderthal"):                          # wears nothing else
        assert draw(side).tobytes() == draw(furs).tobytes()
    else:
        assert draw(side).tobytes() != draw(furs).tobytes()
        assert draw({"type": "face", "who": who}).tobytes() != draw({"type": "face", "who": who, "wear": "furs"}).tobytes()


def test_an_old_man_in_furs_has_no_hat():
    hat = (0xA6, 0x3D, 0x78)
    top = (560, 0, 1360, 420)
    assert near(draw({"type": "face", "who": "elder"}), top, hat) > 3000
    assert near(draw({"type": "face", "who": "elder", "wear": "furs"}), top, hat) < 100


def test_furs_are_clothes_and_not_a_colour_for_charts():
    with pytest.raises(PackError):
        draw({"type": "bars", "items": [{"label": "A", "value": 1, "color": "furs"}]})


@pytest.mark.parametrize("place", ["savanna", "cave", "tundra", "village", "shore"])
def test_the_old_places_change_with_the_time_of_day(place):
    assert place in spec.PLACES
    assert len({draw({"type": "story", "place": place, "time": t}).tobytes() for t in spec.TIMES}) == 3


def test_a_cave_is_indoors_and_its_fire_burns():
    assert "cave" in places.INDOORS
    cave = {"type": "story", "place": "cave", "time": "night"}
    assert draw(cave, 1.0).tobytes() != draw(cave, 1.2).tobytes()
    assert fire(cave) > 2000


def fire(s):
    return sum(r > 230 and g > 120 and b < 120 for r, g, b in draw(s).crop((900, 700, 1350, 1080)).get_flattened_data())


def test_the_fire_in_a_cave_can_be_out():
    cave = {"type": "story", "place": "cave", "time": "night"}
    assert fire(cave) > 2000 > 50 > fire(dict(cave, lights=False))


def test_the_hands_are_on_the_wall_only_when_asked_for():
    cave = {"type": "story", "place": "cave"}
    red = lambda s: sum(r > 1.8 * g and r > 90 for r, g, b in draw(s).crop((1150, 180, 1800, 520)).get_flattened_data())  # noqa: E731
    assert red(dict(cave, hands=True)) > 5000 > 200 > red(cave)
    with pytest.raises(PackError, match="hands"):
        draw(dict(cave, hands="two"))
    with pytest.raises(PackError, match="hands"):
        draw({"type": "story", "place": "savanna", "hands": True})


def test_the_ice_age_lies_under_snow():
    px = list(draw({"type": "story", "place": "tundra", "time": "day"}).crop((0, 930, 1920, 1060)).get_flattened_data())
    assert sum(min(p) for p in px) / len(px) > 170


def test_the_shore_is_a_beach_without_anything_built():
    im = draw({"type": "story", "place": "shore", "time": "day"})
    r, g, b = im.getpixel((960, 700))
    assert b > r + 60
    r, g, b = im.getpixel((960, 1000))
    assert r > b + 40


def test_the_new_things_are_there():
    assert NEW <= set(things.THINGS)


def test_a_neanderthal_woman_has_no_beard():
    beard = (400, 640, 1520, 900)
    man, woman = (draw({"type": "face", "who": w}) for w in ("neanderthal", "neanderthalwoman"))
    assert near(man, beard, (0x7D, 0x3A, 0x1C)) > 2 * near(woman, beard, (0x7D, 0x3A, 0x1C))


@pytest.mark.parametrize("held", spec.CARRIED)
@pytest.mark.parametrize("do", ["stand", "walk", "sit"])
def test_somebody_small_can_be_carried(held, do):
    s = {"type": "story", "place": "shore", "cast": [{"who": "woman", "do": do, "wear": "furs"}]}
    with_child = {"type": "story", "place": "shore", "cast": [{"who": "woman", "do": do, "wear": "furs", "holds": held}]}
    assert draw(s).tobytes() != draw(with_child).tobytes()


def test_a_child_is_not_an_icon():
    with pytest.raises(PackError):
        draw({"type": "icons", "items": [{"icon": "child"}]})


def test_people_in_furs_sit_on_a_rock():
    def seat(**k):
        s = {"type": "story", "place": "shore", "time": "day", "cast": [{"who": "man", "do": "sit", **k}]}
        return near(draw(s), (760, 700, 1160, 960), (0x8A, 0x4B, 0x3A), 6)
    assert seat() > 500 > 50 > seat(wear="furs")
