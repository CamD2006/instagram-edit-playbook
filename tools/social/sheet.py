"""sheet.py CLIP OUT.jpg [n=12] [t0] [t1] : contact sheet, n frames evenly spaced, timestamp on each."""
import sys, os, subprocess, io
from PIL import Image, ImageDraw, ImageFont
import _paths  # noqa: F401
import config, vhash
clip, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
pr = vhash.probe(clip)
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else pr["dur"]
vert = pr["h"] > pr["w"]
cw, ch = (200, 356) if vert else (360, 203)
cols = 6 if vert else 4
rows = (n + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * ch), (0, 0, 0))
dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype(config.FONT_BOLD, 18)
except Exception: font = ImageFont.load_default()
for i in range(n):
    t = t0 + (t1 - t0) * (i + 0.5) / n
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", clip, "-frames:v", "1",
                        "-vf", f"scale={cw}:{ch}:force_original_aspect_ratio=decrease,pad={cw}:{ch}:(ow-iw)/2:(oh-ih)/2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    if not b: continue
    im = Image.open(io.BytesIO(b)).convert("RGB")
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x, y))
    lab = f"{t:.1f}s"
    dr.rectangle([x, y, x + 8 + 11 * len(lab), y + 24], fill=(0, 0, 0))
    dr.text((x + 4, y + 2), lab, fill=(255, 255, 0), font=font)
sheet.save(out, quality=82)
print(out)
