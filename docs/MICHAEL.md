# Michael: face ID and clean runs

Many edits feature the club president (Michael Andre), referred to as Michael everywhere else in this repo.
Two things must be true of every Michael frame: it is him (face print), and it is flattering (clean run).
Both are checked by tools, then by eye.

The face print and every face-crop sheet are biometric material. They live on the build machine only. They
are never committed, uploaded or sent anywhere. This page only says how to build them.

## 1. The face print

**What it is:** a 128-d SFace embedding (unit length), the mean over many frames of his face.

**Source:** `UFCR_BACK/source/townhall.mp4` (1920x1080, 23.976 fps), 0-65 s: his opening remarks at the town hall,
grey suit, he is the main face on screen, and he introduces himself by name and title at 21.0-24.9 s, which is
what makes the identity certain.

**Build:**

```sh
cd tools/michael
python build_faceprint.py "$FACE_PRINT"            # defaults: townhall.mp4, 0-65 s, 30 frames
```

It samples 30 frames evenly, embeds the largest face in each, drops outliers (cosine below 0.5 to the first
mean), averages again and writes `<print>.png`, a sheet of the crops it used. Look at every crop; all must be
him. A rebuild with the defaults scored 0.98 against the original print (27 of 30 frames kept).

Models: YuNet (`yunet.onnx`, OpenCV Zoo `face_detection_yunet_2023mar`) and SFace (`sface.onnx`, OpenCV Zoo
`face_recognition_sface_2021dec`) in `$FACE_MODELS`.

## 2. Scoring frames

```python
import faceid                                   # tools/michael/faceid.py
ref = faceid.load_print()
for row in faceid.detect(rgb, 0.5):             # [x, y, w, h, 5 landmark pairs, score]
    s = float(faceid.embed(rgb, row) @ ref)
```

| Score | Meaning |
| --- | --- |
| > 0.45 | Michael (identity threshold) |
| 0.6-0.9 | Real Michael on good footage; the clean-run pipeline requires > 0.6 |
| < 0.45 | Not him, or too small, dark or turned to tell; never use as Michael |

Faces under about 24 px can't be embedded reliably; under about 60-100 px the expression landmarks are not
reliable, so small-face footage can confirm identity but cannot pass the flattery check.

- Whole file: `scan.py SRC OUT.json [step] [t0] [t1]` lists every matching face (time, score, centre, face px).
- Social clips: `onepass.py` records Michael hits at 1 fps into the social index (`michael_andre.ranges`).
- Finished edit: `review_michael.py OUT.mp4 PREFIX` crops every Michael frame onto sheets and flags frames where
  his head is cut by the frame edge.

## 3. Flattering frames: the clean-run pipeline

He talks through nearly all footage, so single "good" timestamps are not enough: slowing a window around one
good instant stretched mid-word and blink frames into five edits. The pipeline measures every native frame:

1. `clean_measure.py SRC T0 T1 OUT.npz [scale]` (MediaPipe venv): face score, MediaPipe FaceLandmarker (478
   landmarks, 52 blendshapes, head pose) on a 2x face crop, plus teeth and mouth-cavity pixel measures.
   `run_clean_all.sh` runs the standard segments in parallel under `nice`.
2. `clean_runs.py NAME...`: classifies each frame with calibrated thresholds, checks for a hand over the face
   (MediaPipe HandLandmarker), drops frames next to a blink, and merges clean frames into runs of 6 or more
   frames (safe to slow) and islands of 3-5 frames (freeze-frame only). Writes `$CLEAN_DIR/runs_draft.json`.
3. `clean_verify.py runs_draft.json`: first/middle/last and every-frame face-crop sheets per run, and a check
   that no known bad window falls inside a run.
4. **Check every frame of every run by eye.** Drop anything doubtful (one island was dropped as heavy-lidded
   just before a blink).
5. Assemble `michael_clean_runs.json` from the draft: rename `short_islands` to `freeze_frame_only`, add
   `dropped_by_eye`, `known_bad_windows`, `segments_checked`, `not_used` and `social` (below).

Thresholds were calibrated by eye on the town hall opening and close-up (`clean_stats.py` for percentiles,
`clean_calib.py` for crops per metric bin):

| Threshold | Value | Meaning |
| --- | --- | --- |
| sim | 0.60 | face print match |
| ear_min / ear_min_grin | 0.27 / 0.25 | eye aspect ratio, each eye (open eyes read 0.30-0.45); a real grin narrows the eyes |
| blink_max / blink_edge | 0.40 / 0.18 | MediaPipe eyeBlink; the edge value next to a failed-eyes frame means the lids are moving |
| look_down_max | 0.30 | eyeLookDown |
| open_closed | 0.045 | inner-lip gap / inter-ocular distance (closed 0.00-0.04, mid-word 0.08-0.36) |
| pucker_max / funnel_max | 0.25 / 0.15 | rejects "O" mouths |
| smile_closed | 0.20 | mean mouthSmile for a closed smile |
| grin | width >= 1.00 IOD, opening <= 0.46 of inner width, jawOpen <= 0.25, smiles >= 0.6, teeth >= 0.25 | a genuine grin, not wide-open talking |
| brow_inner_max / brow_outer_max | 0.22 / 0.35 | rejects raised-brow talking faces (his neutral is about 0.05) |
| yaw / pitch | |yaw| <= 60, pitch -15 to +18 degrees | |

