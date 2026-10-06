#!/usr/bin/env python3
"""beat_onsets.py: measure audio onsets in a reference video and check its cuts against them.

    beat_onsets.py REF.mp4                         detect cuts from frame diffs, print the cut-vs-onset table
    beat_onsets.py REF.mp4 --cuts 22,36,81,103     use these cut frames (reference frame numbers) instead
    beat_onsets.py REF.mp4 --cuts-json cuts.json   ... or a JSON list of frames (or {"cuts": [...]})
    beat_onsets.py REF.mp4 --fps 30                output frame rate if it differs from the reference
    beat_onsets.py REF.mp4 --onsets --t0 9 --t1 20 just list the onsets in a time range
    beat_onsets.py REF.mp4 --json work/onsets.json write onsets and the table as JSON

Method (lifted from the 22A, 36A and 44A builds, where the owner said cuts were "a frame or two off"):
  - mono 44.1 kHz audio decoded with ffmpeg
  - two spectral-flux detectors with a 2.0 ms hop (88 samples):
      full band: 1024-point STFT, log(1 + 100|X|), positive differences summed
      low band:  4096-point STFT limited to 200 Hz (kicks and bass hits)
  - peaks above a running median + 3 MAD (+-0.3 s window), at least 60 ms apart
  - attack time: the steepest rise of the log RMS envelope (150 Hz high-passed, 1 ms, for full; 180 Hz
    low-passed, 2 ms, for low) in the 30 ms (full) or
    90 ms (low) before each flux peak, so the onset is when the transient starts, not when the flux window
    centre passes it
  - strength: peak flux over the 90th percentile of all peaks in that band (1.0 = a typical strong hit)

The table: for every cut, the nearest strong onset (strength >= --min-strength, within --window seconds),
its frame floor(onset_s * fps) (the frame on screen when the transient hits), and the offset in frames.
Rule: if the cut is within 1 frame of the onset keep it, otherwise snap it to floor(onset_s * fps).
Report the table with the edit so the lead can check the beat.
"""
import argparse, json, math, subprocess, sys
import numpy as np

SR = 44100
HOP = 88                                    # 2.0 ms at 44.1 kHz


# ------------------------------------------------------------------------------------------- io
def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(n) / float(d), float(j["format"]["duration"])


def audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    if not len(x):
        sys.exit(f"{path}: no audio stream")
    return x


