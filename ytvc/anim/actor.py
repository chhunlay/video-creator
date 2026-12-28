"""People with joints: they go from one pose to the next, land on the ground by themselves, and show what they feel."""
import math

from . import draw as d, faces, light, move
from .cast import blob, d_mix, fill, limb, rgb

sin, cos, pi = math.sin, math.cos, math.pi
UPPER, FORE, THIGH, SHIN, BACK, NECK = 78, 72, 98, 96, 150, 66                 # lengths at scale 1; a person is about 520 tall
INK = "#24103a"

# skin, hair, hairstyle, top, legs, shoes, and what makes this person easy to know again
LOOKS = {
    "mara": dict(skin="#d99a72", hair="#4a2b3f", style="bun", top="#5f86c9", legs="#33406f", shoe="#f0e6d6"),
    "tom": dict(skin="#f0bd98", hair="#c9622f", style="short", top="#3fa88a", legs="#5b4a6f", shoe="#fff0d8", glasses=True),
    "zoe": dict(skin="#8f5a42", hair="#2a1730", style="puffs", top="#ffb52e", legs="#3f5fb0", shoe="#ff6f7f"),
    "ravi": dict(skin="#b87850", hair="#1f1430", style="short", top="#7a5fc0", legs="#2f3a5f", shoe="#e8e6f7", beard=True),
    "sam": dict(skin="#e6ab84", hair="#8f94a8", style="short", top="#6f8a4f", legs="#4a4038", shoe="#5a3a2a"),
    "ines": dict(skin="#c98560", hair="#3a1a2a", style="long", top="#f0506f", legs="#4a2f6f", shoe="#ffd45c"),
    "ben": dict(skin="#f2c4a2", hair="#6b4326", style="messy", top="#e8794a", legs="#3a5a80", shoe="#fff0d8"),
    "lin": dict(skin="#efc09a", hair="#1c1530", style="bob", top="#8fd0c0", legs="#3a3560", shoe="#e4304f"),
    "ada": dict(skin="#a56a4a", hair="#5a2a1f", style="long", top="#d9a8e8", legs="#5f6fb0", shoe="#fff0d8"),
    "nora": dict(skin="#f0b894", hair="#d9402f", style="bob", top="#2f9ab0", legs="#2f2a55", shoe="#ffc14d"),
    "omar": dict(skin="#8a5540", hair="#1a1028", style="curly", top="#c9b04a", legs="#3f3a5a", shoe="#d6deee"),
    "kim": dict(skin="#e0a580", hair="#6f4fa8", style="bun", top="#7fb0e8", legs="#6b3f5f", shoe="#fff0d8"),
    "guide": dict(skin="#c98a63", hair="#f2f0ff", style="short", top="#8a1fb0", legs="#2a1f4f", shoe="#ffd45c", scarf="#ffd45c"),
}


def _p(lean=0.0, head=0.0, near=(.12, .22), far=(-.10, .10), leg=(.07, .02), back=(-.09, -.05), roll=0.0, shrug=0.0):
    return (lean, head, *near, *far, *leg, *back, roll, shrug)


