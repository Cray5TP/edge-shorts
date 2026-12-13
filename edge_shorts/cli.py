"""edge-shorts: script + image folder -> short vertical video (mp4).

  edge-shorts script.txt --images pics/ --out result.mp4
  edge-shorts script.txt --images pics/ --out result.mp4 --ratio 9:16,16:9,1:1 --bgm music.mp3 --lut grade.cube

- script.txt: one line = one scene = narration = subtitle. Blank lines are skipped.
  Write "Headline | spoken line" to also burn a headline at the top (no pipe = spoken line only).
- --images: .png/.jpg/.jpeg in file-name order; cycled if there are more scenes than images.
- Free tools only: edge-tts (Microsoft Edge online voices, unofficial) + ffmpeg/ffprobe on PATH.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

RATIOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
DEFAULT_RATIO = "9:16"
DEFAULT_VOICE = "en-US-AriaNeural"   # list all with: edge-tts --list-voices

FPS = 30
MIN_SCENE_SECONDS = 2.0  # shortest scene
SCENE_PAD_SECONDS = 0.5  # silence appended after each narration line
MIN_SECONDS = 25.0       # shortest video; shorter ones get their scenes stretched evenly

ZOOM_STEP = 0.0015  # zoom added per frame (Ken Burns)
MAX_ZOOM = 1.2

BLUR_SIGMA = 40    # gaussian sigma of the blurred background copy
BG_DARKEN = -0.15  # background brightness (eq filter, -1..1)

# Fonts tried in order when --font is not given: (ASS family name, file names that prove it is installed).
FONT_CANDIDATES: list[tuple[str, tuple[str, ...]]] = [
    ("Pretendard", ("Pretendard-Bold.otf", "Pretendard-Bold.ttf")),
    ("NanumSquareRound", ("NanumSquareRoundEB.ttf", "NanumSquareRoundB.ttf")),
    ("Noto Sans CJK KR", ("NotoSansCJK-Bold.ttc", "NotoSansCJKkr-Bold.otf")),
    ("Arial", ("arialbd.ttf", "Arial Bold.ttf")),
    ("DejaVu Sans", ("DejaVuSans-Bold.ttf",)),
]
FALLBACK_FONT = "Sans"  # nothing found: let libass/fontconfig choose


def font_dirs() -> list[Path]:
    """Folders where installed fonts usually live on Windows, macOS and Linux."""
    home = Path.home()
    dirs = [Path(os.environ["WINDIR"]) / "Fonts"] if os.environ.get("WINDIR") else []
    if os.environ.get("LOCALAPPDATA"):
        dirs.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts")
    dirs += [Path("/Library/Fonts"), Path("/System/Library/Fonts"), home / "Library" / "Fonts",
             Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), home / ".local" / "share" / "fonts",
             home / ".fonts"]
    return [d for d in dirs if d.is_dir()]


def pick_font(extra_dir: Path | None = None) -> str:
    """First installed font from FONT_CANDIDATES (also looks in extra_dir), else FALLBACK_FONT."""
    dirs = font_dirs() + ([extra_dir] if extra_dir else [])
    for name, filenames in FONT_CANDIDATES:
        if any(next(d.rglob(f), None) for d in dirs for f in filenames):
            return name
    return FALLBACK_FONT


CAPTION_FONT_RATIO = 0.045   # caption size = width * ratio
HEADLINE_FONT_RATIO = 0.062  # headline size = width * ratio
CAPTION_WRAP_CHARS = 18      # wrap captions to two lines past this many characters
MARGIN_LOWER_THIRD_RATIO = 0.18  # portrait/square caption distance from the bottom (fraction of height)
MARGIN_BOTTOM_RATIO = 0.06       # landscape caption distance from the bottom
MARGIN_HEADLINE_RATIO = 0.09     # portrait/square headline distance from the top
MARGIN_HEADLINE_LANDSCAPE_RATIO = 0.05
BORDER_STYLE = 1   # ASS BorderStyle: 1 = outline + shadow (3 = opaque box)
OUTLINE_WIDTH = 1
SHADOW_DEPTH = 6
BLUR_STRENGTH = 4  # \blur override that softens outline and shadow

BGM_VOLUME_DB = -20  # background music level
FADE_SECONDS = 2.0   # background music fade-out at the end

IMAGE_EXTS = (".png", ".jpg", ".jpeg")
TTS_TRIES = 3

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: caption,{font},{caption_size},&H00FFFFFF,&H00000000,&H00000000,-1,0,{border_style},{outline},{shadow},2,60,60,{caption_margin},1
Style: headline,{font},{headline_size},&H00FFFFFF,&H00000000,&H00000000,-1,0,{border_style},{outline},{shadow},8,60,60,{headline_margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    """Run an external command; on failure raise RuntimeError with the tail of stderr."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except FileNotFoundError:
        raise RuntimeError(f"{cmd[0]} not found - install ffmpeg and put ffmpeg/ffprobe on PATH") from None
    if result.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd)}\n{result.stderr[-2000:]}")
    return result


