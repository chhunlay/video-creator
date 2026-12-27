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
