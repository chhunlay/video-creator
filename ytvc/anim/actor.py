"""People with joints, in the clothes and with the faces of the cast: they go from one pose to the next, land on the ground by themselves, and show what they feel."""
import math

from . import draw as d, faces, light, move
from .cast import _hair_back, _hair_front, blob, d_mix, fill, limb, rgb, solid

sin, cos, pi = math.sin, math.cos, math.pi
UPPER, FORE, THIGH, SHIN, BACK, NECK = 76, 70, 94, 92, 150, 66                 # lengths at scale 1; a person is about 520 tall
INK = "#1f0c30"


def _look(coat, leg, skin, hair, style, **more):
    """coat: (base, shadow, light); leg: (far, near, light); skin: (base, light); hair: (base, light); style: whose hair of the cast."""
    return dict(coat=coat, leg=leg, skin=skin, hair=hair, style=style, **{"shoe": "#2a0f3d", "sole": "#ffd9a8", "hem": 28, "wide": 66, **more})


BROWN, DARK, TAN, LIGHT, PEACH = ("#8d4f3a", "#a9654a"), ("#7a4432", "#94583f"), ("#c9764f", "#e0915f"), ("#f0b08a", "#ffcba6"), ("#f2a57c", "#ffc09a")
LOOKS = {
    "mara": _look(("#f2a93b", "#d47a2c", "#ffd672"), ("#7a2350", "#a5325f", "#e0658a"), BROWN, ("#24103a", "#4a2370"), "woman", hem=60, wide=72, belt="#c42f6b"),
    "tom": _look(("#e4572e", "#b23a48", "#ff9558"), ("#1d2b5e", "#2c4488", "#5b84d6"), TAN, ("#2a1433", "#4b2458"), "man", shirt="#fff0d8"),
    "zoe": _look(("#ff7f9f", "#d9557f", "#ffb0c2"), ("#3a2f6e", "#574a9e", "#8f82da"), BROWN, ("#2a1433", "#5a2f62"), "girl", hem=50, wide=72, shoe="#7a4fb0", sole="#ffffff"),
    "ravi": _look(("#8a5fc0", "#653f98", "#b793e6"), ("#2a2456", "#40387c", "#6f66b8"), ("#d99468", "#efb080"), ("#3a241c", "#6a4632"), "scholar", beard=True, shoe="#5a3320", sole="#c98a62"),
    "sam": _look(("#5f9a55", "#43763f", "#93c97f"), ("#3a3560", "#544d85", "#8179bb"), ("#eba47c", "#ffc49a"), ("#a9a4c4", "#d8d4ec"), "scientist"),
    "ines": _look(("#d8433f", "#a52c45", "#ff8468"), ("#2b1a55", "#3d2a78", "#7a4fb0"), TAN, ("#24103a", "#4a2370"), "lady", long=True, hem=44, wide=70),
    "ben": _look(("#3f7be0", "#2c50b0", "#7fb4ff"), ("#2b3a6b", "#40589c", "#7d9ae0"), LIGHT, ("#7a3420", "#b4552e"), "teen", shirt="#ffffff", shoe="#f4efff", sole="#c42f4b"),
    "lin": _look(("#58bfa6", "#3a9484", "#9fe8d2"), ("#33305f", "#4a4688", "#7a74c4"), LIGHT, ("#1c1230", "#54407c"), "host", bob=True, hem=44, wide=70, shoe="#c42f4b"),
    "ada": _look(("#b98ae0", "#8f62ba", "#dcbcf6"), ("#3f4f86", "#5a6fb4", "#8fa6e4"), DARK, ("#3a1a22", "#6e3640"), "lady", hem=60, wide=74),
    "nora": _look(("#1f9aa8", "#17707f", "#66d6da"), ("#2b2a5a", "#3f3f80", "#6e70c0"), PEACH, ("#b8432a", "#e4713c"), "woman", bob=True, hem=36, shoe="#d98a2a"),
    "omar": _look(("#a8b545", "#7f8a30", "#d6e07a"), ("#2a3052", "#40497a", "#6f7ab4"), DARK, ("#1c1230", "#43306a"), "scholar", shoe="#e8e6f7", sole="#8f88b8"),
    "kim": _look(("#6fa8e0", "#4a7fba", "#a9d6fa"), ("#5a2f5f", "#7f4585", "#b070b8"), ("#e8a87c", "#ffc79c"), ("#3a2030", "#6a4052"), "neighbor", shoe="#6b4a38", sole="#c9a27a"),
    "guide": _look(("#1f8f86", "#176b70", "#5fd6a8"), ("#2b1a55", "#3d2a78", "#7a4fb0"), ("#f08a68", "#ffa582"), ("#f7f2ff", "#cfc3ea"), "elder", white=True, sole="#ff9a5c", scarf="#ff9a3c"),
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
           shake=0.0, shadow=True):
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
    points = ((hip, 40), (knee1, 20), (knee2, 20), (foot1, 14 + 7 * abs(sin(ls))), (foot2, 14 + 7 * abs(sin(bs))), (neck, 46))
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

    if tint:
        c.push_group()
    (coat, shade, bright), (far_leg, leg, leg_light), skin = p["coat"], p["leg"], p["skin"][0]
    dark_skin = d_mix(skin, "#5a1f4a", .22)
    limb(c, [sh2, el2, ha2], 33, shade)                                       # far arm
    d.circle(c, *ha2, 17)
    fill(c, dark_skin)
    for x0, knee, foot, sa, near_ in ((-8, knee2, foot2, bs, False), (6, knee1, foot1, ls, True)):
        limb(c, [(x0, -2), knee, foot], 41, leg if near_ else far_leg)
        if near_:
            limb(c, [(x0 + 9, 4), (knee[0] + 9, knee[1]), (foot[0] + 8, foot[1] - 14)], 11, leg_light)
        c.save()
        c.translate(*foot)
        c.rotate(-sa * .55 - roll * .1)
        blob(c, [(-26, -20), (16, -22), (50, 0), (48, 14), (-26, 14)])
        fill(c, p["shoe"])
        c.rectangle(-23, 7, 69, 7)
        fill(c, p["sole"])
        c.restore()
    c.save()                                                                  # the coat bends with the back
    c.rotate(lean)
    hem = p["hem"] - (p["hem"] - 14) * d.clamp(max(lt, bt) / 1.1)             # and gives way to the knees of somebody who sits
    wide = p["wide"] - (p["wide"] - 60) * d.clamp(max(lt, bt) / 1.1)
    shape = [(-44, -BACK - 8), (34, -BACK - 10), (56, -88), (wide, hem), (0, hem + 12), (-wide - 2, hem), (-62, -88)]
    solid(c, shape, p["coat"], [(-24, -150), (-38, -50), (-36, 90)], [(32, -150), (48, -50), (52, 90)])
    if p.get("shirt"):
        blob(c, [(-4, -BACK - 14), (34, -BACK - 14), (40, -120), (23, -98), (4, -120)])
        fill(c, p["shirt"])
    if p.get("belt"):
        c.save()
        blob(c, shape)
        c.clip()
        c.rectangle(-90, -44, 190, 13)
        fill(c, p["belt"])
        c.restore()
    if p.get("scarf"):
        for i in range(3):
            d.circle(c, 20 + i * 3, -104 + i * 38, 5.5)
            fill(c, "#ffd27a")
        limb(c, [(-16, -BACK - 4), (-26 - 4 * sin(t * 2), -BACK + 66)], 25, p["scarf"])
        limb(c, [(-34, -BACK - 6), (30, -BACK - 8)], 25, p["scarf"])
    c.restore()
    limb(c, [neck, (neck[0] + 8 * sin(lean), neck[1] - 20)], 30, dark_skin)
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
    limb(c, [sh1, el1, ha1], 34, d_mix(coat, bright, .22))                    # near arm, over everything
    limb(c, [(sh1[0] + 7, sh1[1] + 2), (el1[0] + 6, el1[1] - 2)], 9, bright)
    d.circle(c, *ha1, 18)
    fill(c, skin)
    if tint:
        c.set_operator(light.cairo.OPERATOR_ATOP)
        c.set_source_rgba(*rgb(tint[0]), tint[1])
        c.paint()
        c.pop_group_to_source()
        c.paint()
    c.restore()


