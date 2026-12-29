"""Voice loudness matching and music that ducks under the voice."""
import json
import subprocess
from types import SimpleNamespace

import pytest

from ytvc import audio, media, story
from ytvc.errors import PackError
from ytvc.timeline import Layout


def db(gain):
    return 20 * audio.math.log10(gain)


def tone(path, volume):
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"sine=d=3,volume={volume}dB", "-ar", "48000",
                    "-ac", "2", str(path)], check=True)
    return path


def bed(speech, lift=6.0, length=9999, end=300, total=400):
    st = SimpleNamespace(music=[SimpleNamespace(track="T", artist="A", chapters=[1], level=0.1, lift=lift)])
    lay = Layout({1: 0}, {1: end}, end, total, [], [], [])
    return audio.music_clips(st, lay, lambda name: ("t.mp3", length), speech)[0]


# ---- loudness
def test_loudness_reads_level_and_peak(tmp_path):
    quiet, loud = (media.loudness(tone(tmp_path / f"{v}.wav", v)) for v in (-20, -10))
    assert loud[0] - quiet[0] == pytest.approx(10, abs=0.3)
    assert loud[1] - quiet[1] == pytest.approx(10, abs=0.3)


def test_loudness_of_silence_is_none(tmp_path):
    f = tmp_path / "silent.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "2", str(f)],
                   check=True)
    assert media.loudness(f) is None


def test_voice_gains_bring_chapters_to_the_target():
    gains = audio.voice_gains({1: (-22.0, -12.0), 2: (-18.0, -10.0)})
    assert db(gains[1]) == pytest.approx(6) and db(gains[2]) == pytest.approx(2)


def test_voice_gains_never_clip_and_still_match():
    gains = audio.voice_gains({1: (-24.0, -5.0), 2: (-20.0, -9.0)})   # chapter 1 can only rise 4 dB
    assert db(gains[1]) == pytest.approx(4)
    assert -24 + db(gains[1]) == pytest.approx(-20 + db(gains[2]))


def test_voice_gains_leave_a_silent_chapter_alone():
    assert audio.voice_gains({1: None}) == {1: 1.0}
    assert audio.voice_gains({1: None, 2: (-20.0, -10.0)})[1] == 1.0


def test_voice_gain_stays_within_premieres_limit():
    assert db(audio.voice_gains({1: (-50.0, -40.0)})[1]) == pytest.approx(audio.MAX_GAIN_DB)


# ---- where the voice speaks
def test_speech_joins_short_pauses_and_splits_long_ones():
    lay = Layout({1: 0, 2: 330}, {1: 300, 2: 480}, 480, 600, [], [], [])
    silences = {1: ([], [(2.0, 2.3), (5.0, 6.0), (9.8, 10.0)]), 2: ([], [])}
    # 0.3 s pause ignored, 1 s pause splits, the chapter gap splits
    assert audio.speech(lay, silences) == [(0, 150), (180, 294), (330, 480)]


def test_speech_of_an_all_silent_chapter_is_empty():
    lay = Layout({1: 0}, {1: 60}, 60, 60, [], [], [])
    assert audio.speech(lay, {1: ([], [(0.0, 2.0)])}) == []


# ---- ducking
def test_music_sits_at_level_under_voice_and_rises_in_a_long_pause():
    clip = bed([(0, 100), (200, 300)])[0]
    keys = dict(clip.level_keys)
    assert keys[100] == pytest.approx(0.1) and keys[200] == pytest.approx(0.1)
    assert keys[100 + audio.RISE] == pytest.approx(0.1 * 10 ** (6 / 20))
    assert keys[200 - audio.FALL] == pytest.approx(0.1 * 10 ** (6 / 20))


def test_music_rises_only_part_way_in_a_short_pause():
    keys = dict(bed([(0, 100), (118, 300)])[0].level_keys)
    peak = max(v for t, v in keys.items() if 100 < t < 118)
    assert 0.1 < peak < 0.1 * 10 ** (6 / 20)


def test_music_rises_after_the_last_word_then_fades_out():
    keys = bed([(0, 300)])[0].level_keys
    assert dict(keys)[355] == pytest.approx(0.1 * 10 ** (6 / 20))
    assert keys[-1] == (400, 0.0)


def test_lift_zero_keeps_the_music_flat():
    assert {v for _, v in bed([(0, 100), (200, 300)], lift=0)[0].level_keys} == {0.0, 0.1}


