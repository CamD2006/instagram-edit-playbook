"""review_michael.py OUT.mp4 SHEET_PREFIX [thr=0.45]

Lead review of a finished edit: every frame in which Michael's face print matches (score > thr) is cropped
around his face (1.8x the face box, so captions or logos that touch the face are visible) and laid out on
sheets SHEET_PREFIX_<k>.jpg, labelled with the frame number and score. It also flags frames where his head is
cut by the frame edge (face box plus a forehead and chin margin outside the picture).

Then look at every crop at full size: eyes open, mouth closed / closed smile / real grin, no "O" mouth, no
raised-brow talking face, nothing (text, shield, caption box) over forehead to chin.
"""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw
import _paths  # noqa: F401
import config, faceid


def probe(src):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
    n, d = o[2].split("/")
    return int(o[0]), int(o[1]), float(n) / float(d)


def main(src, prefix, thr=0.45):
    W, H, fps = probe(src)
    ref = faceid.load_print()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    cell, hits, edge, k = 180, [], [], 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        for f in faceid.detect(im, 0.5):
            if f[3] < 20:
                continue
            s = float(np.dot(faceid.embed(im, f), ref))
            if s <= thr:
                continue
            x, y, w, h = [float(v) for v in f[:4]]
            cut = x < 0.05 * w or x + w > W - 0.05 * w or y - 0.45 * h < 0 or y + 1.25 * h > H
            c = 0.9 * max(w, h); cx, cy = x + w / 2, y + h / 2
            x0, y0, x1, y1 = int(max(0, cx - c)), int(max(0, cy - c)), int(min(W, cx + c)), int(min(H, cy + c))
            crop = Image.fromarray(im[y0:y1, x0:x1]); crop.thumbnail((cell, cell))
            hits.append((k, round(s, 2), cut, crop))
            if cut:
                edge.append(k)
        k += 1
    p.wait()
    cols, per = 10, 80
    font = config.font(13, bold=True)
    for si in range(0, len(hits), per):
        part = hits[si:si + per]
        rows = (len(part) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell, rows * (cell + 18)), (18, 18, 18))
        d = ImageDraw.Draw(sheet)
        for i, (fr, s, cut, crop) in enumerate(part):
            X, Y = (i % cols) * cell, (i // cols) * (cell + 18)
            sheet.paste(crop, (X + (cell - crop.width) // 2, Y + (cell - crop.height) // 2))
            d.text((X + 3, Y + cell + 1), f"f{fr} {s:.2f}" + (" EDGE" if cut else ""),
                   fill=(255, 80, 80) if cut else (255, 230, 120), font=font)
        sheet.save(f"{prefix}_{si // per}.jpg", quality=88)
    print(json.dumps(dict(frames=k, michael_frames=len(hits), sheets=(len(hits) + per - 1) // per,
                          head_cut_by_edge=edge[:200])))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.45)
