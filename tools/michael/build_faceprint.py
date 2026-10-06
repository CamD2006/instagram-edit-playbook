"""build_faceprint.py OUT.npy [SRC] [T0] [T1] [N]

Builds a face print (mean SFace embedding, unit length) from N frames of a video where the person is the
main speaker. Defaults reproduce the club president's print: townhall.mp4, 0-65 s (his opening remarks; he
introduces himself by name at 21.0-24.9 s), 30 frames.

Per frame it embeds the largest face, then drops outliers (cosine to the first mean below 0.5, e.g. a frame
where someone else is the biggest face) and averages again. It also writes OUT.png, a sheet of every face
crop it used: look at it and confirm every crop is the right person before using the print.

The print is biometric data. Keep it on the build machine; never commit it or send it anywhere.
"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw
import _paths  # noqa: F401
import config, faceid


def duration(src):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                                capture_output=True, text=True).stdout)


def main(out, src=config.TOWNHALL, t0=0.0, t1=65.0, n=30):
    t1 = min(t1, duration(src) - 0.1)
    rows = []
    for k in range(n):
        t = t0 + (t1 - t0) * (k + 0.5) / n
        im = faceid.frame(src, t)
        fs = [f for f in faceid.detect(im, 0.6) if f[3] >= 60]
        if not fs:
            continue
        f = max(fs, key=lambda r: r[2] * r[3])
        rows.append((t, im, f, faceid.embed(im, f)))
    if len(rows) < 8:
        sys.exit(f"only {len(rows)} usable frames; pick a window where the person's face is large and frontal")
    E = np.stack([r[3] for r in rows])
    m = E.mean(0); m /= np.linalg.norm(m)
    keep = E @ m >= 0.5
    ref = E[keep].mean(0); ref /= np.linalg.norm(ref)
    np.save(out, ref.astype(np.float32))
    # review sheet of the crops that went in (and the dropped ones, marked red)
    cell, cols = 160, 10
    sheet = Image.new("RGB", (cols * cell, ((len(rows) + cols - 1) // cols) * (cell + 20)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, ((t, im, f, e), ok) in enumerate(zip(rows, keep)):
        x, y, w, h = [int(v) for v in f[:4]]
        c = Image.fromarray(im[max(0, y - h // 4):y + h + h // 4, max(0, x - w // 4):x + w + w // 4]).resize((cell, cell))
        X, Y = (i % cols) * cell, (i // cols) * (cell + 20)
        sheet.paste(c, (X, Y))
        d.text((X + 4, Y + cell + 3), f"{t:.1f}s {float(e @ ref):.2f}", fill=(255, 230, 120) if ok else (255, 60, 60))
    sheet.save(os.path.splitext(out)[0] + ".png")
    print(f"{out}: {int(keep.sum())} of {len(rows)} frames used; self-similarity "
          f"{float((E[keep] @ ref).min()):.2f}-{float((E[keep] @ ref).max()):.2f}; check {os.path.splitext(out)[0]}.png")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    main(a[0], a[1] if len(a) > 1 else config.TOWNHALL, float(a[2]) if len(a) > 2 else 0.0,
         float(a[3]) if len(a) > 3 else 65.0, int(a[4]) if len(a) > 4 else 30)
