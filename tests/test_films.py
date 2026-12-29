"""Film scenes (drawn by the story's own script), the drawings made for them, our own sounds and the music's hush."""
import json

import pytest

pytest.importorskip("cairo")
np = pytest.importorskip("numpy")

import cairo  # noqa: E402

from ytvc import audio, media, outputs, sounds, story  # noqa: E402
from ytvc.anim import beings, draw as d, film, light, move, render, sea, spec, tiles  # noqa: E402
from ytvc.errors import PackError  # noqa: E402
from ytvc.timeline import Layout  # noqa: E402
from ytvc.transcript import Word  # noqa: E402

WORDS = [Word("The", 1.0, 1.2), Word("deep,", 1.2, 1.9), Word("dark", 2.0, 2.4), Word("sea.", 2.4, 3), Word("The", 4.0, 4.2), Word("deep", 4.2, 5)]
SHOT = '''
from ytvc.anim import draw as d
def dot(c, t, dur, at):
    if t > at("dark"):
        d.circle(c, 960, 540, 300); d.fill(c, (1, 0, 0))
def lost(c, t, dur, at):
    at("purple")
'''


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "Animation").mkdir()
    name = f"shots_{tmp_path.name.replace('-', '_')}"
    (tmp_path / "Animation" / f"{name}.py").write_text(SHOT)
    return tmp_path, f"Animation/{name}.py"


def entry(file, shot="dot"):
    s = {"type": "film", "file": file, "shot": shot}
    spec.validate(s, "Scene 1", "bold")
    return s


def red(s, t, draw=render.draw_frame):
    return b"\x00\x00\xff\xff" in draw((s, 5.0, [], t))


def test_a_film_scene_moves_on_the_spoken_words(folder):
    root, file = folder
    s = render.ready(entry(file), root, WORDS, 130, 100)            # the scene starts 1 s into the chapter
    assert not red(s, 0.9) and red(s, 1.1)
    assert red(s, 1.1, render.draw_portrait_frame)


def test_a_moment_knows_repeated_phrases_and_names_a_missing_one():
    at = film.Moment((("the", -1.0), ("deep", -.8), ("the", 2.0), ("deep", 2.2)), 9.0)
    assert at("the deep") == -1.0 and at("The deep!", 2) == 2.0 and at.start == 9.0
    for wrong in (("purple",), ("deep", 3), ("",)):
        with pytest.raises(PackError):
            at(*wrong)


@pytest.mark.parametrize("file", ("/etc/x.py", "../x.py", "Animation/../../x.py", "x.txt", "", 5))
def test_a_film_script_must_be_inside_the_story_folder(file):
    with pytest.raises(PackError):
        entry(file)


def test_a_missing_script_or_shot_is_named(folder):
    root, file = folder
    with pytest.raises(PackError, match="no shot"):
        render.ready(entry(file, "nothing"), root, WORDS, 0, 0)
    with pytest.raises(PackError, match="no file"):
        render.ready(entry("Animation/gone.py"), root, WORDS, 0, 0)


def test_a_link_out_of_the_folder_is_refused(folder, tmp_path_factory):
    root, _ = folder
    other = tmp_path_factory.mktemp("other") / "evil.py"
    other.write_text(SHOT)
    (root / "Animation" / "evil.py").symlink_to(other)
    with pytest.raises(PackError, match="outside"):
        render.ready(entry("Animation/evil.py"), root, WORDS, 0, 0)


def test_a_film_needs_the_bold_style(folder):
    with pytest.raises(PackError):
        spec.validate({"type": "film", "file": folder[1], "shot": "dot"}, "Scene 1", "classic")


def picture(paint):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 480, 270)
    c = cairo.Context(surf)
    c.scale(.25, .25)
    paint(c)
    surf.flush()
    return bytes(surf.get_data())


ANIMALS = {f: getattr(sea, f) for f in ("fish", "coin_fish", "glass", "angler", "jelly", "whale", "titanic", "snailfish", "cucumber", "amphipod", "clam",
                                        "turtle", "diver", "trieste", "bag", "sub")}


@pytest.mark.parametrize("name", ANIMALS)
def test_everybody_in_the_sea_can_be_drawn(name):
    assert any(picture(lambda c: ANIMALS[name](c, 960, 540, .8, 1.5)))


