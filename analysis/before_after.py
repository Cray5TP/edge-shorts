"""Builds assets/before-after.png: the four input pictures vs. four frames of the short edge-shorts built from them.
Reads the committed assets/sample.mp4 (made by analysis/measure_sample.py), so no network is needed. Needs ffmpeg on PATH.
Run: python analysis/before_after.py"""
import io
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TW, TH = 180, 320
SCENE_TIMES = (2, 8, 14, 21)                                  # one moment inside each of the four scenes

def compose(before, after, cap_b, cap_a, out, W=1600, pad=30):
    """Two labelled panels (Before / After) with a wrapped caption under each, dark background."""
    pw = (W - 3 * pad) // 2
    f = lambda s: ImageFont.load_default(s)
    def wrap(t, font):
        lines, cur = [], ""
        for w in t.split():
            if font.getlength((cur + " " + w).strip()) > pw: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        return "\n".join(lines + [cur])
    ims = []
    for im in (before, after):
        im = im.convert("RGB"); ims.append(im.resize((pw, round(im.height * pw / im.width)), Image.Resampling.LANCZOS))
    ph = max(i.height for i in ims)
    caps = [wrap(c, f(22)) for c in (cap_b, cap_a)]
    ch = max(c.count("\n") + 1 for c in caps) * 30
    can = Image.new("RGB", (W, pad + 56 + ph + 18 + ch + pad), (28, 30, 34)); d = ImageDraw.Draw(can)
    for i, (im, label, cap) in enumerate(zip(ims, ("Before", "After"), caps)):
        x = pad + i * (pw + pad)
        d.text((x, pad), label, font=f(34), fill=(240, 240, 240))
        can.paste(im, (x, pad + 56))
        d.multiline_text((x, pad + 56 + ph + 18), cap, font=f(22), fill=(175, 180, 190), spacing=6)
    can.save(out)


def tile(im):
    return im.convert("RGB").resize((TW, TH), Image.Resampling.LANCZOS)


def grab(t):
    png = subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-ss", str(t), "-i", str(ROOT / "assets" / "sample.mp4"),
                          "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png))


def strip(ims):
    s = Image.new("RGB", (len(ims) * TW + (len(ims) - 1) * 8, TH), (28, 30, 34))
    for i, im in enumerate(ims):
        s.paste(tile(im), (i * (TW + 8), 0))
    return s


pics = [Image.open(ROOT / "examples" / "sample" / "pics" / f"0{i}.png") for i in range(1, 5)]
compose(strip(pics), strip([grab(t) for t in SCENE_TIMES]),
        "The input: four still pictures in a folder and four lines of text. No sound, no motion, no captions.",
        "The output: frames from the 25 s 1080x1920 short, one per scene, with the line burned in as a caption and a slow zoom between them.",
        ROOT / "assets" / "before-after.png")