# every angle is measured from straight down, forward is positive: (upper arm, forearm), (thigh, shin)
POSES = {
    "stand": _p(),
    "proud": _p(-.06, -.10, (-.30, 1.15), (.32, -1.05)),
    "slump": _p(.24, .42, (.02, .10), (-.02, .06), (.10, -.06), (-.04, -.12), shrug=.3),
    "shrink": _p(.22, .30, (.55, 2.30), (.42, 2.10), (.10, -.05), (-.02, -.10), shrug=1),
    "sit": _p(.04, .02, (.35, 1.15), (.25, 1.00), (1.50, .05), (1.42, .10)),
    "sitslump": _p(.36, .46, (.42, .90), (.30, .75), (1.50, .05), (1.42, .10), shrug=.4),
    "chin": _p(.30, .16, (.95, 2.75), (.55, 1.30), (1.50, .05), (1.42, .10)),
    "hug": _p(.34, .50, (1.05, 1.62), (.95, 1.50), (2.42, .42), (2.34, .36), shrug=.6),
    "kneel": _p(.16, .22, (.75, 1.35), (.60, 1.20), (.12, -1.45), (.02, -1.50)),
    "lie": _p(0, .10, (.12, .18), (-.05, .05), (.05, .02), (-.02, -.02), roll=-pi / 2),
    "curl": _p(.40, .55, (1.10, 1.70), (.90, 1.50), (1.70, -.30), (1.60, -.35), roll=-pi / 2),
    "reach": _p(.14, -.02, (1.55, 1.60), (-.15, .10), (.22, .02), (-.22, -.12)),
    "both": _p(.12, 0, (1.45, 1.55), (1.32, 1.45), (.20, .02), (-.20, -.10)),
    "up": _p(-.08, -.16, (2.40, 2.70), (-2.40, -2.70), (.14, .02), (-.16, -.06)),
    "wave": _p(-.02, -.05, (2.10, 2.95), (-.10, .10)),
    "head": _p(.16, .30, (1.75, 2.95), (1.55, 2.80), (.10, -.02), (-.08, -.10), shrug=.7),
    "sithead": _p(.40, .42, (1.55, 2.95), (1.40, 2.80), (1.50, .05), (1.42, .10), shrug=.7),
    "ears": _p(.20, .20, (1.95, 3.25), (-1.95, -3.25), (.12, -.06), (-.08, -.14), shrug=.8),
    "chest": _p(.20, .12, (.35, 2.25), (.15, .55), (.22, -.10), (-.20, -.25), shrug=.8),
    "phone": _p(.10, .34, (.35, 1.95), (-.08, .12)),
    "point": _p(.02, 0, (1.58, 1.62), (-.12, .12)),
    "hold": _p(-.04, 0, (.60, 1.70), (.45, 1.60)),
    "lean": _p(.30, .10, (1.25, 1.75), (-.20, .05), (.30, .05), (-.30, -.20)),
    "back": _p(-.30, -.10, (1.15, 1.85), (.95, 1.75), (.35, .05), (-.15, -.35)),
    "spread": _p(-.05, -.12, (1.45, 1.75), (-1.45, -1.75), (.18, .03), (-.18, -.05)),
}
SEATED = ("sit", "sitslump", "chin", "sithead")
MOODS = ("calm", "happy", "sad", "worried", "scared", "angry", "tired", "asleep", "empty", "wild")


def pose_at(t, keys):
    """
    The joint angles at a time.

    Parameters:
    keys (str | list): A pose, or [(seconds, pose), ...]: at each time the body starts to move to that pose. It dips a little the other way first,
        swings a little too far, and settles.
    """
    if isinstance(keys, str):
        return POSES[keys]
    now = POSES[keys[0][1]]
    for i, (start, name) in enumerate(keys[1:]):
        if t <= start:
            break
        want = POSES[name]
        x = d.clamp((t - start) / .62)
        k = 1 - (1 - x) ** 3 * cos(x * 4.2) - .10 * sin(min(1, x / .3) * pi) * (x < .3)
        now = tuple(a + (b - a) * k for a, b in zip(now, want))
    return now


def _seat(t, keys, seat):
    """How high the hips rest on furniture: only as far as the pose is a seated one."""
    if isinstance(keys, str):
        return seat if keys in SEATED else 0.0
    value = float(keys[0][1] in SEATED)
    for start, name in keys[1:]:
        value += (float(name in SEATED) - value) * d.smooth(d.clamp((t - start) / .45))
    return seat * value


def _end(x, y, a, ln):
    return x + ln * sin(a), y + ln * cos(a)


