"""Builds the sample short for real and measures it. Needs internet (edge-tts) and ffmpeg on PATH.

    python analysis/measure_sample.py [output_dir]      # writes analysis/results.json, mp4s go to output_dir (default: a temp dir)

1) CLI wall time: 3 runs of `python -m edge_shorts` (9:16 only), timed from process start to exit.
2) One in-process run with all three ratios, with each stage (TTS, audio, clips, mux) timed by wrapping the functions.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from edge_shorts import cli as C   # noqa: E402

SCRIPT, PICS = ROOT / "examples" / "sample" / "script.txt", ROOT / "examples" / "sample" / "pics"


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,duration", "-show_entries", "format=duration,size",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_name"] == "h264")
    return {"file": path.name, "width": v["width"], "height": v["height"], "duration_s": round(float(j["format"]["duration"]), 2),
            "size_mb": round(int(j["format"]["size"]) / 1e6, 2)}


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="edge_shorts_sample_"))
    out.mkdir(parents=True, exist_ok=True)
    res = {"voice": C.DEFAULT_VOICE, "scenes": len(C.read_lines(SCRIPT)), "images": len(C.list_images(PICS)),
           "script_chars": sum(len(s) for _, s in C.read_lines(SCRIPT)), "cli_runs": [], "stages_3_ratios": {}}
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    for i in range(3):
        t0 = time.perf_counter()
        subprocess.run([sys.executable, "-m", "edge_shorts", str(SCRIPT), "--images", str(PICS), "--out", str(out / f"run{i}.mp4")],
                       check=True, capture_output=True, env=env)
        wall = round(time.perf_counter() - t0, 1)
        res["cli_runs"].append({"wall_s": wall, **probe(out / f"run{i}-9x16.mp4")})
        print("run", i, wall, "s", res["cli_runs"][-1])
        time.sleep(5)                                    # be polite to the TTS service
    stages, spoken = defaultdict(float), []
    for name in ("speak", "pad_audio", "concat_clips", "make_scene_clip", "mux"):
        def wrap(fn, name=name):
            def inner(*a, **k):
                t0 = time.perf_counter()
                try:
                    r = fn(*a, **k)
                    if name == "speak":
                        spoken.append(r)
                    return r
                finally:
                    stages[name] += time.perf_counter() - t0
            return inner
        setattr(C, name, wrap(getattr(C, name)))
    t0 = time.perf_counter()
    files, total = C.render(SCRIPT, PICS, out / "all.mp4", ["9:16", "16:9", "1:1"])
    res["wall_3_ratios_s"] = round(time.perf_counter() - t0, 1)
    res["narration_s"] = round(sum(spoken), 1)          # raw TTS length, before padding / stretching to the 25 s minimum
    res["stages_3_ratios"] = {k: round(v, 1) for k, v in stages.items()}
    res["outputs_3_ratios"] = [probe(f) for f in files]
    res["median_wall_s"] = sorted(r["wall_s"] for r in res["cli_runs"])[1]
    (ROOT / "analysis" / "results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    print("mp4 files in", out)


if __name__ == "__main__":
    main()
