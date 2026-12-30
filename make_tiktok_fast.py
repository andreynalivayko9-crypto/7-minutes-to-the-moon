import json, os, subprocess, sys
from PIL import Image, ImageFilter, ImageEnhance
import imageio_ffmpeg

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "video_assets")
SLIDES = os.path.join(ASSETS, "slides")
VSLIDES = os.path.join(ASSETS, "slides_tiktok")
OUT = os.path.join(ROOT, "tiktok")
for d in (VSLIDES, OUT):
    os.makedirs(d, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1080, 1920

def vertical_slide(src):
    name = os.path.basename(src)
    dst = os.path.join(VSLIDES, name)
    if os.path.exists(dst):
        return dst
    img = Image.open(src).convert("RGB")
    # blurred cover background: scale to fill height, center-crop, blur, darken
    scale = max(W / img.width, H / img.height)
    big = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    x = (big.width - W) // 2
    bg = big.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(45))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    fg = img.resize((W, round(img.height * W / img.width)), Image.LANCZOS)
    bg.paste(fg, (0, (H - fg.height) // 2))
    bg.save(dst)
    return dst

def convert(ep):
    out = os.path.join(OUT, f"episode{ep:02d}_tiktok_1080x1920.mp4")
    if os.path.exists(out):
        print(f"ep{ep}: exists, skip", flush=True); return
    with open(os.path.join(ASSETS, "scenes.json"), encoding="utf-8") as f:
        scenes = [s for s in json.load(f) if s["episode"] == ep]
    cmd = [FF, "-y"]
    for s in scenes:
        cmd += ["-loop", "1", "-t", str(s["dur"]), "-i", vertical_slide(s["img"])]
    cmd += ["-i", os.path.join(ASSETS, f"ep{ep:02d}_mix.wav"),
            "-filter_complex",
            "".join(f"[{i}:v]" for i in range(len(scenes))) +
            f"concat=n={len(scenes)}:v=1:a=0,fps=24,format=yuv420p,fade=t=in:st=0:d=0.8,fade=t=out:st=418:d=2[v]",
            "-map", "[v]", "-map", f"{len(scenes)}:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
            "-c:a", "aac", "-b:a", "128k", "-t", "420",
            "-movflags", "+faststart", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2500:]); raise SystemExit(f"ffmpeg failed ep{ep}")
    print("done", out, flush=True)

if __name__ == "__main__":
    for ep in ([int(a) for a in sys.argv[1:]] or list(range(1, 11))):
        convert(ep)