def person(c, x, y, s, who, t, keys="stand", mood="calm", left=False, gait=None, pace=1.0, seat=104, look=(0, 0), talk=False, near=None, tint=None,
           shake=0.0, shadow=True, glow=True):
    """
    Draws somebody whose lowest point stands on y.

    Parameters:
    who (str): One of LOOKS.
    keys: A pose or a list of (seconds, pose), see pose_at().
    mood (str): One of MOODS.
    gait (str): "walk", "run" or "tiptoe": the legs step by themselves, over the pose of the arms for "tiptoe".
    pace (float): How fast the steps are.
    seat (float): Height of the seat for seated poses, at scale 1.
    near (callable): Draws what the front hand holds, called with (c) at the hand.
    tint (tuple): (colour, 0-1): the light of the room on the whole person.
    shake (float): 0-1, trembling.
    glow (bool): Give the body the bright edge of the scene's light.
    """
    lean, tilt, nu, nf, fu, ff, lt, ls, bt, bs, roll, shrug = pose_at(t, keys)
    bob = 0.0
    if gait:
        ph = t * {"walk": 5.6, "run": 11.5, "tiptoe": 3.6}[gait] * pace
        big = {"walk": .52, "run": .95, "tiptoe": .42}[gait]
        a, b = sin(ph), sin(ph + pi)
        lt, bt = big * a + (.12 if gait == "run" else 0), big * b + (.12 if gait == "run" else 0)
        bend = {"walk": .75, "run": 1.55, "tiptoe": 1.1}[gait]
        ls, bs = lt - bend * max(.06, cos(ph)), bt - bend * max(.06, cos(ph + pi))
        if gait != "tiptoe":
            swing = {"walk": .55, "run": 1.0}[gait]
            nu, fu = swing * b, swing * a
            nf, ff = nu + (.35 if gait == "walk" else 1.35), fu + (.35 if gait == "walk" else 1.35)
        lean += {"walk": .05, "run": .24, "tiptoe": .16}[gait]
        bob = -10 * abs(cos(ph)) * (2.2 if gait == "run" else 1)
    k = move.kick(t)
    breath = sin(t * (2.0 if mood not in ("scared", "wild") else 5.2) + len(who))
    lean += .012 * breath + .05 * k
    tilt += .035 * sin(t * .9 + len(who) * 2) + .06 * k
    nu += .03 * sin(t * 1.3)
    fu += .03 * sin(t * 1.1 + 1)
    p = LOOKS[who]
    # joints around the hips at (0, 0)
    hip = 0, 0
    neck = BACK * sin(lean), -BACK * cos(lean)
    knee1, knee2 = _end(8, 6, lt, THIGH), _end(-10, 6, bt, THIGH)
    foot1, foot2 = _end(*knee1, ls, SHIN), _end(*knee2, bs, SHIN)
    lift = 9 * shrug
    sh1, sh2 = (neck[0] + 8, neck[1] + 22 - lift), (neck[0] - 12, neck[1] + 24 - lift)
    el1, el2 = _end(*sh1, nu, UPPER), _end(*sh2, fu, UPPER)
    ha1, ha2 = _end(*el1, nf, FORE), _end(*el2, ff, FORE)
    points = ((hip, 40), (knee1, 20), (knee2, 20), (foot1, 13), (foot2, 13), (neck, 46))
    cr, sr = cos(roll), sin(roll)
    low = max(px * sr + py * cr + r for (px, py), r in points)
    high = _seat(t, keys, seat)
    if high > 0:
        low = max(low * (1 - high / max(seat, 1)), high + 30 if high > seat * .5 else low)
    c.save()
    c.translate(x + shake * 3.2 * sin(t * 43), y + shake * 1.6 * sin(t * 51 + 1))
    c.scale(-s if left else s, s)
    if shadow:
        c.save()
        c.scale(1, .14)
        d.circle(c, 10 - 60 * abs(sr), 0, 96 + 120 * abs(sr))
        c.restore()
        fill(c, light.air()["shade"], .38)
    c.translate(0, -low + bob)
    c.rotate(roll)

    def body(c):
        c.push_group()
        skin, dark = p["skin"], d_mix(p["skin"], "#5a1f4a", .30)
        top, shade = p["top"], d_mix(p["top"], "#1f1050", .34)
        legs, legs2 = p["legs"], d_mix(p["legs"], "#0f0830", .38)
        limb(c, [sh2, el2], 31, shade)                                        # far arm
        limb(c, [el2, ha2], 25, shade)
        d.circle(c, *ha2, 16)
        fill(c, dark)
        for knee, foot, sa, col in ((knee2, foot2, bs, legs2), (knee1, foot1, ls, legs)):
            limb(c, [(-8 if col == legs2 else 6, -2), knee], 44, col)
            limb(c, [knee, foot], 33, col)
            c.save()
            c.translate(*foot)
            c.rotate(-sa * .55 - roll * .1)
            blob(c, [(-17, -10), (8, -14), (40, 2), (38, 13), (-18, 13)])
            fill(c, p["shoe"] if col == legs else d_mix(p["shoe"], "#1f1050", .35))
            c.restore()
        c.save()                                                              # the trunk bends with the lean
        c.rotate(lean)
        blob(c, [(-34, -BACK + 4), (26, -BACK), (50, -BACK + 30), (50, -50), (46, 18), (0, 30), (-46, 18), (-50, -50), (-50, -BACK + 34)])
        fill(c, top)
        blob(c, [(-34, -BACK + 6), (-14, -BACK + 10), (-24, -70), (-18, 24), (-46, 18), (-50, -50), (-50, -BACK + 34)])
        fill(c, shade)
        if p.get("scarf"):
            blob(c, [(-34, -BACK - 6), (30, -BACK - 10), (40, -BACK + 14), (-30, -BACK + 20)])
            fill(c, p["scarf"])
            limb(c, [(-26, -BACK + 10), (-48 - 5 * sin(t * 3), -BACK + 70)], 18, p["scarf"])
        c.restore()
        limb(c, [neck, (neck[0] + 8 * sin(lean), neck[1] - 20)], 26, dark)
        c.save()
        c.translate(neck[0] + NECK * sin(lean + tilt * .5) + 4, neck[1] - NECK * cos(lean + tilt * .5) + lift * .4)
        c.rotate(lean * .45 + tilt * .8)
        _head(c, p, who, t, mood, look, talk)
        c.restore()
        if near:
            c.save()
            c.translate(*ha1)
            c.rotate(-roll)
            near(c)
            c.restore()
        limb(c, [sh1, el1], 33, d_mix(top, "#ffffff", .10))                   # near arm, over everything
        limb(c, [el1, ha1], 27, d_mix(top, "#ffffff", .10))
        d.circle(c, *ha1, 17)
        fill(c, skin)
        if tint:
            c.set_operator(light.cairo.OPERATOR_ATOP)
            c.set_source_rgba(*rgb(tint[0]), tint[1])
            c.paint()
        c.pop_group_to_source()
        c.paint()
    if glow and s >= .3:
        light.lit(c, body, s)
    else:
        body(c)
    c.restore()


