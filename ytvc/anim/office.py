"""Nora, her desk and Ugh, the monster of what we put off. In a film script: from ytvc.anim.office import *"""
from .kit import *

# ---- Nora and her desk
MINT, FUR = "#5fd6a8", "#8f6ad8"
actor.LOOKS["thursday"] = {**actor.LOOKS["nora"], "coat": ("#ffffff", "#c9d6f2", "#ffffff"), "belt": "#ffd45c", "shoe": "#ff5a6e", "sole": "#ffffff"}


def ugh(c, x, y, s, t, mood="doubt", look=(0, 0), col=FUR, arms=None, tie=False, talk=False, squash=0.0, spoon=False):
    """
    The monster: a round heap of fur that sits on y, about 400 * s wide and 360 * s high.

    Parameters:
    mood (str): A face of beings.face (happy, doubt, worried, surprised, asleep).
    arms (str): None, "up", "hold" (both in front), "wave" or "lean" (one elbow on the thing beside it).
    tie (bool): It has dressed up.
    squash (float): 0-1, how flat it is pressed.
    """
    if s < .02:
        return
    dark, lit = d_mix(col, "#1a0a38", .42), d_mix(col, "#ffffff", .28)
    br = 1 + .025 * sin(t * 2.2 + x)
    c.save()
    c.translate(x, y)
    c.scale(s * (1 + .25 * squash) * (2 - br), s * (1 - .3 * squash) * br)
    c.save()
    c.scale(1, .1)
    d.circle(c, 0, 0, 200)
    c.restore()
    fill(c, "#0a0628", .35)
    for q in (-1, 1):                                                         # small horns
        blob(c, [(q * 70, -300), (q * 128, -392 + 6 * sin(t * 2 + q)), (q * 140, -286), (q * 112, -262)])
        fill(c, "#fff0d0")
    n = 30                                                                    # the outline is tufts of fur
    pts = []
    for i in range(n * 2):
        a = pi + i * TAU / (n * 2)
        r = 1.0 if i % 2 else 1.10 + .02 * sin(t * 3 + i * 1.7)
        px, py = 190 * r * cos(a), -165 + 165 * r * sin(a)
        pts.append((px * (1.06 if py > -120 else 1), min(4, py)))
    d.poly(c, pts)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    fill(c, dark)
    c.save()
    c.translate(12, -8)
    c.scale(.92, .93)
    d.poly(c, pts)
    fill(c, col)
    c.restore()
    r_ = rng(3)
    for i in range(16):
        px, py = r_.uniform(-130, 140), r_.uniform(-300, -30)
        if (px / 165) ** 2 + ((py + 165) / 150) ** 2 < .9 and not (abs(px) < 115 and -240 < py < -80):
            limb(c, [(px, py), (px + 9, py + 22)], 7, lit)
    for q in (-1, 1):
        faces.squircle(c, q * 78, -4, 52, 20)
        fill(c, dark)
    c.save()
    c.translate(6, -190)
    b.face(c, 1.25, look, faces.blink(t + x, 0), "surprised" if talk and sin(t * 11) > 0 else mood, col, 54, cheeks=True)
    if mood in ("happy", "doubt") and not (talk and sin(t * 11) > 0):         # one tooth
        d.poly(c, [(8, 84), (28, 84), (18, 104)])
        fill(c, "#ffffff")
    c.restore()
    if tie:
        d.poly(c, [(-60, -84), (6, -62), (-60, -40)])
        fill(c, "#fff8ec")
        d.poly(c, [(72, -84), (6, -62), (72, -40)])
        fill(c, "#fff8ec")
        d.poly(c, [(-14, -72), (26, -72), (18, -48), (-6, -48)])
        fill(c, RED)
        d.poly(c, [(-6, -48), (18, -48), (34, 6), (6, 30), (-22, 6)])
        fill(c, RED)
    if arms:
        w = 34
        for q in (-1, 1):
            p0 = (q * 168, -150)
            if arms == "up":
                p = [p0, (q * 236, -230), (q * 226, -330 + 10 * sin(t * 6 + q))]
            elif arms == "hold":
                p = [p0, (q * 190, -70), (q * 92, -52)]
            elif arms == "wave":
                p = [p0, (q * 230, -220), (q * 240 + 24 * sin(t * 7), -320)] if q > 0 else [p0, (q * 214, -90), (q * 180, -24)]
            else:
                p = [p0, (q * 236, -120), (q * 250, -40)]
            limb(c, p, w, dark if q < 0 else col)
            if spoon and q > 0:
                limb(c, [p[-1], (p[-1][0] + 14, p[-1][1] - 110)], 11, "#e6ecff")
                faces.squircle(c, p[-1][0] + 18, p[-1][1] - 136, 22, 32)
                fill(c, "#e6ecff")
    c.restore()


