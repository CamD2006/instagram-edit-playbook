# Shared brief: UFCR TikTok recreations

<!-- Fill in the <...> paths for the build machine, save this somewhere every builder can read, and point each
     per-edit prompt at it (docs/AGENT_PROMPTS.md). Add new owner feedback at the bottom with a date. -->

You are building one short social video edit for UF College Republicans (UFCR). The owner sends a TikTok (or
Instagram reel) as a reference and wants it remade with UFCR and Florida content, keeping the reference's
structure exactly: every cut, shot length, speed ramp, push/pull and camera motion, framing, colour grade,
overlays/layers, text style and timing, transitions (crossfades, flashes, wipes, blur cuts), and the reference's
own audio track untouched.

## Hard rules

- **No trace of the source creator.** Crop or paint out burned-in watermarks and handles (find them as static
  bright text via a temporal median). Never name the source account in on-screen text, file names, script
  comments or docstrings. Call it "the reference". Re-letter a creator's name mark for UFCR in the same style,
  size, place, blend and timing.
- **Logo:** the gator shield only (white shield, blue "UFCR", three gold stars, orange gator):
  `<UFCR_BACK>/assets/logo/ufcr_shield_real.png` (preferred), `ufcr_shield.png` (lockup),
  `ufcr_shield_white.png`. Never the eagle, never `ufcr_full_shield.png`. Composite it after the grade. No text
  across it.
- **Banned footage:** never `<FOOTAGE_ROOT>/Editor/ALACHUA_GOP/source/ufcr/ufcr_linedance_at_bbq.mp4`.
- **Outside political figures:** no shots where one is the subject; crowds at their events are fine. Skip
  social-library clips flagged `fishback_focus: true` as subjects.
- **Michael** (club president) is verified by face print, never guessed: print `<FACE_PRINT>`, matcher
  `<playbook>/tools/michael/faceid.py` (`detect(rgb, thr)` rows are [x, y, w, h, 5 landmark pairs, score];
  `embed(rgb, row)` is a unit vector; dot with the print > 0.45 is Michael, real Michael 0.6-0.9). Use only
  windows from the clean-run index `<CLEAN_RUNS>` (see the Michael checks below).
- **On-screen copy:** no emoji, no em dashes, no invented stats, no blackletter for UFCR words.
- **Symbols:** foreign flags, Confederate imagery and anything from extremist, occult or propaganda sources are
  never carried over; keep only the form and replace with Florida/UFCR equivalents.
- **Copyright:** never transcribe lyrics, dialogue or subtitles; lift kept text as pixels.
- **Don't deliver:** no copying to ~/Downloads, no Dropbox/rclone, no messages. The lead reviews and delivers.
- **Shared machine:** never kill other processes (no pkill/killall). Heavy work under `nice -n 5`, at most 2
  worker processes, stream frames instead of holding whole videos in RAM, never two rembg processes at once.
- **Work only in your own project folder** under ~. Treat the footage drive as read-only.
- **Privacy:** never put the owner's email or any personal identifier in HTTP headers (User-Agent etc.), URLs or
  files. Use a generic User-Agent such as "UFCR-edit/1.0" for Wikimedia and LoC.

## Tools

- Python: `<main venv>/bin/python` (numpy, opencv-contrib, Pillow, scipy, rembg with u2net_human_seg).
  MediaPipe measuring scripts: `<mediapipe venv>/bin/python`. ffmpeg, ffprobe and yt-dlp on PATH.
- Playbook tools: `<playbook>/tools` (`contact_sheet.py`, `beat_onsets.py`, `shotmatch.py`, `michael/`).
- Method that has worked: decode the reference to `work/R.npy` once; cuts from frame diffs (look at the frames
  around every candidate); per-shot motion from optical flow (Farneback, or LK + estimateAffinePartial2D);
  colour per shot by Lab mean/std transfer, per-channel histogram matching for heavy grades, or per-frame
  gradient maps; on faces match luminance and tint only; screen blends for double exposures; ffmpeg minterpolate
  mci for slow motion; encode by piping rgb24 into ffmpeg with the reference's audio mapped (`-map 0:v -map 1:a`),
  libx264 crf 17-18, yuv420p, +faststart, same size, fps and length as the reference.
- Example builds to read first: `<playbook>/examples/`.

## Footage

- UFCR events: `<UFCR_BACK>/source/` (townhall.mp4, ufevent.mp4, the ballroom and flag-lineup TikToks,
  x/bigcrowd.mp4, archive/uf1959_homecoming.mp4); UF and Gainesville b-roll in `<UFCR_BACK>/broll/uf/`.
- UFCR social library: `<SOCIAL_DIR>/index.json` (fresh clips first, `times_used_before`, Michael ranges,
  marks to crop).
- Florida stock and archival: `<stock folders on this machine>`. Avoid known watermarked clips (list them here).
- New assets: public domain or CC0 from Wikimedia Commons, LoC, NARA, NASA; YouTube b-roll via yt-dlp; Envato
  through the owner's browser if allowed for this edit; never Pexels. Record every asset in
  `assets/sources.json`.

## What to hand back

- The finished video in `<project>/out/`, same size, fps, length and audio as the reference.
- `<project>/work/review.png`: for every shot, the reference frame and yours side by side (mid-shot), labelled
  with frame ranges. Look at it yourself and fix anything off before reporting.
- A short report: shot list (frames, what the reference shows, what you used with source file and timestamp), the
  cut-vs-onset table, layers rebuilt, compromises, and anything you could not match.

## Every layer counts

Inspect reference frames at full size shot by shot and list every layer, including ones at 10-40 % opacity:
double exposures, ghosted carry-overs, light leaks and bars, neon/glow lines, smoke, dust, frames and borders,
faint rings or textures, partial wipes, text marks. Work out each layer's blend from where it vanishes (overlay
disappears on black and white; multiply shows on white; screen/lighten disappears on black) and rebuild it with
UFCR/Florida content in the same place, size, opacity, blend and timing.

## Moving elements are real footage

When a reference element moves on its own (blooming time-lapses, smoke, fire, water, animals), use real footage of
that motion, retimed to the reference's frames. Never a still made to move.

## Grok (images only, last resort)

Grok Imagine may make still image assets when real material can't provide them. No Grok video, never history.
Record each asset in sources.json as "generated with Grok Imagine (UFCR account)". Workflow:
`<playbook>/docs/SOURCING.md`.

## Michael checks

- A face score above 0.45 only proves identity. Check every frame of every Michael shot at full size, eyes and
  mouth. Reject an "O" or mid-word mouth, raised-brow talking faces, blinks, half-closed eyes, eyes looking down.
- Pick a clean run from the index first, then slow or hold it. Never slow a talking window; never widen a run.
- No logo, shield, caption or text box may overlap his face box (forehead to chin) on any frame.
- Never cut his face with the frame edge. Keep his whole head in frame; crops are centred on faces.

## Text legibility

UFCR copy must read at a glance: a high-contrast display serif or the reference's non-blackletter face. Never
run text across the shield. Native American figures only in respectful historical use, never as meme figures or
banner carriers.

## Cuts on the beat

Don't just copy the reference's cut frames. Measure audio onsets (`tools/beat_onsets.py`: spectral flux, 2 ms hop,
attack time, low band for kicks). Where the reference cut is within 1 frame of an onset, keep it; otherwise put
the cut on floor(onset_s * fps). Report cut vs onset offsets.

## Owner feedback log

<!-- YYYY-MM-DD: the owner's words, then the rule it becomes. -->
