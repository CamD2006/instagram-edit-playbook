"""Face-cropped, labelled contact sheets of exact frames."""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import _paths  # noqa: F401
import config
import clean_metrics as cmx

FONT = config.FONT


def crop(im, box, pad=1.7):
    x, y, w, h = box
    cx, cy, s = x + w / 2, y + h / 2.2, pad * max(w, h)
    H, W = im.shape[:2]
    x0, y0 = int(max(0, cx - s / 2)), int(max(0, cy - s / 2))
    x1, y1 = int(min(W, cx + s / 2)), int(min(H, cy + s / 2))
    return Image.fromarray(im[y0:y1, x0:x1])


def sheet(items, out, cols=8, cell=220, title=None):
    """items: [(src, t, box, label_line1, label_line2)]"""
    def grab(it):
        try:
            return crop(cmx.frame(it[0], it[1]), it[2])
        except Exception:
            return Image.new("RGB", (cell, cell), (60, 0, 0))
    with ThreadPoolExecutor(4) as ex:
        ims = list(ex.map(grab, items))
    rows = (len(items) + cols - 1) // cols
    top = 34 if title else 0
    lab = 40
    S = Image.new("RGB", (cols * cell, top + rows * (cell + lab)), (18, 18, 18))
    d = ImageDraw.Draw(S)
    f1, f2 = ImageFont.truetype(FONT, 17), ImageFont.truetype(FONT, 14)
    if title:
        d.text((8, 7), title, fill=(255, 255, 255), font=ImageFont.truetype(FONT, 20))
    for k, (it, im) in enumerate(zip(items, ims)):
        r, c = divmod(k, cols)
        k_ = min(cell / im.width, cell / im.height)
        im = im.resize((max(1, int(im.width * k_)), max(1, int(im.height * k_))), Image.LANCZOS)
        x, y = c * cell, top + r * (cell + lab)
        S.paste(im, (x + (cell - im.width) // 2, y))
        d.text((x + 4, y + cell + 2), it[3], fill=(255, 230, 120), font=f1)
        if len(it) > 4 and it[4]:
            d.text((x + 4, y + cell + 21), it[4], fill=(200, 200, 200), font=f2)
    S.save(out)
    return out
