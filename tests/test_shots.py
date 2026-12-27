import pytest

cairo = pytest.importorskip("cairo")

from PIL import Image, ImageChops  # noqa: E402

from ytvc.anim import render, spec, things  # noqa: E402
from ytvc.anim.draw import H, W  # noqa: E402
from ytvc.errors import PackError  # noqa: E402

from test_bold import bold, image  # noqa: E402

FACE = {"type": "face", "who": "man"}
IDEA = {"type": "idea", "thing": "brain", "label": "Your brain"}
SPLIT = {"type": "split", "items": [{"thing": "coffee", "label": "Coffee"}, {"who": "man", "mood": "angry"}, {"thing": "clock"}]}
ALONE = {"type": "alone", "who": "man", "tired": 3, "eyes": True}
SHOTS = {"face": FACE, "idea": IDEA, "split": SPLIT, "alone": ALONE}


def ok(s):
    spec.validate(s, "Scene 1", "bold")
    return image(bold(s))


@pytest.mark.parametrize("kind", SHOTS)
def test_every_shot_draws_and_moves(kind):
    s = SHOTS[kind]
    spec.validate(s, "Scene 1", "bold")
    a, b = image(bold(s), 1.0), image(bold(s), 2.0)
    assert ImageChops.difference(a, b).getbbox()
    colours = b.resize((96, 54)).getcolors(10000)
    assert colours is None or len(colours) > 20


@pytest.mark.parametrize("kind", SHOTS)
def test_the_shots_need_the_bold_style(kind):
    with pytest.raises(PackError, match='"style": "bold"'):
        spec.validate(SHOTS[kind], "Scene 1")


def test_every_person_has_their_own_face():
    assert len({ok(dict(FACE, who=w)).tobytes() for w in spec.WHO}) == len(spec.WHO)


def test_every_mood_looks_different():
    assert len({ok(dict(FACE, mood=m)).tobytes() for m in spec.FACE_MOODS}) == len(spec.FACE_MOODS)


@pytest.mark.parametrize("shot", spec.FACE_SHOTS)
def test_a_face_gets_more_tired_in_every_shot(shot):
    assert len({ok(dict(FACE, shot=shot, tired=n)).tobytes() for n in range(4)}) == 4


def test_every_face_shot_looks_different():
    assert len({ok(dict(FACE, shot=s)).tobytes() for s in spec.FACE_SHOTS}) == len(spec.FACE_SHOTS)


def test_eyes_blink_and_stay_shut_when_asleep():
    def eyes(t, **k):
        return image(bold(dict(FACE, shot="eyes", **k)), t).resize((48, 27))
    white = [sum(1 for p in eyes(t / 10).get_flattened_data() if min(p) > 215) for t in range(60)]
    assert min(white) == 0 < max(white)
    assert all(sum(1 for p in eyes(t / 4, mood="asleep").get_flattened_data() if min(p) > 215) == 0 for t in range(12))


def test_a_face_can_stand_to_the_side_to_leave_room_for_text():
    assert len({ok(dict(FACE, side=s)).tobytes() for s in ("left", "center", "right")}) == 3


def test_every_thing_draws_inside_its_circle():
    assert set(things.THINGS) == set(spec.THINGS)
    for name, draw in things.THINGS.items():
        for t in (0.0, 1.7, 5.0):
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 700, 700)
            c = cairo.Context(surf)
            c.translate(350, 350)
            draw(c, t)
            surf.flush()
            box = Image.frombuffer("RGBA", (700, 700), bytes(surf.get_data()), "raw", "BGRA", 0, 1).getchannel("A").point(
                lambda v: 255 * (v > 200)).getbbox()
            assert box, name
            assert box[0] >= 60 and box[1] >= 60 and box[2] <= 640 and box[3] <= 640, (name, box)


def test_an_idea_can_show_any_icon_and_colour():
    assert ok({"type": "idea", "thing": "train"}).tobytes() != ok({"type": "idea", "thing": "train", "tone": "green"}).tobytes()


