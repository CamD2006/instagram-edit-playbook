"""Perceptual hashes of video frames (DCT pHash, 64 bit) via ffmpeg pipe."""
import subprocess, json, numpy as np, cv2

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,width,height,avg_frame_rate",
                        "-of", "json", path], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    v = [s for s in j.get("streams", []) if s.get("codec_type") == "video"]
    a = [s for s in j.get("streams", []) if s.get("codec_type") == "audio"]
    dur = float(j.get("format", {}).get("duration", 0) or 0)
    if not v:
        return dict(dur=dur, w=0, h=0, fps=0, audio=bool(a))
    n, d = (v[0].get("avg_frame_rate") or "0/1").split("/")
    fps = round(float(n) / float(d), 3) if float(d) else 0
    return dict(dur=round(dur, 3), w=v[0]["width"], h=v[0]["height"], fps=fps, audio=bool(a))

def phash(g32):
    d = cv2.dct(np.float32(g32))[:8, :8]
    m = np.median(d.ravel()[1:])
    bits = (d > m).ravel()
    return int("".join("1" if b else "0" for b in bits), 2)

def frame_hashes(path, fps=1.0, t0=0, t1=None):
    cmd = ["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-ss", str(t0), "-i", path]
    if t1: cmd += ["-t", str(t1 - t0)]
    cmd += ["-vf", f"fps={fps},scale=32:32:flags=area,format=gray", "-f", "rawvideo", "-"]
    b = subprocess.run(cmd, capture_output=True).stdout
    n = len(b) // 1024
    a = np.frombuffer(b[: n * 1024], np.uint8).reshape(n, 32, 32)
    return [(round(t0 + i / fps, 2), phash(a[i])) for i in range(n)]

def ham(a, b):
    return bin(a ^ b).count("1")
