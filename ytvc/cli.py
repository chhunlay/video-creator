"""The `ytvc` command: check, listen, script, voice, rough, draft, animate, imagine, review, build, short, thumbnail, sounds, feedback, presets."""
import argparse
import sys
import webbrowser
from pathlib import Path

from . import __version__, attention, build, draft, feedback, imagine, pack, presets, review, short, story, transcript, voice
from .errors import PackError


def cmd_check(args):
    warnings = pack.check(args.folder)
    print(f"Pack ready in \"{args.folder / pack.PACK}\" (contact sheet: Contact sheet.jpg)")
    for w in warnings:
        print(f"  ! {w}")


def cmd_listen(args):
    pack_dir = args.folder / pack.PACK
    chapters = sorted((f for f in pack_dir.glob("Chapter *.*") if pack.chapter_number(f.name)),
                      key=lambda f: pack.chapter_number(f.name))
    if not chapters:
        raise PackError("No chapter voiceovers in Pack Media: run `ytvc check` first.")
    out_dir = pack_dir / "Transcript"
    out_dir.mkdir(exist_ok=True)
    for f in chapters:
        n = pack.chapter_number(f.name)
        out = out_dir / f"Chapter {n}.json"
        if out.exists() and not args.force:
            print(f"Chapter {n}: already transcribed")
            continue
        print(f"Chapter {n}: transcribing...", flush=True)
        words, silences = transcript.transcribe(f, out, args.model, voice.spoken_text(pack_dir, n))
        (out_dir / f"Chapter {n}.txt").write_text(transcript.readable(words))
        print(f"Chapter {n}: {len(words)} words, {len(silences)} pauses")


def cmd_voice(args):
    made = voice.make(args.folder, force=args.force)
    print(f"Voiceover ready ({len(made)} chapter(s) made). Next: ytvc draft" if made else "Nothing to do.")


def cmd_script(args):
    seconds, warnings = attention.report(args.folder)
    print(f"About {int(seconds // 60)}:{int(seconds % 60):02d} long. "
          + (f"{len(warnings)} place(s) where viewers may leave:" if warnings else "Nothing stands out. Next: ytvc rough"))
    for w in warnings:
        print(f"  ! {w}")


def cmd_rough(args):
    try:
        from . import rough
    except ImportError:
        raise PackError("The rough version needs pycairo: run  .venv/bin/pip install -e \".[anim]\"") from None
    cmd_script(args)
    voice.make(args.folder)
    xml, cards = rough.make(args.folder)
    print(f"Done: {xml.name} ({cards} sketches)")
    print("In Premiere: Claude Updater -> Load latest. Watch it once without stopping: where you get bored, the story needs work.")


def cmd_draft(args):
    draft.draft(args.folder)
    print("Next: edit story.json (labels, sounds, music), then ytvc build --placeholders")


def cmd_animate(args):
    try:
        from .anim import render
    except ImportError:
        raise PackError("Animation needs pycairo: run  .venv/bin/pip install -e \".[anim]\"") from None
    written, skipped = render.animate(args.folder, preview=args.preview, only=set(args.only) or None, test=args.test, slow=args.slow)
    if args.test:
        print("Every frame can be drawn.")
        return
    if args.preview:
        print(f"{len(written)} preview(s) in \"{pack.PACK}/{render.PREVIEWS}\"")
        return
    print(f"{len(written)} scene(s) animated." + (" Next: ytvc check, then ytvc build" if written else ""))
    if skipped:
        print(f"  Skipped (already have a file; give the scene a new number to redo it): "
              f"{', '.join(map(str, skipped))}")


def cmd_imagine(args):
    written, skipped = imagine.imagine(args.folder, only=set(args.only) or None)
    print(f"{len(written)} AI picture(s) made." + (" Next: ytvc check, then ytvc build" if written else ""))
    if skipped:
        print(f"  Skipped (already have a file; give the scene a new number to redo it): "
              f"{', '.join(map(str, skipped))}")


def cmd_review(args):
    page, problems = review.make(args.folder)
    print(f"Review page: {page.name} ({problems} problem(s) found)")
    if not args.no_open:
        webbrowser.open(page.as_uri())


def cmd_build(args):
    xml, warnings = build.build(args.folder, args.library, placeholders=args.placeholders, slow=args.slow)
    print(f"Done: {xml.name}")
    print("In Premiere: Claude Updater -> tick the new version -> Load latest.")
    for w in warnings:
        print(f"  ! {w}")


