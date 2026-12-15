<p align="center"><img src="assets/hero.png" alt="4 images and a script in, a narrated short out in 19.8 seconds, measured" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-338ced?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-10_passing-00a888?style=flat-square" alt="10 tests passing">
  <img src="https://img.shields.io/badge/sample_short-19.8_s_command_to_mp4-d28e05?style=flat-square" alt="19.8 s command to mp4">
</p>

<h1 align="center">🎬 A script and 4 images in.<br>A narrated 1080x1920 short out in 19.8 seconds.</h1>

<h3 align="center">One text line per scene: free edge-tts narration, Ken Burns zoom and burned-in subtitles, as 9:16, 16:9 or 1:1.<br>Measured on a real sample: 4 sentences, 4 images drawn in code, voice en-US-AriaNeural.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 19.8 s</h2><b>command to finished mp4</b><br><sub>median of 3 runs, range 16.7–22.5 s</sub></td>
<td align="center" width="33%"><h2>🎞️ 25 s</h2><b>1080x1920, 2.04 MB</b><br><sub>H.264 + AAC, subtitles burned in</sub></td>
<td align="center" width="33%"><h2>📐 41.2 s</h2><b>for all three ratios in one run</b><br><sub>2.04 + 1.93 + 1.34 MB</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Four frames cut from the sample short, with timing and file size" width="100%"></p>

<p align="center"><img src="assets/preview.gif" alt="7-second preview of the sample short" width="30%"></p>

<p align="center"><sub>7 s of the sample, downscaled. The full 25 s file is <a href="assets/sample.mp4">assets/sample.mp4</a> (2.04 MB). Inputs: <a href="examples/sample/script.txt">script</a> and <a href="examples/sample/pics">4 images</a>.</sub></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the four input pictures. Right: one frame per scene from the 25 s short `edge-shorts` made from them and four script lines, with narration, captions burned in and a slow zoom. Made with `python analysis/before_after.py` from the committed `assets/sample.mp4`.

## 🤔 Why

Making a narrated slideshow short by hand means recording or synthesizing voice, timing every image to its line, zooming, and burning subtitles. `edge-shorts` does it from two inputs, with no paid API:

| You give | You get |
|---|---|
| one script line = one scene | one narration clip and one subtitle per scene |
| a folder of `.png` / `.jpg` | a slow zoom on every image; transparent PNGs sit on a blurred copy of themselves, never on black |
| nothing else | scene length follows the real narration length (plus padding), stretched to a minimum total (default 25 s) |
| optional `--bgm`, `--lut`, headline | ducked background music with a fade-out, a `.cube` colour grade, a headline on top |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="python -m edge_shorts, ffprobe and stat with real output" width="88%"></p>

Requires Python 3.10+ and **ffmpeg + ffprobe on your PATH** (`ffmpeg -version` must work; the build needs libx264, libass and libmp3lame, which standard builds have).

```bash
pip install edge-shorts
```

From a checkout, `python -m edge_shorts ...` does the same as `edge-shorts ...`.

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


## 📊 Results

One sample, built end to end on one PC (Windows, Python 3.12, ffmpeg N-118175, internet for edge-tts): [4 sentences](examples/sample/script.txt) of 291 characters, 4 generated images, `en-US-AriaNeural`, default options. Narration alone is 22.3 s, so the 25 s default minimum applies.

- **19.8 s from command to finished mp4** (median of 3 runs: 22.5, 19.8, 16.7 s). The output is 25 s, 1080x1920, 2.04 MB.
- **All three ratios in one run: 41.2 s** (2.04 MB for 9:16, 1.93 MB for 16:9, 1.34 MB for 1:1). The voice is synthesized once and shared.
- **Where the time goes** (that 3-ratio run): voice 13 s, Ken Burns clips 13.6 s, subtitles + mux 13.6 s, audio padding and joins 0.9 s.

<table><tr>
<td width="50%"><img src="assets/fig1.png" alt="Fig. 1 wall time"><br><sub><b>Fig. 1</b> Command to mp4: 16.7–22.5 s for one ratio, 41.2 s for three.</sub></td>
<td width="50%"><img src="assets/fig2.png" alt="Fig. 2 stages"><br><sub><b>Fig. 2</b> Voice, clips and mux take about a third each.</sub></td>
</tr><tr>
<td><img src="assets/fig3.png" alt="Fig. 3 file size"><br><sub><b>Fig. 3</b> File size per ratio: 1.34–2.04 MB.</sub></td>
<td><img src="assets/fig4.png" alt="Fig. 4 length"><br><sub><b>Fig. 4</b> Narration 22.3 s + padding is under 25 s, so scenes are stretched.</sub></td>
</tr></table>

## 🔬 Measure your own

```bash
python analysis/measure_sample.py          # 3 timed runs + one 3-ratio run, writes analysis/results.json (needs internet)
python assets/src/build.py && python assets/src/render.py   # redraw the figures (needs playwright)
```

## ⚙️ How it works

1. `edge-tts` synthesizes each line (3 tries with backoff); `ffprobe` measures it.
2. Each scene is a `zoompan` clip over a blurred cover copy of the image; clips are concatenated.
3. Narration clips are padded with silence to scene length and concatenated.
4. An ASS subtitle file is generated per ratio and burned in with ffmpeg's `subtitles` filter, together with the optional LUT and music mix.

## ⚠️ Limits

- edge-tts uses Microsoft Edge's online voice service through an unofficial client. It needs internet, can change or break without notice, and you should check Microsoft's terms for your use. Lines are synthesized one by one with no extra parallel load.
- The timings include the network. Three runs of this sample ranged 16.7–22.5 s; earlier runs of a slightly different script on the same PC ranged 14.5–24.6 s. Read them as "about 20 s", not exact.
- One PC, one 4-scene sample. Longer scripts cost roughly one more TTS call and one more clip per line.
- Caption wrapping is by character count (18) (hyphenated words are kept whole). It is tuned for CJK/short lines; long words in other languages may wrap oddly.
- Fixed canvases: 1080x1920, 1920x1080, 1080x1080, 30 fps. Subtitles are burned into the picture; no separate subtitle file.
- The sample images are drawn with HTML and have no photos; real photos change file size, not timing much.

## 🧪 Tests

```bash
pip install -e ".[test]"
pytest -q
```

TTS is mocked, so tests are offline. The render test needs ffmpeg and is skipped without it.

## ⭐ If this helped

Star the repo so others find it, and tell me what you made.

## 📄 License

MIT, see [LICENSE](LICENSE).
