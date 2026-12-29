import subprocess
from pathlib import Path

import pytest
from PIL import Image

from ytvc import errors, media, pack


def test_scene_number_from_generator_names():
    assert pack.scene_number("Scene_02_-_Option_1:_20261024225725.jpg") == 2
    assert pack.scene_number("Scene_31_–_Young_man_20261024225725.jpg") == 31
    assert pack.scene_number("Scene 083b.jpg") == 83
    assert pack.scene_number("Driver_turning_steering_wheel_2026.mp4") is None


def test_reference_files_are_never_scenes():
    assert pack.is_reference("Character_reference_sheet_illust…_20261024225725.jpg")
    assert pack.is_reference("Reference_Sheet_–_Main_Characters_2026.jpg")
    assert pack.is_reference("Cover_–_The_man_who_2026.jpg")
    assert not pack.is_reference("Scene_04_–_Exchanging_the_2026.jpg")


def test_chapter_number_with_or_without_space():
    assert pack.chapter_number("Chapter1.mp3") == 1
    assert pack.chapter_number("Chapter 5.mp3") == 5
    assert pack.chapter_number("Forest Lullabye.mp3") is None


def test_safe_name_drops_ampersand():
    assert pack.safe_name("Salt & Pepper") == "Salt and Pepper"


def test_majority_size_wins():
    assert pack.majority_size([(1376, 768), (1376, 768), (1920, 1080)]) == (1376, 768)


def test_check_accepts_chapters_made_by_ytvc_voice(tmp_path):
    out = tmp_path / "Pack Media"
    out.mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "1",
                    str(out / "Chapter 1.wav")], check=True)
    Image.new("RGB", (1376, 768), "gray").save(tmp_path / "Scene 1.jpg")
    assert pack.check(tmp_path) == []
    assert (out / "Scene 001.jpg").exists()


def test_voice_file_picks_the_newest_take(tmp_path):
    for name in ("Chapter 1.mp3", "Chapter 1 - take 2.wav", "Chapter 1 - take 10.wav", "Chapter 12.wav", "Chapter 1 - notes.txt"):
        (tmp_path / name).write_bytes(b"x")
    assert pack.voice_file(tmp_path, 1).name == "Chapter 1 - take 10.wav"
    assert pack.voice_file(tmp_path, 12).name == "Chapter 12.wav"
    assert pack.voice_file(tmp_path, 3) is None


def test_a_stopped_check_leaves_no_half_written_scene(tmp_path, monkeypatch):
    out = tmp_path / "Pack Media"
    out.mkdir()
    (out / "Chapter 1.wav").write_bytes(b"x")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=320x180:r=30", "-t", "2",
                    str(tmp_path / "Scene 1.mp4")], check=True)
    real = media.run

    def stopped(cmd):
        if cmd[0] == "ffmpeg":
            Path(cmd[-1]).write_bytes(b"half a video")
            raise KeyboardInterrupt
        return real(cmd)
    monkeypatch.setattr(media, "run", stopped)
    with pytest.raises(KeyboardInterrupt):
        pack.check(tmp_path)
    assert not (out / "Scene 001.mp4").exists()
    monkeypatch.setattr(media, "run", real)
    pack.check(tmp_path)
    assert media.probe(out / "Scene 001.mp4")["frames"] >= 60
    assert not list(out.glob(".making*"))


def test_contact_sheet_takes_a_clip_shorter_than_a_second(tmp_path):
    clip = tmp_path / "Scene 001.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=320x180:r=30:d=0.5", str(clip)], check=True)
    pack.contact_sheet([(1, clip)], tmp_path / "Contact sheet.jpg")
    with Image.open(tmp_path / "Contact sheet.jpg") as im:
        r, g, b = im.getpixel((120, 90))
    assert r > 180 and g < 60 and b < 60


def test_scenes_are_found_in_their_own_folder_and_in_the_story_folder(tmp_path):
    (tmp_path / "Scenes").mkdir()
    new, old = tmp_path / "Scenes" / "Scene 1.mp4", tmp_path / "Scene_02_-_A_man.jpg"
    for f in (new, old, tmp_path / "Scenes" / ".DS_Store"):
        f.write_bytes(b"x")
    assert pack.scene_files(tmp_path) == {1: new, 2: old}


def test_the_same_scene_in_both_places_is_an_error(tmp_path):
    (tmp_path / "Scenes").mkdir()
    for f in (tmp_path / "Scenes" / "Scene 1.mp4", tmp_path / "Scene 1.jpg"):
        f.write_bytes(b"x")
    with pytest.raises(errors.PackError, match="Two files for scene 1: Scene 1.jpg and Scenes/Scene 1.mp4"):
        pack.scene_files(tmp_path)
