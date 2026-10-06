# Example build (scrubbed copy for the playbook).
# 40A STICKERS. Reference: a flat cyan band on black with cut-out stickers that pop on and off.
# UFCR approach: the band, sticker sizes and places kept, every sticker swapped for UFCR / Florida
# material (shield tile grid, members row, Florida map card, horses, flowers, gators, JOIN UFCR).
# Shows: a TIMELINE table with each pop snapped to the measured onset and the offset noted per row,
# faint layers carried over (specks, outlines), re-lettered marks, per-sticker review sheet.
# Paths go through HOME and FOOTAGE_ROOT. It needs the project's ref/, work/ and assets/ folders
# to run; read it for method.
"""Edit 40A: UFCR sticker-pop remake of the reference.

The reference is a flat cyan band (rows 280-999, 720x720) on black, with cut-out stickers that pop on and off
with no motion. This build keeps the band, the sticker sizes and places, and swaps every sticker for UFCR /
Florida material. Pops are snapped to the audio onsets measured in work/onsets.json (see TIMELINE).

Stages:  python build.py stickers   (renders every sticker to work/stk/)
         python build.py render     (composes frames, encodes out/UFCR_40A_STICKERS.mp4)
         python build.py review     (work/review.png, reference vs ours for every sticker)
"""
# ---- playbook path config: set FOOTAGE_ROOT to the drive that holds UFCR_BACK and the b-roll ----
import os as _os
HOME = _os.path.expanduser("~")
FOOTAGE_ROOT = _os.environ.get("FOOTAGE_ROOT", "/Volumes/FOOTAGE")
# -------------------------------------------------------------------------------------------------

import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = f"{ROOT}/work"
ASSETS = f"{ROOT}/assets"
STK = f"{WORK}/stk"
OUT = f"{ROOT}/out/UFCR_40A_STICKERS.mp4"
REF = f"{ROOT}/ref/ref.mp4"
W, H, FPS, NFR = 720, 1280, 30, 192
BAND_Y = 280            # band rows 280..999
BS = 720                # band is 720x720
CYAN = (0, 190, 254)

SUPP = "/System/Library/Fonts/Supplemental"
F_FUTURA = (f"{SUPP}/Futura.ttc", 2)          # Futura Bold
F_DIN = (f"{SUPP}/DIN Condensed Bold.ttf", 0)
F_ARIAL = (f"{SUPP}/Arial.ttf", 0)
F_ARIALBLACK = (f"{SUPP}/Arial Black.ttf", 0)
F_HAND = (f"{ASSETS}/fonts/GloriaHallelujah-Regular.ttf", 0)
F_WHIMSY = (f"{ASSETS}/fonts/HennyPenny-Regular.ttf", 0)
F_TIMES_I = (f"{SUPP}/Times New Roman Italic.ttf", 0)
F_TIMES = (f"{SUPP}/Times New Roman.ttf", 0)

# ---------------------------------------------------------------------------------------------------------
# Timeline. ref = the reference's frames; ours = after snapping each pop to the nearest strong onset
# (floor(onset_s * 30)) when the reference was more than 1 frame off. Inclusive frame ranges.
TIMELINE = [
    # key        ours (a, b)   ref (a, b)       pop vs onset (floor(onset_s * 30))
    ("s01_join",      (0, 9),     (0, 6)),   # onset f1: starts with the video
    ("s02_grid",      (10, 13),   (7, 13)),   # onset 0.356 s f10: ref -3, snapped
    ("s03_members",   (14, 18),   (14, 20)),   # onset 0.504 s f15: ref -1, kept
    ("s04_answer",    (19, 23),   (21, 27)),   # onset 0.651 s f19: ref +2, snapped
    ("s05_card",      (24, 32),   (28, 34)),   # onset 0.803 s f24: ref +4, snapped
    ("s06_horses",    (33, 40),   (35, 42)),   # onset 1.100 s f33: ref +2, snapped
    ("s07_patriots",  (41, 49),   (43, 49)),   # onset 1.399 s f41: ref +2, snapped; off on 1.699 s f50
    ("s08_blossom",   (55, 63),   (57, 63)),   # onset 1.846 s f55: ref +2, snapped
    ("s09_hibiscus",  (69, 75),   (69, 75)),   # onset 2.313 s f69: ref 0; off f76 vs 2.599 s f77, kept
    ("s10_patriotic", (82, 90),   (80, 86)),   # onset 2.744 s f82: ref -2, snapped
    ("s11_figurine",  (91, 94),   (87, 93)),   # onset 3.039 s f91: ref -4, snapped
    ("s12_gators",    (95, 99),   (94, 99)),   # onset 3.191 s f95: ref -1, moved anyway so s11 keeps 4 frames
    ("s13_cartoon",   (100, 108), (100, 106)),   # onset 3.347 s f100: ref 0
    ("s14_chomp",     (109, 116), (107, 116)),   # onset 3.635 s f109: ref -2, snapped; off f117 vs 3.937 s f118, kept
    ("s15_flamingos", (119, 129), (119, 129)),   # onset 3.937 s f118: ref +1, kept
    ("s16_alligator", (130, 144), (130, 144)),   # onset 4.381 s f131: ref -1, kept
    ("s16_specks",    (145, 150), (145, 150)),   # off-pop f145 vs 4.832 s f144: ref +1, kept
    ("s17_end",       (153, 191), (151, 191)),   # onset 5.132 s f153: ref -2, snapped
]


def font(spec, size):
    return ImageFont.truetype(spec[0], size, index=spec[1])


def rgba(size=BS):
    return Image.new("RGBA", (size, size), (0, 0, 0, 0))


def soften(im, r=0.9):
    """The reference stickers are slightly soft (upscaled); match that. Premultiplied, so edges keep colour."""
    if r <= 0:
        return im
    a = np.asarray(im).astype(np.float32) / 255.0
    pm = a[..., :3] * a[..., 3:4]
    k = int(r * 3) * 2 + 1
    pm = cv2.GaussianBlur(pm, (k, k), r)
    al = cv2.GaussianBlur(a[..., 3], (k, k), r)
    rgb = np.where(al[..., None] > 1e-4, pm / np.maximum(al[..., None], 1e-4), 0)
    out = np.dstack([np.clip(rgb, 0, 1), al]) * 255
    return Image.fromarray(out.round().astype(np.uint8), "RGBA")


