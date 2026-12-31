import math

from ytvc import media, voice
from ytvc import pack as pack_mod

SCRIPT = "---\ntitle: Test\nvoice: bm_george\n---\n# Chapter 1: One\nHello there.\n\nSecond part.\n# Chapter 2: Two\nBye.\n"


class FakeEngine:
    def __init__(self):
        self.calls = []

    def speak(self, text, v, speed):
        self.calls.append(text)
        rate = 24000
        return [0.2 * math.sin(i / 10) for i in range(rate)], rate    # 1 s per paragraph


def test_writes_48k_stereo_and_joins_paragraphs(tmp_path):
    (tmp_path / "script.md").write_text(SCRIPT)
    eng = FakeEngine()
    assert voice.make(tmp_path, eng, listen=False, log=lambda *a: None) == [1, 2]
    info = media.probe(tmp_path / "Pack Media" / "Chapter 1.wav")
    assert (info["samplerate"], info["channels"]) == (48000, 2)
    assert info["frames"] == round((1 + voice.PARAGRAPH_GAP + 1) * 30)    # two paragraphs + one gap
    assert eng.calls == ["Hello there.", "Second part.", "Bye."]


def test_skips_unchanged_and_remakes_changed_chapter(tmp_path):
    (tmp_path / "script.md").write_text(SCRIPT)
    voice.make(tmp_path, FakeEngine(), listen=False, log=lambda *a: None)
    media.probe.cache_clear()
    assert voice.make(tmp_path, FakeEngine(), listen=False, log=lambda *a: None) == []
    (tmp_path / "script.md").write_text(SCRIPT.replace("Bye.", "Goodbye, friends."))
    eng = FakeEngine()
    pack = tmp_path / "Pack Media"
    before = (pack / "Chapter 2.wav").read_bytes()
    assert voice.make(tmp_path, eng, listen=False, log=lambda *a: None) == [2]
    assert eng.calls == ["Goodbye, friends."]
    assert (pack / "Chapter 2.wav").read_bytes() == before            # the imported take is untouched
    assert pack_mod.voice_file(pack, 2).name == "Chapter 2 - take 2.wav"
    assert pack_mod.voice_file(pack, 1).name == "Chapter 1.wav"


def test_spoken_text_leaves_out_the_voice_settings(tmp_path):
    (tmp_path / "Script").mkdir()
    (tmp_path / "Script" / "Chapter 2.txt").write_text("voice=am_michael speed=0.95\n\nHello there.\n\nBye.")
    assert voice.spoken_text(tmp_path, 2) == "Hello there.\n\nBye."
    assert voice.spoken_text(tmp_path, 3) is None


CUES = ("---\ntitle: T\nvoice: am_michael\nspeed: 1\nvoices: Agata = bf_emma 1.1\n---\n"
        "# Chapter 1: One\n[pause 1]\nYou knock. [pause 2] Nothing.\n\nAgata: Are you there?\n")


class Voices(FakeEngine):
    def speak(self, text, v, speed):
        self.calls.append((text, v, speed))
        rate = 24000
        quiet = [0.0] * rate                                         # half a second of nothing on both sides
        return quiet[:rate // 2] + [0.2 * math.sin(i / 10) for i in range(rate)] + quiet[:rate // 2], rate


def test_every_character_has_a_voice_and_a_pause_is_as_long_as_written(tmp_path):
    (tmp_path / "script.md").write_text(CUES)
    eng = Voices()
    media.probe.cache_clear()
    voice.make(tmp_path, eng, listen=False, log=lambda *a: None)
    assert eng.calls == [("You knock.", "am_michael", 1.0), ("Nothing.", "am_michael", 1.0), ("Are you there?", "bf_emma", 1.1)]
    secs = media.probe(tmp_path / "Pack Media" / "Chapter 1.wav")["frames"] / 30
    # the quiet edges of the speech beside a written pause are cut, so 2 s is 2 s
    assert abs(secs - (1 + 1 + 2 + 1.5 + voice.PARAGRAPH_GAP + 2)) < 0.4
    assert voice.spoken_text(tmp_path / "Pack Media", 1) == "You knock. Nothing.\n\nAre you there?\n"


def test_a_new_pause_or_voice_makes_a_new_take(tmp_path):
    (tmp_path / "script.md").write_text(CUES)
    quiet = dict(listen=False, log=lambda *a: None)
    assert voice.make(tmp_path, Voices(), **quiet) == [1] and voice.make(tmp_path, Voices(), **quiet) == []
    (tmp_path / "script.md").write_text(CUES.replace("pause 2", "pause 3"))
    assert voice.make(tmp_path, Voices(), **quiet) == [1]
    (tmp_path / "script.md").write_text(CUES.replace("pause 2", "pause 3").replace("bf_emma", "bf_alice"))
    assert voice.make(tmp_path, Voices(), **quiet) == [1]


def test_a_script_without_marks_keeps_the_voiceover_it_has():
    from ytvc.script import Chapter, Line, Script
    ch = Chapter(1, "One", ["Hello.", "Bye."], [Line("Hello."), Line("Bye.")])
    assert voice._signature(ch, Script("T", "bm_george", 0.95, [ch])) == "voice=bm_george speed=0.95\n\nHello.\n\nBye.\n"