def test_the_parts_of_a_split_come_in_one_after_another():
    s = bold(SPLIT)
    assert len(spec.parts(SPLIT)) == 3
    early, late = image(s, .6), image(s, 5.0)
    right = (W * 3 // 4, 0, W, H)
    assert max(early.crop(right).convert("L").getextrema()) < max(late.crop(right).convert("L").getextrema())


@pytest.mark.parametrize("s, message", [
    (dict(FACE, who="robot"), 'unknown who "robot"'), (dict(FACE, mood="bored"), 'unknown mood "bored"'),
    (dict(FACE, shot="feet"), 'unknown shot "feet"'), (dict(FACE, side="up"), 'unknown side "up"'),
    (dict(FACE, tired=5), '"tired" must be'), (dict(FACE, wear="tartan"), 'unknown wear "tartan"'),
    (dict(IDEA, thing="unicorn"), 'unknown thing "unicorn"'), (dict(IDEA, tone="beige"), 'unknown tone "beige"'),
    ({"type": "split", "items": [{"thing": "coffee"}]}, "2-3 items"), ({"type": "split", "items": [{"label": "a"}] * 2}, "needs a \"thing\" or a \"who\""),
    ({"type": "split", "items": [{"thing": "coffee", "who": "man"}] * 2}, "needs a \"thing\" or a \"who\""),
    (dict(ALONE, eyes="yes"), '"eyes" must be true or false'), (dict(ALONE, mood="asleep"), 'unknown mood "asleep"'),
    (dict(ALONE, do="fly"), 'unknown do "fly"'),
])
def test_wrong_shots_are_refused_with_a_clear_message(s, message):
    with pytest.raises(PackError, match=message):
        spec.validate(s, "Scene 1", "bold")


@pytest.mark.parametrize("kind", SHOTS)
def test_every_shot_works_in_a_short(kind):
    s = bold(SHOTS[kind])
    data = render.draw_portrait_frame((s, 6.0, [.3 + i * .8 for i in range(len(spec.parts(s)))], 3.0))
    im = Image.frombuffer("RGBA", (render.PW, render.PH), data, "raw", "BGRA", 0, 1)
    assert im.getchannel("A").getextrema() == (255, 255)
    assert len(im.convert("RGB").resize((54, 96)).getcolors(10000)) > 20


def test_nobody_wears_a_hat_in_bed():
    def hat(shot):
        im = image(bold(dict(FACE, who="elder", shot=shot)))
        return sum(1 for r, g, b in im.get_flattened_data() if r > 240 and 185 < g < 210 and 80 < b < 110)     # its yellow band
    assert hat("bust") > 2000 and hat("bed") == 0


def _middle(im, bright):
    """Mean x of the pixels brighter than the ground."""
    im = im.convert("L").resize((192, 108))
    xs = [i % 192 for i, v in enumerate(im.get_flattened_data()) if v > bright]
    return sum(xs) / len(xs) / 192


@pytest.mark.parametrize("s", [{"type": "idea", "thing": "coffee"}, dict(FACE, shot="bed", mood="surprised"), FACE])
def test_the_picture_makes_room_for_a_text_beside_it(s):
    def at(side):
        pop = {"kind": "word", "text": "x", "side": side, "at": "later"}
        spec_ = dict(bold(s), pops=[pop])
        return _middle(Image.frombuffer("RGBA", (W, H), render.draw_frame((spec_, 9.0, [8.5], 3.0)), "raw", "BGRA", 0, 1), 170)
    assert at("right") < _middle(image(bold(s), 3.0), 170) - .05
    assert at("left") > _middle(image(bold(s), 3.0), 170) + .05


def test_a_day_ribbon_does_not_cover_the_face():
    pop = {"kind": "day", "text": "Day 3", "at": "later"}
    im = Image.frombuffer("RGBA", (W, H), render.draw_frame((dict(bold(FACE), pops=[pop]), 9.0, [8.5], 3.0)), "raw", "BGRA", 0, 1)
    ground = im.convert("RGB").crop((760, 0, 1160, 190)).getchannel("G")
    assert min(ground.get_flattened_data()) > 35                    # no dark hair up there


def test_a_split_never_waits_with_an_empty_black_hole():
    im = image(bold(SPLIT), .6)
    for x in (W // 6, W // 2, W * 5 // 6):
        assert max(im.getpixel((x, 60))) > 60