def paper(c, x, y, s, t=0, lines=0.0, turn=0.0, name=False, ugly=0.0, flat=0.0, glow=False, col="#fffaf0"):
    """
    The page, its middle at (x, y), 260 * s wide.

    Parameters:
    lines (float): 0-7, how many lines are written.
    ugly (float): 0-1: blots, crossings-out.
    flat (float): 0-1: seen lying on the desk.
    """
    if s < .02:
        return
    if glow:
        parts.glow(c, x, y, 330 * s, YELLOW, .55)
    c.save()
    c.translate(x, y)
    c.scale(s, s * (1 - .72 * flat))
    c.rotate(turn)
    box(c, -124, -160, 260, 340, "#1a0a38", 8, .3)
    box(c, -130, -170, 260, 340, col, 8)
    if name:
        d.text(c, "Nora", -100, -122, 44, col=rgb("#2f4fb0"), anchor="l")
    r = rng(5)
    for i in range(7):
        k = max(0, min(1, lines - i))
        y0 = -76 + i * 34
        if k > 0:
            w = (200 if i % 3 != 2 else 130) * k
            limb(c, [(-100 + j * w / 8, y0 + (5 + 6 * ugly) * sin(j * 2.1 + i)) for j in range(9)], 7, "#3a3f7a")
            if ugly > .3 and i % 2 == 0 and k >= 1:
                limb(c, [(-108, y0 + 4), (-100 + w, y0 - 6)], 7, RED)
        else:
            box(c, -100, y0, 200, 3, "#cfc6dc")
    if ugly > .2:
        for i in range(4):
            faces.squircle(c, r.uniform(-90, 90), r.uniform(-60, 140), 14 * ugly * r.uniform(.6, 1.5), 12 * ugly * r.uniform(.6, 1.5))
            fill(c, "#2a2f6a", .85)
    c.restore()


def pen(c, x, y, s, turn=-.7, col=RED):
    def draw(c):
        box(c, -12, -150, 24, 150, col, 6)
        box(c, -12, -150, 24, 26, "#fff0d8", 6)
        d.poly(c, [(-12, 0), (12, 0), (0, 34)])
        fill(c, "#ffe0b0")
        d.poly(c, [(-5, 20), (5, 20), (0, 34)])
        fill(c, INK)
    scaled(c, x, y, s, draw, turn)


def workdesk(c, x, y, w=760, col="#c9855a"):
    """Nora's desk, its feet on y, its top 250 above; with a lamp."""
    for q in (-1, 1):
        box(c, x + q * (w / 2 - 50) - 15, y - 240, 30, 240, d_mix(col, "#2a1048", .4), 4)
    box(c, x + w / 2 - 230, y - 230, 180, 130, d_mix(col, "#2a1048", .22), 8)
    d.circle(c, x + w / 2 - 140, y - 165, 10)
    fill(c, YELLOW)
    box(c, x - w / 2, y - 262, w, 34, col, 9)
    box(c, x - w / 2, y - 262, w, 12, d_mix(col, "#ffffff", .3), 6)


