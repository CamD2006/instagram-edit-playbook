"""Shared engine for the UFCR / Florida TikTok recreations.

An Edit holds the reference (frames, fps, size, audio) and a list of shots on the reference's own frame
numbers. Each shot has a source (video, still, cut-out over a background, or any callable), a framing,
a speed, a grade and effects. render() builds every frame; encode() writes the result with the
reference's audio.

Grades
  "hist"   per-channel histogram match to the reference shot (keeps the source's own colours, takes the look)
  "gmap"   per-frame gradient map from the reference frame: source brightness ranks take the reference's
           colour at the same rank. Reproduces duotones, solarised and false-colour frames exactly, frame by frame
  "face"   brightness-only match tinted with the reference's colour (clean skin)
  "mix"    hist, then a share of gmap
Effects
  "flash"  follow the reference's own brightness jumps (white flashes, fades to black)
  "finish" grain, halation and an RGB split over everything (the owner's "more filters" rule)
"""
import io, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageOps

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

S = config.STOCK
U = f"{config.UFCR_BACK}/source"
TH = config.TOWNHALL; UE = f"{U}/ufevent.mp4"                  # town hall; 11 March ballroom
BAL = f"{U}/tiktok/20260312_7616254995284888846.mp4"           # ballroom crowd (UFCR's own TikTok)
B2 = f"{U}/tiktok/20260315_7617599780687973663.mp4"            # same footage, re-encode
FLAG = f"{U}/tiktok/20260312_7616474886411734286.mp4"          # night flag lineup (group crops only)
LOGO = config.LOGO                                              # the gator shield


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    w, h, r = out.split(",")[:3]
    a, b = r.split("/")
    return int(w), int(h), float(a) / float(b), r


_cache = {}
def vid(path, t0, n, fps, speed=1.0, crop=None):
    """n frames from t0 at the given output fps (speed < 1 is slow motion, frame-repeated by ffmpeg's fps)."""
    key = (path, round(t0, 3), n, round(fps, 3), speed, crop)
    if key in _cache:
        return _cache[key]
    vf = []
    if speed != 1:
        vf.append(f"setpts=PTS/{speed}")
    vf.append(f"fps={fps}")
    if crop:
        vf.append(f"crop={crop}")
    k = "min(1\\,1440/max(iw\\,ih))"                    # cap the size after any crop, so crops stay sharp
    vf.append(f"scale=trunc(iw*{k}/2)*2:trunc(ih*{k}/2)*2")
    vfs = ",".join(vf)
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", path, "-frames:v", "1", "-vf", vfs,
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    w1, h1 = Image.open(io.BytesIO(p.stdout)).size
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", path, "-frames:v", str(n), "-vf", vfs,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8)
    m = len(a) // (w1 * h1 * 3)
    fr = a[: m * w1 * h1 * 3].reshape(m, h1, w1, 3)
    if len(_cache) > 40:
        _cache.pop(next(iter(_cache)))
    _cache[key] = fr
    return fr


def still(path):
    key = ("still", path)
    if key not in _cache:
        Image.MAX_IMAGE_PIXELS = None
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        if max(im.size) > 2400:
            im.thumbnail((2400, 2400))
        _cache[key] = np.array(im)
    return _cache[key]


