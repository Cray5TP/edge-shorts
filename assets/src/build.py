"""Writes the figure HTML files from analysis/results.json (so every number in the images is the measured one).

    python analysis/measure_sample.py && python assets/src/build.py && python assets/src/render.py
"""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
R = json.loads((HERE.parents[1] / "analysis" / "results.json").read_text())
runs = [r["wall_s"] for r in R["cli_runs"]]
med, lo, hi = R["median_wall_s"], min(runs), max(runs)
vid = R["cli_runs"][0]
S = R["stages_3_ratios"]
OUT3 = R["outputs_3_ratios"]
META = f"{R['scenes']} scenes · {R['images']} images · voice {R['voice']} · output {vid['width']}x{vid['height']}, {vid['duration_s']:g} s"
ACC, B, G, O = "var(--fable)", "var(--opus)", "var(--haiku)", "var(--sonnet)"

CSS = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>
.frame{width:960px;height:660px;padding:48px 56px}
h2{font:700 36px/1.1 Inter;letter-spacing:-.025em;margin:12px 0 8px}
.lead{font:400 18px Inter;color:var(--text-secondary)}
.chart{position:relative;margin:30px 120px 0 230px}
.row{position:relative;height:%dpx;display:flex;align-items:center}
.row .l{position:absolute;right:calc(100%% + 16px);white-space:nowrap;font:500 17px 'JetBrains Mono';color:var(--text-secondary)}
.row .b{height:%dpx;border-radius:4px}
.row .v{margin-left:12px;font:700 18px 'JetBrains Mono';color:var(--text-primary);white-space:nowrap}
.foot{position:absolute;left:56px;bottom:24px}
</style></head><body><div class="frame">"""


def fig(name, eyebrow, title, lead, rows, hi_v, rowh=64, fmt=lambda v: f"{v:g} s"):
    out = CSS % (rowh, int(rowh * .56))
    out += f'<div class="eyebrow">{eyebrow}</div><h2>{title}</h2><div class="lead">{lead}</div><div class="chart" style="width:{960 - 56 * 2 - 230 - 120}px">'
    for label, v, col in rows:
        out += f'<div class="row"><span class="l">{label}</span><div class="b" style="width:{max(v / hi_v * 100, .4):.2f}%;background:{col}"></div><span class="v">{fmt(v)}</span></div>'
    out += f'</div><div class="foot">{META}</div></div></body></html>'
    (HERE / f"{name}.html").write_text(out, encoding="utf-8")


fig("fig1", "FIG. 1 · wall time, command to finished mp4", "About 20 seconds for a 25-second short",
    "python -m edge_shorts, one 9:16 output, 3 runs, then all 3 ratios in one run.",
    [(f"run {i + 1} · 9:16", v, ACC) for i, v in enumerate(runs)] + [("3 ratios · 1 run", R["wall_3_ratios_s"], B)], 45)
other = round(R["wall_3_ratios_s"] - sum(S.values()), 1)
fig("fig2", "FIG. 2 · where the time goes (3 ratios, one run)", "Voice, clips and the final mux take a third each",
    "Each stage wrapped with a timer; the 3 ratios share one TTS pass.",
    [("edge-tts voice", S["speak"], ACC), ("Ken Burns clips x3", S["make_scene_clip"], G), ("subtitles + mux x3", S["mux"], B),
     ("audio pad + concat", S["pad_audio"] + S["concat_clips"], O)], 15)
fig("fig3", "FIG. 3 · file size per ratio", f"{min(o['size_mb'] for o in OUT3):g}–{max(o['size_mb'] for o in OUT3):g} MB per 25-second video", "H.264 + AAC, 30 fps, from the same script and images.",
    [(f"{o['width']}x{o['height']}", o["size_mb"], G) for o in OUT3], 2.5, fmt=lambda v: f"{v:g} MB")
nar, pad = R["narration_s"], round(0.5 * R["scenes"], 1)
fig("fig4", "FIG. 4 · why the video is 25.0 s", "Short scripts get stretched to the minimum",
    "Narration plus padding is under the 25 s --min-seconds default, so scenes stretch.",
    [("narration (edge-tts)", nar, ACC), ("+ padding, 4 x 0.5 s", round(nar + pad, 1), B), ("output length", vid["duration_s"], G)], 28)

frames = "".join(f'<div class="fr"><img src="frame_{t}.jpg"><span>{t // 60}:{t % 60:02d}</span></div>' for t in (3, 9, 15, 22))
results = f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>
.frame{{width:1280px;height:720px;padding:40px 64px}}
h2{{font:700 38px/1.1 Inter;letter-spacing:-.025em;margin:12px 0 6px}}
.lead{{font:400 18px Inter;color:var(--text-secondary)}}
.strip{{display:flex;gap:28px;margin-top:26px;justify-content:center}}
.fr{{position:relative;width:232px}} .fr img{{width:100%;height:412px;object-fit:cover;border-radius:16px;border:1px solid var(--line);display:block}}
.fr span{{position:absolute;left:10px;top:10px;font:600 13px 'JetBrains Mono';background:#0b0c0eb0;padding:3px 8px;border-radius:6px}}
.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:22px}}
.card{{padding:14px 20px}} .card .k{{font:700 30px 'JetBrains Mono';letter-spacing:-.03em;margin:6px 0 2px}} .card .d{{font:400 14px Inter;color:var(--text-secondary)}}
</style></head><body><div class="frame">
<div class="eyebrow">MEASURED · real output of the sample, frames cut from the mp4</div>
<h2>4 images + 4 sentences = a narrated 25-second short</h2>
<div class="lead">One command. Burned-in subtitles, Ken Burns zoom, en-US-AriaNeural voice.</div>
<div class="strip">{frames}</div>
<div class="stats">
 <div class="card"><div class="eyebrow">COMMAND TO MP4 · MEDIAN OF 3</div><div class="k" style="color:var(--fable)">{med:g} s</div><div class="d">range {lo:g}–{hi:g} s</div></div>
 <div class="card"><div class="eyebrow">OUTPUT</div><div class="k" style="color:var(--opus)">{vid['width']}x{vid['height']}</div><div class="d">{vid['duration_s']:g} s · {vid['size_mb']:g} MB · H.264 + AAC</div></div>
 <div class="card"><div class="eyebrow">ALL 3 RATIOS</div><div class="k" style="color:var(--haiku)">{R['wall_3_ratios_s']:g} s</div><div class="d">9:16, 16:9 and 1:1 in one run</div></div>
</div></div></body></html>"""
(HERE / "results.html").write_text(results, encoding="utf-8")