# ------------------------------------------------------------------------------------------- filters
def filt(x, kind, f0, order):
    """Zero-phase Butterworth filter (scipy), with a cascaded-biquad numpy fallback."""
    try:
        from scipy.signal import butter, sosfiltfilt
        return sosfiltfilt(butter(order, f0, kind, fs=SR, output="sos"), x)
    except ImportError:
        pass
    w = 2 * math.pi * f0 / SR; c, s_ = math.cos(w), math.sin(w); al = s_ / (2 * 0.7071)
    b = [(1 - c) / 2, 1 - c, (1 - c) / 2] if kind == "lp" else [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    a = [1 + al, -2 * c, 1 - al]
    b = [v / a[0] for v in b]; a = [v / a[0] for v in a]

    def run(v):
        y = np.zeros_like(v); x1 = x2 = y1 = y2 = 0.0
        for i, xi in enumerate(v):
            yi = b[0] * xi + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
            x2, x1, y2, y1 = x1, xi, y1, yi; y[i] = yi
        return y
    for _ in range(max(1, order // 2)):
        x = run(run(x)[::-1])[::-1]
    return x


# ------------------------------------------------------------------------------------------- onsets
def stft_flux(sig, nfft, fmax=None):
    win = np.hanning(nfft)
    n = (len(sig) - nfft) // HOP
    flux = np.zeros(max(n - 1, 0))
    t = (np.arange(1, n) * HOP + nfft / 2) / SR                       # window centres
    prev = None
    step = 2048                                                        # frames per chunk (bounded memory)
    for a in range(0, n, step):
        b = min(n, a + step)
        idx = np.arange(nfft)[None, :] + HOP * np.arange(a, b)[:, None]
        S = np.abs(np.fft.rfft(sig[idx] * win, axis=1))
        if fmax:
            S = S[:, :int(fmax / (SR / nfft)) + 1]
        L = np.log1p(100 * S)
        if prev is not None:
            L = np.vstack([prev, L])
        d = np.maximum(0, np.diff(L, axis=0)).sum(1)
        off = a - 1 if prev is not None else a
        flux[off:off + len(d)] = d
        prev = L[-1:]
    return t, flux


def envelope(sig, ms):
    k = max(1, int(SR * ms / 1000))
    return np.sqrt(np.convolve(sig ** 2, np.ones(k) / k, "same"))


def attack(t_peak, env, before, after=0.010):
    a = max(int((t_peak - before) * SR), 0); b = int((t_peak + after) * SR)
    seg = env[a:b]
    if len(seg) < 10:
        return t_peak
    d = np.convolve(np.diff(np.log(seg + 1e-6)), np.ones(44) / 44, "same")   # 1 ms smoothed slope
    return (a + int(np.argmax(d))) / SR


def running_stat(fl, half=150):
    """Running median and MAD over +-half hops, computed in chunks."""
    pad = np.pad(fl, half, mode="edge")
    med = np.empty_like(fl); mad = np.empty_like(fl)
    view = np.lib.stride_tricks.sliding_window_view(pad, 2 * half + 1)
    for a in range(0, len(fl), 4096):
        w = view[a:a + 4096]
        m = np.median(w, axis=1)
        med[a:a + 4096] = m
        mad[a:a + 4096] = np.median(np.abs(w - m[:, None]), axis=1)
    return med, mad + 1e-6


def peaks(fl, min_dist, k=3.0):
    med, mad = running_stat(fl)
    thr = med + k * mad
    cand = np.where((fl > thr) & (fl >= np.roll(fl, 1)) & (fl >= np.roll(fl, -1)))[0]
    keep = []
    for c in cand[np.argsort(-fl[cand])]:                  # strongest first, then enforce spacing
        if all(abs(c - q) >= min_dist for q in keep):
            keep.append(c)
    return np.array(sorted(keep), int)


def onsets(x):
    hp = filt(x, "hp", 150, 2)
    lp = filt(x, "lp", 180, 4)
    out = []
    # flux is measured on the raw mix; the filtered signals only give the attack envelopes
    for band, sig, nfft, fmax, env_ms, before in (("full", hp, 1024, None, 1.0, 0.030),
                                                   ("low", lp, 4096, 200, 2.0, 0.090)):
        t, fl = stft_flux(x, nfft, fmax)
        pk = peaks(fl, int(0.06 * SR / HOP))
        if not len(pk):
            continue
        ref = np.percentile(fl[pk], 90) + 1e-9
        env = envelope(sig, env_ms)
        for p in pk:
            out.append(dict(band=band, t=round(attack(t[p], env, before), 4), strength=round(float(fl[p] / ref), 2)))
    return sorted(out, key=lambda o: o["t"])


# ------------------------------------------------------------------------------------------- cuts
def detect_cuts(path, w0, h0, thumb_w=160):
    tw = thumb_w; th = max(2, int(round(h0 * tw / w0 / 2)) * 2)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={tw}:{th},format=gray",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    prev, d = None, []
    while True:
        b = p.stdout.read(tw * th)
        if len(b) < tw * th:
            break
        g = np.frombuffer(b, np.uint8).astype(np.int16)
        if prev is not None:
            d.append(float(np.abs(g - prev).mean()))
        prev = g
    p.wait()
    d = np.array(d)
    if not len(d):
        return []
    med = float(np.median(d))
    return [i + 1 for i in range(len(d)) if d[i] > max(15, 3 * med) and (i == 0 or d[i] > d[i - 1])
            and (i + 1 == len(d) or d[i] >= d[i + 1])]


def table(cuts, ons, ref_fps, fps, min_strength, window):
    strong = [o for o in ons if o["strength"] >= min_strength]
    rows = []
    for c in cuts:
        cs = c / ref_fps
        near = [o for o in strong if abs(o["t"] - cs) <= window]
        if not near:
            rows.append(dict(cut_frame=c, cut_s=round(cs, 3), onset=None, action="keep (no strong onset near)"))
            continue
        o = min(near, key=lambda o: (abs(o["t"] - cs), o["band"] != "low"))
        of = math.floor(o["t"] * fps + 1e-6)
        off = round(cs * fps - o["t"] * fps, 2)
        rows.append(dict(cut_frame=c, cut_s=round(cs, 3), onset_s=o["t"], band=o["band"], strength=o["strength"],
                         onset_frame=of, offset_frames=off,
                         action="keep" if abs(off) <= 1.0 else f"snap -> {of}"))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ref")
    ap.add_argument("--fps", type=float, help="output frame rate (default: the reference's)")
    ap.add_argument("--cuts", help="comma-separated reference frame numbers")
    ap.add_argument("--cuts-json")
    ap.add_argument("--min-strength", type=float, default=0.5)
    ap.add_argument("--window", type=float, default=0.15, help="seconds either side of a cut to look for an onset")
    ap.add_argument("--onsets", action="store_true", help="list onsets only")
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float, default=1e9)
    ap.add_argument("--json")
    a = ap.parse_args()

    w0, h0, ref_fps, dur = probe(a.ref)
    fps = a.fps or ref_fps
    ons = onsets(audio(a.ref))
    res = dict(ref=a.ref, ref_fps=round(ref_fps, 4), fps=round(fps, 4), hop_ms=round(1000 * HOP / SR, 2), onsets=ons)
    sel = [o for o in ons if a.t0 <= o["t"] <= a.t1]
    if a.onsets:
        print(f"{len(sel)} onsets in {a.t0:g}-{min(a.t1, dur):g} s (frame = floor(t * {fps:g}))")
        print(f"{'t (s)':>8} {'frame':>6} {'band':>5} {'strength':>8}")
        for o in sel:
            print(f"{o['t']:8.4f} {math.floor(o['t'] * fps + 1e-6):6d} {o['band']:>5} {o['strength']:8.2f}")
    else:
        if a.cuts:
            cuts = [int(v) for v in a.cuts.replace(" ", "").split(",") if v]
        elif a.cuts_json:
            j = json.load(open(a.cuts_json))
            cuts = [int(v) for v in (j["cuts"] if isinstance(j, dict) else j)]
        else:
            cuts = detect_cuts(a.ref, w0, h0)
            print(f"cuts from frame diffs: {cuts}  (check the frames around each one; soft cuts and flashes are missed)")
        cuts = [c for c in cuts if a.t0 <= c / ref_fps <= a.t1]
        rows = table(cuts, ons, ref_fps, fps, a.min_strength, a.window)
        res["cuts"] = rows
        print(f"reference {ref_fps:g} fps, output {fps:g} fps, {len(ons)} onsets, strong >= {a.min_strength}")
        print(f"{'cut':>5} {'cut s':>7} {'onset s':>8} {'band':>5} {'str':>5} {'on fr':>6} {'off':>6}  action")
        for r in rows:
            if r.get("onset_s") is None:
                print(f"{r['cut_frame']:5d} {r['cut_s']:7.3f} {'-':>8} {'-':>5} {'-':>5} {'-':>6} {'-':>6}  {r['action']}")
            else:
                print(f"{r['cut_frame']:5d} {r['cut_s']:7.3f} {r['onset_s']:8.4f} {r['band']:>5} {r['strength']:5.2f} "
                      f"{r['onset_frame']:6d} {r['offset_frames']:+6.2f}  {r['action']}")
        n_snap = sum(1 for r in rows if r["action"].startswith("snap"))
        print(f"{n_snap} of {len(rows)} cuts need snapping")
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
        print("wrote", a.json)


if __name__ == "__main__":
    main()
