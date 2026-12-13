"""Runs the commands shown in terminal.gif for real (in a scratch folder) and stores command + output in terminal_data.js."""
import json, os, pathlib, shutil, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
CMDS = ["time python -m edge_shorts script.txt --images pics --out short.mp4",
        "ffprobe -v error -show_entries stream=width,height,duration -of default=nw=1 short-9x16.mp4",
        "stat -c '%s bytes' short-9x16.mp4"]

work = pathlib.Path(tempfile.mkdtemp(prefix="edge_shorts_term_"))
shutil.copy(ROOT / "examples/sample/script.txt", work)
shutil.copytree(ROOT / "examples/sample/pics", work / "pics")
env = dict(os.environ, PYTHONPATH=str(ROOT), TIMEFORMAT="wall %Rs")   # not installed: run from the checkout
L = []
for c in CMDS:
    r = subprocess.run(["bash", "-c", c], cwd=work, env=env, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    print(c, "->", r.returncode); print(out)
    L += [["cmd", c], ["out", out.replace("&", "&amp;").replace("<", "&lt;")]]
(pathlib.Path(__file__).parent / "terminal_data.js").write_text("const L=" + json.dumps(L) + ";\n", encoding="utf-8")
print("kept", work)