def fit_into(im, box, mode="contain"):
    """Scale an RGBA image (cropped to its alpha bbox) into box=(x0, y0, x1, y1); returns (scaled, (x, y))."""
    a = np.asarray(im.convert("RGBA"))[..., 3]
    ys, xs = np.where(a > 40)                      # ignore faint stray matte pixels when measuring
    if len(xs):
        im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = min(bw / im.width, bh / im.height) if mode == "contain" else max(bw / im.width, bh / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    x = box[0] + (bw - im.width) // 2
    y = box[1] + (bh - im.height) // 2
    return im, (x, y)


def place(canvas, im, box, mode="contain", anchor="center"):
    im2, (x, y) = fit_into(im, box, mode)
    if anchor == "bottom":
        y = box[3] - im2.height
    elif anchor == "top":
        y = box[1]
    if anchor in ("left", "bottomleft"):
        x = box[0]
    if anchor == "bottomleft":
        y = box[3] - im2.height
    canvas.alpha_composite(im2, (int(x), int(y)))
    return canvas


def band_box(x0, y0, x1, y1):
    """Reference measurements are in full-frame coords; convert to band coords."""
    return (x0, y0 - BAND_Y, x1, y1 - BAND_Y)


def save_stk(key, im_or_list):
    os.makedirs(STK, exist_ok=True)
    if isinstance(im_or_list, list):
        for i, im in enumerate(im_or_list):
            im.save(f"{STK}/{key}_{i:02d}.png")
    else:
        im_or_list.save(f"{STK}/{key}.png")


def load_stk(key):
    p = f"{STK}/{key}.png"
    if os.path.exists(p):
        return [Image.open(p).convert("RGBA")]
    seq, i = [], 0
    while os.path.exists(f"{STK}/{key}_{i:02d}.png"):
        seq.append(Image.open(f"{STK}/{key}_{i:02d}.png").convert("RGBA"))
        i += 1
    return seq


# ---------------------------------------------------------------------------------------------------------
# Pattern fills (the reference's pop-art tiles and letters use stripes and polka dots)
def pat_stripes(size, c1, c2, period=7, horizontal=True, phase=0):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    t = (yy if horizontal else xx) + phase
    m = ((t % period) < period / 2.0)[..., None]
    a = np.where(m, np.array(c1, np.float32), np.array(c2, np.float32))
    return Image.fromarray(a.astype(np.uint8), "RGB")


def pat_dots(size, bg, dot, spacing=16, r=3.0, stagger=True, dot2=None):
    w, h = size
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    for j, y in enumerate(np.arange(-spacing, h + spacing, spacing * (0.87 if stagger else 1.0))):
        off = spacing / 2 if (stagger and j % 2) else 0
        for i, x in enumerate(np.arange(-spacing, w + spacing, spacing)):
            col = dot2 if (dot2 is not None and (i + j) % 2) else dot
            d.ellipse((x + off - r, y - r, x + off + r, y + r), fill=col)
    return im


def text_mask(txt, spec, cap_h, tracking=0, erode=0.0, dilate=0.0):
    """Render txt in a font, crop to ink, scale so the ink height equals cap_h. Returns an L mask.
    erode/dilate are in output pixels and applied at render resolution, so edges stay smooth."""
    if erode or dilate:
        big = text_mask(txt, spec, 400, tracking)
        k = int(round((erode or dilate) * 400 / cap_h)) * 2 + 1
        big = big.filter(ImageFilter.MinFilter(k) if erode else ImageFilter.MaxFilter(k))
        big = big.crop(big.getbbox())
        return big.resize((max(1, round(big.width * cap_h / big.height)), cap_h), Image.LANCZOS)
    F = font(spec, 400)
    if tracking == 0:
        bb = F.getbbox(txt)
        m = Image.new("L", (bb[2] + 40, bb[3] + 40), 0)
        ImageDraw.Draw(m).text((20 - bb[0] + 0, 20 - bb[1] + 0), txt, font=F, fill=255)
    else:
        adv = sum(F.getlength(ch) for ch in txt) + tracking * (len(txt) - 1)
        m = Image.new("L", (int(adv) + 200, 700), 0)
        d = ImageDraw.Draw(m)
        x = 100
        for ch in txt:
            d.text((x, 100), ch, font=F, fill=255)
            x += F.getlength(ch) + tracking
    m = m.crop(m.getbbox())
    s = cap_h / m.height
    return m.resize((max(1, round(m.width * s)), cap_h), Image.LANCZOS)


def fill_mask(mask, fill_img):
    out = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    out.paste(fill_img.crop((0, 0) + mask.size).convert("RGBA"), (0, 0), mask)
    return out


# ---------------------------------------------------------------------------------------------------------
# 1. "JOIN / UFCR" in the reference's stacked pop type: line 1 in the pale-cyan pink-dot fill, line 2 in the
#    pink stripe fill. Reference lines: cap height ~122 px, centred on x 356; block centred on y 628.
def s01_join():
    cv = rgba()
    cap, gap = 122, 18
    l1 = text_mask("JOIN", F_FUTURA, cap, erode=2.0)    # thin the stems to the reference's weight
    l2 = text_mask("UFCR", F_FUTURA, cap, erode=2.0)
    f1 = pat_dots(l1.size, (212, 244, 250), (240, 168, 208), spacing=17, r=3.2)
    f2 = pat_stripes(l2.size, (238, 160, 200), (248, 214, 234), period=7.5)
    top = 628 - BAND_Y - (2 * cap + gap) // 2
    cv.alpha_composite(fill_mask(l1, f1), (356 - l1.width // 2, top))
    cv.alpha_composite(fill_mask(l2, f2), (356 - l2.width // 2, top + cap + gap))
    return soften(cv, 1.6)


# ---------------------------------------------------------------------------------------------------------
# 2. 3x3 grid of gator-shield tiles in the reference's pink/blue pop-art treatment (no peace signs).
SHIELD = f"{ASSETS}/ufcr_shield_real.png"


def shield_img(h):
    im = Image.open(SHIELD).convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def duotone(im, dark, light, light_fill=None, gamma=1.0):
    a = np.asarray(im).astype(np.float32)
    L = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255.0
    L = np.clip((L - 0.15) / 0.8, 0, 1) ** gamma
    dark, light = np.array(dark, np.float32), np.array(light, np.float32)
    rgb = dark + (light - dark) * L[..., None]
    if light_fill is not None:
        lf = np.asarray(light_fill.convert("RGB").resize(im.size)).astype(np.float32)
        w = np.clip((L - 0.8) / 0.12, 0, 1)[..., None]
        rgb = rgb * (1 - w) + lf * w
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., 3]]).astype(np.uint8), "RGBA")


def gingham(size, c_bg, c_line, period=6, lw=2):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    m = ((yy % period) < lw) | ((xx % period) < lw)
    a = np.where(m[..., None], np.array(c_line, np.float32), np.array(c_bg, np.float32))
    return Image.fromarray(a.astype(np.uint8), "RGB")


def vstripes3(size, cols, period=9):
    w, h = size
    xx = np.tile(np.arange(w), (h, 1))
    idx = ((xx % period) * len(cols) // period)
    a = np.array(cols, np.float32)[idx]
    return Image.fromarray(a.astype(np.uint8), "RGB")


def s02_grid():
    cv = rgba()
    xs = [188, 302, 416, 530]
    ys = [468, 583, 698, 812]
    T = 114
    pink, mag, cyan, pale = (250, 186, 224), (214, 38, 122), (24, 184, 236), (222, 245, 251)
    tiles = [
        # (background, shield dark, shield light, light fill)
        (pat_stripes((T, T), (192, 236, 246), (236, 250, 252), period=4),
         (238, 118, 178), (252, 244, 250), pat_dots((T, T), (252, 244, 250), (244, 168, 210), spacing=7, r=1.6)),
        (pat_dots((T, T), mag, (252, 236, 246), spacing=9, r=2.4), (0, 118, 196), cyan, None),
        (Image.new("RGB", (T, T), (0, 178, 240)), (40, 150, 208), (168, 228, 245),
         pat_dots((T, T), (168, 228, 245), (240, 252, 255), spacing=10, r=2.4)),
        (gingham((T, T), (36, 186, 232), (236, 250, 254), 7, 2), (206, 36, 128), (246, 160, 214),
         pat_dots((T, T), (246, 160, 214), (214, 40, 128), spacing=12, r=2.2)),
        (pat_dots((T, T), pink, (255, 255, 255), spacing=14, r=2.0), None, None, None),       # true-colour centre
        (pat_dots((T, T), pale, (40, 180, 228), spacing=10, r=2.6), (196, 30, 118), (250, 240, 248),
         vstripes3((T, T), [(214, 40, 128), (250, 244, 250), (40, 180, 228)], 9)),
        (pat_dots((T, T), (30, 184, 236), (244, 252, 255), spacing=11, r=1.6), (234, 112, 176), (250, 216, 236),
         gingham((T, T), (250, 216, 236), (255, 250, 253), 6, 2)),
        (vstripes3((T, T), [(236, 120, 184), (250, 244, 250), (40, 184, 232), (250, 244, 250)], 12),
         (0, 124, 198), (36, 188, 240), pat_dots((T, T), (36, 188, 240), (240, 252, 255), spacing=11, r=2.2)),
        (pat_stripes((T, T), (250, 202, 230), (255, 240, 248), period=5), (140, 0, 74), (230, 30, 130),
         pat_dots((T, T), (230, 30, 130), (255, 246, 250), spacing=12, r=2.2)),
    ]
    sh = shield_img(98)
    for k, (bg, dk, lt, lf) in enumerate(tiles):
        r, c = divmod(k, 3)
        x0, y0 = xs[c], ys[r] - BAND_Y
        tw, th = xs[c + 1] - xs[c], ys[r + 1] - ys[r]
        tile = Image.new("RGBA", (tw, th))
        tile.paste(bg.resize((tw, th)), (0, 0))
        s = sh if dk is None else duotone(sh, dk, lt, lf)
        tile.alpha_composite(s, ((tw - s.width) // 2, (th - s.height) // 2))
        d = ImageDraw.Draw(tile)
        d.rectangle((0, 0, tw - 1, th - 1), outline=(236, 250, 254, 150), width=1)
        cv.alpha_composite(tile, (x0, y0))
    return soften(cv, 0.8)


# ---------------------------------------------------------------------------------------------------------
# 4. "UFCR is the Answer" in the reference's cream felt-tip hand, left aligned, same baselines.
def hand_line(txt, spec, size, dilate=0):
    F = font(spec, size * 4)
    bb = F.getbbox(txt)
    m = Image.new("L", (bb[2] - bb[0] + 80, F.size * 2), 0)
    asc, desc = F.getmetrics()
    ImageDraw.Draw(m).text((40 - bb[0], 0), txt, font=F, fill=255)
    if dilate:
        m = m.filter(ImageFilter.MaxFilter(int(dilate * 4) * 2 + 1))
    m = m.resize((m.width // 4, m.height // 4), Image.LANCZOS)
    return m, asc // 4      # mask, baseline y inside the mask


def s04_answer():
    cv = rgba()
    col = (240, 233, 166)
    size = 60
    m, _ = hand_line("Answer", F_HAND, size, dilate=2.6)
    bb = m.getbbox()
    sx = 298 / (bb[2] - bb[0])                 # reference "Answer" spans x 113-411, ink height 82
    sy = 82 / (bb[3] - bb[1])
    lines = [("UFCR", 693, 112), ("is the", 789, 120), ("Answer", 879, 113)]
    for txt, base, x in lines:
        m, by = hand_line(txt, F_HAND, size, dilate=2.0)
        m = m.resize((round(m.width * sx), round(m.height * sy)), Image.LANCZOS)
        by = by * sy
        bbox = m.getbbox()
        layer = Image.new("RGBA", m.size, col + (0,))
        layer.putalpha(m)
        cv.alpha_composite(layer, (int(x - bbox[0]), int(base - BAND_Y - bbox[3])))
    return soften(cv, 0.8)


# ---------------------------------------------------------------------------------------------------------
# 7. "PATRIOTS NEEDED / TUESDAYS 6:30 PM" in the reference's blurred multicolour sticker: soft pastel blobs
#    behind each word, a white haze round the whole thing, bold DIN letters each in its own colour.
F_DINALT = (f"{SUPP}/DIN Alternate Bold.ttf", 0)


def blur_rgba(im, sigma):
    return soften(im, sigma)


def s07_patriots():
    cap = 47
    words = [  # text, centre x, centre y (full frame), letter colour, blob colour
        ("PATRIOTS", 424, 462, (150, 98, 12), (252, 190, 204)),
        ("NEEDED", 424, 534, (166, 36, 140), (192, 200, 248)),
        ("TUESDAYS", 424, 607, ((136, 80, 122), (64, 76, 128)), ((186, 166, 196), (204, 150, 228))),
        ("6:30", 352, 678, (40, 168, 24), (236, 240, 110)),
        ("PM", 512, 678, (204, 0, 60), (250, 140, 176)),
    ]
    lay_letters = rgba()
    lay_blob = rgba()
    union = Image.new("L", (BS, BS), 0)
    for txt, cx, cy, lc, bc in words:
        m = text_mask(txt, F_DINALT, cap, tracking=40, dilate=1.4)
        x, y = cx - m.width // 2, cy - BAND_Y - m.height // 2
        two = isinstance(lc[0], tuple)        # one word, two colours (left half / right half)
        split = m.width // 2 if two else m.width
        if two:   # split between letters 4 and 5: find the widest empty column near the middle
            cols = np.asarray(m).max(0)
            mid = m.width // 2
            gaps = [i for i in range(mid - m.width // 6, mid + m.width // 6) if cols[i] < 8]
            split = gaps[len(gaps) // 2] if gaps else mid
        pad = 26
        for k, (x0, x1) in enumerate([(0, split), (split, m.width)] if two else [(0, m.width)]):
            mm = Image.new("L", m.size, 0)
            mm.paste(m.crop((x0, 0, x1, m.height)), (x0, 0))
            layer = Image.new("RGBA", m.size, (lc[k] if two else lc) + (0,))
            layer.putalpha(mm)
            lay_letters.alpha_composite(layer, (x, y))
            box = (x + x0 - (pad if x0 == 0 else 4), y - pad + 4, x + x1 + (pad if x1 == m.width else 4),
                   y + m.height + pad - 4)
            b = Image.new("L", (BS, BS), 0)
            ImageDraw.Draw(b).rounded_rectangle(box, radius=30, fill=255)
            blob = Image.new("RGBA", (BS, BS), (bc[k] if two else bc) + (0,))
            blob.putalpha(b)
            lay_blob.alpha_composite(blob)
            union = Image.fromarray(np.maximum(np.asarray(union), np.asarray(b)))
    halo = Image.new("RGBA", (BS, BS), (246, 240, 250, 0))
    halo.putalpha(union.filter(ImageFilter.MaxFilter(9)))
    cv = rgba()
    cv.alpha_composite(blur_rgba(halo, 9))
    cv.alpha_composite(blur_rgba(lay_blob, 9))
    cv.alpha_composite(blur_rgba(lay_letters, 1.7))
    return cv


# ---------------------------------------------------------------------------------------------------------
# 10. "patriotic" in the reference's stacked multicolour letters: a heavy grotesque stretched ~2x wide, on a
#     3-column grid with edge letters cropped by the frame, thin darker outline. Reads pa / tri / ot / ic.
def big_letter(ch, col, sy=0.502, sx=1.034):
    F = font(F_ARIALBLACK, 400)
    asc, _ = F.getmetrics()
    m = Image.new("L", (900, 800), 0)
    ImageDraw.Draw(m).text((100, 100), ch, font=F, fill=255)
    base = 100 + asc
    bb = m.getbbox()
    m = m.crop((bb[0], 0, bb[2], 800))
    m = m.resize((round(m.width * sx), round(800 * sy)), Image.LANCZOS)
    edge = m.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    dark = tuple(int(c * 0.72) for c in col)
    e = Image.new("RGBA", m.size, dark + (0,))
    e.putalpha(edge)
    out.alpha_composite(e)
    f = Image.new("RGBA", m.size, col + (0,))
    f.putalpha(m.filter(ImageFilter.MinFilter(3)))
    out.alpha_composite(f)
    return out, round(base * sy)


def s10_patriotic():
    cv = rgba()
    # (letter, colour, column, baseline in band coords). Columns: 1 = right edge at x 222, 2 = centred on
    # x 360, 3 = left edge at x 500 (the reference's grid); baselines from the reference rows.
    rows = [
        [("p", (235, 236, 170), 1), ("a", (169, 79, 114), 3)],
        [("t", (230, 138, 66), 1), ("r", (140, 205, 186), 2), ("i", (144, 150, 55), 3)],
        [("o", (225, 174, 35), 1), ("t", (132, 123, 118), 2)],
        [("i", (38, 92, 168), 1), ("c", (191, 178, 167), 2)],
    ]
    bases = [144, 318, 488, 660]
    for row, base in zip(rows, bases):
        for ch, col, c in row:
            im, by = big_letter(ch, col)
            x = {1: 222 - im.width, 2: 360 - im.width // 2, 3: 500}[c]
            cv.alpha_composite(im, (x, base - by)) if x >= 0 else cv.alpha_composite(im.crop((-x, 0, im.width, im.height)), (0, base - by))
    return soften(cv, 1.0)


# ---------------------------------------------------------------------------------------------------------
# 14. "CHOMP!" in the reference's whimsical hand lettering. As the reference turns its E into a long-snouted
#     creature, our C is drawn as a gator head with open jaws (teeth, tongue, bulging eyes).
OUTLINE = (112, 92, 168)


def wobble(mask, amp=3.0, scale=40.0, seed=0):
    """Hand-drawn wobble: displace a mask with smooth noise."""
    rng = np.random.default_rng(seed)
    h, w = mask.shape
    sh, sw = max(2, int(h / scale)), max(2, int(w / scale))
    dx = cv2.resize(rng.standard_normal((sh, sw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * amp
    dy = cv2.resize(rng.standard_normal((sh, sw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * amp
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return cv2.remap(mask, xx + dx, yy + dy, cv2.INTER_LINEAR)


def ink_layer(mask, fill, outline=OUTLINE, ow=8, glow=(250, 244, 226), gw=10):
    """mask: float 0..1 at 4x. Returns RGBA float array: glow, outline ring, fill."""
    m8 = (mask * 255).astype(np.uint8)
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    outer = cv2.dilate(m8, k(ow // 2)).astype(np.float32) / 255
    inner = cv2.erode(m8, k(ow // 2)).astype(np.float32) / 255
    if gw > 0:
        gl = cv2.GaussianBlur(cv2.dilate(m8, k(ow // 2 + gw)), (0, 0), gw / 2).astype(np.float32) / 255 * 0.55
    else:
        gl = np.zeros(mask.shape, np.float32)
    h, w = mask.shape
    out = np.zeros((h, w, 4), np.float32)

    def over(rgb, a):
        a = a[..., None]
        out[..., :3] = out[..., :3] * (1 - a) + np.array(rgb, np.float32) / 255 * a
        out[..., 3:] = out[..., 3:] * (1 - a) + a
    over(glow, gl)
    over(outline, outer)
    over(fill, inner)
    return out


def comp_float(dst, src, x, y):
    h, w = src.shape[:2]
    a = src[..., 3:]
    d = dst[y:y + h, x:x + w]
    d[..., :3] = d[..., :3] * (1 - a) + src[..., :3] * a
    d[..., 3:] = d[..., 3:] * (1 - a) + a


def glyph_mask4(ch, spec, cap4):
    m = np.asarray(text_mask(ch, spec, cap4)).astype(np.float32) / 255
    return np.pad(m, 30)


def heart(d, cx, cy, r, fill):
    d.ellipse((cx - r, cy - r, cx, cy), fill=fill)
    d.ellipse((cx, cy - r, cx + r, cy), fill=fill)
    d.polygon([(cx - r * 0.97, cy - r * 0.35), (cx + r * 0.97, cy - r * 0.35), (cx, cy + r * 1.05)], fill=fill)


def gator_c4():
    """The C drawn as an open-jawed gator head facing right (4x scale). Returns RGBA float array."""
    Wc, Hc = 560, 640
    m = Image.new("L", (Wc, Hc), 0)
    d = ImageDraw.Draw(m)
    d.pieslice((30, 120, 330, 600), 90, 270, fill=255)                     # back of the head
    d.polygon([(180, 120), (420, 92), (520, 120), (528, 168), (470, 205), (300, 232), (180, 260)], fill=255)  # upper jaw
    d.ellipse((470, 80, 540, 150), fill=255)                              # nostril bump
    d.polygon([(180, 460), (300, 470), (440, 500), (470, 540), (430, 590), (180, 600)], fill=255)          # lower jaw
    d.ellipse((150, 250, 260, 470), fill=0)                               # throat (keeps it a C)
    mask = wobble(np.asarray(m).astype(np.float32) / 255, 4, 60, seed=3)
    out = np.zeros((Hc, Wc, 4), np.float32)
    # tongue and teeth sit behind the outline of the jaws
    t = Image.new("L", (Wc, Hc), 0)
    ImageDraw.Draw(t).rounded_rectangle((200, 330, 470, 392), radius=30, fill=255)
    comp_float(out, ink_layer(wobble(np.asarray(t).astype(np.float32) / 255, 3, 50, 5), (240, 112, 192), ow=7, gw=0), 0, 0)
    teeth = Image.new("L", (Wc, Hc), 0)
    td = ImageDraw.Draw(teeth)
    for x in range(250, 480, 52):
        y_up = 228 - (x - 250) * 0.12
        td.polygon([(x, y_up - 8), (x + 46, y_up - 12), (x + 23, y_up + 52)], fill=255)
    for x in range(236, 450, 52):
        y_lo = 470 + (x - 240) * 0.13
        td.polygon([(x, y_lo + 10), (x + 46, y_lo + 12), (x + 23, y_lo - 46)], fill=255)
    comp_float(out, ink_layer(np.asarray(teeth).astype(np.float32) / 255, (224, 240, 150), ow=6, gw=0), 0, 0)
    comp_float(out, ink_layer(mask, (250, 178, 150)), 0, 0)
    # bulging eyes on top of the head, ringed like the reference creature's
    e = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    ed = ImageDraw.Draw(e)
    for cx, cy, r in [(160, 84, 80), (300, 66, 70)]:
        ed.ellipse((cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7), fill=OUTLINE + (255,))
        ed.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(196, 150, 226, 255))
        ed.ellipse((cx - r * 0.72, cy - r * 0.6, cx + r * 0.72, cy + r * 0.84), fill=(244, 232, 120, 255))
        ed.ellipse((cx - r * 0.45, cy - r * 0.3, cx + r * 0.45, cy + r * 0.6), fill=(150, 220, 130, 255))
        ed.ellipse((cx - r * 0.22, cy - r * 0.05, cx + r * 0.22, cy + r * 0.4), fill=(70, 46, 110, 255))
    ea = np.asarray(e).astype(np.float32) / 255
    comp_float(out, ea, 0, 0)
    return out


def s14_chomp():
    S = 4
    cap4 = 140 * S
    big = np.zeros((900, 5200, 4), np.float32)
    x = 60
    base = 820
    g = gator_c4()
    comp_float(big, g, x, base - g.shape[0] + 10)
    x += g.shape[1] - 90
    letters = [  # char, fill, cap height (4x), rotation
        ("H", (246, 236, 150), cap4, 2),
        ("O", (104, 92, 214), int(cap4 * 0.55), -3),
        ("M", (196, 150, 222), int(cap4 * 1.02), 1),
        ("P", (250, 178, 150), int(cap4 * 0.9), -2),
        ("!", (246, 132, 188), int(cap4 * 0.98), -12),
    ]
    for k, (ch, fill, ch4, rot) in enumerate(letters):
        gm = glyph_mask4(ch, F_WHIMSY, ch4)
        gm = cv2.resize(gm, (int(gm.shape[1] * 0.85), int(gm.shape[0] * 1.2)), interpolation=cv2.INTER_AREA)  # taller, like the ref
        gm = cv2.dilate(gm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))   # the reference's strokes are heavier
        if rot:
            gm = np.asarray(Image.fromarray((gm * 255).astype(np.uint8)).rotate(rot, Image.BICUBIC, expand=True)).astype(np.float32) / 255
        gm = wobble(gm, 3, 50, seed=10 + k)
        lay = ink_layer(gm, fill)
        y0 = base - lay.shape[0] + 30
        comp_float(big, lay, x, y0)
        if ch in ("O", "M", "!"):
            hl = Image.new("RGBA", (lay.shape[1], lay.shape[0]), (0, 0, 0, 0))
            hd = ImageDraw.Draw(hl)
            hx, hy = lay.shape[1] / 2, lay.shape[0] * (0.56 if ch == "O" else 0.5 if ch == "M" else 0.86)
            heart(hd, hx, hy, 46 if ch != "M" else 44, (246, 120, 172, 255))
            comp_float(big, np.asarray(hl).astype(np.float32) / 255, x, y0)
        x += lay.shape[1] - 110
    word = Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8), "RGBA")
    word = word.crop(word.getbbox())
    # reference word: x 160-561, y 412-567 (155 tall), centred on x 360
    s = min(160 / word.height, 470 / word.width)
    word = word.resize((round(word.width * s), round(word.height * s)), Image.LANCZOS)
    out = rgba()
    out.alpha_composite(word, (360 - word.width // 2, 569 - BAND_Y - word.height))
    return soften(out, 0.6)


# ---------------------------------------------------------------------------------------------------------
# 5. Framed figure card, white line art on the cyan (the reference is an inverted encyclopedia thumbnail of a
#    looping attractor). Ours: real looping hurricane tracks over the Florida coastline (NOAA HURDAT2 best
#    tracks, Natural Earth coastline; both public domain), with a short caption.
STORMS = [("EASY", "1950"), ("ELENA", "1985"), ("JEANNE", "2004"), ("GORDON", "1994"), ("KATE", "1985")]


def hurdat_tracks():
    tracks, cur = {}, None
    for line in open(f"{ASSETS}/hurdat2.txt"):
        p = [x.strip() for x in line.split(",")]
        if len(p[0]) == 8 and p[0].startswith("AL") and p[0][2:].isdigit():
            cur = (p[1], p[0][4:])
            tracks[cur] = []
        elif cur and len(p) > 6:
            lat = float(p[4][:-1]) * (1 if p[4][-1] == "N" else -1)
            lon = float(p[5][:-1]) * (-1 if p[5][-1] == "W" else 1)
            tracks[cur].append((lon, lat))
    return tracks


def catmull(pts, n=8):
    pts = np.asarray(pts, np.float64)
    if len(pts) < 3:
        return pts
    P = np.vstack([pts[0], pts, pts[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1])
    return np.array(out)


def coast_lines(bounds):
    lon0, lon1, lat0, lat1 = bounds
    segs = []
    for fn in ("ne_50m_coastline.geojson", "ne_50m_states_lines.geojson"):
        gj = json.load(open(f"{ASSETS}/{fn}"))
        for ft in gj["features"]:
            g = ft["geometry"]
            if fn.startswith("ne_50m_states") and ft["properties"].get("adm0_a3") != "USA":
                continue
            lines = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
            for ln in lines:
                a = np.array(ln)
                if ((a[:, 0] > lon0 - 2) & (a[:, 0] < lon1 + 2) & (a[:, 1] > lat0 - 2) & (a[:, 1] < lat1 + 2)).any():
                    segs.append(a)
    return segs


def s05_card():
    S = 3                                              # draw at 3x, then downsample
    cv = Image.new("RGBA", (BS * S, BS * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    white = (255, 255, 255, 255)
    # frames measured on the reference (band coords)
    d.rectangle((82 * S, 100 * S, 649 * S, 604 * S), outline=white, width=2 * S)
    ix0, iy0, ix1, iy1 = 90, 110, 639, 450
    d.rectangle((ix0 * S, iy0 * S, ix1 * S, iy1 * S), outline=white, width=2 * S)
    bounds = (-89.0, -68.0, 22.4, 33.8)
    lon0, lon1, lat0, lat1 = bounds
    k = math.cos(math.radians(28))

    def proj(lon, lat):
        u = (lon - lon0) * k / ((lon1 - lon0) * k)
        v = (lat1 - lat) / (lat1 - lat0)
        return ((ix0 + 6 + u * (ix1 - ix0 - 12)) * S, (iy0 + 6 + v * (iy1 - iy0 - 12)) * S)

    clip = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(clip)
    for seg in coast_lines(bounds):
        cd.line([proj(*p) for p in seg], fill=(255, 255, 255, 250), width=int(2.8 * S))
    tr = hurdat_tracks()
    for i, key in enumerate(STORMS):
        pts = [p for p in tr[key] if lon0 - 3 < p[0] < lon1 + 3 and lat0 - 3 < p[1] < lat1 + 3]
        sm = catmull(pts, 10)
        xy = [proj(*p) for p in sm]
        cd.line(xy, fill=white, width=int(3.6 * S), joint="curve")
        # a fainter strand beside each track, like the reference's doubled orbit lines
        cd.line([(x + 2.2 * S, y + 1.4 * S) for x, y in xy], fill=(255, 255, 255, 120), width=int(1.0 * S))
    m = Image.new("L", cv.size, 0)
    ImageDraw.Draw(m).rectangle(((ix0 + 3) * S, (iy0 + 3) * S, (ix1 - 3) * S, (iy1 - 3) * S), fill=255)
    cv.paste(clip, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(clip)[..., 3])))
    # enlarge icon, bottom right under the figure (as on the reference)
    d.rectangle((604 * S, 466 * S, 618 * S, 476 * S), outline=white, width=int(1.5 * S))
    d.rectangle((612 * S, 461 * S, 627 * S, 471 * S), outline=white, width=int(1.5 * S))
    # caption, encyclopedia style: sans text with italic serif maths
    sans = font(F_ARIAL, 25 * S)
    ital = font(F_TIMES_I, 29 * S)
    rom = font(F_TIMES, 29 * S)
    sub = font(F_TIMES, 19 * S)
    lines = [
        [("Every storm, every Tuesday, we", sans, 0)],          # UFCR copy (no reference words)
        [("still meet. Gainesville at ", sans, 0), ("\u03c6", ital, 0), ("0", sub, 6), (" = 29.65", rom, 0)],
        [("and ", sans, 0), ("\u03bb", ital, 0), ("0", sub, 6), (" = \u221282.32.", rom, 0)],
    ]
    bases = [486, 532, 578]
    txt_layer = Image.new("L", cv.size, 0)
    td = ImageDraw.Draw(txt_layer)
    for parts, base in zip(lines, bases):
        x = 98 * S
        for txt, F, drop in parts:
            asc = F.getmetrics()[0]
            td.text((x, (base + drop) * S - asc), txt, font=F, fill=255)
            x += F.getlength(txt) + (2 * S if drop else 0)
    txt_layer = txt_layer.filter(ImageFilter.MaxFilter(3))          # the reference caption is heavier
    wl = Image.new("RGBA", cv.size, white)
    wl.putalpha(txt_layer)
    cv.alpha_composite(wl)
    out = cv.resize((BS, BS), Image.LANCZOS)
    return soften(out, 0.5)


# ---------------------------------------------------------------------------------------------------------
# 3. A row of real UFCR members (fresh raw tabling clips from the UFCR social library, cut out with a person
#    matte, five consecutive frames so they move), in the reference's pale-cyan holographic treatment:
#    iridescent horizontal scan stripes and vertical streaks dripping from the bottom of the row.
MEM = f"{ASSETS}/cut/mem"
MEMBER_FIGS = {   # name: keep-box (x0, y0, x1, y1) and exclude-boxes, source pixels (drops tablecloth, signs, flags)
    "lawnA": ((150, 520, 600, 1560), [(420, 0, 700, 630), (380, 1250, 700, 1600)]),
    "lawnB": ((0, 620, 560, 1350), [(295, 740, 380, 835)]),
    "lawnA2": ((60, 380, 560, 1040), [(450, 380, 600, 700)]),
    "febC": ((180, 560, 470, 1100), []),
    "febD": ((400, 0, 712, 760), []),
}
# background caught by the person matte, dropped by colour inside a box (source pixels of the held frame):
# (x0, y0, x1, y1, "lum", max luminance kept) or (..., "red", max R - G kept). febD (frame 2 held): the lit
# trees right of his collar and shoulder (his coat is near black) and the red tent stripe behind his neck.
MEMBER_DROP = {
    "febD": [(586, 176, 760, 430, "lum", 75), (606, 90, 760, 176, "lum", 75), (440, 120, 500, 215, "red", 90),
             (440, 100, 476, 220, "lum", 140)],
}
# row layout: (figure, centre x, head top y, height to the cut, mirror, frame offset); band coords
MEMBER_ROW = [
    ("febC", 84, 218, 280, False, 0),
    ("lawnA", 168, 204, 320, False, 0),
    ("lawnB", 258, 226, 262, False, 0),
    ("febD", 348, 212, 236, False, 0),
    ("lawnA2", 438, 214, 266, True, 2),
    ("lawnB", 540, 222, 264, True, 3),
    ("febC", 634, 212, 286, True, 1),
]


MEMBER_FRAMES = {"febC": [1, 1, 2, 2, 4],     # febC frames 0 and 3 pick up the poll board; hold the clean ones
                 "febD": [2, 2, 2, 2, 2]}     # febD: the camera shakes and the matte grabs trees; hold frame 2


def member_cut(name, k):
    k = MEMBER_FRAMES.get(name, list(range(5)))[k]
    im = Image.open(f"{MEM}/{name}_{k}.png").convert("RGBA")
    a = np.asarray(im).copy()
    (x0, y0, x1, y1), excl = MEMBER_FIGS[name]
    keep = np.zeros(a.shape[:2], bool)
    keep[y0:y1, x0:x1] = True
    for ex0, ey0, ex1, ey1 in excl:
        keep[ey0:ey1, ex0:ex1] = False
    lum = a[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    red = a[..., 0].astype(np.float32) - a[..., 1]
    for dx0, dy0, dx1, dy1, kind, thr in MEMBER_DROP.get(name, []):
        sub = keep[dy0:dy1, dx0:dx1]
        sub &= (lum if kind == "lum" else red)[dy0:dy1, dx0:dx1] <= thr
    m = ((a[..., 3] > 40) & keep).astype(np.uint8)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    mo = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)          # detach thin bits (flag corners, sign edges)
    n, lab, st, _ = cv2.connectedComponentsWithStats(mo)
    if n > 1:
        big = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
        big = cv2.dilate(big, ker) & m
        a[..., 3] = np.where(big > 0, a[..., 3], 0)
    else:
        a[..., 3] = 0
    out = Image.fromarray(a)
    return out.crop(out.getbbox())


def holo(im, seed=0):
    """Pale cyan holographic look: luminance to a blue-cyan-white ramp, a per-figure iridescent tint, wavy
    horizontal scan stripes (the reference figures alternate pink, lilac, cyan and cream)."""
    a = np.asarray(im).astype(np.float32) / 255
    L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    al = a[..., 3]
    sel = al > 0.5
    lo, hi = (np.percentile(L[sel], 5), np.percentile(L[sel], 95)) if sel.any() else (0, 1)
    L = np.clip((L - lo) / max(hi - lo, 1e-3), 0, 1) ** 0.75
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ramp = np.array([[84, 182, 238], [170, 230, 250], [252, 254, 255]], np.float32) / 255
    t = L[..., None]
    base = np.where(t < 0.5, ramp[0] + (ramp[1] - ramp[0]) * (t / 0.5), ramp[1] + (ramp[2] - ramp[1]) * ((t - 0.5) / 0.5))
    tints = np.array([[246, 168, 226], [204, 188, 252], [158, 236, 252], [246, 244, 200]], np.float32) / 255
    tint = tints[seed % 4]
    sweep = (np.sin((yy / h * 1.6 + xx / w * 0.5 + seed * 0.3) * 2 * np.pi) * 0.5 + 0.5)[..., None]
    col = base * (0.66 - 0.12 * sweep) + tint * (0.34 + 0.12 * sweep)
    wav = np.sin((yy + 2.0 * np.sin(xx / 9.0 + seed)) * 2 * np.pi / 5.0)[..., None]
    col = np.clip(col * (1 + 0.16 * wav) + 0.03, 0, 1)
    return Image.fromarray((np.dstack([col, al * 0.9]) * 255).astype(np.uint8), "RGBA")


def drip(canvas, y_from, y_to, seed=0):
    """Vertical streaks below the row: each column smears the colour at its own lowest opaque pixel downward,
    broken into separate lines, fading out by y_to (the reference's dripping scan lines)."""
    a = np.asarray(canvas).astype(np.float32) / 255
    rng = np.random.default_rng(seed)
    on = rng.random(a.shape[1]) < 0.6
    for x in np.where(on)[0]:
        col = a[:y_from, x, 3]
        ys = np.where(col > 0.3)[0]
        if len(ys) == 0 or ys[-1] < y_from - 120:
            continue
        y0 = ys[-1]
        L = int(rng.integers(int((y_to - y0) * 0.4), max(y_to - y0, 2)))
        src = a[y0, x].copy()
        fade = np.linspace(0.85, 0.0, L)
        dst = a[y0:y0 + L, x]
        sa = (src[3] * fade)[:, None]
        ao = sa + dst[:, 3:4] * (1 - sa)
        dst[:, :3] = (src[:3] * sa + dst[:, :3] * dst[:, 3:4] * (1 - sa)) / np.maximum(ao, 1e-4)
        dst[:, 3:4] = ao
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGBA")


def s03_members():
    frames = []
    for k in range(5):
        cv = rgba()
        for i, (name, cx, top, hh, mirror, off) in enumerate(MEMBER_ROW):
            im = member_cut(name, (k + off) % 5)
            if mirror:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            s = hh / im.height
            im = im.resize((max(1, round(im.width * s)), hh), Image.LANCZOS)
            im = holo(im, seed=i)
            cv.alpha_composite(im, (cx - im.width // 2, top))
        cut_y = 462                                    # row bottom; below it the reference drips to ~y 540
        arr = np.asarray(cv).copy()
        arr[cut_y:, :, 3] = 0
        cv = drip(Image.fromarray(arr), cut_y, 544, seed=7)
        frames.append(soften(cv, 1.2))
    return frames


# ---------------------------------------------------------------------------------------------------------
# 9. Hibiscus: a real yellow hibiscus photo cut out (Commons, CC0), in the reference flower's box.
CUT = f"{ASSETS}/cut"


def s09_hibiscus():
    cv = rgba()
    im = Image.open(f"{CUT}/hibiscus.png").convert("RGBA").rotate(-8, Image.BICUBIC, expand=True)
    place(cv, im, band_box(170, 544, 531, 871))
    return soften(cv, 0.7)


# 11. Gator figurine: a roadside gator statue (John Margolies Roadside America archive, Library of Congress,
#     no known restrictions), cut out, standing in the figurine's box, with the reference's yellow sparkle.
def sparkle(d, cx, cy, r, col, w=3):
    for ang in (0, 90, 45, 135):
        rr = r if ang in (0, 90) else r * 0.55
        dx, dy = math.cos(math.radians(ang)) * rr, math.sin(math.radians(ang)) * rr
        d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=col, width=w)


def s11_figurine():
    cv = rgba()
    im = Image.open(f"{CUT}/gator_statue.png").convert("RGBA")
    im2, (x, y) = fit_into(im, band_box(224, 412, 513, 821))
    # the source photo's spotlight on a pole sits right behind the statue's head: erase it (im2 pixels)
    m = Image.new("L", im2.size, 255)
    ImageDraw.Draw(m).polygon([(90, 46), (119, 46), (117, 72), (106, 82), (90, 92)], fill=0)
    im2.putalpha(Image.fromarray(np.minimum(np.asarray(im2)[..., 3], np.asarray(m))))
    cv.alpha_composite(im2, (x, band_box(0, 821, 0, 821)[1] - im2.height))
    d = ImageDraw.Draw(cv)
    # sparkle on the statue's eye (the reference has a yellow-green twinkle on the figurine's eye)
    ex, ey = x + int(im2.width * 0.587) - 9, band_box(0, 821, 0, 821)[1] - im2.height + int(im2.height * 0.168) - 9
    sparkle(d, ex, ey, 30, (226, 238, 92, 235), 3)
    return soften(cv, 0.8)


# 6. Ocala horses collage: two exercise riders on thoroughbreds at an Ocala training track (a real frame from
#    the Ocala stud footage on disk), cut out and turned into the reference's pop-art print: posterised flat
#    colours, halftone dots, dark contour lines; cropped flat at the left and bottom like the reference card.
POP = np.array([[70, 22, 34], [124, 46, 140], [222, 40, 132], [244, 120, 40], [250, 206, 58], [252, 236, 170]],
               np.float32)


def pop_art(im, levels=POP, dot=7):
    a = np.asarray(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    L = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])
    sel = al > 60
    qs = np.percentile(L[sel], np.linspace(0, 100, len(levels) + 1)[1:-1])
    idx = np.searchsorted(qs, L)
    # hue nudges: reddish source areas (bay coats) lean orange/magenta, bluish areas (jeans, sky) lean purple/cyan
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    warm = (r > b + 25)
    cool = (b > r + 10)
    out = levels[np.clip(idx, 0, len(levels) - 1)].copy()
    out[warm & (idx == 1)] = [178, 64, 38]
    out[warm & (idx == 2)] = [234, 96, 40]
    out[cool & (idx <= 2)] = [96, 70, 190]
    out[cool & (idx == 3)] = [196, 120, 222]
    out[cool & (idx >= 4)] = [246, 170, 206]
    # halftone: dark dots on the mid tones
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w]
    cx = (xx % dot) - dot / 2 + 0.5
    cy = (yy % dot) - dot / 2 + 0.5
    rr = np.sqrt(cx ** 2 + cy ** 2)
    tone = 1 - (L / 255.0)
    dots = (rr < tone * dot * 0.55) & (idx >= 1) & (idx <= 4)
    out[dots] = out[dots] * 0.55
    edges = cv2.Canny(cv2.GaussianBlur(L.astype(np.uint8), (5, 5), 0), 40, 110) > 0
    edges = cv2.dilate(edges.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
    out[edges] = [60, 22, 30]
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), al]).astype(np.uint8), "RGBA")


def s06_horses():
    cv = rgba()
    im = Image.open(f"{CUT}/ocala_horses.png").convert("RGBA")
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] > 90, 255, 0).astype(np.uint8)      # solid print edges
    im = Image.fromarray(a)
    im = im.crop(im.getbbox())
    s = 0.82
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im = pop_art(im)
    # reference card: flat left edge at x 48, flat bottom at y 935 (band 655), top of the riders ~y 604 (band 324)
    x, y = 28, 320
    cv.alpha_composite(im, (x, y))
    arr = np.asarray(cv).copy()
    arr[:, :48, 3] = 0
    arr[656:, :, 3] = 0
    return soften(Image.fromarray(arr), 0.7)


# 12. Grid of tiny alligators (3 x 6, rows 4-6 repeat rows 1-3 as the reference's horses do): real alligators
#     cut out of public-domain NARA / USFWS photos and three frames of Everglades footage, all facing right,
#     muted to the reference's grey-blue.
def tiny(im, h=58, flip=True, rot=0, keep_top=1.0):
    if keep_top < 1.0:                                           # g8: drop the rock under the juvenile
        im = im.crop((0, 0, im.width, int(im.height * keep_top)))
    a = np.asarray(im).copy()
    m = (a[..., 3] > 170).astype(np.uint8)                     # drop ghosted water and grass
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
    if n > 1:
        m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    a[..., 3] = np.where(cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0, a[..., 3], 0)
    im = Image.fromarray(a)
    im = im.crop(im.getbbox())
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    w = min(104, round(im.width * h / im.height))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    L = a[..., :3].mean(-1, keepdims=True)
    grey = np.array([132, 146, 168], np.float32) * (0.45 + L / 255 * 0.9)
    a[..., :3] = np.clip(a[..., :3] * 0.35 + grey * 0.65, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def s12_gators():
    cv = rgba()
    rows = [
        [tiny(Image.open(f"{CUT}/gator_g1.png"), 40, rot=r) for r in (8, 2, -5)],
        [tiny(Image.open(f"{CUT}/gator_g8.png"), 44, rot=r, keep_top=0.5) for r in (4, -2, 0)],
        [tiny(Image.open(f"{CUT}/gator_g5.png"), 50, rot=r) for r in (0, 4, -4)],
    ]
    xs = [254, 362, 470]                       # column centres (full frame), reference horse grid
    ys = [452, 527, 600, 673, 748, 822]        # row centres
    for r, yc in enumerate(ys):
        for c, xc in enumerate(xs):
            im = rows[r % 3][c]
            cv.alpha_composite(im, (xc - im.width // 2, yc - BAND_Y - im.height // 2))
    return soften(cv, 0.5)


# 16. Vintage alligator illustration in the tiger's place and pose (facing right, jaws open, tail curled up at
#     the left): the "Pike-nosed Cayman, C. lucius" (the American alligator) engraving from Griffith's 1827
#     edition of Cuvier's Animal Kingdom (public domain), cut out from its scenery and hand-tinted.
ALLI_POLY = [(8, 5), (40, 0), (75, 5), (78, 20), (55, 25), (35, 40), (30, 70), (60, 95), (110, 88), (150, 100),
             (180, 140), (200, 200), (220, 250), (250, 290), (290, 310), (330, 312), (400, 305), (470, 308),
             (560, 315), (620, 330), (650, 325), (690, 300), (740, 285), (800, 268), (835, 252), (842, 262),
             (820, 290), (780, 330), (765, 360), (800, 375), (858, 395), (860, 410), (820, 413), (760, 410),
             (715, 415), (700, 425), (680, 420), (640, 428), (620, 445), (600, 470), (590, 520), (600, 545),
             (615, 552), (610, 565), (570, 565), (550, 550), (545, 520), (560, 470), (530, 450), (450, 445),
             (380, 440), (300, 440), (262, 445), (245, 470), (240, 500), (255, 515), (245, 525), (195, 525),
             (172, 510), (175, 480), (190, 440), (200, 410), (175, 390), (160, 360), (150, 320), (130, 250),
             (110, 190), (85, 140), (60, 120), (25, 110), (5, 80), (0, 40)]   # contour guide, 1043 px preview units
MOUTH_POLY = [(745, 345), (790, 318), (842, 262), (850, 275), (800, 330), (770, 368), (860, 395), (858, 412),
              (770, 405), (735, 380)]


def alligator_cut():
    cut = Image.open(f"{CUT}/alligator_1827.png").convert("RGBA")     # isnet cut of the engraving (with scenery)
    ca = np.asarray(cut).astype(np.float32)
    lum = 0.299 * ca[..., 0] + 0.587 * ca[..., 1] + 0.114 * ca[..., 2]
    g = np.where(ca[..., 3] > 20, lum, 235.0)
    crop = cut
    k = cut.width / 1043.0
    poly = Image.new("L", crop.size, 0)
    ImageDraw.Draw(poly).polygon([(x * k, y * k) for x, y in ALLI_POLY], fill=255)
    dark = cv2.GaussianBlur(255 - g, (0, 0), 5)
    m = ((dark > 60) & (np.asarray(poly) > 0)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = np.zeros_like(m)
    cv2.drawContours(m, cnts, -1, 1, -1)                          # fill holes
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    # hand tint: ink lines stay dark, paper takes olive-green on the back fading to ochre on the belly,
    # pink inside the jaws (the tiger's watercolour is warm; ours keeps the alligator's own colours)
    h, w = g.shape
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32) / h
    back = np.array([150, 178, 86], np.float32)
    belly = np.array([238, 212, 122], np.float32)
    tint = back + (belly - back) * np.clip((yy - 0.45) / 0.35, 0, 1)[..., None]
    mouth = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mouth).polygon([(x * k, y * k) for x, y in MOUTH_POLY], fill=255)
    mo = cv2.GaussianBlur(np.asarray(mouth).astype(np.float32) / 255, (0, 0), 6)[..., None]
    tint = tint * (1 - mo) + np.array([226, 120, 128], np.float32) * mo
    ink = (np.clip(g / 235.0, 0, 1) ** 0.55)[..., None]
    rgb = tint * (0.22 + 0.78 * ink)
    rgb = rgb * 0.92 + np.array([40, 30, 20], np.float32) * 0.08 * (1 - ink)
    out = np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def s16_alligator():
    cv = rgba()
    im = alligator_cut()
    place(cv, im, band_box(38, 400, 662, 866))
    # the reference sticker carries a stray khaki fleck up and left of the tail (band x 38-50, y 168-214);
    # our tail curl sits there, so the fleck moves 26 px left to stay clear of it
    fleck = [(38, 169), (50, 168), (49, 190), (46, 206), (41, 214), (38, 206), (41, 188), (38, 180)]
    ImageDraw.Draw(cv).polygon([(x - 26, y) for x, y in fleck], fill=(128, 123, 98, 255))
    return soften(cv, 0.7)


# 8. Orange-blossom doodle: the reference's green crayon doodle (dark green blobs, pale yellow-green glow lines,
#    yellow accents). Traced from a real orange-blossom painting (M. E. Eaton, National Geographic 1917, public
#    domain): ink-dark areas become green blobs, edges become glow lines, the blossom centres turn yellow.
def s08_blossom():
    src = Image.open(f"{ROOT}/work/cand/ob_ngm.jpg").convert("RGB")
    src = src.crop((110, 0, 500, 430))                   # the blossom cluster and upper leaves
    S = 330 / src.height
    src = src.resize((round(src.width * S * 1.6), round(330 * 1.6)), Image.LANCZOS)   # work at 1.6x
    a = np.asarray(src).astype(np.float32)
    L = a.mean(-1)
    hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    h, w = L.shape
    dark = cv2.GaussianBlur((L < 112).astype(np.float32), (0, 0), 1.6) > 0.4
    blobs = dark                                          # only the deep shadows and veins become green blobs
    yel = (hsv[..., 0] > 8) & (hsv[..., 0] < 32) & (hsv[..., 1] > 90) & (L > 90)
    yel = cv2.morphologyEx(yel.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    e = cv2.Canny(cv2.GaussianBlur(L.astype(np.uint8), (5, 5), 0), 18, 60)
    e = cv2.dilate(e, np.ones((3, 3), np.uint8)) > 0
    out = np.zeros((h, w, 4), np.float32)

    def over(mask, rgb, alpha):
        m = mask.astype(np.float32)[..., None] * alpha
        out[..., :3] = out[..., :3] * (1 - m) + np.array(rgb, np.float32) / 255 * m
        out[..., 3:] = out[..., 3:] * (1 - m) + m
    glow = cv2.GaussianBlur(e.astype(np.float32), (0, 0), 3.0)
    over(np.clip(glow * 1.6, 0, 1), (226, 246, 170), 0.55)
    over(e, (210, 242, 140), 0.92)
    over(wobble(blobs.astype(np.float32), 1.5, 30, 4) > 0.5, (64, 158, 42), 0.95)
    over(cv2.dilate(yel.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, (238, 226, 66), 1.0)
    fy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
    fx = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    rng = np.random.default_rng(8)                                      # no straight crop edges: a wide,
    nz = cv2.resize(rng.random((h // 40 + 2, w // 40 + 2)).astype(np.float32), (w, h),  # ragged fade
                    interpolation=cv2.INTER_CUBIC)
    out[..., 3] *= np.clip((np.minimum(fx, fy) - 20 + (nz - 0.5) * 60) / 60.0, 0, 1)
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")
    cv = rgba()
    place(cv, im, band_box(94, 616, 367, 913))
    return soften(cv, 0.8)


# 15. Cartoon flamingos in the reference's loose doodle style (black wobbly contour, offset yellow and pink fills,
#     lashed eyes, a tiny hand signature re-lettered "UF"). Drawn here as generic cartoon flamingos: tracing the
#     Audubon and Catesby plates gave muddy silhouettes, so these are simple hand-style shapes (no mascot art).
def bezier(pts, n=40):
    pts = np.asarray(pts, np.float64)
    out = []
    for t in np.linspace(0, 1, n):
        p = pts.copy()
        while len(p) > 1:
            p = p[:-1] * (1 - t) + p[1:] * t
        out.append(p[0])
    return np.array(out)


def cartoon_flamingo(pose, seed, fill1, fill2):
    """pose: dict with neck control points, head, beak direction, legs (lists of polylines). 3x scale canvas."""
    W3, H3 = 720, 1000
    m = Image.new("L", (W3, H3), 0)
    d = ImageDraw.Draw(m)
    bx, by = pose["body"]
    body = [(bx + 160 * math.cos(t) * (1.0 + 0.25 * math.cos(t)), by + 95 * math.sin(t) - 40 * max(0, math.cos(t)) ** 3)
            for t in np.linspace(0, 2 * math.pi, 60)]
    d.polygon(body, fill=255)
    neck = bezier(pose["neck"], 60)
    tg = np.gradient(neck, axis=0)
    nrm = np.stack([-tg[:, 1], tg[:, 0]], 1) / np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-6)
    hw = np.linspace(26, 17, len(neck))[:, None]
    d.polygon([tuple(p) for p in np.vstack([neck + nrm * hw, (neck - nrm * hw)[::-1]])], fill=255)
    hx, hy = pose["head"]
    d.ellipse((hx - 42, hy - 38, hx + 42, hy + 38), fill=255)
    bk = pose["beak"]
    d.polygon(bk, fill=255)
    mask = wobble(np.asarray(m).astype(np.float32) / 255, 5, 70, seed)
    mb = (mask > 0.5).astype(np.uint8)
    out = np.zeros((H3, W3, 4), np.float32)

    def over(mm, rgb, alpha=1.0, dx=0, dy=0):
        mm = np.roll(np.roll(mm.astype(np.float32), dy, 0), dx, 1)[..., None] * alpha
        out[..., :3] = out[..., :3] * (1 - mm) + np.array(rgb, np.float32) / 255 * mm
        out[..., 3:] = out[..., 3:] * (1 - mm) + mm
    rng = np.random.default_rng(seed)
    er = cv2.erode(mb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    blob = Image.new("L", (W3, H3), 0)
    ImageDraw.Draw(blob).ellipse((bx - 150, by - 70, bx + 120, by + 90), fill=255)
    over(er & (np.asarray(blob) > 0), fill1, 0.96, dx=int(rng.integers(8, 18)), dy=int(rng.integers(-12, 0)))
    nb = Image.new("L", (W3, H3), 0)
    for (x0, y0), (x1, y1) in zip(neck[5:30:], neck[6:31]):
        ImageDraw.Draw(nb).line((x0, y0, x1, y1), fill=255, width=22)
    over(er & (np.asarray(nb) > 0), fill2, 0.9, dx=-8, dy=6)
    line = np.zeros((H3, W3), np.uint8)
    cnts, _ = cv2.findContours(mb, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    for c in cnts:
        cv2.polylines(line, [cv2.approxPolyDP(c, 3, True)], True, 1, 10, cv2.LINE_AA)
    legs = np.zeros((H3, W3), np.uint8)
    for leg in pose["legs"]:
        pts = np.array(leg, np.int32)
        cv2.polylines(legs, [pts], False, 1, 10, cv2.LINE_AA)
        fx, fy = leg[-1]
        cv2.polylines(legs, [np.array([(fx - 30, fy + 4), (fx, fy), (fx + 34, fy + 6)], np.int32)], False, 1, 10, cv2.LINE_AA)
    over(line > 0, (34, 22, 34))
    over(wobble(legs.astype(np.float32), 4, 60, seed + 9) > 0.4, (34, 22, 34))
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")
    dd = ImageDraw.Draw(im)
    # beak tip and lashed eye
    tip = pose["beak"][2]
    dd.ellipse((tip[0] - 16, tip[1] - 16, tip[0] + 16, tip[1] + 16), fill=(34, 22, 34, 255))
    ex, ey = hx + pose.get("eye_dx", 6), hy - 6
    dd.ellipse((ex - 15, ey - 8, ex + 15, ey + 8), fill=(20, 16, 24, 255))
    for k in range(3):
        dd.line((ex - 10 + k * 10, ey - 6, ex - 14 + k * 13, ey - 22), fill=(20, 16, 24, 255), width=5)
    im = im.crop(im.getbbox())
    return im.resize((im.width * 9 // 20, im.height * 9 // 20), Image.LANCZOS)


FLAMINGO_POSES = [
    dict(body=(380, 470), neck=[(250, 430), (150, 330), (330, 230), (230, 120)], head=(250, 110),
         beak=[(215, 120), (170, 160), (150, 205), (185, 170), (235, 140)], eye_dx=12,
         legs=[[(400, 555), (405, 760), (400, 960)], [(430, 555), (520, 700), (420, 720)]]),
    dict(body=(360, 420), neck=[(240, 390), (120, 300), (130, 520), (230, 640)], head=(250, 660),
         beak=[(215, 680), (200, 730), (230, 780), (230, 735), (265, 690)], eye_dx=14,
         legs=[[(350, 505), (330, 720), (360, 960)], [(400, 505), (450, 720), (440, 960)]]),
    dict(body=(390, 500), neck=[(270, 460), (190, 360), (360, 250), (250, 150)], head=(265, 135),
         beak=[(232, 150), (185, 185), (168, 235), (205, 196), (252, 168)], eye_dx=10,
         legs=[[(390, 585), (330, 760), (370, 960)], [(430, 585), (500, 770), (470, 960)]]),
]


def s15_flamingos():
    cv = rgba()
    yel, pink = (250, 238, 90), (246, 160, 206)
    birds = [
        (cartoon_flamingo(FLAMINGO_POSES[0], 1, yel, pink), 70, 604, False),
        (cartoon_flamingo(FLAMINGO_POSES[1], 2, pink, yel), 236, 590, False),
        (cartoon_flamingo(FLAMINGO_POSES[2], 3, yel, pink), 400, 606, True),
    ]
    for im, x, bottom, mirror in birds:
        if mirror:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        cv.alpha_composite(im, (x, bottom - im.height))
    d = ImageDraw.Draw(cv)
    d.text((306, 552), "UF", font=font(F_HAND, 20), fill=(30, 22, 30, 255))   # re-lettered artist initials
    return soften(cv, 0.6)


# 13. Small pastel cartoon gators (generic, not UF mascot art) in the reference's line-drawing style: a sun with
#     a face, a scrawled caption ("IN THE SWAMP"), and two cartoon gators playing a DJ deck; pale fills, olive,
#     pink and navy lines.
def cartoon_base():
    S = 3
    cv = Image.new("RGBA", (BS * S, BS * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    olive, pinkl, navy, lilac = (84, 96, 70, 255), (214, 70, 150, 255), (22, 26, 84, 255), (150, 110, 180, 255)
    pale = (150, 222, 246, 255)
    P = lambda x, y: (x * S, (y - BAND_Y) * S)
    # sun with a face
    cx, cy, r = 258, 727, 26
    for k in range(16):
        ang = k * 2 * math.pi / 16 + 0.1
        L = 78 if k % 2 == 0 else 52
        x1, y1 = cx + math.cos(ang) * (r + 4), cy + math.sin(ang) * (r + 4)
        x2, y2 = cx + math.cos(ang) * L, cy + math.sin(ang) * L
        d.line([P(x1, y1), P(x2, y2)], fill=olive, width=2 * S)
    d.line([P(cx + 2, cy - 128), P(cx, cy - r - 4)], fill=olive, width=2 * S)
    d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)], fill=pale, outline=olive, width=2 * S)
    d.arc([P(cx - 14, cy - 8), P(cx - 4, cy)], 200, 340, fill=olive, width=2 * S)
    d.arc([P(cx + 4, cy - 8), P(cx + 14, cy)], 200, 340, fill=olive, width=2 * S)
    d.arc([P(cx - 10, cy + 2), P(cx + 10, cy + 14)], 20, 160, fill=olive, width=2 * S)
    # DJ deck
    dx0, dy0, dx1, dy1 = 106, 845, 408, 918
    d.polygon([P(dx0 + 18, dy0), P(dx1 - 18, dy0), P(dx1, dy1), P(dx0, dy1)], fill=pale, outline=lilac)
    d.line([P(dx0 + 18, dy0), P(dx1 - 18, dy0), P(dx1, dy1), P(dx0, dy1), P(dx0 + 18, dy0)], fill=lilac, width=2 * S)
    for tx in (190, 318):
        d.ellipse([P(tx - 52, 860), P(tx + 52, 910)], fill=(170, 230, 248, 255), outline=lilac, width=2 * S)
        d.ellipse([P(tx - 4, 882), P(tx + 4, 888)], fill=lilac)
    d.rectangle([P(250, 852), P(258, 912)], outline=lilac, width=S)
    return cv, d, S, P, (olive, pinkl, navy, lilac, pale)


def cartoon_gator(d, P, S, x, y, line, fill, face=1, dark_top=None):
    """Upright cartoon gator, head at (x, y) (full-frame coords), snout pointing in direction face (+1 right)."""
    w = 2 * S
    # body (a rounded bean) down to the deck
    d.rounded_rectangle([P(x - 34, y + 22), P(x + 30, y + 120)], radius=26 * S, fill=fill, outline=line, width=w)
    # head: rounded cranium plus long snout
    d.ellipse([P(x - 30, y - 22), P(x + 22, y + 26)], fill=fill, outline=line, width=w)
    sx = x + face * 16
    d.rounded_rectangle([P(min(sx, sx + face * 62), y - 4), P(max(sx, sx + face * 62), y + 20)], radius=10 * S,
                        fill=fill, outline=line, width=w)
    d.line([P(sx, y + 8), P(sx + face * 58, y + 8)], fill=line, width=w)          # mouth line
    for k in range(5):                                                             # teeth
        tx = sx + face * (8 + k * 10)
        d.polygon([P(tx, y + 8), P(tx + face * 5, y + 8), P(tx + face * 2.5, y + 14)], fill=(250, 250, 240, 255))
    d.ellipse([P(sx + face * 52 - 3, y - 1), P(sx + face * 52 + 3, y + 4)], fill=line)   # nostril
    # eye bumps
    for ex in (x - 12, x + 6):
        d.ellipse([P(ex - 9, y - 32), P(ex + 9, y - 14)], fill=fill if dark_top is None else dark_top, outline=line, width=w)
        d.arc([P(ex - 5, y - 26), P(ex + 5, y - 18)], 20, 160, fill=line, width=w)   # closed happy eyes
    # back ridges
    for k in range(4):
        by = y + 30 + k * 20
        bx = x - face * 34
        d.polygon([P(bx, by), P(bx - face * 10, by + 6), P(bx, by + 12)], fill=fill, outline=line)
    # arm reaching to the turntable
    d.line([P(x + face * 10, y + 50), P(x + face * 34, y + 92), P(x + face * 30, y + 106)], fill=line, width=w * 2)


def s13_cartoon():
    cv, d, S, P, (olive, pinkl, navy, lilac, pale) = cartoon_base()
    cartoon_gator(d, P, S, 178, 760, pinkl, (186, 236, 250, 255), face=1)
    cartoon_gator(d, P, S, 320, 768, navy, (162, 226, 248, 255), face=-1, dark_top=(40, 70, 140, 255))
    # redraw the deck front edge over the bodies so the gators stand behind it
    d.line([P(106, 918), P(408, 918)], fill=lilac, width=2 * S)
    F = font(F_HAND, 21 * S)
    for txt, (tx, ty) in (("IN THE", (322, 636)), ("SWAMP", (318, 660))):
        d.text(P(tx, ty), txt, font=F, fill=(118, 97, 106, 255))
    out = cv.resize((BS, BS), Image.LANCZOS)
    a = np.asarray(out).astype(np.float32) / 255
    a[..., :3] = np.clip(a[..., :3], 0, 1)
    out = Image.fromarray((a * 255).astype(np.uint8), "RGBA")
    return soften(out, 0.6)


# ---------------------------------------------------------------------------------------------------------
# 16b. Faint specks (frames 145-150): when the tiger pops off, the reference keeps a few faint grey marks
#      (compression residue, ~100 px at 10-15% contrast) flickering in the band at x 40-207, y 400-447 for six
#      frames. Not content, just a layer: carried over pixel for pixel from the reference, frame by frame.
SPECK_BOX = (30, 390, 220, 460)          # full-frame coords
SPECK_FRAMES = range(145, 151)
CLEAN_FRAME = 170                        # an empty band frame of the reference


def s16_specks():
    R = np.load(f"{WORK}/R.npy", mmap_mode="r")
    x0, y0, x1, y1 = SPECK_BOX
    base = np.asarray(R[CLEAN_FRAME, y0:y1, x0:x1]).astype(np.int16)
    frames = []
    for f in SPECK_FRAMES:
        cut = np.asarray(R[f, y0:y1, x0:x1]).astype(np.int16)
        d = np.abs(cut - base).sum(2)
        cv = np.zeros((BS, BS, 4), np.uint8)
        sub = cv[y0 - BAND_Y:y1 - BAND_Y, x0:x1]
        sub[..., :3] = cut.clip(0, 255).astype(np.uint8)
        sub[..., 3] = np.where(d > 6, 255, 0).astype(np.uint8)
        frames.append(Image.fromarray(cv, "RGBA"))
    return frames


# ---------------------------------------------------------------------------------------------------------
# 17. End: the reference's empty band gets the gator shield, popping in on the onset at frame 153, with
#     UFCR.ONLINE small below it (navy Archivo caps, a clear gap so nothing touches the shield).
F_ARCHIVO = f"{ASSETS}/fonts/Archivo-VF.ttf"
NAVY = (19, 32, 74, 255)
END_SHIELD_H, END_SHIELD_TOP = 380, 128      # band coords
END_URL, END_URL_CAP, END_URL_GAP = "UFCR.ONLINE", 30, 50


def tracked_text(txt, size, weight=800, width=100, tracking=0.0, fill=NAVY):
    f = ImageFont.truetype(F_ARCHIVO, size)
    f.set_variation_by_axes([weight, width])
    advs = [f.getlength(c) for c in txt]
    w = int(sum(advs) + tracking * (len(txt) - 1)) + 8
    im = Image.new("RGBA", (w, size * 2), (0, 0, 0, 0))
    d, x = ImageDraw.Draw(im), 4.0
    for c, a in zip(txt, advs):
        d.text((x, 0), c, font=f, fill=fill)
        x += a + tracking
    return im.crop(im.getbbox())


def s17_end():
    cv = rgba()
    sh = shield_img(END_SHIELD_H)
    cv.alpha_composite(sh, ((BS - sh.width) // 2, END_SHIELD_TOP))
    size = round(END_URL_CAP / 0.70)                     # Archivo cap height is ~0.70 em
    url = tracked_text(END_URL, size, tracking=size * 0.08)
    url = url.resize((round(url.width * END_URL_CAP / url.height), END_URL_CAP), Image.LANCZOS)
    cv.alpha_composite(url, ((BS - url.width) // 2, END_SHIELD_TOP + sh.height + END_URL_GAP))
    return soften(cv, 0.6)


# ---------------------------------------------------------------------------------------------------------
# Stages
W, H, FPS, N = 720, 1280, 30, 192
BUILDERS = {key: globals()[key] for key, _, _ in TIMELINE}


def stage_stickers(keys=None):
    for key in keys or BUILDERS:
        res = BUILDERS[key]()
        for p in [f"{STK}/{key}.png"] + [f"{STK}/{key}_{i:02d}.png" for i in range(40)]:
            if os.path.exists(p):
                os.remove(p)                       # a key may switch between single and sequence
        save_stk(key, res)
        print("sticker", key, len(res) if isinstance(res, list) else 1, flush=True)


def frame_plan():
    """frame -> (key, index into that sticker's sequence) or None for an empty band."""
    plan = [None] * N
    for key, (a, b), _ in TIMELINE:
        for f in range(a, b + 1):
            plan[f] = (key, f - a)
    return plan


def compose(f, plan, cache):
    fr = np.zeros((H, W, 3), np.uint8)
    band = Image.new("RGBA", (BS, BS), CYAN + (255,))
    if plan[f] is not None:
        key, i = plan[f]
        if key not in cache:
            cache[key] = load_stk(key)
        seq = cache[key]
        band.alpha_composite(seq[min(i, len(seq) - 1)])
    fr[BAND_Y:BAND_Y + BS] = np.asarray(band.convert("RGB"))
    return fr


def stage_render():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    plan, cache = frame_plan(), {}
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", REF, "-map", "0:v", "-map", "1:a", "-c:a", "copy",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-threads", "2", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(compose(f, plan, cache).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg failed")
    print("wrote", OUT)


def decode_band(path, frames):
    """Decode `path` and return {frame: band rgb} for the requested frame numbers (streamed, not all held)."""
    want, out = set(frames), {}
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    for f in range(N):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        if f in want:
            out[f] = np.frombuffer(buf, np.uint8).reshape(H, W, 3)[BAND_Y:BAND_Y + BS].copy()
    p.stdout.close()
    p.wait()
    return out


def stage_review(sc=0.4, per_row=3):
    R = np.load(f"{WORK}/R.npy", mmap_mode="r")
    rows = [(key, ours, ref, (ours[0] + ours[1]) // 2, (ref[0] + ref[1]) // 2) for key, ours, ref in TIMELINE]
    got = decode_band(OUT, [r[3] for r in rows])
    t = round(BS * sc)
    cell_w, cell_h, lab = 2 * t + 6, t + 26, 26
    sheet = Image.new("RGB", (per_row * cell_w + (per_row - 1) * 14, -(-len(rows) // per_row) * (cell_h + 12)),
                      (24, 24, 24))
    fnt = font(F_ARIAL, 15)
    d = ImageDraw.Draw(sheet)
    for i, (key, (oa, ob), (ra, rb), om, rm) in enumerate(rows):
        x, y = (i % per_row) * (cell_w + 14), (i // per_row) * (cell_h + 12)
        ref = cv2.resize(np.ascontiguousarray(R[rm, BAND_Y:BAND_Y + BS]), (t, t), interpolation=cv2.INTER_AREA)
        ours = cv2.resize(got[om], (t, t), interpolation=cv2.INTER_AREA)
        sheet.paste(Image.fromarray(ref), (x, y + lab))
        sheet.paste(Image.fromarray(ours), (x + t + 6, y + lab))
        d.text((x + 2, y + 4), f"{key}   ref {ra}-{rb} (f{rm})   ours {oa}-{ob} (f{om})", font=fnt,
               fill=(235, 235, 235))
    sheet.save(f"{WORK}/review.png")
    print("wrote", f"{WORK}/review.png", sheet.size)


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("stickers", "all"):
        stage_stickers(sys.argv[2:] or None)
    if stage in ("render", "all"):
        stage_render()
    if stage in ("review", "all"):
        stage_review()
