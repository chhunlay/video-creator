import json

import pytest

pytest.importorskip("cairo")

from PIL import Image  # noqa: E402

from ytvc import story  # noqa: E402
from ytvc.anim import render, spec  # noqa: E402
from ytvc.anim.draw import H, W  # noqa: E402
from ytvc.errors import PackError  # noqa: E402

from test_anim import SAMPLES  # noqa: E402

TALK = {"type": "story", "place": "home", "time": "night",
        "cast": [{"who": "man", "do": "talk", "say": "Who is that?"}, {"who": "elder", "holds": "radio"}]}


def bold(s):
    return dict(s, _style="bold")


def image(s, t=2.0, dur=6.0, size=(W, H), draw=render.draw_frame):
    rev = [0.3 + i * 0.8 for i in range(len(spec.parts(s)))]
    return Image.frombuffer("RGBA", size, draw((s, dur, rev, t)), "raw", "BGRA", 0, 1).convert("RGB")


def write_story(tmp_path, scenes, **extra):
    (tmp_path / "story.json").write_text(json.dumps({"title": "T", "chapters": [{"n": 1}], "scenes": scenes, **extra}))
    return story.load(tmp_path / "story.json")


@pytest.mark.parametrize("kind", SAMPLES)
def test_every_scene_type_has_a_bold_look(kind):
    s = SAMPLES[kind]
    assert image(s).tobytes() != image(bold(s)).tobytes()


@pytest.mark.parametrize("place", spec.PLACES)
def test_every_place_looks_different_by_day_sunset_and_night(place):
    looks = {image(bold({"type": "story", "place": place, "time": t})).tobytes() for t in spec.TIMES}
    assert len(looks) == len(spec.TIMES)


@pytest.mark.parametrize("who", spec.WHO)
def test_every_character_can_do_everything(who):
    looks = {image(bold({"type": "story", "place": "street", "cast": [{"who": who, "do": do}]}), 3.0).tobytes()
             for do in spec.ACTIONS}
    assert len(looks) == len(spec.ACTIONS)


@pytest.mark.parametrize("mood", spec.MOODS)
def test_moods_show_on_the_face(mood):
    s = {"type": "story", "place": "home", "cast": [{"who": "woman", "mood": mood}]}
    other = "sad" if mood != "sad" else "happy"
    assert image(bold(s)).tobytes() != image(bold(dict(s, cast=[{"who": "woman", "mood": other}]))).tobytes()


def test_the_speech_bubble_waits_for_its_phrase():
    s = bold(TALK)
    assert spec.parts(s) == [TALK["cast"][0]]
    white = lambda t: sum(p == (255, 255, 255) for p in image(s, t).get_flattened_data())
    assert white(2.0) > white(0.1) + 10000


def test_drawing_the_same_moment_twice_gives_the_same_picture():
    s = bold({"type": "story", "place": "countryside", "cast": [{"who": "elder", "do": "walk"}]})
    assert image(s, 1.7).tobytes() == image(s, 1.7).tobytes()


def test_the_story_style_reaches_every_animation(tmp_path):
    scenes = [{"scene": 1, "chapter": 1, "anim": SAMPLES["icons"]}, {"scene": 2, "chapter": 1, "from": "x", "anim": TALK}]
    assert [s.anim["_style"] for s in write_story(tmp_path, scenes, style="bold").scenes] == ["bold", "bold"]


def test_classic_stories_are_left_alone(tmp_path):
    st = write_story(tmp_path, [{"scene": 1, "chapter": 1, "anim": SAMPLES["icons"]}])
    assert st.scenes[0].anim == SAMPLES["icons"]


@pytest.mark.parametrize("style, anim, message", [
    ("neon", SAMPLES["icons"], "unknown style \"neon\""),
    (None, TALK, "needs \"style\": \"bold\""),
    (None, {"type": "person", "who": "woman"}, "needs \"style\": \"bold\""),
    ("bold", dict(TALK, place="castle"), "unknown place \"castle\""),
    ("bold", dict(TALK, time="noon"), "unknown time \"noon\""),
    ("bold", dict(TALK, cast=[{"who": "dog"}]), "unknown who \"dog\""),
    ("bold", dict(TALK, cast=[{"who": "man", "do": "fly"}]), "unknown do \"fly\""),
    ("bold", dict(TALK, cast=[{"who": "man", "holds": "sword"}]), "unknown icon \"sword\""),
    ("bold", dict(TALK, cast=[{"who": "man"}] * 4), "at most 3"),
    ("bold", dict(TALK, cast=[{"who": "man", "at": "x"}]), "\"at\" needs \"say\""),
    ("bold", dict(TALK, cast=[{"do": "walk"}]), "needs \"who\""),
    ("bold", {"type": "person", "who": "dog"}, "unknown who \"dog\""),
])
def test_mistakes_are_named(tmp_path, style, anim, message):
    with pytest.raises(PackError, match=message):
        write_story(tmp_path, [{"scene": 1, "chapter": 1, "anim": anim}], **({"style": style} if style else {}))


@pytest.mark.parametrize("s", [TALK, SAMPLES["person"], SAMPLES["icons"], {"type": "story", "place": "seabed"}])
def test_shorts_fill_the_tall_frame(s):
    im = image(bold(s), size=(render.PW, render.PH), draw=render.draw_portrait_frame)
    for y in (5, render.PH - 5):
        assert max(im.getpixel((540, y))) > 0


