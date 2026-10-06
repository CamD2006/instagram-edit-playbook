# tools

Cleaned copies of the scripts the edits were built with. Every path goes through `config.py`, and every value
there can be overridden with an environment variable of the same name. Typical setup:

```sh
export FOOTAGE_ROOT=/Volumes/<your drive>      # holds Editor/UFCR_BACK and the b-roll libraries
export RCLONE_REMOTE=<remote>                   # only the lead needs this, for delivery
# optional: FACE_MODELS, MP_MODELS, FACE_PRINT, MICHAEL_WORK, UFCR_STOCK, SOCIAL_DIR, CRAWL_DIR, UFCR_QUEUE
```

Two Python environments (see the main README): the main venv (numpy, opencv-contrib, Pillow, scipy, rembg) runs
everything except the `clean_*` measuring scripts, which need the MediaPipe venv (mediapipe 0.10.21 pins numpy 1.x).

Nothing in here contains footage, a face print, credentials or rclone config, and it never should.

## Top level

| Script | What it does |
| --- | --- |
| `config.py` | Paths and the label font. Read it first. |
| `resolve_link.sh LINK` | Turns a `tiktok.com/t/...` short link into the full video URL with `curl -sI` and a browser User-Agent, query string stripped (it carries the sharer's id). |
| `qadd.sh NUM SUFFIX LINK "note"` | Makes `~/UFCR_<NUM>_<SUFFIX>/{ref,work,out,assets}`, downloads the reference to `ref/ref.mp4` with yt-dlp, appends a QUEUED line to the queue. |
| `contact_sheet.py VIDEO OUTDIR` | Cut list (`cuts.json`) and segment sheets (first/middle/last frame of every segment). `--grid N` for an even contact sheet, `--frames a,b` for full-size frames. |
| `beat_onsets.py REF` | Spectral-flux onsets (2 ms hop, attack time, full and low band) and a cut-vs-onset table with keep/snap per cut. `--onsets` lists onsets; `--fps` for a different output rate; `--cuts-json` takes `contact_sheet.py`'s list. |
| `shotmatch.py` | The shared rendering engine from the third batch: an `Edit` holds the reference, shots on reference frame numbers, grades (`hist`, `gmap`, `face`, `mix`), flash following, a finishing pass, `check()` review sheets and `encode()` with the reference audio. |
| `publish_check.sh PATH... [-- words]` | Greps for @handles, emails, phone numbers, tokens, home paths and any extra words (the reference account's name), and prints MP4 container tags. Run on a delivery folder and on this repo before anything leaves the machine. |
| `deliver.sh OUT NAME [files]` | Lead only. `~/Downloads/<NAME>/`, a phone copy under ~28 MB if needed, `rclone copy` to `$RCLONE_REMOTE:UFCR Back/<NAME>` and a share link. |

## michael/ (face ID and clean runs)

| Script | What it does |
| --- | --- |
| `faceid.py` | YuNet detection + SFace embedding. `detect(rgb, thr)`, `embed(rgb, row)`, `load_print()`. Score = dot with the print; > 0.45 is Michael, real Michael scores 0.6-0.9. |
| `build_faceprint.py OUT.npy [SRC T0 T1 N]` | Builds the face print (defaults: townhall.mp4, 0-65 s, 30 frames) and a sheet of the crops used. A rebuild with the defaults matched the original print at 0.98. |
| `scan.py SRC OUT.json [step t0 t1]` | Every face matching the print, sampled every `step` seconds. |
| `flatter.py SRC T0 T1 FPS OUT.json` | Quick per-frame flattery scores from YuNet landmarks (mouth cavity, eye contrast, yaw, chin). Older and rougher than the clean-run pipeline; use it to shortlist. |
| `clean_measure.py SRC T0 T1 OUT.npz [scale]` | Every native frame: face score, MediaPipe landmarks, 52 blendshapes, head pose, teeth and mouth-cavity pixels. MediaPipe venv. |
| `clean_metrics.py` | Turns a measurement into per-frame metrics (eye aspect ratio, lip gap, grin width, brows, yaw/pitch). Library. |
| `clean_stats.py NPZ [t0 t1 ...]` | Percentiles of every metric, then frame rows for given windows. For calibrating thresholds. |
| `clean_calib.py OUT.png METRIC EDGES FILTER NPZ...` | Sample face crops per metric bin, to set a threshold by eye. |
| `clean_runs.py NAME...` | Classifies every frame, checks hands over the face, merges clean frames into runs (>= 6 frames) and short islands (3-5), writes `runs_draft.json`. |
| `clean_verify.py RUNS.json` | First/middle/last and every-frame face-crop sheets per run, and a check that no known bad window sits inside a run. |
| `clean_sheet.py` | Face-cropped labelled sheets of exact frames. Library. |
| `run_clean_all.sh` | Runs `clean_measure.py` over the standard segments in parallel under `nice`. |
| `review_michael.py OUT.mp4 PREFIX` | Lead review of a finished edit: a face crop of every frame where Michael matches, and a list of frames where his head is cut by the frame edge. |

Models: `yunet.onnx` (OpenCV Zoo `face_detection_yunet_2023mar.onnx`) and `sface.onnx` (OpenCV Zoo
`face_recognition_sface_2021dec.onnx`) in `$FACE_MODELS`; `face_landmarker.task` and `hand_landmarker.task`
(MediaPipe model bucket) in `$MP_MODELS`.

## social/ (UFCR social footage library)

Rebuild order (details in `docs/SOURCING.md`):

1. `x_collect.js` in the browser on the X search `from:UFCR filter:videos`, saved as `$CRAWL_DIR/xlist.txt`.
2. `x_download.sh`, `tt_download.sh`, `ig_download.sh`: one yt-dlp call per post into `$SOCIAL_DIR`.
3. `run_all.py` (safe to run 2 at once): `onepass.py` per clip (1 fps pHashes, cut estimates, static-overlay
   boxes, Michael face hits) plus `sheet.py` contact sheets.
4. `ref_hash.py LIST OUTDIR` over the local library, then `dedupe.py OUTDIR $SOCIAL_DIR/dedupe.json`.
5. Look at every sheet and record by-eye notes with `note.py` (JSON lines on stdin: `desc`, `tags`, `kind`,
   `michael_note`, `fishback_focus`, `marks`, `moments`, `dup_of`).
6. `build_index.py` writes `index.json` with `times_used_before`, `fresh`, Michael ranges and duplicates.
7. Michael in social clips: `mich_measure.sh <ids>`, `mich_runs.py`, `mich_sheets.py`, then check every frame by eye.

`vhash.py` is the shared probe and perceptual-hash library.
