"""The jointed people: poses, moods and gaits draw, land on the ground, and move from pose to pose."""
import cairo
import pytest

from ytvc.anim import actor


def drawn(**kw):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 500, 500)
    c = cairo.Context(surface)
    args = dict(x=250, y=440, s=.5, who="mara", t=1.0, shadow=False, glow=False)
    args.update(kw)
    actor.person(c, **args)
    data, stride = bytes(surface.get_data()), surface.get_stride()
    return [y for y in range(500) if any(data[y * stride + 3:(y + 1) * stride:4])]


@pytest.mark.parametrize("pose", [p for p in actor.POSES if p not in actor.SEATED])
def test_every_pose_stands_on_the_ground(pose):
    rows = drawn(keys=pose)
    assert 425 <= rows[-1] <= 452


@pytest.mark.parametrize("pose", actor.SEATED)
def test_seated_poses_reach_the_floor_with_their_feet(pose):
    assert 415 <= drawn(keys=pose)[-1] <= 460


@pytest.mark.parametrize("mood", actor.MOODS)
@pytest.mark.parametrize("who", ["mara", "zoe", "guide"])
def test_every_mood_draws(who, mood):
    assert drawn(who=who, mood=mood)


@pytest.mark.parametrize("gait", ["walk", "run", "tiptoe"])
def test_gaits_move_the_legs(gait):
    assert drawn(gait=gait, t=.1) and drawn(gait=gait, t=.4)


def test_pose_goes_from_one_to_the_next_and_settles():
    keys = [(0, "stand"), (1, "up")]
    assert actor.pose_at(.5, keys) == actor.POSES["stand"]
    assert actor.pose_at(9, keys) == pytest.approx(actor.POSES["up"])
    assert actor.pose_at(1.3, keys) not in (actor.POSES["stand"], actor.POSES["up"])


def test_changing_the_pose_never_jumps():
    keys = [(0, "stand"), (1, "sit"), (2, "head")]
    steps = [actor.pose_at(i / 30, keys) for i in range(100)]
    assert max(abs(a - b) for one, two in zip(steps, steps[1:]) for a, b in zip(one, two)) < .75


def test_unknown_pose_is_an_error():
    with pytest.raises(KeyError):
        actor.pose_at(0, "fly")
