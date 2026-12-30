import os, subprocess
import imageio_ffmpeg
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "video")
lst = os.path.join(OUT, "playlist.txt")
with open(lst, "w", encoding="utf-8") as f:
    for i in range(1, 11):
        f.write(f"file 'episode{i:02d}.mp4'\n")
cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-f", "concat", "-safe", "0", "-i", lst,
       "-c", "copy", "-movflags", "+faststart", os.path.join(OUT, "7_minut_do_luny_ALL_70min.mp4")]
r = subprocess.run(cmd, capture_output=True, text=True, cwd=OUT)
print(r.stderr[-1500:])
raise SystemExit(r.returncode)