hero = f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css">
<style>
.frame{{width:1280px;height:640px;padding:64px 72px;display:grid;grid-template-columns:1.25fr 1fr;gap:56px;align-items:center}}
h1{{font:800 46px/1.08 Inter;letter-spacing:-.035em;margin:22px 0 20px}}
h1 em{{font-style:normal;background:linear-gradient(90deg,var(--fable),var(--sonnet));-webkit-background-clip:text;color:transparent}}
p.sub{{font:400 21px/1.45 Inter;color:var(--text-secondary);max-width:560px}}
.chips{{display:flex;flex-wrap:wrap;gap:10px;margin-top:34px}}
.stat{{padding:36px 36px 30px;position:relative}}
.stat .big{{font:700 92px/1 'JetBrains Mono';letter-spacing:-.04em;margin:14px 0 10px}}
.stat .lbl{{font:500 18px/1.4 Inter}}
.stat .note{{font:400 14px/1.5 Inter;color:var(--text-secondary);margin-top:16px}}
.badge{{position:absolute;top:22px;right:22px;font:600 12px 'JetBrains Mono';color:#0b0c0e;background:var(--fable);padding:5px 9px;border-radius:6px}}
.phone{{width:120px;height:213px;border-radius:14px;border:1px solid var(--line);object-fit:cover}}
.row{{display:flex;gap:14px;margin-top:6px}}
</style></head><body><div class="frame">
<div>
  <div class="eyebrow">pip install edge-shorts · free voice, no API key</div>
  <h1>4 images and a script in.<br>A narrated short out<br>in <em>{med:g} seconds</em>.</h1>
  <p class="sub">One line per scene: edge-tts narration, Ken Burns zoom and burned-in subtitles, as 9:16, 16:9 or 1:1.</p>
  <div class="chips">
    <span class="chip"><span class="dot" style="background:var(--fable)"></span>edge-tts <small>voice</small></span>
    <span class="chip"><span class="dot" style="background:var(--haiku)"></span>zoompan <small>Ken Burns</small></span>
    <span class="chip"><span class="dot" style="background:var(--opus)"></span>libass <small>subtitles</small></span>
  </div>
</div>
<div class="card stat">
  <span class="badge">MEASURED</span>
  <div class="eyebrow">median of 3 runs, command to mp4</div>
  <div class="big">{med:g} s</div>
  <div class="lbl">for a {vid['duration_s']:g} s, {vid['width']}x{vid['height']} short ({vid['size_mb']:g} MB)</div>
  <div class="row" style="margin-top:20px"><img class="phone" src="frame_3.jpg"><img class="phone" src="frame_9.jpg"><img class="phone" src="frame_15.jpg"></div>
  <div class="note">Reproduce: <span class="mono" style="color:var(--text-primary)">python analysis/measure_sample.py</span></div>
</div>
</div></body></html>"""
(HERE / "hero.html").write_text(hero, encoding="utf-8")
print("wrote html")
