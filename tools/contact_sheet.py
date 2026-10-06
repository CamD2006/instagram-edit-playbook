#!/usr/bin/env python3
"""contact_sheet.py: contact sheets and a cut list for a reference, a stock clip or a finished edit.

    contact_sheet.py VIDEO OUTDIR                 cut detection + segment sheets (first / middle / last frame of
                                                  every segment, frame numbers in yellow) -> OUTDIR/segs_<k>.jpg,
                                                  OUTDIR/cuts.json
    contact_sheet.py VIDEO OUTDIR --grid 40       40 evenly spaced frames, time in seconds -> OUTDIR/grid.jpg
    contact_sheet.py VIDEO OUTDIR --frames 10,55  just these frames at full size -> OUTDIR/f<n>.png (for checking
                                                  faint layers, watermarks and faces at 100 %)
    options: --width 320 (thumbnail width), --save-small (keep OUTDIR/ref_small.npy for later measuring)

Cut detection: mean absolute difference between consecutive downsampled frames; a cut is a local maximum above
max(15, 3 x median). It misses soft cuts, crossfades, flashes and whip pans, and fires on strobes, so always
look at the frames around every candidate (the "near misses" list prints the next tier down). The cut list
feeds beat_onsets.py --cuts-json OUTDIR/cuts.json.
"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402


def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                                   "stream=width,height,r_frame_rate,nb_read_packets:format=duration", "-of", "json", path],
                                  capture_output=True, text=True, check=True).stdout)
    s = j["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(n) / float(d), int(s.get("nb_read_packets") or 0), float(j["format"]["duration"])


def label(im, text, size=14):
    d = ImageDraw.Draw(im)
    f = config.font(size, bold=True)
    d.rectangle([0, 0, 8 + int(size * 0.62 * len(text)), size + 6], fill=(0, 0, 0))
    d.text((4, 2), text, fill=(255, 230, 0), font=f)
    return im


def stream(path, w, h):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def cuts_mode(a, W0, H0, fps, nb):
    w = a.width; h = max(2, int(round(H0 * w / W0 / 2)) * 2)
    path = os.path.join(a.outdir, "ref_small.npy")
    small = np.lib.format.open_memmap(path, "w+", np.uint8, (nb + 8, h, w, 3))
    diffs, prev, k = [], None, 0
    for k, fr in enumerate(stream(a.video, w, h)):
        if k >= len(small):
            break
        small[k] = fr
        g = fr.astype(np.int16)
        if prev is not None:
            diffs.append(float(np.abs(g - prev).mean()))
        prev = g
    n = k + 1
    d = np.array(diffs); med = float(np.median(d)) if len(d) else 0.0
    thr = max(15.0, 3 * med)
    loc = [i for i in range(len(d)) if (i == 0 or d[i] > d[i - 1]) and (i + 1 == len(d) or d[i] >= d[i + 1])]
    cuts = [i + 1 for i in loc if d[i] > thr]
    near = [i + 1 for i in loc if 0.5 * thr < d[i] <= thr]
    json.dump(dict(video=a.video, frames=n, fps=round(fps, 4), threshold=round(thr, 2), cuts=cuts, near_misses=near,
                   diffs=[round(v, 2) for v in d]), open(os.path.join(a.outdir, "cuts.json"), "w"))
    print(f"{n} frames {W0}x{H0} @ {fps:.3f} fps; median diff {med:.1f}; {len(cuts)} cuts: {cuts}")
    print(f"near misses (check by eye): {near}")
    bounds = [0] + cuts + [n]
    tiles = []
    for s, e in zip(bounds[:-1], bounds[1:]):
        for f in sorted({s, (s + e) // 2, e - 1}):
            tiles.append(np.asarray(label(Image.fromarray(np.array(small[f])), str(f))))
    cols = 10
    tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % cols)
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    nsheets = 0
    for part in range(0, len(rows), 8):
        Image.fromarray(np.vstack(rows[part:part + 8])).save(os.path.join(a.outdir, f"segs_{part // 8}.jpg"), quality=84)
        nsheets += 1
    del small
    if a.save_small:
        arr = np.load(path, mmap_mode="r")[:n]
        np.save(path + ".tmp.npy", arr); os.replace(path + ".tmp.npy", path)
    else:
        os.remove(path)
    print(f"sheets: {nsheets} (segs_*.jpg), cuts.json in {a.outdir}")


def grid_mode(a, W0, H0, dur):
    n = a.grid; w = a.width; cols = 8 if W0 >= H0 else 10
    tiles = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", "-vf",
                            f"scale={w}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        if b:
            import io
            tiles.append(label(Image.open(io.BytesIO(b)).convert("RGB"), f"{t:.1f}s"))
    if not tiles:
        sys.exit("no frames decoded")
    th = tiles[0].height
    sheet = Image.new("RGB", (cols * w, ((len(tiles) + cols - 1) // cols) * th))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * w, (i // cols) * th))
    out = os.path.join(a.outdir, "grid.jpg"); sheet.save(out, quality=84); print(out)


def frames_mode(a, fps):
    for f in [int(v) for v in a.frames.split(",") if v]:
        out = os.path.join(a.outdir, f"f{f}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", f"select=eq(n\\,{f})", "-vsync", "0",
                        "-frames:v", "1", out], check=True)
        print(out, f"({f / fps:.3f} s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("outdir")
    ap.add_argument("--grid", type=int); ap.add_argument("--frames")
    ap.add_argument("--width", type=int, default=320)
    ap.add_argument("--save-small", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    W0, H0, fps, nb, dur = probe(a.video)
    if a.frames:
        frames_mode(a, fps)
    elif a.grid:
        grid_mode(a, W0, H0, dur)
    else:
        cuts_mode(a, W0, H0, fps, nb or int(dur * fps) + 2)


if __name__ == "__main__":
    main()
