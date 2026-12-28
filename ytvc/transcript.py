"""`ytvc listen`: word timings (whisper-cli) and pauses (ffmpeg silencedetect) for each chapter voiceover."""
import difflib
import json
import re
import subprocess
import tempfile
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

from . import media
from .errors import PackError

DEFAULT_MODEL = Path.home() / "Library/Application Support/ClaudeUpdater/models/ggml-large-v3-turbo.bin"

DTW_MODELS = {f"{size}{lang}" for size in ("tiny", "base", "small", "medium") for lang in ("", ".en")} | {
    "large.v1", "large.v2", "large.v3", "large.v3.turbo"}
# whisper copies the style of its prompt: without one it sometimes leaves all punctuation out of a chapter
PROMPT = "Hello, and welcome. This is a story, told in short sentences. Shall we begin? Yes, let's."


@dataclass(frozen=True)
class Word:
    text: str
    start: float
    end: float


def normalize(s):
    """Lowercase words only, so 'Don’t, 1914!' matches 'dont 1914'."""
    s = unicodedata.normalize("NFKC", s).lower().replace("’", "").replace("'", "")
    return " ".join(re.sub(r"[^\w]+", " ", s).split())


def dtw_preset(model):
    """whisper's name for the precise timing table that fits a model file, or None for an unknown model."""
    m = re.fullmatch(r"ggml-(.+?)(?:-q\d\w*)?\.bin", Path(model).name)
    name = m.group(1).replace("-", ".") if m else None
    return name if name in DTW_MODELS else None


def parse_whisper(data, silences, total):
    """
    Words with their times from whisper's full JSON.

    A token's normal offsets can be a second early in long chapters, which put cuts before the previous sentence was
    over; "t_dtw" follows the sound itself. A word lasts until the next one, or until the pause after it starts.

    Parameters:
    data (dict): whisper-cli -ojf output.
    silences (list[tuple[float, float]]): Pauses in the audio.
    total (float): Length of the audio in seconds.

    Returns:
    list[Word]: The words in order.
    """
    found = []
    for t in (t for seg in data["transcription"] for t in seg["tokens"]):
        text = t["text"]
        if text.startswith("[_") or not text.strip():
            continue
        if found and not text.startswith(" "):      # a word whisper split into pieces, or its punctuation
            found[-1][0] += text.strip()
            continue
        start = t["t_dtw"] / 100 if t.get("t_dtw", -1) >= 0 else t["offsets"]["from"] / 1000
        found.append([text.strip(), max(start, found[-1][1]) if found else start])
    words = []
    for (text, start), following in zip(found, [f[1] for f in found[1:]] + [total]):
        pause = next((a for a, _ in silences if start < a < following), following)
        words.append(Word(text, start, pause))
    return words


def drop_invented(words, spoken):
    """
    Leaves out words the transcriber made up: at the end of a chapter it can repeat a line or add a stray word.

    Only words with nothing in their place in the text go; "2011" for "twenty eleven" stays.

    Parameters:
    words (list[Word]): The transcript.
    spoken (str): What the voice was given to say.

    Returns:
    list[Word]: The words that were really spoken.
    """
    pieces = [(p, i) for i, w in enumerate(words) for p in normalize(w.text).split()]
    ops = difflib.SequenceMatcher(None, [p for p, _ in pieces], normalize(spoken).split(), autojunk=False).get_opcodes()
    kept = {pieces[k][1] for op, a, b, _, _ in ops if op != "delete" for k in range(a, b)}
    return [w for i, w in enumerate(words) if i in kept]


def parse_silences(log, total):
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    ends += [total] * (len(starts) - len(ends))
    return [(round(a, 3), round(b, 3)) for a, b in zip(starts, ends)]


def save(path, words, silences):
    Path(path).write_text(json.dumps({"words": [asdict(w) for w in words], "silences": silences}, indent=1))


def load(path):
    d = json.loads(Path(path).read_text())
    return [Word(**w) for w in d["words"]], [tuple(s) for s in d["silences"]]


def transcribe(audio, out_json, model=DEFAULT_MODEL, spoken=None):
    """
    Writes one chapter's words and pauses to a JSON file next to the pack.

    Parameters:
    audio (Path): The chapter voiceover (mp3/wav).
    out_json (Path): Where the transcript goes.
    model (Path): The whisper ggml model.
    spoken (str): The text the voice was given, when it is known: words that are not in it are dropped.

    Returns:
    tuple[list[Word], list[tuple[float, float]]]: Words and silences, in seconds.
    """
    if not Path(model).exists():
        raise PackError(f"Whisper model not found: {model}")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "voice.wav"
        media.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-ar", "16000", "-ac", "1", str(wav)])
        preset = dtw_preset(model)
        precise = ["-dtw", preset, "-nfa"] if preset else []        # flash attention would switch the timing off
        base = ["whisper-cli", "-m", str(model), "-f", str(wav), "-ojf", *precise, "-of", str(Path(tmp) / "out"), "-np"]
        try:
            media.run([*base, "--prompt", PROMPT])
        except PackError:
            media.run(base)              # some recordings crash whisper 1.9 when a prompt meets the precise timing
        data = json.loads((Path(tmp) / "out.json").read_text(errors="replace"))
    log = subprocess.run(["ffmpeg", "-i", str(audio), "-af", "silencedetect=noise=-35dB:d=0.15", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    total = media.probe(audio)["frames"] / media.FPS
    silences = parse_silences(log, total)
    words = parse_whisper(data, silences, total)
    if spoken:
        words = drop_invented(words, spoken)
    save(out_json, words, silences)
    return words, silences


def readable(words):
    """One sentence per line with its start time, for writing story.json."""
    lines, cur = [], []
    for w in words:
        cur.append(w)
        if w.text[-1:] in ".?!":
            lines.append(f"[{cur[0].start:7.2f}] " + " ".join(x.text for x in cur))
            cur = []
    if cur:
        lines.append(f"[{cur[0].start:7.2f}] " + " ".join(x.text for x in cur))
    return "\n".join(lines) + "\n"