## 4. The clean-run index

`$MICHAEL_WORK/michael_clean_runs.json` (plus a `.md` summary and review sheets next to it).

- **Time convention:** seconds from file start (`ffmpeg -ss`). `start_s` is the first clean frame, `end_s` is
  exclusive (last clean frame + 1 frame), `last_frame_s` is the last clean frame. Cut with
  `-ss start_s -to end_s` (accurate seek). Never widen a window: the frames either side fail.
- **`runs`:** 6+ clean frames, safe to slow down. Each entry: `id`, `source`, `start_s`, `end_s`,
  `last_frame_s`, `n_frames`, `fps`, `face_score_mean/min`, `label` (grin, closed smile, calm, three-quarter,
  looking off), `mouth`, `head_yaw_deg`, `head_pitch_deg`, `face_box_px` (w, h, cx, cy), `frame_size`,
  `eye_ear_min`, `mouth_open_max`, `brow_inner_max`, `segment`.
- **`freeze_frame_only`:** 3-5 clean frames. Use as a still or at real speed, never slowed.
- **`dropped_by_eye`**, **`known_bad_windows`**, **`segments_checked`** (per segment: frames, frames above 0.6,
  median face px, eyes ok, mouth ok, candidates, clean frames, runs), **`not_used`** (why a source was skipped).
- **`social`:** runs found in UFCR's social clips with the same method, each mapped back to the town hall
  moment it re-edits where possible.

**Regenerate** after new Michael footage arrives: measure the new segments with `clean_measure.py`, run
`clean_runs.py` on the old and new segment names, verify, check by eye, and merge into the index without
changing existing ids (builders cite them).

## 5. Known windows (townhall.mp4)

Clean runs (every frame checked):

| Id | Window (s) | Frames | Look |
| --- | --- | --- | --- |
| R03 | 25.692-26.235 | 13 | calm, closed mouth, looking off to frame right; face about 180 px |
| R01 | 1.418-1.877 | 11 | genuine grin, near frontal; face about 140 px |
| R04 | 8517.259-8517.593 | 8 | close-up, soft closed smile, looking off left; face about 334 px |
| R02 | 8.008-8.258 | 6 | three-quarter, soft closed smile; face about 134 px |
| (by eye) | 8513.63-8513.93 | | close-up, closed smile into a grin (lead-verified by eye) |

Freeze-frame singles: 8514.17 (close-up grin), 22.69 and 22.90 (three-quarter, calm), 8511.05 (close-up,
looking off), 8464.41 (close-up, three-quarter).

Known bad windows: 8513.1-8513.6 ("O" mouth, raised brows), 8517.0-8517.25 (eyes closed), 8.30-8.40 (mid-word),
1.17-1.30 (wide open, talking), 8516.55 (pre-blink).

Social-only runs (seconds in the social file): SOC03 `tt_7691537288982957325` 6.967-7.200 (grin), SOC15 and
SOC16 `x_2107159808902074752` 18.433-18.800 and 18.833-19.233 (looking off). Most other social runs are
regrades of the town hall windows above; use `townhall.mp4` itself for those.

## 6. Sources, best to worst

- **Town hall close-up**, 8460-8519 s: face about 370 px, scores 0.71-0.84. Best for close-ups.
- **Town hall opening**, 0-65 s: 1080p, grey suit. A 1080p copy of his 11 March ballroom opening remarks is
  in the social library as `x_2031966481412501992` (the local copies are 720p).
- **UFCR table clip** (`source/x/mardin.mp4`): scores about 0.5-0.63, every candidate frame mid-word.
- **Avoid:** the invite video (`yt/mikey_invite.mp4`: mic in frame, straight-on, caption burned in below
  y 880) and the panel clip (dark, small face). Footage where his face is 42-63 px (wide room shots) confirms
  identity only.
- **Stills:** old notes listed several lectern photos as "verified Michael stills"; two were not him and others
  score low. Don't trust a still without a face-print check, and prefer video.

## 7. Making the shot

- **Mattes:** use a solo matte: `~/UFCR_STOCK/mattes/solo_frames.npy` + `solo_masks.npy` (town hall 13.8-17.9 s,
  alone, 62 frames at 15 fps, knees up). An older full-figure matte included a seated man behind him; check
  any matte on a contact sheet for other people first.
- **Slow motion:** pick a clean run first, then slow it with `ffmpeg minterpolate=mi_mode=mci` (up to about 5x).
  Never slow a talking window, never use frame blends.
- **Grade:** gradient maps can turn his face black when the reference subject is in shadow; grade his shots at
  about half strength or with the face grade (luminance match plus tint). On faces match luminance and tint
  only, or skin blotches.
- **Look:** an on-machine reference build (`~/UFCR_ANDRE_SWAP/build_swap.py`, `beautify()`) does skin smoothing
  with eyes and mouth protected, sculpted face light, eye clarity and a 3 % slim; `portrait_light()` adds a
  face-centred falloff.
- **Framing:** crops centred on his face, whole head in frame, nothing over forehead to chin on any frame.
- **Viggle dances:** his face holds up in solo templates (scores 0.48-0.54) but fails in close-up group shots.