def test_maps_come_in_day_sunset_and_night():
    looks = {image(bold(dict(SAMPLES["map"], **bg))).tobytes() for bg in ({}, {"bg": "sky"}, {"bg": "night"})}
    assert len(looks) == 3


def test_a_route_stays_alive_after_it_arrives():
    """Lights keep running along the line, so a long scene does not freeze."""
    s = bold({"type": "map", "items": [{"route": ["London", "New York"]}]})
    a, b = (image(s, t, dur=9.0).crop((500, 150, 1400, 500)) for t in (7.0, 7.4))
    changed = sum(max(abs(p - q) for p, q in zip(x, y)) > 60 for x, y in zip(a.get_flattened_data(), b.get_flattened_data()))
    assert changed > 150


@pytest.mark.parametrize("name", spec.ICON_NAMES)
def test_bold_icons_have_light_and_shadow_but_the_same_outline(name):
    import cairo

    from ytvc.anim import icons, parts

    def drawn(draw):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 300)
        draw(cairo.Context(surf), name, 150, 150, 200)
        surf.flush()
        return Image.frombuffer("RGBA", (300, 300), bytes(surf.get_data()), "raw", "BGRA", 0, 1)
    flat, lit = drawn(icons.icon), drawn(parts.icon)
    off = max(abs(a - b) for a, b in zip(flat.getchannel("A").get_flattened_data(), lit.getchannel("A").get_flattened_data()))
    assert off <= 3
    assert flat.convert("RGB").tobytes() != lit.convert("RGB").tobytes()


def test_wear_changes_the_clothes():
    def scene(**extra):
        return bold({"type": "story", "place": "street", "cast": [dict({"who": "woman"}, **extra)]})
    assert len({image(scene(**w)).tobytes() for w in ({}, {"wear": "blue"}, {"wear": "green"})}) == 3


def test_an_unknown_clothes_colour_is_refused():
    with pytest.raises(PackError, match='unknown wear "tartan"'):
        spec.validate({"type": "story", "place": "street", "cast": [{"who": "woman", "wear": "tartan"}]}, "Scene 1", "bold")


@pytest.mark.parametrize("who", spec.WHO)
def test_a_speech_bubble_stays_clear_of_the_heading(who):
    def top(**extra):
        s = {"type": "story", "place": "shop", "title": "The oldest payment system", "cast": [dict({"who": who}, **extra)]}
        return image(bold(s), 5.0).crop((0, 0, W, 175)).tobytes()
    assert top() == top(say="Pay me tomorrow.")


@pytest.mark.parametrize("place", ["countryside", "street", "ocean", "home"])
def test_an_aurora_colours_the_night_sky(place):
    night, aurora = (image(bold({"type": "story", "place": place, "time": t})) for t in ("night", "aurora"))
    assert night.tobytes() != aurora.tobytes()


def test_an_aurora_needs_a_place_with_a_sky():
    spec.validate({"type": "story", "place": "street", "time": "aurora"}, "Scene 1", "bold")
    with pytest.raises(PackError, match="aurora.*can only be seen from"):
        spec.validate({"type": "story", "place": "seabed", "time": "aurora"}, "Scene 1", "bold")


@pytest.mark.parametrize("name", ["train", "sun", "telegraph", "hook", "drive"])
def test_the_new_icons_can_be_used(name):
    spec.validate({"type": "icons", "items": [{"icon": name}]}, "Scene 1")


@pytest.mark.parametrize("who", spec.WHO)
def test_each_tired_level_looks_different(who):
    def scene(**extra):
        return image(bold({"type": "story", "place": "home", "cast": [dict({"who": who}, **extra)]})).tobytes()
    assert scene() == scene(tired=0)
    assert len({scene(tired=n) for n in range(4)}) == 4


@pytest.mark.parametrize("level", [-1, 4, 1.5, "very", True, None])
def test_an_unknown_tired_level_is_refused(level):
    with pytest.raises(PackError, match='"tired" must be 0, 1, 2 or 3'):
        spec.validate({"type": "story", "place": "home", "cast": [{"who": "man", "tired": level}]}, "Scene 1", "bold")


def test_everybody_in_the_cast_list_can_be_drawn_and_told_apart():
    from ytvc.anim import cast
    assert set(spec.WHO) == set(cast.PEOPLE) and {"teen", "host", "scientist"} <= set(spec.WHO)
    looks = {image(bold({"type": "story", "place": "street", "cast": [{"who": w, "wear": "blue"}]})).tobytes() for w in spec.WHO}
    assert len(looks) == len(spec.WHO)


@pytest.mark.parametrize("name", ["microphone", "clipboard"])
def test_the_radio_and_science_props_can_be_used(name):
    s = {"type": "icons", "items": [{"icon": name}]}
    spec.validate(s, "Scene 1")
    assert image(s).tobytes() != image({"type": "icons", "items": [{"icon": "phone"}]}).tobytes()


NEW_PLACES = ("bedroom", "lab", "studio", "ice", "mind")


@pytest.mark.parametrize("place", NEW_PLACES)
def test_a_new_place_can_be_used_and_moves(place):
    s = bold({"type": "story", "place": place, "time": "night"})
    spec.validate({"type": "story", "place": place, "time": "night"}, "Scene 1", "bold")
    assert image(s, 1.0).tobytes() != image(s, 2.0).tobytes()


@pytest.mark.parametrize("place", ("bedroom", "ice"))
def test_an_aurora_can_be_seen_from_the_new_places_with_a_sky(place):
    spec.validate({"type": "story", "place": place, "time": "aurora"}, "Scene 1", "bold")