def _head(c, p, who, t, mood, look, talk):
    """The head, about 116 wide, turned a little to the front; its middle is (0, 0)."""
    hair, hair2, skin = p["hair"], d_mix(p["hair"], "#ffffff", .16), p["skin"]
    style, sway = p["style"], 3 * sin(t * 1.7)
    if style == "long":
        blob(c, [(-58, -40), (0, -70), (54, -30), (44, 40), (52 + sway, 104), (-10, 112), (-74 + sway, 100), (-66, 30)])
        fill(c, hair)
    elif style == "bun":
        d.circle(c, -30 + sway * .4, -70, 29)
        fill(c, hair)
    elif style == "puffs":
        for q in (-1, 1):
            d.circle(c, q * 52 - 6 + sway * .4, -46, 34)
            fill(c, hair)
    elif style == "bob":
        blob(c, [(-62, -30), (-4, -68), (56, -28), (58, 36), (40, 52), (-44, 56), (-68, 36)])
        fill(c, hair)
    faces.squircle(c, 0, 0, 52, 57, 2.3)
    fill(c, skin)
    faces.squircle(c, -44, 10, 13, 17)                                        # ear
    fill(c, d_mix(skin, "#5a1f4a", .16))
    c.save()
    faces.squircle(c, 0, 0, 52, 57, 2.3)
    c.clip()
    blob(c, [(-60, -70), (-24, -70), (-34, 0), (-20, 70), (-60, 70)])
    fill(c, "#7a2f5a", .16)
    if p.get("beard"):
        blob(c, [(-54, 10), (-22, 26), (12, 18), (38, 22), (54, 8), (50, 64), (-50, 64)])
        fill(c, hair)
    c.restore()
    if style in ("short", "messy", "curly"):
        blob(c, [(-58, 6), (-62, -34), (-30, -70), (22, -72), (54, -42), (50, -20), (16, -36), (-26, -28), (-40, 4)])
        fill(c, hair)
        if style == "messy":
            for a in (-44, -22, 2, 26, 44):
                d.poly(c, [(a - 13, -50), (a + 13, -52), (a + 8 + sway, -86 + abs(a) * .35)])
                fill(c, hair)
        elif style == "curly":
            for i in range(7):
                d.circle(c, -54 + i * 17, -44 - 22 * sin(pi * i / 6), 19)
                fill(c, hair if i % 2 else hair2)
    else:
        blob(c, [(-56, 10), (-60, -36), (-20, -68), (28, -66), (56, -34), (52, -4), (30, -34), (-14, -30), (-40, -6)])
        fill(c, hair)
        blob(c, [(-34, -48), (0, -62), (30, -54), (8, -48)])
        fill(c, hair2)
    _face(c, p, who, t, mood, look, talk)