def desklamp(c, x, y, on=1.0):
    """A small lamp that stands on y."""
    if on > 0:
        parts.glow(c, x + 70, y - 90, 260, "#ffe6a0", .6 * on)
    box(c, x - 44, y - 14, 88, 14, "#2a3f8a", 6)
    limb(c, [(x, y - 10), (x - 34, y - 110), (x + 28, y - 190)], 12, "#3f5fc0")
    d.poly(c, [(x + 4, y - 214), (x + 60, y - 196), (x + 92, y - 128), (x + 4, y - 160)])
    fill(c, "#ff7a5a")


def chair(c, x, y, s=1.0, col="#3f6fd0", left=False):
    q = -1 if left else 1

    def draw(c):
        c.scale(q, 1)
        for lx in (-58, 58):
            box(c, lx - 9, -112, 18, 112, d_mix(col, "#120a38", .5), 4)
        box(c, -80, -126, 160, 26, col, 10)
        box(c, -86, -300, 24, 190, d_mix(col, "#120a38", .25), 8)
        box(c, -92, -310, 34, 110, col, 12)
    scaled(c, x, y, s, draw)


def room(c, t, time="day", view=True):
    """Nora's study: a wall, a window, a shelf with books and a plant."""
    night = time == "night"
    top, low = ("#3a3a8a", "#6a5ab0") if night else (("#ff9a7a", "#ffd9a0") if time == "sunset" else ("#6fc0c8", "#d6f0dc"))
    sky(c, top, low, 860)
    box(c, -20, 860, W + 40, 260, "#3a2350" if night else "#9a5a48")
    for i in range(9):
        box(c, i * 230 - 60, 860, 5, 230, "#000000", 0, .10)
    box(c, -20, 850, W + 40, 16, "#fff0d8" if not night else "#8a7ac8")
    if view:
        box(c, 140, 130, 420, 370, "#fff4e0", 12)
        c.save()
        c.rectangle(162, 152, 376, 326)
        c.clip()
        sky(c, *(("#141a50", "#4a4a9a") if night else ("#ff8a6a", "#ffe0a0") if time == "sunset" else ("#5ab0f0", "#d8f2ff")), 500)
        if night:
            stars(c, t, 60, 5, 1, 480)
        d.circle(c, 440, 236, 40)
        fill(c, "#fff3c0")
        for i in range(4):
            blob(c, [(110 + i * 130, 500), (170 + i * 130, 400 - 20 * (i % 2)), (240 + i * 130, 500)])
            fill(c, "#2a4a6a" if night else "#5fb06a")
        c.restore()
        box(c, 343, 152, 14, 326, "#fff4e0")
        box(c, 162, 306, 376, 14, "#fff4e0")
        box(c, 120, 492, 460, 22, "#ffe6c4", 6)
    box(c, 1400, 330, 400, 20, "#a8643f", 6)                                  # shelf
    r = rng(4)
    x = 1420
    while x < 1690:
        w, h = r.uniform(22, 40), r.uniform(90, 140)
        box(c, x, 330 - h, w - 3, h, r.choice(("#e0506a", "#3f8fd0", "#ffb84a", "#5fb08a", "#8f6ad0")), 4)
        x += w
    box(c, 1722, 282, 52, 48, "#e0683a", 8)
    for i in range(5):
        a = -pi / 2 + (i - 2) * .42 + .03 * sin(t + i)
        blob(c, [(1748, 284), (1748 + 44 * cos(a) - 10, 284 + 44 * sin(a)), (1748 + 86 * cos(a), 284 + 86 * sin(a)), (1748 + 44 * cos(a) + 10, 284 + 44 * sin(a))])
        fill(c, "#2f9a6a")


def cup(c, x, y, s, t, col="#ffffff"):
    thing(c, "coffee", x, y - 50 * s, 60 * s, t)


def octopus(c, x, y, s, t, col="#ff7a8a"):
    def draw(c):
        for i in range(6):
            q = (i - 2.5) * 34
            limb(c, [(q * .8, 20), (q * 1.4, 70 + 10 * sin(t * 3 + i)), (q * 1.7 + 14 * sin(t * 2.4 + i), 112)], 24, d_mix(col, "#7a1f4a", .2 * (i % 2)))
        faces.squircle(c, 0, -34, 88, 82)
        fill(c, col)
        c.translate(0, -24)
        b.face(c, .72, (.5 * sin(t), 0), faces.blink(t, 0), "happy", col, 50)
    scaled(c, x, y, s, draw)