def test_the_sea_gets_darker_all_the_way_down():
    shade = []
    for m in (0, 200, 1000, 6000, 10935, 20000):
        shot = picture(lambda c: sea.sea(c, 1, m, snow=0))
        shade.append(sum(shot) - sum(shot[3::4]))                # without the alpha
    assert shade == sorted(shade, reverse=True) and shade[0] > 3 * shade[4]


@pytest.mark.parametrize("mood", beings.MOODS)
def test_things_can_have_every_mood(mood):
    assert any(picture(lambda c: beings.sun(c, 960, 540, 1, 1, mood)))


def test_a_tile_waits_for_its_moment():
    drop = lambda t: picture(lambda c: tiles.tile(c, 960, 540, 300, t, 1.0, "green", lambda c, w: tiles.house(c, 0, 0, w)))  # noqa: E731
    assert not any(drop(.9)) and any(drop(2.0))


def test_path_rests_at_both_ends():
    assert [beings.path(t, (1, 10), (2, 20)) for t in (0, 1, 1.5, 2, 9)] == [10, 10, 15, 20, 20]


# ---- sounds
def test_our_sounds_are_clean_and_never_replaced(tmp_path):
    first = sounds.save(tmp_path / "SFX")
    assert len(first) > 40 and all(f.name.startswith("Soft ") for f in first)
    assert media.probe(first[0])["frames"] > 0
    first[0].write_bytes(b"mine")
    assert sounds.save(tmp_path / "SFX") == [] and first[0].read_bytes() == b"mine"
    for name, x in sounds.make().items():
        assert np.isfinite(x).all() and abs(np.abs(x).max() - 1) < 1e-6, name
        assert np.abs(x[-200:]).max() < .06, f"{name} ends with a click"


def test_only_other_peoples_effects_need_a_credit():
    assert outputs.SFX_CREDIT not in outputs.credits([], False)


# ---- hush
def load(tmp_path, hush):
    (tmp_path / "story.json").write_text(json.dumps({"title": "T", "chapters": [{"n": 1}], "scenes": [], "music": [
        {"track": "M", "chapters": [1], "level": .1, "lift": 0, "hush": hush}]}))
    return story.load(tmp_path / "story.json")


def test_the_music_nearly_stops_on_the_words_and_comes_back(tmp_path):
    st = load(tmp_path, [{"chapter": 1, "at": "dark", "dur": 3}])
    st.music[0].artist = "A"
    lay = Layout({1: 0}, {1: 600}, 600, 600, [], [], [])
    keys = dict(audio.music_clips(st, lay, lambda n: ("m.mp3", 9999), [(30, 400)], {1: (WORDS, [])})[0][0].level_keys)
    assert [keys[f] for f in (48, 60, 150, 195)] == pytest.approx([.1, .005, .005, .1])


@pytest.mark.parametrize("hush", ([{"at": "dark"}], [{"chapter": 2, "at": "dark"}], [{"chapter": 1}], [{"chapter": 1, "at": "dark", "dur": 0}], ["dark"], "dark"))
def test_a_wrong_hush_is_explained(tmp_path, hush):
    with pytest.raises(PackError, match="hush"):
        load(tmp_path, hush)


@pytest.mark.parametrize("name", ANIMALS)
def test_nothing_is_drawn_at_size_zero(name):
    assert not any(picture(lambda c: ANIMALS[name](c, 960, 540, 0, 1.5)))


def test_text_may_pop_in_from_nothing():
    assert not any(picture(lambda c: d.text(c, "Stop", 960, 540, .4)))


def test_a_crash_leaves_no_half_written_video(tmp_path):
    class Broken:
        def imap(self, *args, **kwargs):
            yield bytes(render.W * render.H * 4)
            raise ValueError("a shot failed")

    with pytest.raises(ValueError):
        render.render_video(Broken(), {"type": "film"}, 1, [], tmp_path / "Scene 1.mp4")
    assert not list(tmp_path.iterdir())