HEAD = [(-46, -36), (6, -58), (50, -34), (52, 20), (20, 50), (-30, 44), (-52, 10)]


def _head(c, p, who, t, mood, look, talk):
    """The head of the cast, looking to the right: a clean face without shadows; its middle is (0, 0)."""
    hair, sway, style = p["hair"][0], 3 * sin(t * 1.7), p["style"]
    if p.get("long"):
        blob(c, [(-60, -40), (0, -66), (20, -30), (0, 40), (6 + sway, 108), (-40, 118), (-84 + sway, 104), (-74, 30)])
        fill(c, hair)
    elif p.get("bob"):
        blob(c, [(-62, -36), (0, -66), (14, -30), (0, 40), (-8, 58), (-52, 60), (-78, 40)])
        fill(c, hair)
    else:
        _hair_back(c, p, style)
    if style == "girl":
        d.circle(c, -66, 16 + sway, 25)
        fill(c, hair)
    solid(c, HEAD, (p["skin"][0], p["skin"][0], p["skin"][1]), [(-200, 0)], [(42, -60), (46, 0), (34, 60)])
    _face(c, p, who, t, mood, look, talk)
    _hair_front(c, p, style)


BROWS = {"happy": (-30, -29), "calm": (-29, -28), "sad": (-34, -24), "worried": (-38, -26), "scared": (-42, -33), "angry": (-20, -32), "tired": (-28, -23),
         "asleep": (-26, -23), "empty": (-28, -24), "wild": (-36, -42)}         # inner and outer end
