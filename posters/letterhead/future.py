# Futuristic faint layers for the CRA-format release: wireframe globe (the sun, rebuilt), hologram statue
# (horizontal line screen), dot-matrix Florida, blueprint-line Capitol, perspective grid, HUD ticks, particles.
# Writes art/u_<v>_under.png (opaque) and art/u_<v>_over.png (RGBA, above the light-beam stripes).
import sys, math, numpy as np, cv2
exec(open('/Users/YOU/FCR_LETTERHEAD/study/faint.py').read().split("# ---------------------------------------------------------------- versions")[0])

VC = '/Users/YOU/FCR_LETTERHEAD/vibe/cut/'


def globe(cx, cy, r, tilt=22, spin=18, lat_step=15, lon_step=20, width=2):
    """Orthographic wireframe sphere. Returns (front, back) line alphas."""
    front = np.zeros((H * 2, W * 2), np.uint8); back = np.zeros_like(front)
    t, s = math.radians(tilt), math.radians(spin)
    def proj(lat, lon):
        x = math.cos(lat) * math.cos(lon + s); y = math.sin(lat); z = math.cos(lat) * math.sin(lon + s)
        y2 = y * math.cos(t) - z * math.sin(t); z2 = y * math.sin(t) + z * math.cos(t)
        return (cx + r * x) * 2, (cy - r * y2) * 2, z2
    def draw(path):
        for (x0, y0, z0), (x1, y1, z1) in zip(path, path[1:]):
            lay = front if (z0 + z1) / 2 > 0 else back
            cv2.line(lay, (int(x0), int(y0)), (int(x1), int(y1)), 255, width * 2, cv2.LINE_AA)
    for la in range(-90 + lat_step, 90, lat_step):
        draw([proj(math.radians(la), math.radians(lo)) for lo in range(0, 361, 3)])
    for lo in range(0, 180, lon_step):
        draw([proj(math.radians(la), math.radians(lo)) for la in range(-90, 271, 3)])
    cv2.circle(front, (int(cx * 2), int(cy * 2)), int(r * 2), 255, width * 2, cv2.LINE_AA)
    f = cv2.resize(front, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    b = cv2.resize(back, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return f, b


def disc(cx, cy, r, soft=2.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.clip((r - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)) / soft, 0, 1)


def holo(path, w=None, h=None, period=6.0, gamma=0.9, s=0.25):
    """Statue as a horizontal line screen: line thickness follows brightness (a hologram scan)."""
    a = load(path); a = resize(a, w=w, h=h)
    L = tone(a[..., :3], a[..., 3], lo=2, hi=98, gamma=gamma, s=s)
    hh, ww = L.shape; ss = 3
    Ls = cv2.resize(L, (ww * ss, hh * ss), interpolation=cv2.INTER_CUBIC)
    y = (np.arange(hh * ss, dtype=np.float32)[:, None] / ss) / period
    d = np.abs((y - np.floor(y)) - 0.5) * 2               # 0 at line centre .. 1 between lines
    cov = (d < Ls * 0.95).astype(np.float32)
    cov = cv2.resize(cov, (ww, hh), interpolation=cv2.INTER_AREA)
    return cov * a[..., 3]


def edges(path, w, lo=50, hi=130, crop=None):
    """Blueprint line drawing from a photo cut-out."""
    a = load(path)
    if crop:
        hh, ww = a.shape[:2]; x0, y0, x1, y1 = crop; a = a[int(y0 * hh):int(y1 * hh), int(x0 * ww):int(x1 * ww)]
    a = resize(a, w=w)
    g = cv2.cvtColor((a[..., :3] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 1.0)
    e = cv2.Canny(g, lo, hi).astype(np.float32) / 255
    al = cv2.erode((a[..., 3] > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    outline = cv2.morphologyEx((a[..., 3] > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
    return np.clip(e * al + outline, 0, 1)


def glow(alpha, sigma=6, k=0.9):
    return np.clip(alpha + cv2.GaussianBlur(alpha, (0, 0), sigma) * k, 0, 1)


def fl_dots(x0, y0, w, step=13, r=2.4):
    pts = frac.florida_pts(x0, y0, w)
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(pts)], 1)
    lay = np.zeros((H * 2, W * 2), np.uint8)
    for yy in range(int(pts[:, 1].min()), int(pts[:, 1].max()), step):
        off = (step / 2) if ((yy // step) % 2) else 0
        for xx in np.arange(pts[:, 0].min() + off, pts[:, 0].max(), step):
            xi, yi = int(xx), int(yy)
            if 0 <= xi < W and 0 <= yi < H and m[yi, xi]:
                cv2.circle(lay, (xi * 2, yi * 2), int(r * 2), 255, -1, cv2.LINE_AA)
    return cv2.resize(lay, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def persp_grid(horizon, vx, n_v=28, n_h=10, width=1):
    def d(lay, w):
        for i in range(-n_v, n_v + 1):
            cv2.line(lay, (int(2 * vx), int(2 * horizon)), (int(2 * (vx + i * 95)), 2 * (H + 60)), 255, w, cv2.LINE_AA)
        for k in range(1, n_h + 1):
            y = horizon + (H - horizon) * (k / n_h) ** 2.0
            cv2.line(lay, (0, int(2 * y)), (2 * W, int(2 * y)), 255, w, cv2.LINE_AA)
    g = lines(d, width)
    yy = np.arange(H, dtype=np.float32)[:, None]
    g[: int(horizon)] = 0
    return g * np.clip((yy - horizon) / 160, 0, 1)


def ticks(x, y0, y1, step=16, major=5, short=8, long=20):
    def d(lay, w):
        for i, y in enumerate(range(y0, y1, step)):
            L = long if i % major == 0 else short
            cv2.line(lay, (2 * x, 2 * y), (2 * (x + L), 2 * y), 255, w, cv2.LINE_AA)
    return d


def brackets(m=34, arm=46):
    def d(lay, w):
        for (cx, cy, sx, sy) in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
            cv2.line(lay, (2 * cx, 2 * cy), (2 * (cx + sx * arm), 2 * cy), 255, w, cv2.LINE_AA)
            cv2.line(lay, (2 * cx, 2 * cy), (2 * cx, 2 * (cy + sy * arm)), 255, w, cv2.LINE_AA)
    return d


def targets(pts, r=16):
    def d(lay, w):
        for x, y in pts:
            cv2.circle(lay, (2 * x, 2 * y), 2 * r, 255, w, cv2.LINE_AA)
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                cv2.line(lay, (2 * (x + dx * (r - 6)), 2 * (y + dy * (r - 6))), (2 * (x + dx * (r + 10)), 2 * (y + dy * (r + 10))), 255, w, cv2.LINE_AA)
    return d


def particles(n, seed, rmin=0.8, rmax=2.0):
    rng = np.random.default_rng(seed)
    lay = np.zeros((H * 2, W * 2), np.uint8)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.circle(lay, (int(2 * x), int(2 * y)), max(1, int(2 * rng.uniform(rmin, rmax))), int(rng.uniform(90, 255)), -1, cv2.LINE_AA)
    return cv2.resize(lay, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def scan(period=4, k=1.0):
    y = np.arange(H, dtype=np.float32)[:, None]
    return np.broadcast_to(((y % period) < 1).astype(np.float32) * k, (H, W)).copy()


def build(base_stops, glows, globe_col, globe_fill, holo_src, holo_col, holo_w, line_col, cap_op, grid_op, fl_op, seed, holo_h=None, accent2=None):
    under = field(base_stops, glows=glows, seed=seed, g=0.018)
    GX, GY, GR = 1010, 860, 372
    fill = disc(GX, GY, GR)
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    grad = hexc(globe_fill[0]) * (1 - np.clip((yy - (GY - GR)) / (2 * GR), 0, 1)) + hexc(globe_fill[1]) * np.clip((yy - (GY - GR)) / (2 * GR), 0, 1)
    under = under * (1 - fill[..., None] * 0.20) + grad * fill[..., None] * 0.20
    ov = np.zeros((H, W, 4), np.float32)
    over(ov, mono(persp_grid(1330, 675), line_col), 0, 0, grid_op)
    f, b = globe(GX, GY, GR)
    over(ov, mono(glow(f, 5, 0.6), globe_col), 0, 0, 0.28)
    over(ov, mono(b, globe_col), 0, 0, 0.12)
    over(ov, mono(lines(circles([(GX, GY, GR + 70), (GX, GY, GR + 140)])), line_col), 0, 0, 0.12)
    hol = holo(holo_src, w=holo_w, h=holo_h)
    hx, hy = GX - hol.shape[1] / 2 + 20, GY - GR + 40
    if accent2:
        over(ov, mono(hol, accent2), hx + 5, hy, 0.10)     # chromatic offset
    over(ov, mono(glow(hol, 3, 0.5), holo_col), hx, hy, 0.24)
    cap = edges(VC + 'capitol.png', 1250, crop=(0.0, 0.0, 1.0, 0.86))
    over(ov, mono(glow(cap, 4, 0.7), line_col), 1350 - 1250 + 80, 1688 - cap.shape[0] + 20, cap_op)
    over(ov, mono(fl_dots(-30, 1060, 560), line_col), 0, 0, fl_op)
    over(ov, mono(lines(brackets()), '#f4efe6'), 0, 0, 0.45)
    over(ov, mono(lines(ticks(34, 300, 1380)), '#f4efe6'), 0, 0, 0.22)
    over(ov, mono(lines(targets([(1250, 300), (640, 1392), (110, 470)])), line_col), 0, 0, 0.30)
    over(ov, mono(particles(260, seed), '#f4efe6'), 0, 0, 0.35)
    over(ov, mono(scan(4, 1.0), '#000010'), 0, 0, 0.10)
    return under, ov


V = {
    'orbit': lambda: build([(0, '#050817'), (0.5, '#0a1030'), (1, '#0c1238')],
                           [('#ff5a1f', 1010, 860, 520, 520, 0.18), ('#2f6bff', 1250, 1600, 520, 360, 0.20), ('#7a2b8a', 80, 160, 420, 360, 0.10)],
                           '#ff7a3a', ('#ff5a1f', '#ffb347'), VC + 'david.png', '#8fc0ff', 860, '#6fa8ff', 0.22, 0.10, 0.24, 61, accent2='#ff5a1f'),
    'blueprint': lambda: build([(0, '#08184d'), (0.6, '#0a1d5c'), (1, '#06123a')],
                               [('#ff5a1f', 1010, 860, 480, 480, 0.12), ('#3d7bff', 300, 300, 520, 420, 0.12)],
                               '#f4efe6', ('#2f6bff', '#6fa8ff'), FC + 'antinous.png', '#bcd6ff', None, '#bcd6ff', 0.26, 0.12, 0.26, 62, holo_h=760),
    'ultraviolet': lambda: build([(0, '#2a0b3a'), (0.4, '#1d0f4f'), (0.75, '#10175a'), (1, '#0a1442')],
                                 [('#e2245c', 180, 140, 520, 400, 0.22), ('#ff5a1f', 1010, 860, 480, 480, 0.16), ('#2f6bff', 1250, 1560, 520, 380, 0.22)],
                                 '#ff6fb0', ('#e2245c', '#ffb347'), VC + 'david.png', '#ffb0e0', 860, '#9fb8ff', 0.20, 0.12, 0.24, 63, accent2='#3fd0ff'),
}

if __name__ == '__main__':
    for k in (sys.argv[1:] or list(V)):
        u, o = V[k]()
        save(u, S + f'art/u_{k}_under.png'); save(o, S + f'art/u_{k}_over.png'); print(k, flush=True)