def test_ducking_continues_smoothly_across_a_repeated_track():
    a, b = bed([(0, 100), (200, 300)], length=150)[:2]
    assert a.level_keys[-1][0] == 150 and b.level_keys[0][0] == 0
    assert a.level_keys[-1][1] == pytest.approx(b.level_keys[0][1]) and b.level_keys[0][1] > 0.1


def test_keys_are_in_order_inside_the_clip_and_never_negative():
    for clip in bed([(0, 20), (40, 60), (90, 300)], length=70):
        times = [t for t, _ in clip.level_keys]
        assert times == sorted(set(times)) and times[0] == 0 and times[-1] == clip.end - clip.start
        assert all(v >= 0 for _, v in clip.level_keys)


def test_music_shorter_than_its_fades_still_starts_and_ends_silent():
    keys = bed([(0, 40)], end=40, total=40)[0].level_keys
    assert keys[0] == (0, 0.0) and keys[-1] == (40, 0.0) and max(v for _, v in keys) > 0


@pytest.mark.parametrize("lift", [-1, 13, "loud", True])
def test_story_refuses_a_bad_lift(tmp_path, lift):
    raw = {"title": "T", "chapters": [{"n": 1}], "scenes": [{"scene": 1, "chapter": 1}],
           "music": [{"track": "Calm", "chapters": [1], "lift": lift}]}
    (tmp_path / "story.json").write_text(json.dumps(raw))
    with pytest.raises(PackError, match="Calm.*lift"):
        story.load(tmp_path / "story.json")


# ---- the finished mix
from ytvc import mix  # noqa: E402
from ytvc.xmeml import Clip  # noqa: E402

np = pytest.importorskip("numpy")
LAY = Layout({1: 0}, {1: 90}, 90, 90, [], [], [])


def clip(path, level):
    return Clip("x", path, 0, 90, level=level, level_keys=[(0, level), (90, level)])


def test_a_mix_that_would_distort_is_turned_down_together(tmp_path):
    f = tone(tmp_path / "loud.wav", 20)
    voice, music = [clip(f, 1.0)], [clip(f, .5)]
    mix.balance(voice, music, [], LAY, [(0, 90)])
    assert voice[0].level / music[0].level == pytest.approx(2) and voice[0].level < 1
    assert db(np.abs(mix.render(voice + music, 90)).max()) == pytest.approx(mix.CEILING, abs=.1)


def test_a_good_mix_keeps_its_levels(tmp_path):
    f = tone(tmp_path / "ok.wav", 0)
    voice, music = [clip(f, 1.0)], [clip(f, .2)]
    assert mix.balance(voice, music, [], LAY, [(0, 90)]) == [] and voice[0].level == 1.0


@pytest.mark.parametrize("level, word", ((.01, "hard to hear"), (.9, "fights")))
def test_music_at_the_wrong_level_is_reported(tmp_path, level, word):
    f = tone(tmp_path / "t.wav", 0)
    out = mix.balance([clip(f, 1.0)], [clip(f, level)], [], LAY, [(0, 90)])
    assert len(out) == 1 and word in out[0]


def test_a_sound_past_the_end_or_no_music_is_fine(tmp_path):
    f = tone(tmp_path / "t.wav", 0)
    assert mix.balance([clip(f, 1.0)], [], [Clip("s", f, 80, 170, level=1.0)], LAY, [(0, 90)]) == []


def test_auto_level_puts_a_quiet_and_a_loud_track_at_the_same_place(tmp_path):
    levels = []
    for v in (-10, 5):
        f = tone(tmp_path / f"{v}.wav", v)
        st = SimpleNamespace(music=[SimpleNamespace(track="T", chapters=[1], level="auto", lift=6)])
        audio.set_levels(st, LAY, lambda name, f=f: (f, 90), -16.0)
        levels.append(db(st.music[0].level) + v)
        assert media.loudness(f)[0] + db(st.music[0].level) == pytest.approx(-16 - audio.MUSIC_UNDER, abs=.3)
    assert levels[0] == pytest.approx(levels[1], abs=.3)


def test_a_sound_ends_with_the_video():
    item = SimpleNamespace(name="Bell", level=.5)
    lay = Layout({1: 0}, {1: 90}, 90, 100, [], [], [SimpleNamespace(item=item, start=70, end=0)])
    c, = audio.sfx_clips(lay, lambda name: ("b.wav", 200))
    assert c.end == 100 and c.level_keys[-1] == (30, 0.0)
