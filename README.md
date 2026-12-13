# edge-shorts

**Turn a text script and a folder of images into a vertical short video: free edge-tts narration, Ken Burns zoom, burned-in subtitles, one or several aspect ratios.**

## Why

Making a narrated slideshow short by hand means recording or synthesizing voice, timing every image to
its line, zooming, and burning subtitles. `edge-shorts` does it from two inputs, with no paid API:

- one script line = one scene = one narration clip = one subtitle
- scene length follows the real narration length (plus padding), stretched to a minimum total (default 25 s)
- every image gets a slow zoom; transparent PNG cutouts sit on a blurred copy of themselves, never on black
- optional headline on top, background music (ducked, faded out) and a `.cube` LUT

## Install

Requires Python 3.10+ and **ffmpeg + ffprobe on your PATH** (`ffmpeg -version` must work; build needs libx264, libass and libmp3lame, which standard builds have).

```bash
pip install edge-shorts
```

## Usage

`script.txt`:

```text
The first fact | Honey never really spoils.
Archaeologists found edible honey in ancient tombs.
Last line, no headline.
```

```bash
# 9:16 short -> result-9x16.mp4
edge-shorts script.txt --images pics/ --out result.mp4

# several ratios at once, music and colour grade
edge-shorts script.txt --images pics/ --out result.mp4 --ratio 9:16,16:9,1:1 --bgm music.mp3 --lut grade.cube

# another voice (list them: edge-tts --list-voices) and a specific subtitle font
edge-shorts script.txt --images pics/ --out result.mp4 --voice ko-KR-SunHiNeural --font "Noto Sans CJK KR"

# a font that is not installed system-wide
edge-shorts script.txt --images pics/ --out result.mp4 --font "Pretendard" --fonts-dir ./fonts
```

Options: `--ratio` (`9:16`, `16:9`, `1:1`), `--voice`, `--bgm`, `--lut`, `--font`, `--fonts-dir`, `--min-seconds`.
Images are `.png/.jpg/.jpeg` in file-name order and are reused in a loop if there are more scenes than images.

### Fonts

`--font` is a font family name as libass sees it. Without it, the first installed font from a short built-in
list (Pretendard, NanumSquareRound, Noto Sans CJK KR, Arial, DejaVu Sans) is used; the search covers the
usual Windows, macOS and Linux font folders plus `--fonts-dir`. If none is found, the family name `Sans` is
passed and libass/fontconfig choose a fallback. For Korean/Japanese/Chinese text make sure a CJK font is installed.

## How it works

1. `edge-tts` synthesizes each line (3 tries with backoff); `ffprobe` measures it.
2. Each scene is a `zoompan` clip over a blurred cover copy of the image; clips are concatenated.
3. Narration clips are padded with silence to scene length and concatenated.
4. An ASS subtitle file is generated per ratio and burned in with ffmpeg's `subtitles` filter, together
   with the optional LUT and music mix.

## Limits

- edge-tts uses Microsoft Edge's online voice service through an unofficial client. It needs internet,
  can change or break without notice, and you should check Microsoft's terms for your use. Lines are
  synthesized one by one with no extra parallel load.
- Caption wrapping is by character count (18), tuned for CJK/short lines; long words in other languages may wrap oddly.
- Fixed canvases: 1080x1920, 1920x1080, 1080x1080, 30 fps.
- Only subtitles burned into the picture; no separate subtitle file output.

## Tests

```bash
pip install -e ".[test]"
pytest -q
```

TTS is mocked, so tests are offline. The render test needs ffmpeg and is skipped without it.

## License

MIT, see [LICENSE](LICENSE).