def grape(c, x, y, s, t):
    def draw(c):
        d.circle(c, 0, 0, 50)
        fill(c, "#6a3f8a")
        for i in range(5):
            a = i * 1.25
            limb(c, [(30 * cos(a), 30 * sin(a)), (44 * cos(a + .3), 44 * sin(a + .3))], 5, "#4a2a66")
        limb(c, [(0, -48), (8, -74)], 9, "#6b8a3a")
        limb(c, [(-40, 34), (-40, 60), (-22, 92)], 7, "#c9c2d8")                # a very old grape has a stick and a beard
        blob(c, [(-26, 24), (26, 24), (14, 62), (0, 78), (-14, 62)])
        fill(c, "#f4f0ff")
        c.translate(0, -8)
        b.face(c, .36, (0, 0), faces.blink(t, 0), "doubt", "#6a3f8a", 50, cheeks=False)
    scaled(c, x, y, s, draw)


def spoon(c, x, y, s, turn=0.0):
    scaled(c, x, y, s, lambda c: (box(c, -6, -20, 12, 130, "#d6deee", 5), faces.squircle(c, 0, -50, 26, 38), fill(c, "#d6deee"), faces.squircle(c, 4, -54, 15, 25), fill(c, "#ffffff")), turn)


def fridge(c, x, y, s, t, col="#e8f4ff"):
    """Stands on y."""
    def draw(c):
        box(c, -120, -470, 240, 470, col, 22)
        box(c, 70, -470, 50, 470, d_mix(col, "#7a8ac0", .3), 22)
        box(c, -120, -320, 240, 8, "#a8b8d8")
        box(c, -100, -420, 14, 70, "#8a9ac8", 6)
        box(c, -100, -290, 14, 120, "#8a9ac8", 6)
    scaled(c, x, y, s, draw)


def bus(c, x, y, s, t, col="#ffb02e", label="MOTIVATION"):
    """A bus from the side, its wheels on y, about 640 * s long."""
    def draw(c):
        box(c, -320, -250, 640, 220, col, 34)
        box(c, -320, -100, 640, 24, d_mix(col, "#c2402a", .5))
        for i in range(5):
            box(c, -290 + i * 108, -222, 92, 92, "#bfe6ff", 12)
        box(c, 258, -222, 46, 150, "#bfe6ff", 10)
        d.text(c, label, -20, -62, 40, col=rgb("#7a2a1a"))
        for wx in (-190, 190):
            d.circle(c, wx, -26, 50)
            fill(c, "#2a1a3a")
            d.circle(c, wx, -26, 22)
            fill(c, "#c9c2d8")
    scaled(c, x, y + 4 * sin(t * 9), s, draw)


def brain_(c, x, y, s, t, mood="happy", look=(0, 0)):
    """A brain that is somebody."""
    thing(c, "brain", x, y, 190 * s, t)
    c.save()
    c.translate(x, y + 10 * s)
    b.face(c, .95 * s, look, faces.blink(t, 0), mood, "#c96ac0", 56)
    c.restore()


def ticks(c, x, y, r, k, col=YELLOW, w=22):
    """A ring that fills as the two minutes pass."""
    d.circle(c, x, y, r)
    d.stroke(c, (1, 1, 1), w, .18)
    c.new_sub_path()
    c.arc(x, y, r, -pi / 2, -pi / 2 + TAU * max(.001, min(1, k)))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    d.stroke(c, rgb(col), w)


def plates(c, x, y, s, n=6, dirty=False):
    """A stack of plates standing on (x, y)."""
    for i in range(n):
        faces.squircle(c, x + 5 * s * sin(i * 2), y - (14 + i * 20) * s, 84 * s, 16 * s)
        fill(c, "#b8a890" if dirty else "#ffffff" if i % 2 else "#c9d6f2")
