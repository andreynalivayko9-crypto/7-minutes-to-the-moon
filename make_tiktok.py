import os, subprocess, sys
import imageio_ffmpeg

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "video")
OUT = os.path.join(ROOT, "tiktok")
os.makedirs(OUT, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
FC = ("[0:v]fps=30,split=2[bg][fg];"
      "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5,eq=brightness=-0.08[bg2];"
      "[fg]scale=1080:-2[fg2];"
      "[bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]")

def convert(ep):
    inp = os.path.join(SRC, f"episode{ep:02d}.mp4")
    out = os.path.join(OUT, f"episode{ep:02d}_tiktok_1080x1920.mp4")
    if os.path.exists(out):
        print(f"ep{ep}: exists, skip", flush=True); return
    cmd = [FF, "-y", "-i", inp, "-filter_complex", FC, "-map", "[v]", "-map", "0:a",
           "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2500:]); raise SystemExit(f"failed ep{ep}")
    print("done", out, flush=True)

if __name__ == "__main__":
    for ep in ([int(a) for a in sys.argv[1:]] or list(range(1, 11))):
        convert(ep)
