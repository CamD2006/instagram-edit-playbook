"""clean_runs.py NAME... : classify every measured frame (work/clean/NAME.npz), check hands over the face on the
candidates, merge CLEAN frames into runs of >= MIN_RUN frames and write work/michael_clean_runs.json.
Thresholds were calibrated by eye on the town hall close-up and opening (calib_*.png in work/clean)."""
import sys, os, json, subprocess, numpy as np
import _paths  # noqa: F401
import config
import clean_metrics as cmx

WORK = config.MICHAEL_WORK
CLEAN = config.CLEAN_DIR
MIN_RUN = 6
T = dict(                       # calibrated thresholds
    sim=0.60,                   # face print match
    ear_min=0.27,               # eye aspect ratio, each eye (lids heavy / mid-blink below this)
    ear_min_grin=0.25,          # a genuine grin narrows the eyes; still read as open down to here
    blink_max=0.40,             # MediaPipe eyeBlink, each eye
    blink_edge=0.18,            # ...and above this next to a failed-eyes frame = lids already moving
    look_down_max=0.30,         # MediaPipe eyeLookDown, each eye
    open_closed=0.045,          # inner-lip gap / inter-ocular distance: closed below this
    pucker_max=0.25, funnel_max=0.15,
    smile_closed=0.20,          # mean mouthSmile for a closed smile
    grin_width=1.00,            # mouth corner width / IOD (neutral ~0.85)
    grin_mar=0.46,              # opening height / inner width (round "O" and talking are taller)
    grin_jaw=0.25, grin_smile=0.60, grin_teeth=0.25,
    brow_inner_max=0.22,        # MediaPipe browInnerUp (his neutral ~0.04-0.06)
    brow_outer_max=0.35,
    yaw_max=60.0, pitch_down_max=18.0, pitch_up_max=15.0,
)


def classify(m):
    sm_l, sm_r = m["mouthSmileLeft"], m["mouthSmileRight"]
    ear = np.minimum(m["ear_r"], m["ear_l"])
    closed = (m["open"] < T["open_closed"]) & (m["mouthPucker"] < T["pucker_max"]) & (m["mouthFunnel"] < T["funnel_max"])
    grin = (m["mwidth"] >= T["grin_width"]) & (m["mar"] <= T["grin_mar"]) & (m["jawOpen"] <= T["grin_jaw"]) & \
           (np.minimum(sm_l, sm_r) >= T["grin_smile"]) & (m["teeth"] >= T["grin_teeth"])
    eyes = (ear >= np.where(grin, T["ear_min_grin"], T["ear_min"])) & \
           (np.maximum(m["eyeBlinkLeft"], m["eyeBlinkRight"]) < T["blink_max"]) & \
           (np.maximum(m["eyeLookDownLeft"], m["eyeLookDownRight"]) < T["look_down_max"])
    mouth = np.where(grin, "grin", np.where(closed, np.where((sm_l + sm_r) / 2 >= T["smile_closed"], "closed smile", "closed"), "open"))
    brow = (m["browInnerUp"] < T["brow_inner_max"]) & (np.maximum(m["browOuterUpLeft"], m["browOuterUpRight"]) < T["brow_outer_max"])
    pose = (np.abs(m["yaw"]) <= T["yaw_max"]) & (m["pitch"] <= T["pitch_down_max"]) & (m["pitch"] >= -T["pitch_up_max"])
    cand = m["ok"] & (m["sim"] > T["sim"]) & eyes & (mouth != "open") & brow & pose
    return cand, mouth, dict(eyes=eyes, brow=brow, pose=pose)