def probe_duration(path: Path) -> float:
    """Duration in seconds, via ffprobe."""
    result = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(result.stdout.strip())


def speak(line: str, voice: str, out_path: Path) -> float:
    """Synthesize one line with edge-tts (retried with backoff); return its length in seconds."""
    for attempt in range(TTS_TRIES):
        try:
            run([sys.executable, "-m", "edge_tts", "-v", voice, "-t", line, "--write-media", str(out_path)])
            break
        except RuntimeError:
            if attempt == TTS_TRIES - 1:
                raise
            time.sleep(2.0 ** attempt)
    return probe_duration(out_path)


def read_lines(script_path: Path) -> list[tuple[str | None, str]]:
    """Read non-blank script lines as (headline, spoken). "Headline | spoken" splits on the first pipe."""
    raw = [line.strip() for line in script_path.read_text(encoding="utf-8").splitlines()]
    raw = [line for line in raw if line]
    if not raw:
        raise RuntimeError(f"script is empty: {script_path}")
    scenes = []
    for line in raw:
        if "|" in line:
            headline_text, _, spoken_text = line.partition("|")
            scenes.append((headline_text.strip() or None, spoken_text.strip()))
        else:
            scenes.append((None, line))
    return scenes


def list_images(images_dir: Path) -> list[Path]:
    """png/jpg files of a folder in file-name order."""
    images = sorted(path for path in images_dir.iterdir() if path.suffix.lower() in IMAGE_EXTS)
    if not images:
        raise RuntimeError(f"no images in: {images_dir}")
    return images


def scene_durations(raw_durations: list[float], min_seconds: float = MIN_SECONDS) -> list[float]:
    """Narration length + padding per scene; stretch evenly if the total is below min_seconds."""
    padded = [max(duration + SCENE_PAD_SECONDS, MIN_SCENE_SECONDS) for duration in raw_durations]
    total = sum(padded)
    if total < min_seconds:
        factor = min_seconds / total
        padded = [duration * factor for duration in padded]
    return padded


def wrap_caption(line: str) -> str:
    """Wrap to at most two lines, joined with the ASS line break (\\N)."""
    parts = textwrap.wrap(line, CAPTION_WRAP_CHARS, break_on_hyphens=False) or [line]
    if len(parts) > 2:
        parts = [parts[0], " ".join(parts[1:])]
    return r"\N".join(parts)


def ass_text(line: str) -> str:
    """ASS Text for one caption: wrapped, with a blur override for a soft shadow."""
    return rf"{{\blur{BLUR_STRENGTH}}}{wrap_caption(line)}"


def ass_time(seconds: float) -> str:
    """Seconds -> ASS time (H:MM:SS.CC)."""
    total_cs = round(seconds * 100)
    hours, rest = divmod(total_cs, 360000)
    minutes, rest = divmod(rest, 6000)
    secs, centis = divmod(rest, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def write_ass(scenes: list[tuple[str | None, str]], durations: list[float], width: int, height: int,
              out_path: Path, font: str = FALLBACK_FONT) -> None:
    """Write the subtitle file: caption in the lower third, plus a headline on top if the scene has one."""
    landscape = width > height  # landscape keeps text closer to the edges
    caption_size = round(width * CAPTION_FONT_RATIO)
    headline_size = round(width * HEADLINE_FONT_RATIO)
    caption_margin = round(height * (MARGIN_BOTTOM_RATIO if landscape else MARGIN_LOWER_THIRD_RATIO))
    headline_margin = round(height * (MARGIN_HEADLINE_LANDSCAPE_RATIO if landscape else MARGIN_HEADLINE_RATIO))
    header = ASS_HEADER.format(width=width, height=height, font=font,
                               caption_size=caption_size, headline_size=headline_size,
                               border_style=BORDER_STYLE, outline=OUTLINE_WIDTH, shadow=SHADOW_DEPTH,
                               caption_margin=caption_margin, headline_margin=headline_margin)
    events = []
    start = 0.0
    for (headline, spoken), duration in zip(scenes, durations, strict=True):
        end = start + duration
        events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},caption,,0,0,0,,{ass_text(spoken)}")
        if headline:
            events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},headline,,0,0,0,,{ass_text(headline)}")
        start = end
    out_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def escape_filter_path(path: Path) -> str:
    """Escape a path for an ffmpeg filter argument (subtitles=, lut3d=, fontsdir=); works on Windows too."""
    text = str(path.resolve()).replace("\\", "/").replace(":", r"\:")
    return f"'{text}'"