def cover(img, w, h, fx=.5, fy=.5, z=1.0, rot=0.0, flip=False):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih) * z
    cw, ch = w / s, h / s
    x0 = float(np.clip(fx * iw - cw / 2, 0, iw - cw)); y0 = float(np.clip(fy * ih - ch / 2, 0, ih - ch))
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    if rot:
        R = cv2.getRotationMatrix2D((w / 2, h / 2), rot, 1.0)
        M = (np.vstack([R, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
    out = cv2.warpAffine(np.ascontiguousarray(img), M, (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REFLECT)
    return out[:, ::-1].copy() if flip else out


def cdf_lut(src_px, ref_px, strength=0.9):
    lut = np.zeros((3, 256), np.float32)
    for c in range(3):
        sv = np.sort(src_px[:, c]); rv = np.sort(ref_px[:, c])
        sq = np.searchsorted(sv, np.arange(256), side="right") / len(sv)
        m = np.maximum.accumulate(np.interp(sq, np.linspace(0, 1, len(rv)), rv))
        m = cv2.GaussianBlur(m.astype(np.float32).reshape(1, -1), (0, 0), 3).ravel()
        lut[c] = np.clip((1 - strength) * np.arange(256) + strength * m, 0, 255)
    return lut


WTS = np.float32([.299, .587, .114])

def gmap_table(ref_img, bins=64):
    """Brightness rank -> mean colour of the reference frame at that rank."""
    px = ref_img.reshape(-1, 3).astype(np.float32)
    L = px @ WTS
    order = np.argsort(L)
    chunks = np.array_split(order, bins)
    return np.stack([px[c].mean(0) for c in chunks])


def apply_gmap(img, table):
    L = img.astype(np.float32) @ WTS
    flat = L.ravel()
    rank = np.empty_like(flat); idx = np.argsort(flat, kind="stable")
    rank[idx] = np.linspace(0, 1, len(flat))
    q = rank.reshape(L.shape) * (len(table) - 1)
    lo = np.floor(q).astype(int); hi = np.minimum(lo + 1, len(table) - 1); f = (q - lo)[..., None]
    return table[lo] * (1 - f) + table[hi] * f


class Edit:
    def __init__(self, root, ref=None, small_w=360):
        self.root = root
        self.ref = ref or f"{root}/ref/ref.mp4"
        self.W, self.H, self.fps, self.fps_str = probe(self.ref)
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", self.ref, "-vf", f"scale={small_w}:-2", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], capture_output=True)
        sh = int(round(self.H * small_w / self.W / 2) * 2)
        a = np.frombuffer(p.stdout, np.uint8)
        self.small = a[: len(a) // (small_w * sh * 3) * small_w * sh * 3].reshape(-1, sh, small_w, 3)
        self.N = len(self.small)
        self.sw, self.sh = small_w, sh
        self.shots = []
        self.overlays = []          # callables (frame, k) -> frame, applied after grading
        self.finish_opts = dict(grain=6, halo=0.5, split=2, vignette=0.25)

    # ------------------------------------------------------------ shots
    def shot(self, a, b, src, grade="hist", strength=0.9, flash=True, box=None, gmix=0.5, after=None):
        """src: ("v", path, t0, dict) | ("i", path, dict) | callable(i, n, w, h) -> RGB uint8.
        dict keys: fx, fy, z, z1 (zoom at the end), speed, crop, rot, flip, mono, drift.
        box: (x0, y0, x1, y1) in output pixels to place the shot inside (letterbox/inset); black elsewhere."""
        self.shots.append(dict(a=a, b=b, src=src, grade=grade, strength=strength, flash=flash, box=box, gmix=gmix, after=after))

    def keep(self, a, b):
        """Keep the reference's own frames (e.g. Lana's shots)."""
        self.shots.append(dict(a=a, b=b, src="keep", grade=None, strength=0, flash=False, box=None, gmix=0, after=None))

    def _frames(self, sh, w, h):
        a, b, src = sh["a"], sh["b"], sh["src"]
        n = b - a
        if callable(src):
            return [src(i, n, w, h) for i in range(n)]
        kind = src[0]
        o = src[-1] if isinstance(src[-1], dict) else {}
        fx, fy, z = o.get("fx", .5), o.get("fy", .5), o.get("z", 1.0)
        z1 = o.get("z1", z * (1 + o.get("drift", 0.04)))
        if kind == "v":
            fr = vid(src[1], src[2], n, self.fps, o.get("speed", 1.0), o.get("crop"))
            out = [cover(fr[min(i, len(fr) - 1)], w, h, fx, fy, z + (z1 - z) * i / max(1, n - 1), o.get("rot", 0), o.get("flip", False)) for i in range(n)]
        elif kind == "i":
            im = still(src[1])
            out = [cover(im, w, h, fx, fy, z + (z1 - z) * i / max(1, n - 1), o.get("rot", 0), o.get("flip", False)) for i in range(n)]
        if o.get("mono"):
            out = [np.repeat(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)[..., None], 3, 2) for f in out]
        return out

    def _refpx(self, a, b, box):
        ks = list(range(a, min(b, self.N), max(1, (b - a) // 6))) or [min(a, self.N - 1)]
        sx, sy = self.sw / self.W, self.sh / self.H
        out = []
        for k in ks:
            f = self.small[k]
            if box:
                x0, y0, x1, y1 = box
                f = f[int(y0 * sy):max(int(y1 * sy), int(y0 * sy) + 2), int(x0 * sx):max(int(x1 * sx), int(x0 * sx) + 2)]
            out.append(f.reshape(-1, 3))
        return np.concatenate(out).astype(np.float32)

    def _grade(self, sh, frames, w, h):
        a, b, g = sh["a"], sh["b"], sh["grade"]
        if g is None:
            return frames
        sp = np.concatenate([cv2.resize(f, (self.sw, int(self.sw * h / w))).reshape(-1, 3) for f in frames[:: max(1, len(frames) // 6)]]).astype(np.float32)
        rp = self._refpx(a, b, sh["box"])
        if g == "face":
            lut = cdf_lut((sp @ WTS)[:, None].repeat(3, 1), (rp @ WTS)[:, None].repeat(3, 1), 1.0)[0]
            lut = cv2.GaussianBlur((0.6 * lut + 0.4 * np.arange(256)).reshape(1, -1), (0, 0), 8).ravel()
            tint = rp.mean(0) / max(float((rp @ WTS).mean()), 1)
            tint = 1 + 0.85 * (tint - 1)
            return [np.clip(0.8 * lut[cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)][..., None] * tint + 0.2 * f, 0, 255).astype(np.uint8) for f in frames]
        out = frames
        if g in ("hist", "mix"):
            lut = cdf_lut(sp, rp, sh["strength"])
            out = [np.stack([lut[c][f[..., c]] for c in range(3)], -1).astype(np.uint8) for f in out]
        if g in ("gmap", "mix"):
            mix = 1.0 if g == "gmap" else sh["gmix"]
            res = []
            sx, sy = self.sw / self.W, self.sh / self.H
            for i, f in enumerate(out):
                k = min(a + i, self.N - 1)
                r = self.small[k]
                if sh["box"]:
                    x0, y0, x1, y1 = sh["box"]
                    r = r[int(y0 * sy):max(int(y1 * sy), int(y0 * sy) + 2), int(x0 * sx):max(int(x1 * sx), int(x0 * sx) + 2)]
                t = gmap_table(r)
                gm = apply_gmap(cv2.resize(f, (w // 2, h // 2)), t)
                gm = cv2.resize(gm.astype(np.float32), (w, h))
                # keep the source's fine detail on top of the mapped colour
                det = f.astype(np.float32) - cv2.GaussianBlur(f.astype(np.float32), (0, 0), 2)
                g2 = np.clip(gm + det * 0.8, 0, 255)
                res.append(np.clip(f.astype(np.float32) * (1 - mix) + g2 * mix, 0, 255).astype(np.uint8))
            out = res
        return out

    def _flash(self, frames, a, b):
        L = np.array([self.small[min(k, self.N - 1)].mean() for k in range(a, b)])
        base = float(np.median(L))
        out = []
        for i, f in enumerate(frames):
            m = L[i]
            x = f.astype(np.float32)
            if m > base + 12:
                al = np.clip((m - base) / max(255 - base, 1), 0, 1)
                x = x + (255 - x) * al
            elif m < base * 0.55:
                x = x * max(m / max(base, 1), 0.0)
            out.append(np.clip(x, 0, 255).astype(np.uint8))
        return out

    def finish(self, x, k):
        o = self.finish_opts
        H, W = x.shape[:2]
        x = x.astype(np.float32)
        if o.get("halo"):
            x = x + cv2.GaussianBlur(np.clip(x - 180, 0, 255), (0, 0), 12) * np.float32([1.0, 0.65, 0.45]) * o["halo"]
        if o.get("split"):
            d = o["split"]
            x[..., 0] = np.roll(x[..., 0], d, 1); x[..., 2] = np.roll(x[..., 2], -d, 1)
        if o.get("vignette"):
            if ("vig", W, H) not in _cache:
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                _cache[("vig", W, H)] = np.clip(1 - o["vignette"] * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3, 0.5, 1)[..., None]
            x = x * _cache[("vig", W, H)]
        if o.get("grain"):
            g = np.random.default_rng(k).normal(0, o["grain"], (H // 2 + 1, W // 2 + 1)).astype(np.float32)
            x = x + cv2.resize(g, (W, H))[..., None]
        return np.clip(x, 0, 255).astype(np.uint8)

    def ref_frame(self, k):
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", self.ref, "-vf", f"select=eq(n\\,{k})", "-vsync", "0", "-vframes", "1",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        return np.frombuffer(p.stdout, np.uint8).reshape(self.H, self.W, 3).copy()

    def _ref_range(self, a, b):
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", self.ref, "-vf", f"select=between(n\\,{a}\\,{b - 1})", "-vsync", "0",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        a_ = np.frombuffer(p.stdout, np.uint8)
        return a_[: len(a_) // (self.W * self.H * 3) * self.W * self.H * 3].reshape(-1, self.H, self.W, 3)

    def render(self, keys=None):
        out = {}
        for sh in self.shots:
            a, b = sh["a"], sh["b"]
            want = [k for k in range(a, b) if keys is None or k in keys]
            if not want:
                continue
            if sh["src"] == "keep":
                R = self._ref_range(a, b)
                for k in want:
                    out[k] = R[min(k - a, len(R) - 1)]
                continue
            box = sh["box"]
            w, h = (box[2] - box[0], box[3] - box[1]) if box else (self.W, self.H)
            fr = self._frames(sh, w, h)
            fr = self._grade(sh, fr, w, h)
            if sh["flash"] and sh["grade"] != "gmap":      # gmap already matches each frame's brightness
                fr = self._flash(fr, a, b)
            for i, k in enumerate(range(a, b)):
                if keys is not None and k not in keys:
                    continue
                f = fr[i]
                if box:
                    c = np.zeros((self.H, self.W, 3), np.uint8)
                    c[box[1]:box[3], box[0]:box[2]] = f
                    f = c
                if sh["after"]:
                    f = sh["after"](f, k)
                out[k] = self.finish(f, k)
        for k in list(out):
            for ov in self.overlays:
                out[k] = ov(out[k], k)
        return out

    def check(self, keys, path, cols=8, tw=240):
        fr = self.render(keys)
        th = int(tw * self.H / self.W)
        tiles = []
        for k in keys:
            r = cv2.resize(self.small[min(k, self.N - 1)], (tw, th))
            m = cv2.resize(fr.get(k, np.zeros((self.H, self.W, 3), np.uint8)), (tw, th))
            t = np.vstack([r, m]); cv2.putText(t, str(k), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 0), 1)
            tiles.append(t)
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % cols)
        Image.fromarray(np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])).save(path, quality=86)

    def encode(self, out_path, crf=17):
        covered = set()
        for sh in self.shots:
            covered.update(range(sh["a"], sh["b"]))
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}",
                                "-r", self.fps_str, "-i", "-", "-i", self.ref, "-map", "0:v", "-map", "1:a?",
                                "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-pix_fmt", "yuv420p",
                                "-c:a", "copy", "-shortest", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
        # render shot by shot to keep memory down
        blank = np.zeros((self.H, self.W, 3), np.uint8)
        order = sorted(self.shots, key=lambda s: s["a"])
        k = 0
        for sh in order:
            while k < sh["a"]:
                enc.stdin.write(blank.tobytes()); k += 1
            fr = self.render(set(range(sh["a"], sh["b"])))
            for kk in range(sh["a"], sh["b"]):
                if kk >= k:
                    enc.stdin.write(fr[kk].tobytes()); k = kk + 1
        while k < self.N:
            enc.stdin.write(blank.tobytes()); k += 1
        enc.stdin.close(); enc.wait()
        return out_path


def deliver(src, name, sources_txt=None, phone_bitrate="auto"):
    """Lead only (builders never deliver). Copy to ~/Downloads/<name>/ (refusing to overwrite an existing folder),
    make a phone copy under ~28 MB when the full file is bigger, upload to Dropbox and return (folder, link).
    The rclone remote comes from $RCLONE_REMOTE (configured once with `rclone config`; never commit its config)."""
    d = os.path.expanduser(f"~/Downloads/{name}")
    if os.path.exists(f"{d}/{name}.mp4"):
        raise FileExistsError(f"{d} already holds {name}.mp4; pick a distinct name")
    os.makedirs(d, exist_ok=True)
    dst = f"{d}/{name}.mp4"
    subprocess.run(["cp", src, dst], check=True)
    if sources_txt:
        if os.path.isfile(sources_txt):                    # a path or the text itself
            sources_txt = open(sources_txt).read()
        open(f"{d}/sources.txt", "w").write(sources_txt)
    if phone_bitrate == "auto" and os.path.getsize(dst) > 28e6:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                                   capture_output=True, text=True).stdout)
        phone_bitrate = f"{max(1.5, min(9.0, 27e6 * 8 / dur / 1e6 - 0.35)):.1f}M"
    elif phone_bitrate == "auto":
        phone_bitrate = None
    if phone_bitrate:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-c:v", "libx264", "-b:v", phone_bitrate, "-maxrate", phone_bitrate,
                        "-bufsize", "16M", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", f"{d}/{name}_phone.mp4"], check=True)
    remote = f"{os.environ['RCLONE_REMOTE']}:UFCR Back/{name.replace('_', ' ')}"
    subprocess.run(["rclone", "copy", d, remote], check=True)
    link = subprocess.run(["rclone", "link", f"{remote}/{name}.mp4"], capture_output=True, text=True).stdout.strip()
    return d, link


def contact(path, out, n=40, cols=8, tw=240, t0=0.0, t1=None):
    """Contact sheet of n evenly spaced frames, each labelled with its time in seconds."""
    from PIL import ImageDraw
    _, _, _, _ = probe(path)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True).stdout.strip())
    t1 = d - 0.1 if t1 is None else t1
    ts = [t0 + (t1 - t0) * (i + 0.5) / n for i in range(n)]
    tiles = []
    for t in ts:
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                            "-vf", f"scale={tw}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        im = Image.open(io.BytesIO(p.stdout)).convert("RGB")
        ImageDraw.Draw(im).text((4, 4), f"{t:.1f}", fill=(255, 255, 0)); tiles.append(im)
    th = tiles[0].height; rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out)
    return out
