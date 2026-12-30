import json, os, subprocess, sys, wave
import numpy as np
import imageio_ffmpeg

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "video_assets")
OUT = os.path.join(ROOT, "video")
os.makedirs(OUT, exist_ok=True)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100

def read_wav(path):
    with wave.open(path, "rb") as wf:
        sr, ch, sw, n = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        t_old = np.arange(len(x)); t_new = np.arange(int(len(x)*SR/sr))
        x = np.interp(t_new, t_old*(SR/sr), x)
    return x

def mix_episode(ep):
    with open(os.path.join(ASSETS, "scenes.json"), encoding="utf-8") as f:
        scenes = [s for s in json.load(f) if s["episode"] == ep]
    music = read_wav(os.path.join(ASSETS, "music_theme.wav")) * 0.32
    mix = np.zeros(SR*420)
    mix[:len(music)] += music[:len(mix)]
    for s in scenes:
        vox = read_wav(s["wav"])
        st = s["start"] * SR
        en = min(len(mix), st + len(vox))
        mix[st:en] += vox[:en-st]
    peak = np.max(np.abs(mix)) or 1.0
    if peak > 0.95: mix *= 0.95 / peak
    wav_out = os.path.join(ASSETS, f"ep{ep:02d}_mix.wav")
    with wave.open(wav_out, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((mix*32767).astype("<i2").tobytes())
    return scenes, wav_out

def encode(ep):
    scenes, wav_out = mix_episode(ep)
    out = os.path.join(OUT, f"episode{ep:02d}.mp4")
    if os.path.exists(out):
        print(f"ep{ep}: exists, skip"); return
    cmd = [FFMPEG, "-y"]
    for s in scenes:
        cmd += ["-loop", "1", "-t", str(s["dur"]), "-i", s["img"]]
    cmd += ["-i", wav_out, "-filter_complex", f"[0:v][1:v][2:v][3:v]concat=n=4:v=1:a=0,fps=12,format=yuv420p,fade=t=in:st=0:d=0.8,fade=t=out:st=418:d=2[v]" if len(scenes)==4 else
            "".join(f"[{i}:v]" for i in range(len(scenes))) + f"concat=n={len(scenes)}:v=1:a=0,fps=12,format=yuv420p,fade=t=in:st=0:d=0.8,fade=t=out:st=418:d=2[v]",
            "-map", "[v]", "-map", f"{len(scenes)}:a", "-c:v", "libx264", "-preset", "ultrafast",
            "-crf", "30", "-c:a", "aac", "-b:a", "96k", "-t", "420", "-movflags", "+faststart", out]
    print("encoding", out, flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:]); raise SystemExit(f"ffmpeg failed ep{ep}")
    print("done", out, flush=True)

if __name__ == "__main__":
    eps = [int(a) for a in sys.argv[1:]] or list(range(1, 11))
    for ep in eps: encode(ep)