WIDE = {"scared": 1.34, "wild": 1.3, "worried": 1.12, "sad": .92, "tired": .95, "empty": .95}


def _face(c, p, who, t, mood, look, talk):
    shut = mood == "asleep" or faces.blink(t + len(who) * 1.7, 0) > .5
    wide = WIDE.get(mood, 1.0)
    for ex in (12, 41):
        if shut:
            c.move_to(ex - 9, -7)
            c.curve_to(ex - 4, -1, ex + 4, -1, ex + 9, -7)
            d.stroke(c, rgb(INK), 4.5)
            continue
        d.circle(c, ex, -8, 10.8 * wide)
        fill(c, "#ffffff")
        d.circle(c, ex + 2.5 + 3 * look[0], -8 + 3 * look[1] + (1.5 if mood in ("sad", "empty") else 0), 4.8 if mood == "scared" else 6.2)
        fill(c, INK)
        if mood in ("tired", "empty"):                                        # a heavy lid in the colour of the skin
            c.save()
            d.circle(c, ex, -8, 10.8 * wide + 1)
            c.clip()
            c.rectangle(ex - 14, -24, 28, 13)
            fill(c, d_mix(p["skin"][0], "#5a1f4a", .16))
            c.restore()
    inner, outer = BROWS[mood]
    brow = p["hair"][1] if p.get("white") else p["hair"][0]
    limb(c, [(2, outer), (20, inner)], 6.5, brow)
    limb(c, [(34, inner), (50, outer)], 6.5, brow)
    blob(c, [(42, -8), (64, -2), (62, 15), (42, 15)])                         # the nose
    fill(c, d_mix(p["skin"][1], "#ff7a5a", .18))
    d.circle(c, -2, 14, 9)
    fill(c, "#ff5a6e", .28)
    if p.get("white"):                                                        # a white beard
        blob(c, [(-20, 12), (16, 18), (54, 14), (56, 44), (28, 76), (-10, 62)])
        fill(c, p["hair"][0])
    if p.get("beard"):
        blob(c, [(-22, 14), (14, 22), (54, 16), (54, 40), (24, 62), (-14, 54)])
        fill(c, p["hair"][0])
    if p.get("glasses"):
        for ex in (12, 41):
            d.circle(c, ex, -8, 15)
            d.stroke(c, rgb("#2a1a4a"), 4)
        limb(c, [(-3, -9), (-34, -14)], 4, "#2a1a4a")
    mx, my = 32, 31
    if talk or mood == "scared":
        o = 3 + 7 * abs(sin(t * 9) * sin(t * 5.3 + 1)) if talk else 9
        faces.squircle(c, mx, my + 2, 11, max(3, o))
        fill(c, "#6b1f3a")
    elif mood == "wild":
        c.move_to(mx - 15, my - 6)
        c.curve_to(mx - 8, my + 15, mx + 10, my + 15, mx + 16, my - 8)
        c.close_path()
        fill(c, "#6b1f3a")
    else:
        bend = {"happy": 10, "calm": 5, "sad": -8, "worried": -6, "angry": -5, "tired": -3, "asleep": 3, "empty": 0}[mood]
        c.move_to(mx - 12, my - bend / 3)
        c.curve_to(mx - 5, my + bend, mx + 6, my + bend, mx + 13, my - bend / 3)
        d.stroke(c, rgb("#e9b8a8" if p.get("beard") else "#6b1f3a"), 5)