def cmd_short(args):
    st = story.load(args.folder / "story.json")
    if not st.shorts:
        raise PackError("story.json has no \"shorts\" yet: add {\"title\", \"chapter\", \"from\", \"to\"} entries.")
    for k in args.only or range(1, len(st.shorts) + 1):
        xml, warnings = short.build_short(args.folder, k, args.library)
        print(f"Done: {xml.name}")
        for w in warnings:
            print(f"  ! {w}")
    print("In Premiere: Claude Updater -> tick the new Short -> Load latest.")


def cmd_thumbnail(args):
    try:
        from .anim import thumb
    except ImportError:
        raise PackError("Thumbnails need pycairo: run  .venv/bin/pip install -e \".[anim]\"") from None
    for f in thumb.make(args.folder):
        print(f"Thumbnail: YouTube/Thumbnails/{f.name}")


def cmd_sounds(args):
    try:
        from . import sounds
    except ImportError:
        raise PackError("Sounds need numpy: run  .venv/bin/pip install -e \".[voice]\"") from None
    written = sounds.save(args.folder / "SFX")
    print(f"{len(written)} new sound(s) in {args.folder / 'SFX'}" + ("" if written else " (all were there already)"))


def cmd_feedback(args):
    print(feedback.summary(args.folder))


def cmd_presets(args):
    if args.letter:
        print(presets.describe(presets.get(args.letter)))
        return
    for p in presets.every():
        print(f"{p.letter} - {p.name}: {p.about}")
    print("Put \"preset: A\" at the top of script.md to use one; `ytvc presets A` shows its rules.")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ytvc", description="Story pack -> Premiere Pro timeline.")
    ap.add_argument("--version", action="version", version=f"ytvc {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, help_ in (("check", cmd_check, "copy and fix the pack, make a contact sheet"),
                            ("listen", cmd_listen, "transcribe the chapter voiceovers"),
                            ("script", cmd_script, "find the places in script.md where viewers may leave"),
                            ("rough", cmd_rough, "voice and simple sketches, to judge the story before drawing it"),
                            ("voice", cmd_voice, "speak script.md with the free voice and transcribe it"),
                            ("draft", cmd_draft, "write a first story.json and shot list"),
                            ("animate", cmd_animate, "draw the scenes that have an \"anim\" entry"),
                            ("imagine", cmd_imagine, "make free AI pictures for scenes with \"ai\""),
                            ("review", cmd_review, "make a page to check every scene before Premiere"),
                            ("build", cmd_build, "build the next <title> vN.xml from story.json"),
                            ("short", cmd_short, "build vertical Shorts from story.json \"shorts\""),
                            ("thumbnail", cmd_thumbnail, "make three thumbnail designs"),
                            ("sounds", cmd_sounds, "make our own soft sound effects for the library"),
                            ("feedback", cmd_feedback, "show the newest Premiere markers / edits"),
                            ("presets", cmd_presets, "list the presets, or explain one")):
        p = sub.add_parser(name, help=help_)
        if name == "sounds":
            p.add_argument("folder", type=Path, nargs="?", default=build.DEFAULT_LIBRARY, help="the sound library")
        elif name == "presets":
            p.add_argument("letter", nargs="?", help="explain this one")
            p.set_defaults(folder=Path("."))
        else:
            p.add_argument("folder", type=Path, help="the story folder")
        p.set_defaults(fn=fn)
        if name == "listen":
            p.add_argument("--model", type=Path, default=transcript.DEFAULT_MODEL)
            p.add_argument("--force", action="store_true", help="transcribe again")
        if name == "voice":
            p.add_argument("--force", action="store_true", help="speak every chapter again")
        if name == "imagine":
            p.add_argument("--only", type=int, nargs="*", default=[], help="scene numbers to do")
        if name == "animate":
            p.add_argument("--test", action="store_true", help="only try every frame, write nothing")
            p.add_argument("--preview", action="store_true", help="still previews instead of videos")
            p.add_argument("--only", type=int, nargs="*", default=[], help="scene numbers to do")
        if name in ("animate", "build"):
            p.add_argument("--slow", action="store_true", help="allow scenes too long for \"pace\": \"fast\"")
        if name == "short":
            p.add_argument("--library", type=Path, default=build.DEFAULT_LIBRARY)
            p.add_argument("--only", type=int, nargs="*", default=[], help="short numbers to build")
        if name == "review":
            p.add_argument("--no-open", action="store_true", help="don't open the page in the browser")
        if name == "build":
            p.add_argument("--library", type=Path, default=build.DEFAULT_LIBRARY)
            p.add_argument("--placeholders", action="store_true", help="placeholder cards for missing scenes")
    args = ap.parse_args(argv)
    args.folder = args.folder.expanduser().resolve()
    if not args.folder.is_dir():
        print(f"Problem: folder not found: {args.folder}", file=sys.stderr)
        return 1
    try:
        args.fn(args)
    except PackError as e:
        print(f"Problem: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
