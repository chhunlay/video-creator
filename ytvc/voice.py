"""`ytvc voice`: narration for each script chapter, made on the Mac with Kokoro (free, offline)."""
import tempfile
import urllib.request
import wave
from pathlib import Path

from . import media, script as script_mod, transcript
from .errors import PackError
from .pack import PACK, voice_file, voice_take

PARAGRAPH_GAP = 0.45            # seconds of silence between paragraphs
QUIET = 0.008                   # below this a sample is the engine's silence, not speech
MODEL_DIR = Path.home() / "Library/Application Support/ytvc/kokoro"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODEL_FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")


class KokoroEngine:
    """Kokoro TTS via kokoro-onnx (Apache-2.0 model; commercial use allowed)."""

    def __init__(self, model_dir=MODEL_DIR):
        try:
            from kokoro_onnx import Kokoro
        except ImportError:
            raise PackError("The free voice isn't installed: run  .venv/bin/pip install -e '.[voice]'") from None
        model_dir = Path(model_dir)
        model_dir.mkdir(parents=True, exist_ok=True)
        for name in MODEL_FILES:
            f = model_dir / name
            if not f.exists() or f.stat().st_size == 0:
                try:
                    urllib.request.urlretrieve(MODEL_URL + name, f)
                except OSError as e:
                    f.unlink(missing_ok=True)
                    raise PackError(f"Could not download the Kokoro voice model ({e}).") from None
        self._k = Kokoro(str(model_dir / MODEL_FILES[0]), str(model_dir / MODEL_FILES[1]))

    def speak(self, text, voice, speed):
        """Returns (samples as float list/array in -1..1, sample_rate)."""
        lang = "en-gb" if voice.startswith("b") else "en-us"
        try:
            return self._k.create(text, voice=voice, speed=speed, lang=lang)
        except (KeyError, ValueError) as e:
            raise PackError(f"Kokoro can't use voice \"{voice}\" ({e}).") from None


def _signature(chapter, sc):
    """Everything that changes how a chapter sounds. Without marks it is the same as before there were any, so old voiceovers stay."""
    cues = [f"{i}:{x.speaker or ''}{sc.voices.get(x.speaker, '')}:{x.pause}" for i, x in enumerate(chapter.lines) if x.speaker or x.pause is not None]
    cues = ([f"lead:{chapter.lead}"] if chapter.lead else []) + cues
    return f"voice={sc.voice} speed={sc.speed}" + (f" cues={'; '.join(cues)}" if cues else "") + f"\n\n{chapter.text}\n"


def _trim(samples, rate, head, tail):
    """Speech without the engine's own quiet edges, so that a written pause has exactly its length."""
    import numpy as np
    loud = np.flatnonzero(np.abs(samples) > QUIET)
    if not len(loud):
        return samples
    a = max(0, loud[0] - int(rate * .03)) if head else 0
    b = loud[-1] + int(rate * .1) if tail else len(samples)
    return samples[a:b]


def _speak(chapter, sc, engine):
    """A chapter as (samples, rate): every line in the voice of its speaker, with its pause after it."""
    import numpy as np
    ends = {id(x) for x in _last_lines(chapter)}
    parts, rate, cut = [], None, bool(chapter.lead)
    for x in chapter.lines:
        samples, rate = engine.speak(x.text, *sc.voices.get(x.speaker, (sc.voice, sc.speed)))
        written = x.pause is not None
        parts.append(_trim(np.asarray(samples, dtype="float32"), rate, cut, written))
        if written or x is not chapter.lines[-1]:
            gap = x.pause if written else PARAGRAPH_GAP if id(x) in ends else 0.0
            parts.append(np.zeros(int(rate * gap), dtype="float32"))
        cut = written
    return np.concatenate([np.zeros(int(rate * chapter.lead), dtype="float32"), *parts]), rate


def _last_lines(chapter):
    """The line that ends each paragraph."""
    k = -1
    for text in chapter.paragraphs:
        said = ""
        while said != text:
            k += 1
            said = f"{said} {chapter.lines[k].text}".strip()
        yield chapter.lines[k]


def _write_wav(samples, rate, path):
    """Mono float samples -> 48 kHz stereo 16-bit WAV (the format Premiere and the XML expect)."""
    import numpy as np
    pcm = (np.clip(np.asarray(samples, dtype="float32"), -1, 1) * 32767).astype("<i2")
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.wav"
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(pcm.tobytes())
        media.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
                   str(path)])


def spoken_text(pack_dir, n):
    """What the free voice was given to say in a chapter; None when the voiceover did not come from script.md."""
    f = Path(pack_dir) / "Script" / f"Chapter {n}.txt"
    return f.read_text().partition("\n\n")[2] if f.exists() else None


def make(folder, engine=None, force=False, listen=True, log=print):
    """
    Speaks every script chapter that has no voiceover yet (or whose text, voice or speed changed) and transcribes it.

    A changed chapter is saved as the next take ("Chapter 1 - take 2.wav"); earlier takes are never replaced.

    Parameters:
    folder (Path): The story folder with script.md.
    engine (object): Something with speak(text, voice, speed) -> (samples, rate); Kokoro by default.
    force (bool): Re-make every chapter.
    listen (bool): Transcribe the new chapters afterwards (word timings for the build).
    log (callable): Progress output.

    Returns:
    list[int]: The chapter numbers that were (re)made.
    """
    folder = Path(folder)
    sc = script_mod.parse(folder / "script.md")
    pack_dir = folder / PACK
    (pack_dir / "Script").mkdir(parents=True, exist_ok=True)
    made = []
    for ch in sc.chapters:
        current = voice_file(pack_dir, ch.n)
        sig_file = pack_dir / "Script" / f"Chapter {ch.n}.txt"
        sig = _signature(ch, sc)
        if current and not force and sig_file.exists() and sig_file.read_text() == sig:
            log(f"Chapter {ch.n}: voiceover is up to date")
            continue
        engine = engine or KokoroEngine()
        log(f"Chapter {ch.n}: speaking {len(ch.text.split())} words ({sc.voice})...")
        samples, rate = _speak(ch, sc, engine)
        # never replace a voiceover Premiere may have imported: a new voice is the next take
        wav = pack_dir / (f"Chapter {ch.n} - take {voice_take(current.name, ch.n) + 1}.wav" if current
                          else f"Chapter {ch.n}.wav")
        _write_wav(samples, rate, wav)
        sig_file.write_text(sig)
        made.append(ch.n)
        old = pack_dir / "Transcript" / f"Chapter {ch.n}.json"
        old.unlink(missing_ok=True)          # timings of the old voice are wrong now
    if listen and made:
        out_dir = pack_dir / "Transcript"
        out_dir.mkdir(exist_ok=True)
        for n in made:
            log(f"Chapter {n}: transcribing...")
            words, _ = transcript.transcribe(voice_file(pack_dir, n), out_dir / f"Chapter {n}.json",
                                             spoken=spoken_text(pack_dir, n))
            (out_dir / f"Chapter {n}.txt").write_text(transcript.readable(words))
    return made