# ---- light
def pixel(data, x, y):
    return tuple(data[4 * (y // 4 * 480 + x // 4) + k] for k in (2, 1, 0))


def test_lit_things_are_bright_towards_the_light_and_dark_away_from_it():
    data = picture(lambda c: light.lit(c, lambda c: (d.circle(c, 960, 540, 200), d.fill(c, (.5, .5, .5))), 4, power=1))
    edge = 200 * .7071 - 6
    top, middle, low = (sum(pixel(data, round(960 + k * edge), round(540 - k * edge))) for k in (1, 0, -1))
    assert top > middle > low


@pytest.mark.parametrize("kind", light.NEAR)
def test_near_shapes_leave_the_middle_free(kind):
    data = picture(lambda c: light.near(c, 1, kind, "#ffffff"))
    assert any(data) and not any(pixel(data, 960, 540))


def test_a_frame_does_not_depend_on_the_one_drawn_before(folder):
    root, _ = folder
    name = f"light_{root.name}"
    (root / "Animation" / f"{name}.py").write_text('''
from ytvc.anim import light, sea
def deep(c, t, dur, at):
    sea.sea(c, t, 9000)
def floor(c, t, dur, at):
    sea.seabed(c, t)
''')
    deep, floor = (film.prepare({"type": "film", "file": f"Animation/{name}.py", "shot": n}, root, WORDS, 0, 0, 30) for n in ("deep", "floor"))
    alone = render.draw_frame((floor, 2, [], 1))
    render.draw_frame((deep, 2, [], 1))
    assert render.draw_frame((floor, 2, [], 1)) == alone


def test_the_light_changes_with_the_depth():
    assert len({sea.lights(m) for m in (0, 100, 500, 2000, 5000, 10935)}) == 6 and sea.lights(20000) == sea.lights(10935)


# ---- movement
def corners(z, x, y):
    c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8))
    move.look(c, z, x, y)
    m = c.get_matrix()
    return m.transform_point(0, 0), m.transform_point(d.W, d.H)


@pytest.mark.parametrize("seed", range(12))
@pytest.mark.parametrize("marks", ((), (2.0, 3.5, 9.0), (.9, 13.0)))
def test_the_camera_never_shows_the_edge_and_never_rests(seed, marks):
    stops = move.camera(None, 14, marks, None, seed)
    places = [move.glide(i / 30, stops) for i in range(14 * 30)]
    for z, x, y in places[::10]:
        (x0, y0), (x1, y1) = corners(z, x, y)
        assert x0 <= .01 and y0 <= .01 and x1 >= d.W - .01 and y1 >= d.H - .01
    jumps = [abs(a[n] - b[n]) for a, b in zip(places, places[1:]) for n in (1, 2)]
    assert max(jumps) < 8
    assert all(max(abs(places[i][n] - places[i + 45][n]) for n in (1, 2)) > 1 for i in range(0, len(places) - 45, 15))


def test_the_camera_stops_on_the_spoken_words():
    at = film.Moment((("deep", 2.0), ("sea", 5.0)), 0)
    stops = move.camera(at, 10, (), [(None, 1.0, 960, 540), ("deep", 2.0, 500, 400), ("sea", 1.5, 900, 500)])
    assert move.glide(2.0, stops) == pytest.approx((2.0, 500, 400)) and move.glide(5.0, stops) == pytest.approx((1.5, 900, 500))


def moving(folder, body, **extra):
    root, _ = folder
    name = f"move_{root.name}"
    (root / "Animation" / f"{name}.py").write_text("from ytvc.anim import beings, draw as d, move, sea\ndef go(c, t, dur, at):\n" + body)
    spec_ = dict({"type": "film", "file": f"Animation/{name}.py", "shot": "go"}, **extra)
    spec.validate(spec_, "Scene 1", "bold")
    ready = film.prepare(spec_, root, WORDS, 0, 0, 30)
    return lambda t: render.draw_frame((ready, 4, [], t))


def test_a_gauge_stays_where_it_is_while_the_scene_moves(folder):
    at = moving(folder, """    with move.still(c):
        c.rectangle(100, 100, 50, 50); d.fill(c, (1, 0, 0))
""")
    assert at(.5) == at(3)


def test_the_camera_can_stand_still(folder):
    body = "    c.rectangle(100, 100, 50, 50); d.fill(c, (1, 0, 0))\n"
    assert moving(folder, body, camera=False)(.5) == moving(folder, body, camera=False)(3)
    assert moving(folder, body)(.5) != moving(folder, body)(3)


@pytest.mark.parametrize("way", move.WAYS)
def test_a_whip_fills_the_whole_picture(folder, way):
    at = moving(folder, "    c.set_source_rgb(1, 1, 1); c.paint()\n", enter=way, leave=way)
    for t in (0, .1, 3.9, 3.99):
        assert min(at(t)[::997 * 4]) > 240


def test_a_label_stays_whole_when_the_camera_comes_close(folder):
    at = moving(folder, "    beings.tag(c, 'Edge', 180, 540, 1, 60, '#ff0000', None)\n", camera=[[None, 1.6, 1200, 540]])
    data = at(1)
    row = [data[4 * (540 * 1920 + x) + 2] for x in range(1920)]
    assert row[0] == 0 and any(v > 200 for v in row)


@pytest.mark.parametrize("wrong", ({"enter": "sideways"}, {"camera": []}, {"camera": [[None, .5, 960, 540]]}, {"camera": [["deep", 1.2, 960]]}, {"camera": "fast"}))
def test_a_wrong_camera_is_explained(wrong):
    with pytest.raises(PackError, match="Scene 1"):
        spec.validate(dict({"type": "film", "file": "Animation/a.py", "shot": "go"}, **wrong), "Scene 1", "bold")


def test_bodies_react_after_a_beat_and_calm_down():
    move._now["beats"] = (1.0,)
    try:
        assert move.kick(.9) == 0 and max(move.kick(1 + i / 30) for i in range(12)) > .4 and abs(move.kick(2.3)) < .01
    finally:
        move._now["beats"] = ()


# ---- cuts, key words and the test of every frame
BROKEN = '''
from ytvc.anim import draw as d
def fine(c, t, dur, at):
    d.circle(c, 960, 540, 300); d.fill(c, (1, 0, 0))
def breaks(c, t, dur, at):
    if 1 < t < 1.2:
        raise ZeroDivisionError("a door of no width")
    at("the")
'''


def test_the_rehearsal_names_every_scene_that_breaks(folder):
    from multiprocessing import Pool
    root, _ = folder
    file = f"Animation/broken_{root.name.replace('-', '_')}.py"
    (root / file).write_text(BROKEN)
    fine, bad = (render.ready(entry(file, s), root, WORDS, 0, 0) for s in ("fine", "breaks"))
    with Pool(2) as pool:
        render.rehearse(pool, [(1, fine, 2.0, [])])
        with pytest.raises(PackError, match=r"Scene 7 at 1.03 s \(5 frame.*no width") as e:
            render.rehearse(pool, [(1, fine, 2.0, []), (7, bad, 2.0, [])])
    assert "Scene 1 " not in str(e.value)


def test_a_phrase_that_means_a_later_time_is_noted(folder):
    root, _ = folder
    file = f"Animation/broken_{root.name.replace('-', '_')}.py"
    (root / file).write_text(BROKEN)
    late = render.ready(entry(file, "breaks"), root, WORDS, 105, 0)                 # the scene starts after the first "the"
    assert "said 2 times" in next(film.repeated(late, 2.0))
    assert not list(film.repeated(render.ready(entry(file, "breaks"), root, WORDS, 15, 0), 2.0))


@pytest.mark.parametrize("kind", ("film", "alone"))
def test_a_cut_jumps_to_another_angle(folder, kind):
    root, file = folder
    s = entry(file) if kind == "film" else {"type": "alone", "who": "man"}
    s = render.ready(dict(s, cuts=[["dark", 3, 960, 540]], _style="bold"), root, WORDS, 0, 0)
    plain = {k: v for k, v in s.items() if k != "_cuts"}
    assert render.draw_frame((s, 5.0, [], 1.5)) == render.draw_frame((plain, 5.0, [], 1.5))
    assert render.draw_frame((s, 5.0, [], 2.5)) != render.draw_frame((plain, 5.0, [], 2.5))


@pytest.mark.parametrize("cuts", ("x", [], [["a", 9, 1, 1]], [[0, 2, 1, 1]], [["a", 2, 1]], [[True, 2, 1, 1]]))
def test_wrong_cuts_are_refused(cuts):
    with pytest.raises(PackError, match="cut"):
        spec.validate({"type": "alone", "who": "man", "cuts": cuts}, "Scene 1", "bold")


def test_key_words_go_on_scenes_without_texts_of_their_own():
    s, keys = {"type": "alone", "who": "man", "_style": "bold"}, [("Nothing", 40), ("one", 200)]
    got = render.key_words(s, keys, 30, 120)
    assert [p["text"] for p in got["pops"]] == ["Nothing"] and render.reveals(got, 30, 120, WORDS, 0, "Scene 1") == [pytest.approx(1 / 3)]
    busy = dict(s, pops=[{"kind": "word", "text": "x"}])
    assert render.key_words(busy, keys, 30, 120) is busy and render.key_words(s, keys, 130, 150) is s
