import itertools

import pytest

pytest.importorskip("cairo")

from PIL import Image  # noqa: E402

from ytvc import errors  # noqa: E402
from ytvc.anim import maps, render, spec  # noqa: E402
from ytvc.anim.draw import H, W  # noqa: E402

WAR = {"type": "map", "title": "June 1914", "items": [
    {"country": ["Austria", "Hungary"], "label": "Austria-Hungary", "color": "red"},
    {"country": "Serbia", "color": "blue"},
    {"route": ["Vienna", "Sarajevo"], "icon": "car"},
    {"place": "Sarajevo"}]}


def frame(s, t, dur=8.0, portrait=False):
    rev = [0.3 + i for i in range(len(s["items"]))]
    draw, size = (render.draw_portrait_frame, (1080, 1920)) if portrait else (render.draw_frame, (W, H))
    return Image.frombuffer("RGBA", size, draw((s, dur, rev, t)), "raw", "BGRA", 0, 1).convert("RGB")


def overlap(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


# ---- names
@pytest.mark.parametrize("name, code", [("France", "FRA"), ("usa", "USA"), ("UK", "GBR"), ("Ivory Coast", "CIV"),
                                        ("Czech Republic", "CZE"), ("Turkey", "TUR"), ("KHM", "KHM"), ("Burma", "MMR"),
                                        ("South Korea", "KOR"), ("Norway", "NOR"), ("Russia", "RUS")])
def test_countries_are_found_by_everyday_names(name, code):
    assert maps.country(name).code == code


def test_unknown_country_suggests_a_close_one():
    with pytest.raises(errors.PackError, match="\"Germny\".*Germany"):
        maps.country("Germny")


def test_the_biggest_city_wins_unless_the_region_is_named():
    assert maps.place("Paris") == pytest.approx((2.35, 48.86), abs=0.1)
    assert maps.place("Birmingham, Alabama") == pytest.approx((-86.8, 33.5), abs=0.1)
    assert maps.place("Birmingham, UK") == maps.place("Birmingham")
    assert maps.place("São Paulo") == maps.place("sao paulo")


def test_a_place_can_be_given_by_coordinates_or_be_a_country():
    assert maps.place({"place": "Constantinople", "lat": 41.0, "lon": 28.9}) == (28.9, 41.0)
    lon, lat = maps.place("Egypt")
    assert 25 < lon < 35 and 22 < lat < 32


def test_unknown_place_says_how_to_fix_it():
    with pytest.raises(errors.PackError, match="\"Atlantis\".*\"lat\" and \"lon\""):
        maps.place("Atlantis")


def test_check_names_the_scene():
    with pytest.raises(errors.PackError, match="Scene 4: .*Atlantis"):
        maps.check({"type": "map", "items": [{"route": ["Paris", "Atlantis"]}]}, "Scene 4")


# ---- the view
def test_view_holds_every_item():
    view = maps.plan(WAR).view
    for name in ("Vienna", "Sarajevo", "Belgrade", "Budapest"):
        x, y = view.xy(*maps.place(name))
        assert 100 < x < W - 100 and 150 < y < H - 80, name


def test_overseas_territories_do_not_shrink_the_country():
    view = maps.plan({"type": "map", "items": [{"country": "France"}]}).view
    west, east = view.xy(-4.7, 48.4)[0], view.xy(8.2, 48.9)[0]
    assert east - west > 500


def test_a_pacific_route_goes_the_short_way():
    view = maps.plan({"type": "map", "items": [{"route": ["Tokyo", "Los Angeles"]}]}).view
    tokyo, la = view.xy(*maps.place("Tokyo"))[0], view.xy(*maps.place("Los Angeles"))[0]
    assert 100 < tokyo < la < W - 100


def test_one_city_shows_its_region_not_a_blank_street():
    view = maps.plan({"type": "map", "items": [{"place": "Phnom Penh"}]}).view
    assert view.xy(*maps.place("Bangkok"))[0] > 0


def test_focus_overrides_the_view():
    s = {"type": "map", "items": [{"country": "Serbia"}]}
    near, wide = maps.plan(s).view, maps.plan(dict(s, focus=["Portugal", "Turkey"])).view
    assert wide.scale < near.scale / 3


# ---- labels
@pytest.mark.parametrize("s", [
    WAR,
    {"type": "map", "items": [{"country": c} for c in ("Serbia", "Austria", "Russia", "Germany", "France", "UK")]},
    {"type": "map", "title": "Low lands", "items": [{"country": "Belgium"}, {"country": "Luxembourg"}, {"country": "Netherlands"},
                                 {"place": "Brussels"}, {"place": "Antwerp"}]},
])
def test_labels_stay_in_frame_and_apart(s):
    labels = maps.plan(s).labels
    assert len(labels) >= len(s["items"]) - 1
    for lb in labels:
        assert lb.box[0] >= 40 and lb.box[1] >= 40 and lb.box[2] <= W - 40 and lb.box[3] <= H - 40, lb.text
    for a, b in itertools.combinations(labels, 2):
        assert not overlap(a.box, b.box), (a.text, b.text)


def test_a_stop_that_is_also_a_place_is_labelled_once():
    assert [lb.text for lb in maps.plan(WAR).labels].count("Sarajevo") == 1


def test_grouped_countries_share_one_label():
    texts = [lb.text for lb in maps.plan(WAR).labels]
    assert "Austria-Hungary" in texts and "Austria" not in texts and "Hungary" not in texts


# ---- drawing
def test_country_fills_only_after_it_appears():
    s = {"type": "map", "items": [{"country": "France", "color": "red", "label": "F"}]}
    view = maps.plan(s).view
    x, y = map(int, view.xy(4.5, 45.0))
    before, after = frame(s, 0.1).getpixel((x, y)), frame(s, 4).getpixel((x, y))
    assert after[0] - after[2] > 80 and before[0] - before[2] < 60


def test_route_reaches_its_end_before_the_scene_does():
    s = {"type": "map", "items": [{"route": ["Lisbon", "Warsaw"], "color": "red"}]}
    early, late = frame(s, 0.6, dur=2.0), frame(s, 1.95, dur=2.0)
    x, y = map(int, maps.plan(s).view.xy(*maps.place("Warsaw")))
    region = (x - 60, y - 60, x + 60, y + 60)
    reds = lambda im: sum(p[0] > 200 and p[1] < 120 for p in im.crop(region).get_flattened_data())
    assert reds(early) == 0 and reds(late) > 100


def test_night_map_is_dark():
    s = {"type": "map", "items": [{"country": "Egypt"}]}
    mean = lambda im: sum(im.resize((1, 1)).getpixel((0, 0)))
    assert mean(frame(dict(s, bg="night"), 1)) < mean(frame(s, 1)) / 2


def test_portrait_map_fills_the_tall_frame():
    im = frame(WAR, 7, portrait=True)
    for y in (40, 1880):
        row = im.crop((0, y, 1080, y + 1)).getcolors(2000)
        assert len(row) > 1                                   # coasts or borders, not a flat band


# ---- story.json checks
@pytest.mark.parametrize("item, msg", [
    ({}, "needs one of country, place or route"),
    ({"country": "France", "place": "Paris"}, "needs one of country, place or route"),
    ({"country": []}, "\"country\" must be"), ({"country": 7}, "\"country\" must be"),
    ({"place": "X", "lat": 10}, "both \"lat\" and \"lon\""), ({"place": "X", "lat": 95, "lon": 0}, "\"lat\" must be"),
    ({"country": "France", "lat": 1, "lon": 1}, "only go with \"place\""),
    ({"route": ["Paris"]}, "2-8 stops"), ({"route": ["Paris", 5]}, "stop 2"),
    ({"route": "Paris"}, "2-8 stops"), ({"route": ["Paris", {"place": "X", "lat": 1}]}, "stop 2"),
])
def test_bad_items_are_named(item, msg):
    with pytest.raises(errors.PackError, match="Scene 3") as e:
        spec.validate({"type": "map", "items": [item]}, "Scene 3")
    assert msg in str(e.value)


@pytest.mark.parametrize("focus", ["France", [], [3]])
def test_bad_focus(focus):
    with pytest.raises(errors.PackError, match="\"focus\""):
        spec.validate({"type": "map", "items": [{"country": "France"}], "focus": focus}, "Scene 3")


# ---- the data
def test_a_damaged_download_is_refused_and_not_kept(tmp_path, monkeypatch):
    bad = tmp_path / "bad.geojson"
    bad.write_text("<html>captive portal</html>")
    monkeypatch.setattr(maps, "BASE_URL", tmp_path.as_uri() + "/")
    monkeypatch.setattr(maps, "FILES", {"bad.geojson": "0" * 64})
    with pytest.raises(errors.PackError, match="map data"):
        maps.ensure_data(tmp_path / "maps")
    assert list((tmp_path / "maps").iterdir()) == []


def test_no_internet_is_a_clear_message(tmp_path, monkeypatch):
    monkeypatch.setattr(maps, "BASE_URL", (tmp_path / "nowhere").as_uri() + "/")
    with pytest.raises(errors.PackError, match="Could not download the map data"):
        maps.ensure_data(tmp_path / "maps")


def test_labels_use_the_name_as_written_but_not_a_bare_code():
    texts = [lb.text for lb in maps.plan({"type": "map", "items": [{"country": "USA"}, {"country": "UK"}, {"country": "KHM"}]}).labels]
    assert sorted(texts) == ["Cambodia", "UK", "USA"]


def test_a_country_label_leaves_the_route_visible():
    p = maps.plan(WAR)
    box = next(lb.box for lb in p.labels if lb.text == "Austria-Hungary")
    assert not any(box[0] < x < box[2] and box[1] < y < box[3] for x, y, _ in p.routes[2])


def test_the_travelling_icon_makes_way_for_a_pin_at_the_end():
    s = {"type": "map", "items": [{"route": ["Vienna", "Sarajevo"], "icon": "car", "color": "orange"},
                                  {"place": "Sarajevo", "color": "purple"}]}
    x, y = maps.plan(s).view.xy(*maps.place("Sarajevo"))
    z = 1 + 0.025 * 7.9 / 8                                                 # the slow push-in of draw_frame
    beside_pin = [(int(W / 2 + (x + dx - W / 2) * z), int(H / 2 + (y - 68 - H / 2) * z)) for dx in (-37, 37)]
    im = frame(s, 7.9)
    assert all(im.getpixel(p) == im.getpixel((p[0], p[1] + 30)) for p in beside_pin)     # plain land, no badge


def test_a_route_bends_through_unnamed_points_without_labels_for_them():
    around = [{"lat": 15, "lon": -25}, {"lat": -36, "lon": 18}, {"lat": -15, "lon": 60}]
    s = {"type": "map", "items": [{"route": ["London", *around, "Kolkata"], "icon": "ship"}]}
    spec.validate(s, "Scene 1")
    p = maps.plan(s)
    assert [lb.text for lb in p.labels] == ["London", "Kolkata"] and len(p.stops[0]) == 2
    for pt in around:
        x, y = p.view.xy(pt["lon"], pt["lat"])
        assert min(abs(x - a) + abs(y - b) for a, b, _ in p.routes[0]) < 15
    chad = p.view.xy(18, 15)
    assert min(abs(chad[0] - a) + abs(chad[1] - b) for a, b, _ in p.routes[0]) > 100      # not across Africa


@pytest.mark.parametrize("route", [[{"lat": 1, "lon": 1}, "Paris"], ["Paris", {"lat": 1, "lon": 1}]])
def test_a_route_starts_and_ends_at_named_stops(route):
    with pytest.raises(errors.PackError, match="first and last stop"):
        spec.validate({"type": "map", "items": [{"route": route}]}, "Scene 3")
