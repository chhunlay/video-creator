import json

from ytvc import transcript
from ytvc.errors import PackError
from ytvc.transcript import Word


def tok(text, dtw, a=0, b=0):
    return {"text": text, "t_dtw": dtw, "offsets": {"from": a, "to": b}}


def whisper(*tokens):
    return {"transcription": [{"tokens": list(tokens)}]}


def test_parse_whisper_joins_tokens_into_words_at_their_precise_times():
    data = whisper(tok("[_BEG_]", -1), tok(" On", 12), tok(" Sara", 40), tok("jevo", 60), tok(",", 80), tok(" 1914", 120), tok(".", 150))
    words = transcript.parse_whisper(data, [], 2.0)
    assert [(w.text, w.start) for w in words] == [("On", 0.12), ("Sarajevo,", 0.4), ("1914.", 1.2)]
    assert [w.end for w in words] == [0.4, 1.2, 2.0]


def test_a_word_ends_where_the_pause_after_it_starts():
    words = transcript.parse_whisper(whisper(tok(" one.", 20), tok(" You", 200)), [(0.8, 1.9), (2.5, 3.0)], 3.0)
    assert [w.end for w in words] == [0.8, 2.5]


def test_times_fall_back_to_the_rough_ones_and_never_run_backwards():
    data = whisper(tok(" a", -1, 100, 300), tok(" b", -1, 300, 500), tok(" c", 20, 500, 700))
    assert [w.start for w in transcript.parse_whisper(data, [], 1.0)] == [0.1, 0.3, 0.3]


def test_the_timing_preset_comes_from_the_model_file():
    assert transcript.dtw_preset("ggml-large-v3-turbo.bin") == "large.v3.turbo"
    assert transcript.dtw_preset("ggml-large-v3-turbo-q5_0.bin") == "large.v3.turbo"
    assert transcript.dtw_preset("my-own-model.bin") is None


def test_parse_silences_from_ffmpeg_log():
    log = ("[silencedetect @ 0x1] silence_start: 3.05\n"
           "[silencedetect @ 0x1] silence_end: 3.42 | silence_duration: 0.37\n"
           "[silencedetect @ 0x1] silence_start: 9.9\n")
    assert transcript.parse_silences(log, total=11.0) == [(3.05, 3.42), (9.9, 11.0)]


def test_normalize_handles_curly_quotes_case_and_punctuation():
    assert transcript.normalize("Don’t, 1914!") == "dont 1914"
    assert transcript.normalize("  The  Wrong—Turn ") == "the wrong turn"


def test_save_and_load_round_trip(tmp_path):
    p = tmp_path / "Chapter 1.json"
    transcript.save(p, [Word("Hi", 0.1, 0.4)], [(0.4, 0.9)])
    words, silences = transcript.load(p)
    assert words == [Word("Hi", 0.1, 0.4)] and silences == [(0.4, 0.9)]


def said(text):
    return [Word(w, i / 2, i / 2 + 0.4) for i, w in enumerate(text.split())]


def heard(words):
    return " ".join(w.text for w in words)


def test_words_the_voice_was_never_given_are_dropped():
    words = said("A radio. And the name The name of it. It was January. memory.")
    kept = transcript.drop_invented(words, "A radio. And the name of it. It was January.")
    assert transcript.normalize(heard(kept)) == "a radio and the name of it it was january"


def test_a_repeated_last_line_is_dropped_but_a_real_repeat_stays():
    words = said("Turns and turns. Knock on their door. knock on their door.")
    assert heard(transcript.drop_invented(words, "Turns and turns. Knock on their door.")) == "Turns and turns. Knock on their door."


def test_numbers_written_as_digits_are_kept():
    words = said("It is 7:59 and 1.8 million, in 2011.")
    assert transcript.drop_invented(words, "It is seven fifty nine and one point eight million, in twenty eleven.") == words


def test_a_crash_with_the_prompt_is_tried_again_without_it(tmp_path, monkeypatch):
    from ytvc import media
    model, calls = tmp_path / "ggml-large-v3-turbo.bin", []
    model.write_text("")

    def run(cmd, *a, **k):
        if cmd[0] != "whisper-cli":
            return
        calls.append(cmd)
        if "--prompt" in cmd:
            raise PackError("whisper-cli failed")
        out = cmd[cmd.index("-of") + 1]
        with open(out + ".json", "w") as f:
            json.dump({"transcription": [{"tokens": [{"text": " Hello", "offsets": {"from": 0, "to": 400}, "t_dtw": 10}]}]}, f)

    monkeypatch.setattr(media, "run", run)
    monkeypatch.setattr(media, "probe", lambda f: {"frames": 30})
    words, _ = transcript.transcribe(tmp_path / "a.wav", tmp_path / "out.json", model)
    assert [w.text for w in words] == ["Hello"]
    assert len(calls) == 2 and "-dtw" in calls[1]
