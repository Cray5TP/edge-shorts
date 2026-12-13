"""Turns 7 s of the sample mp4 into the README preview GIF (300 px wide, 12 fps)."""
import pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).parent
FFMPEG = shutil.which("ffmpeg") or r"C:\ffmpeg\ffmpeg.exe"
subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", "3", "-t", "7", "-i", str(HERE.parent / "sample.mp4"), "-vf",
                "fps=12,scale=300:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle",
                "-loop", "0", str(HERE.parent / "preview.gif")], check=True)
print("wrote preview.gif", (HERE.parent / "preview.gif").stat().st_size // 1024, "KB")