def hands_over_face(m, idx, cache):
    """MediaPipe hand landmarker on a crop around the face for frames idx; True where a hand overlaps the face."""
    if os.path.exists(cache):
        done = dict(np.load(cache, allow_pickle=True).item())
    else:
        done = {}
    todo = [i for i in idx if int(i) not in done]
    if todo:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        hl = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=f"{config.MP_MODELS}/hand_landmarker.task"),
            running_mode=vision.RunningMode.IMAGE, num_hands=2, min_hand_detection_confidence=0.3))
        W, H = m["W"], m["H"]
        # contiguous chunks, decoded once each
        chunks, cur = [], [todo[0]]
        for i in todo[1:]:
            if i == cur[-1] + 1:
                cur.append(i)
            else:
                chunks.append(cur); cur = [i]
        chunks.append(cur)
        for ch in chunks:
            n = ch[-1] - ch[0] + 1
            p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, m['t'][ch[0]] - 0.004):.4f}", "-i", m["src"],
                                "-frames:v", str(n), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               capture_output=True).stdout
            for k in range(min(n, len(p) // (W * H * 3))):
                i = ch[0] + k
                im = np.frombuffer(p[k * W * H * 3:(k + 1) * W * H * 3], np.uint8).reshape(H, W, 3)
                x, y, w, h = m["box"][i]
                s = 3.0 * max(w, h); cx, cy = x + w / 2, y + h / 2 + 0.4 * h
                x0, y0 = int(max(0, cx - s / 2)), int(max(0, cy - s / 2)); x1, y1 = int(min(W, cx + s / 2)), int(min(H, cy + s / 2))
                crop = np.ascontiguousarray(im[y0:y1, x0:x1])
                r = hl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=crop))
                hit = False
                for hand in r.hand_landmarks:
                    px = np.array([[q.x * crop.shape[1] + x0, q.y * crop.shape[0] + y0] for q in hand])
                    inside = (px[:, 0] > x + 0.05 * w) & (px[:, 0] < x + 0.95 * w) & (px[:, 1] > y + 0.15 * h) & (px[:, 1] < y + 1.05 * h)
                    hit |= bool(inside.sum() >= 2)
                done[int(i)] = hit
        np.save(cache, done, allow_pickle=True)
    return np.array([done[int(i)] for i in idx], bool)


def label_run(m, sl, mouth):
    mo = list(mouth[sl])
    yaw = float(np.median(m["yaw"][sl]))
    side = np.maximum(np.maximum(m["eyeLookOutLeft"][sl], m["eyeLookOutRight"][sl]),
                      np.maximum(m["eyeLookInLeft"][sl], m["eyeLookInRight"][sl]))
    if mo.count("grin") * 2 >= len(mo):
        lab = "grin"
    elif mo.count("closed smile") * 2 >= len(mo):
        lab = "closed smile"
    elif abs(yaw) > 35 or float(np.median(side)) > 0.55:
        lab = "looking off"
    elif abs(yaw) >= 15:
        lab = "three-quarter"
    else:
        lab = "calm"
    return lab, yaw


def record(m, name, k, j, mouth):
    sl = slice(k, j + 1)
    lab, yaw = label_run(m, sl, mouth)
    fps = m["fps"]
    return dict(
        id=None, source=m["src"], start_s=round(float(m["t"][k]), 3),
        end_s=round(float(m["t"][j] + 1 / fps), 3), last_frame_s=round(float(m["t"][j]), 3),
        n_frames=int(j - k + 1), fps=round(fps, 4),
        face_score_mean=round(float(m["sim"][sl].mean()), 3), face_score_min=round(float(m["sim"][sl].min()), 3),
        label=lab, mouth=max(set(mouth[sl]), key=list(mouth[sl]).count),
        head_yaw_deg=round(yaw, 1), head_pitch_deg=round(float(np.median(m["pitch"][sl])), 1),
        face_box_px=dict(w=int(np.median(m["box"][sl, 2])), h=int(np.median(m["box"][sl, 3])),
                         cx=int(np.median(m["box"][sl, 0] + m["box"][sl, 2] / 2)),
                         cy=int(np.median(m["box"][sl, 1] + m["box"][sl, 3] / 2))),
        frame_size=dict(w=m["W"], h=m["H"]),
        eye_ear_min=round(float(np.minimum(m["ear_r"], m["ear_l"])[sl].min()), 3),
        mouth_open_max=round(float(m["open"][sl].max()), 3),
        brow_inner_max=round(float(m["browInnerUp"][sl].max()), 3),
        segment=name)