def _face(c, p, who, t, mood, look, talk):
    ox, oy = 10 + 7 * look[0], 4 + 6 * look[1]
    shut = 1.0 if mood == "asleep" else faces.blink(t + len(who) * 1.7, 0)
    wide = {"scared": 1.32, "wild": 1.25, "tired": .62, "empty": .72, "sad": .85}.get(mood, 1.0)
    for q in (-1, 1):
        ex = ox + q * 20
        if shut > .6:
            c.move_to(ex - 8, oy)
            c.curve_to(ex - 4, oy + 6, ex + 4, oy + 6, ex + 8, oy)
            d.stroke(c, rgb(INK), 4.5)
            continue
        if mood in ("scared", "wild", "worried"):
            faces.squircle(c, ex, oy, 12.5 * min(wide, 1.2), 15 * wide, 2.2)
            fill(c, "#fffdf6")
            d.circle(c, ex + 3 * look[0], oy + 3 * look[1], 6.2 if mood == "scared" else 7.5)
            fill(c, INK)
        else:
            faces.squircle(c, ex, oy, 6.8, 9.5 * wide * (1 - shut), 2.2)
            fill(c, INK)
            d.circle(c, ex + 2.4, oy - 3.4 * wide, 2.2)
            fill(c, "#ffffff")
        if mood in ("tired", "empty"):
            c.move_to(ex - 10, oy + 14)
            c.curve_to(ex - 4, oy + 18, ex + 4, oy + 18, ex + 10, oy + 14)
            d.stroke(c, rgb("#7a3f6a"), 3, .55)
    up, slope = {"happy": (-22, 0), "calm": (-19, 0), "sad": (-18, -5), "worried": (-26, -6), "scared": (-31, -5), "angry": (-15, 7), "tired": (-14, -3),
                 "asleep": (-15, -1), "empty": (-15, -2), "wild": (-32, 3)}[mood]
    for q in (-1, 1):
        limb(c, [(ox + q * 11, oy + up + slope), (ox + q * 29, oy + up - slope)], 6, d_mix(p["hair"], INK, .35))
    for q in (-1, 1):
        d.circle(c, ox + q * 32, oy + 19, 9)
        fill(c, "#ff6f5a", .30 if mood in ("happy", "wild", "angry") else .14)
    if p.get("glasses"):
        for q in (-1, 1):
            d.circle(c, ox + q * 20, oy, 17)
            d.stroke(c, rgb("#3a2355"), 4.5)
        limb(c, [(ox - 3, oy - 2), (ox + 3, oy - 2)], 4.5, "#3a2355")
    mx, my = ox + 1, oy + 31
    if talk:
        faces.squircle(c, mx, my, 9, 3 + 6 * abs(sin(t * 9.5) * sin(t * 4.3 + 1)))
        fill(c, "#6b1f3a")
    elif mood in ("happy", "wild"):
        c.move_to(mx - 14, my - 4)
        c.curve_to(mx - 8, my + (14 if mood == "wild" else 10), mx + 8, my + (14 if mood == "wild" else 10), mx + 14, my - 4)
        c.close_path()
        fill(c, "#6b1f3a")
    elif mood == "scared":
        faces.squircle(c, mx, my + 2, 9, 11)
        fill(c, "#6b1f3a")
    else:
        bend = {"calm": 4, "sad": -9, "worried": -6, "angry": -5, "tired": -2, "asleep": 3, "empty": 0}[mood]
        c.move_to(mx - 11, my + (0 if bend >= 0 else 3))
        c.curve_to(mx - 5, my + bend, mx + 5, my + bend, mx + 11, my + (0 if bend >= 0 else 3))
        d.stroke(c, rgb(INK), 5)
