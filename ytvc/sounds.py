"""`ytvc sounds`: our own soft sound effects, made from nothing with numpy: thumps, airy sweeps, small notes, water, ice."""
import wave

import numpy as np

SR = 48000
PEAK = 0.7
PI2 = 2 * np.pi


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def tone(freq, sec=None):
    """A sine; freq may be a number or a curve."""
    f = np.full(int(sec * SR), float(freq)) if np.isscalar(freq) else freq
    return np.sin(PI2 * np.cumsum(f) / SR)


def env(sec, attack, fall):
    """Up in `attack` seconds, then dying away with time constant `fall`, with a clean end."""
    t = tt(sec)
    e = np.minimum(1, t / attack) * np.exp(-np.maximum(0, t - attack) / fall)
    n = int(min(.03, sec / 4) * SR)
    e[-n:] *= np.linspace(1, 0, n)
    return e


def glide(a, b, sec, speed=3.0):
    return b + (a - b) * np.exp(-tt(sec) * speed / sec)


def noise(sec, rng, centre, width):
    """Air: noise around a centre pitch that may move. width is in octaves."""
    n = int(sec * SR)
    x, out, N = rng.standard_normal(n + 4096), np.zeros(n + 4096), 2048
    win, f = np.hanning(N), np.maximum(1, np.fft.rfftfreq(N, 1 / SR))
    c = np.full(n, float(centre)) if np.isscalar(centre) else centre
    for i in range(0, n, N // 4):
        g = np.exp(-.5 * (np.log2(f / c[min(i, n - 1)]) / width) ** 2)
        out[i:i + N] += np.fft.irfft(np.fft.rfft(x[i:i + N] * win) * g * np.sqrt(1000 / c[min(i, n - 1)])) * win
    return out[:n]


def add(*parts):
    """Lays sounds over each other: (sound, start in seconds, loudness)."""
    n = max(int(at * SR) + len(x) for x, at, _ in parts)
    out = np.zeros(n)
    for x, at, vol in parts:
        i = int(at * SR)
        out[i:i + len(x)] += x * vol
    return out


def room(x, sec=1.6, wet=.35, dark=4500, seed=1, pan=0.0):
    """Echo of a big soft room, different in each ear. pan moves the dry sound: -1 left, 1 right (or a curve)."""
    rng = np.random.default_rng(seed)
    n = len(x) + int(sec * SR)
    size = 1 << (n + int(sec * SR)).bit_length()
    f = np.fft.rfftfreq(size, 1 / SR)
    dry = np.pad(x, (0, n - len(x)))
    p = np.full(n, float(pan)) if np.isscalar(pan) else np.pad(pan, (0, n - len(pan)), mode="edge")
    out = []
    for side in (-1, 1):
        ir = rng.standard_normal(int(sec * SR)) * np.exp(-tt(sec) * 6 / sec) * np.minimum(1, tt(sec) / .012)
        ir /= np.sqrt((ir ** 2).sum())
        w = np.fft.irfft(np.fft.rfft(dry, size) * np.fft.rfft(ir, size) / (1 + (f / dark) ** 2) / (1 + (90 / np.maximum(f, 1)) ** 2), size)[:n]
        out.append(dry * np.sqrt((1 + side * p) / 2) * 1.2 + w * wet)
    return np.stack(out, 1)


def pluck(freq, sec=.9, soft=.004):
    """A small wooden note, like a marimba."""
    return add((tone(freq, sec) * env(sec, soft, .20), 0, 1), (tone(freq * 3.93, sec) * env(sec, soft, .045), 0, .28), (tone(freq * 2, sec) * env(sec, soft, .09), 0, .16))


def thump(low=52, high=150, sec=.55):
    return tone(glide(high, low, sec, 9)) * env(sec, .004, .12)


def bell(freqs, sec, fall):
    return add(*((tone(f, sec) * env(sec, .002, fall / (1 + i * .5)), 0, 1 / (1 + i * .7)) for i, f in enumerate(freqs)))


# G major pentatonic: the music is in G, so no effect is ever out of tune.
def note(i, root=196.0):
    """Step i of a pentatonic scale on G, which sits inside most of the library's music."""
    return root * 2 ** ((12 * (i // 5) + (0, 2, 4, 7, 9)[i % 5]) / 12)


def make(root=196.0):
    """Every effect as {name: stereo samples}, each with its loudest point at 1."""
    r = np.random.default_rng(7)
    nt = lambda i: note(i, root)  # noqa: E731
    s = {}
    chord = lambda idx, sec, up, down: sum(tone(nt(i) * d, sec) for i in idx for d in (.997, 1.003)) * np.minimum(1, tt(sec) / up) * np.minimum(1, (sec - tt(sec)) / down)  # noqa: E731
    s["Sun rise"] = room(add((chord((0, 3, 5), 2.6, 1.5, 1.0), 0, .3), (noise(2.6, r, glide(300, 2200, 2.6, 2), .8) * np.sin(np.pi * tt(2.6) / 2.6) ** 2, 0, .25)), 2.4, .6)
    s["Shrug"] = room(add((tone(glide(nt(5), nt(6), .16)) * env(.16, .02, .1), 0, 1), (tone(glide(nt(6), nt(3), .3)) * env(.3, .02, .12), .17, 1)), .8, .25)
    for k in range(3):                                      # a tile lands: thump, a little wood, a note one step higher each time
        s[f"Tile {k + 1}"] = room(add((thump(50 + 5 * k, 150), 0, 1), (noise(.05, r, 1900, .5) * env(.05, .001, .012), 0, .30), (pluck(nt((3, 5, 7)[k])), .015, .34)),
                                  1.3, .3, pan=(-.45, 0, .45)[k])
    s["Tag"] = room(add((pluck(nt(10), .4), 0, .8), (pluck(nt(12), .5), .07, 1), (noise(.03, r, 5000, .5) * env(.03, .001, .008), 0, .25)), .9, .28)
    s["Tag low"] = room(add((pluck(nt(8), .4), 0, .8), (pluck(nt(6), .5), .09, 1)), .9, .28)
    s["Sweep"] = room(noise(1.0, r, 500 + 2600 * np.sin(np.pi * tt(1.0)) ** 2, .7) * np.sin(np.pi * tt(1.0) ** .7) ** 2, 1.8, .55, pan=np.linspace(-.6, .6, SR))
    s["Sweep down"] = room(add((noise(1.1, r, glide(3200, 260, 1.1, 3), .7) * np.sin(np.pi * tt(1.1) ** .6) ** 2, 0, 1), (tone(glide(180, 60, 1.1)) * env(1.1, .2, .3), 0, .5)), 1.8, .5)
    back = .75                                              # the Sun is pulled away: a breath in, then an empty room
    pull = noise(back, r, 400 + 4200 * (tt(back) / back) ** 3, .8) * (tt(back) / back) ** 3 + .6 * tone(120 + 700 * (tt(back) / back) ** 3) * (tt(back) / back) ** 2
    pull[-240:] *= np.linspace(1, 0, 240)
    s["Vanish"] = room(add((pull, 0, .8), (tone(glide(75, 34, 2.2, 4)) * env(2.2, .006, .7), back, 1.1), (pluck(nt(15), .8), back, .12)), 3.4, .5, 2200)
    s["Tick"] = room(add((tone(nt(10), .08) * env(.08, .001, .014), 0, 1), (noise(.02, r, 3600, .4) * env(.02, .001, .004), 0, .6)), .5, .16)
    s["Light hum"] = room(sum(tone(nt(i) * (1 + .002 * np.sin(PI2 * 5 * tt(8.6)))) for i in (5, 8, 10)) / 3 * (.75 + .25 * np.sin(PI2 * 3.2 * tt(8.6))) * np.minimum(1, tt(8.6) / 1.2) * np.minimum(1, (8.6 - tt(8.6)) / .05), 1.2, .35)
    s["Switch off"] = room(add((noise(.03, r, 2600, .5) * env(.03, .0005, .006), 0, 1.6), (thump(60, 260, .3), .01, .8), (tone(glide(nt(5), nt(5) / 6, 1.1, 4)) * env(1.1, .01, .35), .03, .6),
                                (tone(glide(70, 32, 1.8, 3)) * env(1.8, .01, .6), .03, .8)), 2.6, .4, 2500)
    s["Slip"] = room(tone(glide(nt(13), nt(6), .42, 1.2) * (1 + .02 * np.sin(PI2 * 14 * tt(.42)))) * env(.42, .03, .3), .8, .25)
    st = 1.0
    s["String pull"] = room(tone((130 + 210 * (tt(st) / st) ** 2) * (1 + .03 * np.sin(PI2 * 23 * tt(st)))) * (tt(st) / st) * np.minimum(1, (st - tt(st)) / .02) * (.6 + .4 * np.sin(PI2 * 31 * tt(st))), .8, .25)
    n, buf, ks = int(SR / 98), None, np.zeros(int(1.4 * SR))  # a plucked string: a short burst going round and round, losing its edge
    buf = r.uniform(-1, 1, n)
    for i in range(0, len(ks), n):
        m = min(n, len(ks) - i)
        ks[i:i + m] = buf[:m]
        buf = .497 * (buf + np.roll(buf, 1))
    s["String snap"] = room(add((ks * env(1.4, .001, .4), 0, 1), (noise(.05, r, 2400, .8) * env(.05, .0005, .01), 0, 1.4), (thump(60, 240, .3), 0, .8)), 1.8, .4)
    s["Slide away"] = room(add((noise(2.4, r, 240 + 1500 * np.sin(np.pi * tt(2.4) / 2.4), .9) * np.sin(np.pi * tt(2.4) / 2.4) ** 2, 0, 1), (tone(glide(150, 45, 2.4, 2)) * np.sin(np.pi * tt(2.4) / 2.4), 0, .3)), 2.4, .5, pan=np.linspace(.6, -.7, int(2.4 * SR)))
    ice = [(bell([f, f * 2.71, f * 4.3], .5, .10), a, v) for f, a, v in zip(r.uniform(1500, 4200, 34), 1.9 * r.random(34) ** .8, r.uniform(.15, 1, 34))]
    s["Freeze"] = room(add(*ice, (noise(2.2, r, glide(1500, 6500, 2.2, 2), .5) * np.sin(np.pi * tt(2.2) / 2.2), 0, .35)), 2.2, .5, 9000)
    s["Cold wind"] = room(noise(10.6, r, 420 + 170 * np.sin(tt(10.6) * .9) + 90 * np.sin(tt(10.6) * 2.3), .35) * np.minimum(1, tt(10.6) / 1.5) * np.minimum(1, (10.6 - tt(10.6)) / 1.5), 1.5, .5)
    lid = add((bell([610, 1130, 1790, 2630], .9, .22), 0, .55), (thump(42, 130, .8), 0, 1.2), (noise(.08, r, 900, .8) * env(.08, .001, .02), 0, .8))
    s["Lid"] = room(add((lid, 0, 1), (lid, .40, .28), (lid, .54, .12)), 1.8, .35)
    s["Warm below"] = room(sum(tone(f, 3.6) for f in (nt(0) / 2, nt(3) / 2, nt(0) / 4)) * np.sin(np.pi * tt(3.6) / 3.6) ** 2 * (.85 + .15 * np.sin(PI2 * 4 * tt(3.6))), 1.6, .4)
    bub = lambda f, sec: tone(f * (1 + .9 * tt(sec) / sec)) * env(sec, .006, sec / 3)  # noqa: E731
    s["Dive"] = room(add((noise(1.6, r, glide(4200, 180, 1.6, 4), .9) * env(1.6, .08, .5), 0, 1), (thump(38, 110, 1.0), .05, .9),
                          *((bub(r.uniform(260, 900), r.uniform(.05, .13)), .25 + 1.5 * r.random(), r.uniform(.1, .4)) for _ in range(26))), 2.0, .5, 2200)
    s["Deep sea"] = room(add((noise(7.8, r, 130, .7) * np.minimum(1, tt(7.8) / 1) * np.minimum(1, (7.8 - tt(7.8)) / 1), 0, .5),
                              *((bub(r.uniform(280, 760), r.uniform(.06, .14)), 7.2 * r.random(), r.uniform(.1, .5)) for _ in range(46))), 1.6, .5, 2600)
    for k in range(5):
        s[f"Worm {k + 1}"] = room(add((tone(glide(nt(k + 1) * .7, nt(k + 3), .22, 4)) * env(.22, .008, .09), 0, 1), (thump(70, 160, .2), 0, .4)), .8, .25, pan=(-.4, -.25, -.1, .3, .4)[k])
    steps = [(noise(.03, r, r.uniform(1500, 2800), .25) * env(.03, .0008, .006), i * .0875 + .01 * r.random(), r.uniform(.5, 1)) for i in range(31)]
    walk = add(*steps)
    s["Crab walk"] = room(walk, .5, .2, pan=np.linspace(-.9, 0, len(walk)))
    s["Bubble"] = room(add((bub(nt(5), .1), 0, .8), (pluck(nt(10), .4), .05, .8)), .8, .28)
    s["Little sun"] = room(add(*((pluck(nt(k), 1.0, .01), i * .11, .7) for i, k in enumerate((10, 12, 13, 15))), (chord((5, 8), 2.0, .6, 1.0), 0, .18)), 2.6, .6)
    for k in range(4):
        s[f"Gift {k + 1}"] = room(add((pluck(nt((5, 6, 8, 10)[k]), .9), 0, 1), (thump(80, 170, .2), 0, .35)), 1.2, .32, pan=(-.5, -.35, .35, .5)[k])
    up = 1.3
    s["Bloom"] = room(add((noise(up, r, 500 + 5000 * (tt(up) / up) ** 2, .7) * (tt(up) / up) ** 2 * np.minimum(1, (up - tt(up)) / .06), 0, .45), (chord((0, 3, 5, 7, 10), 4.2, .9, 2.6), .3, .22),
                           (thump(40, 110, 1.0), up, .7), *((pluck(nt(int(k)), .8), up + .1 * i, .22) for i, k in enumerate((15, 13, 17, 15, 18, 20)))), 3.0, .55, 7000)
    s["Splash"] = room(add((noise(1.1, r, glide(2600, 500, 1.1, 3), 1.0) * env(1.1, .012, .28), 0, 1), (thump(45, 150, .7), 0, .9),
                            *((bub(r.uniform(300, 1000), r.uniform(.05, .12)), .15 + .9 * r.random(), r.uniform(.1, .35)) for _ in range(22))), 1.6, .4, 4000)
    s["Sonar"] = room(tone(nt(12), 1.2) * env(1.2, .004, .30), 3.0, .8, 3000)
    creak = (95 + 55 * np.sin(tt(1.5) * 3.1) + 20 * np.sin(tt(1.5) * 11)) * (1 + .02 * np.sin(PI2 * 27 * tt(1.5)))
    s["Metal groan"] = room(sum(tone(creak * k) / k for k in (1, 2.02, 2.97, 4.1)) * np.sin(np.pi * tt(1.5) / 1.5) ** 1.5, 2.2, .5, 1800)
    s["Bang"] = room(add((noise(.25, r, 700, 1.4) * env(.25, .001, .05), 0, 1.4), (thump(48, 210, .8), 0, 1.2), (bell([310, 733, 1190], 1.2, .3), .01, .35)), 2.4, .5, 2600)
    call = lambda a, b, sec: tone(glide(a, b, sec, 2) * (1 + .012 * np.sin(PI2 * 5.5 * tt(sec)))) * np.sin(np.pi * tt(sec) / sec) ** .8  # noqa: E731
    s["Whale song"] = room(add((call(nt(2), nt(5), 1.5), 0, .8), (call(nt(5) * .98, nt(1), 1.9), 1.7, 1)), 3.6, .9, 1500)
    s["Quake"] = room(noise(3.2, r, 48, .5) * (np.sin(np.pi * tt(3.2) / 3.2) * (.7 + .3 * np.sin(PI2 * 7 * tt(3.2)))), 2.0, .4, 400)
    s["Propeller"] = room(noise(4.0, r, 170, .6) * (.35 + .65 * np.maximum(0, np.sin(PI2 * 4.5 * tt(4.0))) ** 2) * np.sin(np.pi * tt(4.0) / 4.0) ** .6, 1.4, .4, 900)
    s["Storm"] = room(noise(4.0, r, 380 + 220 * np.sin(tt(4.0) * 2.1), .7) * np.sin(np.pi * tt(4.0) / 4.0), 2.0, .4, 1800)
    s["Engine"] = room((sum(tone(f, 7.0) / k for k, f in ((1, 49), (2, 98.4), (3, 147))) * (.8 + .2 * np.sin(PI2 * 6 * tt(7.0))) + noise(7.0, r, 260, .5) * .15)
                       * np.minimum(1, tt(7.0) / .8) * np.minimum(1, (7.0 - tt(7.0)) / .8), .8, .25, 700)
    boop = lambda a, b, sec: add((tone(glide(a, b, sec, 4)) * env(sec, .012, sec * .5), 0, 1), (tone(glide(a * 2, b * 2, sec, 4)) * env(sec, .012, sec * .3), 0, .22))  # noqa: E731
    s["Boop happy"] = room(add((boop(nt(5), nt(7), .13), 0, .9), (boop(nt(8), nt(10), .18), .15, 1)), .7, .22)
    s["Boop worried"] = room(add((boop(nt(7), nt(6), .16), 0, .9), (boop(nt(6), nt(3), .3), .2, 1)), .7, .22)
    s["Boop surprised"] = room(boop(nt(4), nt(10), .26), .8, .25)
    s["Shutter"] = room(add((noise(.03, r, 3200, .7) * env(.03, .0005, .006), 0, 1), (noise(.05, r, 1900, .7) * env(.05, .0005, .01), .07, .8)), .5, .15)
    s["Squash"] = room(add((noise(.22, r, glide(1600, 300, .22), .6) * env(.22, .004, .07), 0, 1), (thump(55, 170, .4), .03, 1.1), (bell([420, 1010], .4, .06), .02, .25)), .9, .25)
    s["Paper"] = room(add(*((noise(.09, r, r.uniform(2500, 5200), .5) * env(.09, .01, .03), i * .055, r.uniform(.4, 1)) for i in range(5))), .5, .15)
    s["Radio tune"] = room(add(*((pluck(nt(k), .5) , i * .19, .8) for i, k in enumerate((5, 7, 8, 7, 10, 8, 7, 5, 5, 7, 8, 10)))), .7, .2, 3500)
    s["Rope"] = room(add(*((noise(.05, r, 900 + 40 * i, .35) * env(.05, .004, .015), i * .11, .5 + .02 * i) for i in range(24))), .8, .2, pan=.2)
    return {f"Soft {k.lower()}": v / np.abs(v).max() for k, v in s.items()}


def save(folder):
    """
    Writes the effects that are not in the folder yet; an existing file is never replaced, Premiere may be using it.

    Returns:
    list[Path]: The new files.
    """
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    for name, x in make().items():
        f = folder / f"{name}.wav"
        if f.exists():
            continue
        with wave.open(str(f), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x * PEAK * 32767).astype("<i2").tobytes())
        written.append(f)
    return written