def main(names):
    runs, islands, segs = [], [], []
    for name in names:
        m = cmx.load(f"{CLEAN}/{name}.npz")
        cand, mouth, parts = classify(m)
        idx = np.where(cand)[0]
        hand = np.zeros(len(m["t"]), bool)
        if len(idx):
            hand[idx] = hands_over_face(m, list(idx), f"{CLEAN}/hands_{name}.npy")
        clean = cand & ~hand
        # lids in motion: an elevated blink score next to a frame whose eyes fail
        blink = np.maximum(m["eyeBlinkLeft"], m["eyeBlinkRight"])
        eyefail = ~parts["eyes"]
        nb = np.zeros_like(clean); nb[1:] |= eyefail[:-1]; nb[:-1] |= eyefail[1:]
        onset = clean & (blink >= T["blink_edge"]) & nb
        clean &= ~onset
        k, n, nrun = 0, len(clean), 0
        while k < n:
            if not clean[k]:
                k += 1; continue
            j = k
            while j + 1 < n and clean[j + 1]:
                j += 1
            if j - k + 1 >= MIN_RUN:
                runs.append(record(m, name, k, j, mouth)); nrun += 1
            elif j - k + 1 >= 3:
                islands.append(record(m, name, k, j, mouth))
            k = j + 1
        valid = m["ok"] & (m["sim"] > T["sim"])
        segs.append(dict(segment=name, source=m["src"], t0=round(float(m["t"][0]), 2), t1=round(float(m["t"][-1]), 2),
                         frames=int(n), fps=round(m["fps"], 4), score_gt_06=int(valid.sum()),
                         median_face_px=int(np.nanmedian(m["box"][valid, 3])) if valid.sum() else None,
                         eyes_ok=int((valid & parts["eyes"]).sum()), mouth_ok=int((valid & (mouth != "open")).sum()),
                         candidates=int(cand.sum()), hands_over_face=int(hand.sum()), blink_edge=int(onset.sum()),
                         clean_frames=int(clean.sum()), runs=nrun))
    runs.sort(key=lambda r: (r["source"], r["start_s"]))
    for i, r in enumerate(runs):
        r["id"] = f"R{i + 1:02d}"
    islands.sort(key=lambda r: (r["source"], r["start_s"]))
    for i, r in enumerate(islands):
        r["id"] = f"S{i + 1:02d}"
    return runs, islands, segs


if __name__ == "__main__":
    runs, islands, segs = main(sys.argv[1:])
    for g in segs:
        print(f"{g['segment']}: frames {g['frames']}, sim>0.6 {g['score_gt_06']}, face {g['median_face_px']}px, eyes ok {g['eyes_ok']}, "
              f"mouth ok {g['mouth_ok']}, cand {g['candidates']}, hands {g['hands_over_face']}, blink edge {g['blink_edge']}, "
              f"clean {g['clean_frames']}, runs {g['runs']}")
    json.dump(dict(thresholds=T, min_run_frames=MIN_RUN, runs=runs, short_islands=islands, segments=segs),
              open(f"{CLEAN}/runs_draft.json", "w"), indent=1)
    print(f"{len(runs)} runs, {len(islands)} short islands -> {CLEAN}/runs_draft.json")
    for r in runs + islands:
        print(f"{r['id']} {os.path.basename(r['source'])[:12]:12} {r['start_s']:9.3f}-{r['end_s']:9.3f} n={r['n_frames']:3d} "
              f"sim {r['face_score_mean']:.2f} {r['label']:13} yaw {r['head_yaw_deg']:6.1f} face {r['face_box_px']['h']}px")