def make_scene_clip(image: Path, duration: float, width: int, height: int, out_path: Path) -> None:
    """Ken Burns clip from one image.

    Transparent PNG cutouts would turn black if simply cropped, so the image is laid (contain, alpha kept)
    over a blurred, darkened, cropped copy of itself (cover). Under that sits the image's average colour,
    so even a fully transparent image never leaves a black frame.
    """
    frames = max(1, round(duration * FPS))
    zoom = f"min(zoom+{ZOOM_STEP},{MAX_ZOOM})"
    video_filter = (
        f"split=3[a][cov][fg];"
        f"[a]scale=1:1:flags=area,scale={width}:{height}:flags=neighbor,format=yuv420p[avgfill];"
        f"[cov]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
        f"gblur=sigma={BLUR_SIGMA},eq=brightness={BG_DARKEN},format=yuva420p[covblur];"
        f"[avgfill][covblur]overlay=format=yuv420[bg];"
        f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease,format=yuva420p[fgfit];"
        f"[bg][fgfit]overlay=(W-w)/2:(H-h)/2:format=yuv420[merged];"
        f"[merged]zoompan=z='{zoom}':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={width}x{height}:fps={FPS}[zoomed]"
    )
    run(["ffmpeg", "-y", "-loop", "1", "-i", str(image), "-filter_complex", video_filter,
         "-map", "[zoomed]", "-frames:v", str(frames),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out_path)])


def pad_audio(src: Path, duration: float, out_path: Path) -> None:
    """Pad a narration mp3 with trailing silence up to the scene length."""
    run(["ffmpeg", "-y", "-i", str(src), "-af", f"apad=whole_dur={duration}", "-t", f"{duration}",
         "-c:a", "libmp3lame", str(out_path)])


def concat_clips(paths: list[Path], list_file: Path, out_path: Path) -> None:
    """Join same-codec pieces with the concat demuxer."""
    list_file.write_text("\n".join(f"file '{path.resolve().as_posix()}'" for path in paths), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(out_path)])


def mux(video: Path, narration: Path, ass_path: Path, bgm: Path | None, lut: Path | None,
        total_duration: float, out_path: Path, fonts_dir: Path | None = None) -> None:
    """Burn subtitles (+ optional LUT and background music) into the final mp4."""
    subs = f"subtitles={escape_filter_path(ass_path)}"
    if fonts_dir:
        subs += f":fontsdir={escape_filter_path(fonts_dir)}"
    video_filters = [subs]
    if lut:
        video_filters.append(f"lut3d={escape_filter_path(lut)}")
    graph = [f"[0:v]{','.join(video_filters)}[vout]"]
    cmd = ["ffmpeg", "-y", "-i", str(video), "-i", str(narration)]
    audio_map = "1:a"
    if bgm:
        cmd += ["-stream_loop", "-1", "-i", str(bgm)]
        fade_start = max(total_duration - FADE_SECONDS, 0.0)
        graph.append(f"[2:a]atrim=0:{total_duration},volume={BGM_VOLUME_DB}dB,"
                     f"afade=t=out:st={fade_start}:d={FADE_SECONDS}[bgm]")
        graph.append("[1:a][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]")
        audio_map = "[aout]"
    cmd += ["-filter_complex", ";".join(graph), "-map", "[vout]", "-map", audio_map,
            "-t", f"{total_duration}", "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-movflags", "+faststart", str(out_path)]
    run(cmd)


