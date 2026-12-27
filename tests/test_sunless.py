import pytest

pytest.importorskip("cairo")

from ytvc.anim import spec  # noqa: E402
from ytvc.errors import PackError  # noqa: E402

from test_bold import bold, image  # noqa: E402


def scene(place, time, t=2.0, **k):
    s = dict(type="story", place=place, time=time, **k)
    spec.validate(s, "Scene 1", "bold")
    return image(bold(s), t).convert("RGB")


def pixels(im, box):
    return list(im.crop(box).get_flattened_data())


def test_a_world_without_a_sun_has_no_moon_but_stars():
    orb = (1330, 200, 1470, 340)
    assert sum(min(p) > 180 for p in pixels(scene("countryside", "night"), orb)) > 5000
    dark = scene("countryside", "dark")
    assert sum(min(p) > 180 for p in pixels(dark, orb)) < 200
    assert sum(min(p) > 180 for p in pixels(dark, (0, 0, 1920, 400))) > 300


def test_the_frozen_world_lies_under_snow():
    ground = (0, 930, 1920, 1060)
    def light(time):
        px = pixels(scene("countryside", time), ground)
        return sum(sum(p) for p in px) / len(px) / 3
    assert light("frozen") > light("dark") + 50


def test_the_sun_of_the_year_536_is_weak():
    orb = (1360, 230, 1440, 310)
    def light(time):
        px = pixels(scene("countryside", time), orb)
        return sum(sum(p) for p in px) / len(px) / 3
    assert light("dim") < light("day") - 40


@pytest.mark.parametrize("time", spec.SKY_TIMES)
def test_special_skies_need_a_place_with_a_sky(time):
    looks = {scene(p, time).tobytes() for p in spec.SKY_PLACES}
    assert len(looks) == len(spec.SKY_PLACES)
    with pytest.raises(PackError, match="can only be seen from"):
        scene("lab", time)


@pytest.mark.parametrize("place", spec.SKY_PLACES)
def test_every_special_sky_looks_different(place):
    assert len({scene(place, t).tobytes() for t in spec.TIMES + spec.SKY_TIMES}) == len(spec.TIMES + spec.SKY_TIMES)


def warm(im, box):
    return sum(r > 200 and g > 170 and b < 190 for r, g, b in pixels(im, box))


@pytest.mark.parametrize("place,box", [("street", (0, 400, 1920, 880)), ("home", (1540, 370, 1760, 505)), ("bedroom", (1670, 555, 1820, 670))])
def test_a_power_cut_puts_the_lights_out(place, box):
    lit = warm(scene(place, "frozen"), box)
    assert lit > 4000
    assert warm(scene(place, "frozen", lights=False), box) < lit / 20          # what is left is yellow paint


def test_lights_is_true_or_false_and_only_where_there_are_lamps():
    with pytest.raises(PackError, match="lights"):
        scene("street", "dark", lights="off")
    with pytest.raises(PackError, match="lights"):
        scene("ocean", "dark", lights=False)


def test_the_valley_has_its_mirrors_only_by_day():
    first = (1355, 310, 1435, 385)
    def light(time):
        return sum(min(p) > 110 for p in pixels(scene("valley", time), first))
    assert light("day") > 2500
    assert light("sunset") < 300 and light("night") < 300


def test_no_sun_rays_reach_the_deep_sea_in_the_dark():
    assert scene("seabed", "dark").tobytes() != scene("seabed", "night").tobytes()
    px = pixels(scene("seabed", "dark"), (0, 0, 1920, 500))
    assert sum(sum(p) for p in px) / len(px) / 3 < 14
    with pytest.raises(PackError, match="can only be seen from"):
        scene("seabed", "frozen")
