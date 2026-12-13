"""Offline tests: TTS is mocked. The render test needs ffmpeg and Pillow and is skipped without them.
Run: pytest -q"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from edge_shorts import cli as short

FAKE_LINE_SECONDS = 1.2
needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")


def fake_speak(line: str, voice: str, out_path: Path) -> float:
    """Stand-in for edge-tts: a short silent mp3, no network."""
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", str(FAKE_LINE_SECONDS), "-c:a", "libmp3lame", str(out_path)],
                   capture_output=True, check=True)
    return FAKE_LINE_SECONDS


def probe(path: Path, entries: str) -> str:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", entries,
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return r.stdout.strip()


@needs_ffmpeg
def test_render_makes_valid_vertical_short(tmp_path, monkeypatch):
    Image = pytest.importorskip("PIL.Image")
    ImageDraw = pytest.importorskip("PIL.ImageDraw")
    images = tmp_path / "images"
    images.mkdir()
    Image.new("RGB", (800, 600), (255, 0, 0)).save(images / "scene_0.png")
    cutout = Image.new("RGBA", (800, 600), (0, 0, 0, 0))     # transparent PNG with a small shape
    ImageDraw.Draw(cutout).rectangle([250, 150, 550, 450], fill=(0, 0, 255, 255))
    cutout.save(images / "scene_1.png")
    script = tmp_path / "script.txt"
    script.write_text("First scene line\nSecond scene line\n", encoding="utf-8")

    monkeypatch.setattr(short, "speak", fake_speak)
    outputs, total = short.render(script, images, tmp_path / "result.mp4", ["9:16"])

    assert len(outputs) == 1 and outputs[0].name == "result-9x16.mp4"
    assert total >= short.MIN_SECONDS
    assert probe(outputs[0], "stream=width") == "1080"
    assert probe(outputs[0], "stream=height") == "1920"
    assert short.probe_duration(outputs[0]) >= short.MIN_SECONDS - 0.5

    frame = tmp_path / "frame.png"                            # transparent scene must not turn black
    subprocess.run(["ffmpeg", "-y", "-ss", f"{total * 0.75:.3f}", "-i", str(outputs[0]), "-frames:v", "1", str(frame)],
                   capture_output=True, check=True)
    img = Image.open(frame).convert("RGB")
    w, h = img.size
    for corner in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        assert img.getpixel(corner) != (0, 0, 0)


def test_write_ass_headline_only_for_piped_scene_and_uses_font(tmp_path):
    scenes = [("Two lines", "First spoken line"), (None, "Second spoken line")]
    ass = tmp_path / "out.ass"
    short.write_ass(scenes, [1.5, 2.0], 1080, 1920, ass, font="My Test Font")
    text = ass.read_text(encoding="utf-8")
    assert "Style: caption,My Test Font," in text and "Style: headline,My Test Font," in text
    caption = [x for x in text.splitlines() if ",caption,,0,0,0,," in x]
    headline = [x for x in text.splitlines() if ",headline,,0,0,0,," in x]
    assert len(caption) == 2 and len(headline) == 1 and "Two lines" in headline[0]


def test_read_lines_splits_pipe(tmp_path):
    p = tmp_path / "s.txt"
    p.write_text("Headline | spoken words\n\nno pipe here\n", encoding="utf-8")
    assert short.read_lines(p) == [("Headline", "spoken words"), (None, "no pipe here")]


def test_read_lines_empty_script_raises(tmp_path):
    p = tmp_path / "s.txt"
    p.write_text("\n \n", encoding="utf-8")
    with pytest.raises(RuntimeError):
        short.read_lines(p)


def test_scene_durations_stretch_to_minimum():
    d = short.scene_durations([1.0, 1.0])
    assert sum(d) == pytest.approx(short.MIN_SECONDS)
    assert short.scene_durations([30.0])[0] == pytest.approx(30.5)
    assert sum(short.scene_durations([1.0, 1.0], min_seconds=0)) == pytest.approx(4.0)


def test_parse_ratios():
    assert short.parse_ratios("9:16, 1:1") == ["9:16", "1:1"]
    with pytest.raises(RuntimeError):
        short.parse_ratios("4:3")


def test_pick_font_fallback_and_extra_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(short, "font_dirs", lambda: [])
    assert short.pick_font() == short.FALLBACK_FONT
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "Pretendard-Bold.otf").write_bytes(b"")
    assert short.pick_font(tmp_path) == "Pretendard"


def test_escape_filter_path_escapes_drive_colon():
    assert short.escape_filter_path(Path("C:/a b/x.ass")).count(r"\:") <= 1
    assert "\\\\" not in short.escape_filter_path(Path("x.ass"))


def test_speak_retries_then_succeeds(tmp_path, monkeypatch):
    calls = []

    def flaky(cmd):
        calls.append(cmd)
        if len(calls) < 3:
            raise RuntimeError("network")

    monkeypatch.setattr(short, "run", flaky)
    monkeypatch.setattr(short, "probe_duration", lambda p: 2.5)
    monkeypatch.setattr(short.time, "sleep", lambda s: None)
    assert short.speak("hi", "en-US-AriaNeural", tmp_path / "a.mp3") == 2.5 and len(calls) == 3


def test_main_reports_missing_images_without_traceback(tmp_path, capsys):
    s = tmp_path / "s.txt"
    s.write_text("hello\n", encoding="utf-8")
    (tmp_path / "empty").mkdir()
    assert short.main([str(s), "--images", str(tmp_path / "empty"), "--out", str(tmp_path / "o.mp4")]) == 2
    assert "no images" in capsys.readouterr().err