def render(script_path: Path, images_dir: Path, out_path: Path, ratios: list[str], voice: str = DEFAULT_VOICE,
           bgm: Path | None = None, lut: Path | None = None, font: str | None = None,
           fonts_dir: Path | None = None, min_seconds: float = MIN_SECONDS) -> tuple[list[Path], float]:
    """Make one mp4 per ratio. Returns (output files, total seconds)."""
    scenes = read_lines(script_path)
    images = list_images(images_dir)
    font = font or pick_font(fonts_dir)
    with tempfile.TemporaryDirectory(prefix="edge_shorts_") as tmp:
        workdir = Path(tmp)
        audio_paths, raw_durations = [], []
        for index, (_headline, spoken) in enumerate(scenes):
            mp3 = workdir / f"line_{index:03d}.mp3"
            raw_durations.append(speak(spoken, voice, mp3))
            audio_paths.append(mp3)

        durations = scene_durations(raw_durations, min_seconds)
        total = sum(durations)

        padded_audio = []
        for index, (audio, duration) in enumerate(zip(audio_paths, durations, strict=True)):
            padded = workdir / f"audio_{index:03d}.mp3"
            pad_audio(audio, duration, padded)
            padded_audio.append(padded)
        narration = workdir / "narration.mp3"
        concat_clips(padded_audio, workdir / "narration.txt", narration)

        outputs = []
        for ratio in ratios:
            width, height = RATIOS[ratio]
            suffix = ratio.replace(":", "x")
            final = out_path.with_name(f"{out_path.stem}-{suffix}{out_path.suffix}")

            clip_paths = []
            for index, duration in enumerate(durations):
                image = images[index % len(images)]
                clip = workdir / f"{suffix}_clip_{index:03d}.mp4"
                make_scene_clip(image, duration, width, height, clip)
                clip_paths.append(clip)
            video = workdir / f"{suffix}_video.mp4"
            concat_clips(clip_paths, workdir / f"{suffix}_video.txt", video)

            ass_path = workdir / f"{suffix}.ass"
            write_ass(scenes, durations, width, height, ass_path, font)

            mux(video, narration, ass_path, bgm, lut, total, final, fonts_dir)
            outputs.append(final)
        return outputs, total


def parse_ratios(text: str) -> list[str]:
    """"9:16,1:1" -> ["9:16", "1:1"]; unknown ratios raise."""
    ratios = [item.strip() for item in text.split(",") if item.strip()]
    for ratio in ratios:
        if ratio not in RATIOS:
            raise RuntimeError(f"unsupported ratio: {ratio} (choose from: {', '.join(RATIOS)})")
    return ratios


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="edge-shorts",
                                     description="Script + image folder -> short video (edge-tts, Ken Burns, burned subtitles)")
    parser.add_argument("script", type=Path, help="script text file (one line = one scene)")
    parser.add_argument("--images", required=True, type=Path, help="folder with the scene images")
    parser.add_argument("--out", required=True, type=Path, help="output mp4 (a ratio suffix like -9x16 is added)")
    parser.add_argument("--ratio", default=DEFAULT_RATIO, help="comma list of 9:16,16:9,1:1 (default 9:16)")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help=f"edge-tts voice (default {DEFAULT_VOICE})")
    parser.add_argument("--bgm", type=Path, default=None, help="background music file (optional)")
    parser.add_argument("--lut", type=Path, default=None, help=".cube LUT for colour grading (optional)")
    parser.add_argument("--font", default=None, help="subtitle font family name (default: first installed of a built-in list)")
    parser.add_argument("--fonts-dir", type=Path, default=None, help="folder with extra font files for --font")
    parser.add_argument("--min-seconds", type=float, default=MIN_SECONDS,
                        help=f"minimum video length; scenes are stretched to reach it (default {MIN_SECONDS:g})")
    args = parser.parse_args(argv)

    try:
        ratios = parse_ratios(args.ratio)
        outputs, total = render(args.script, args.images, args.out, ratios, args.voice, args.bgm, args.lut,
                                args.font, args.fonts_dir, args.min_seconds)
    except RuntimeError as e:
        print(f"edge-shorts: {e}", file=sys.stderr)
        return 2
    for output in outputs:
        print(output)
    print(f"total length: {total:.1f}s")
    return 0
