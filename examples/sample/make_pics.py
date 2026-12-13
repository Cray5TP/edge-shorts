"""Draws the four sample images (1080x1920) with HTML + Playwright. No third-party images.

    python examples/sample/make_pics.py
"""
import pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).parent / "pics"
BASE = """<!doctype html><meta charset=utf-8><style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800&family=JetBrains+Mono:wght@400;700&display=block');
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;color:#efefef;background:%s;display:flex;align-items:center;justify-content:center}
.mono{font-family:'JetBrains Mono',monospace}
%s</style><body>%s</body>"""

IMAGES = {
"01": ("radial-gradient(900px 700px at 80% 15%,#2b1a55,transparent 60%),radial-gradient(900px 800px at 10% 90%,#1c3a63,transparent 60%),#0b0c0e", """
.win{width:800px;border-radius:28px;background:#191919;border:2px solid #2c2c2c;overflow:hidden;box-shadow:0 40px 120px #000a}
.bar{height:72px;display:flex;align-items:center;gap:14px;padding:0 28px;border-bottom:2px solid #2c2c2c}.bar i{width:20px;height:20px;border-radius:50%;background:#3a3a3a}
.bar span{margin-left:12px;font-size:26px;color:#6f6f6f}
pre{padding:40px 36px;font-size:33px;line-height:1.7;color:#cfcfcf}.k{color:#e76624}.s{color:#00a888}.d{color:#6f6f6f}.h{color:#d28e05}
""", """<div class=win><div class="bar mono"><i></i><i></i><i></i><span>script.txt</span></div>
<pre class=mono><span class=d>1</span>  <span class=h>One command</span> <span class=d>|</span> <span class=s>Write one line</span>
<span class=d>2</span>  <span class=h>Free voice</span> <span class=d>|</span> <span class=s>Narration comes</span>
<span class=d>3</span>  <span class=h>Ken Burns</span> <span class=d>|</span> <span class=s>Every image gets</span>
<span class=d>4</span>  <span class=h>Subtitles</span> <span class=d>|</span> <span class=s>Captions are burned</span>

<span class=k>$</span> edge-shorts script.txt \\
    --images pics/ --out short.mp4</pre></div>"""),
"02": ("radial-gradient(1000px 800px at 50% 50%,#3a1f0a,transparent 65%),#0b0c0e", """
.wave{display:flex;align-items:center;gap:14px;height:900px}
.wave b{width:34px;border-radius:17px;background:linear-gradient(#e76624,#d28e05)}
.lbl{position:absolute;top:470px;font:700 40px 'JetBrains Mono';color:#9c9c9c}
""", "<div class=lbl>en-US-AriaNeural</div><div class=wave>" + "".join(
    f'<b style="height:{int(120 + 600 * abs(__import__("math").sin(i * .55) * __import__("math").cos(i * .17)))}px"></b>' for i in range(21)) + "</div>"),
"03": ("radial-gradient(1000px 900px at 50% 40%,#0c3b46,transparent 65%),#0b0c0e", """
.z{position:relative;width:760px;height:760px}
.z div{position:absolute;border-radius:36px;border:5px solid}
""", "".join(f'<div class=z>' if i == 0 else "" for i in range(1)) + "".join(
    f'<div style="inset:{i*70}px;border-color:rgba(0,168,136,{1-i*.14});background:rgba(0,168,136,{.03+i*.03})"></div>' for i in range(6)) + "</div>"),
"04": ("radial-gradient(900px 700px at 20% 20%,#33204f,transparent 60%),#0b0c0e", """
.row{display:flex;align-items:flex-end;gap:30px}
.b{border-radius:24px;border:5px solid #338ced;background:rgba(51,140,237,.12);display:flex;align-items:center;justify-content:center;font:700 40px 'JetBrains Mono';color:#9fc6f5}
""", '<div class=row><div class=b style="width:200px;height:356px">9:16</div><div class=b style="width:356px;height:200px">16:9</div><div class=b style="width:200px;height:200px">1:1</div></div>'),
}

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1080, "height": 1920})
    for name, (bg, css, body) in IMAGES.items():
        html = BASE % (bg, css, body)
        f = OUT / f"{name}.html"
        f.write_text(html, encoding="utf-8")
        page.goto(f.as_uri()); page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready")
        page.screenshot(path=str(OUT / f"{name}.png"))
        f.unlink()
        print("wrote", OUT / f"{name}.png")
    b.close()
