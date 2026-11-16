# UFCR video and photo playbook

How UF College Republicans' videos and graphics are made. **Video:** the "remake this TikTok" edits (everything below). **Photo:** posters, carousels and letterhead, in [`posters/`](posters/README.md).

It is written so another person or another Claude
session can run the whole thing without the original conversation.

The owner (a UFCR officer) sends a link to a short reference edit. We rebuild it shot for shot, keeping its cuts,
motion, grades, layers, text timing and its own audio, but with UFCR, UF and Florida content: club events, the
club president, the gator shield, Florida places, nature and history. A lead keeps the queue, briefs builders,
reviews every frame and delivers.

## What's here

| Path | Contents |
| --- | --- |
| `docs/RULES.md` | Every hard rule and owner preference, each with the reason. Read first. |
| `docs/WORKFLOW.md` | The queue, pace, revisions, the build method, delivery, the lead's review checklist, common failures. |
| `docs/AGENT_PROMPTS.md` | Template for briefing a builder agent, report format, one real anonymised prompt. |
| `docs/SOURCING.md` | Where footage comes from: UFCR masters, the UFCR social library and how to rebuild it, YouTube, public domain, Envato, Grok, Viggle, Florida subjects that worked, cleared claims. |
| `docs/MICHAEL.md` | Face print, frame scoring, the clean-run index and the known good and bad windows. |
| `docs/CATALOGUE.md` | Edit styles done so far and techniques worth reusing. |
| `tools/` | Configurable scripts: contact sheets and cuts, beat onsets, the render engine, face ID, clean runs, the social library crawler and indexer, queue and delivery helpers. See `tools/README.md`. |
| `examples/` | Four scrubbed build.py files from delivered edits (21A collage, 36A reptile macro, 40A sticker pop, 41A kinetic type), each with a header saying what it was. |
| `templates/` | `edit_brief.md` (the shared builder brief, generic) and `queue.md`. |
| `posters/` | **Photo playbook.** Poster/carousel/letterhead engine (HTML -> Chrome -> print fx), house-style playbook, reference notes, and the build scripts of every delivered poster job. See `posters/README.md`. |

No footage, audio, images, face prints, face crops, credentials or rclone config are in this repo, and none may be
added (`.gitignore` blocks the media types; run `tools/publish_check.sh .` before every push).

## The workflow, end to end

1. **Receive a link.** The owner sends a TikTok, Instagram reel or X post, often with a note ("make it a JOIN
   UFCR edit", "keep the intro"). Add it to the queue immediately with the owner's exact words.
2. **Resolve short links.** `tiktok.com/t/...` links redirect; resolve them with
   `curl -sI -A "<browser User-Agent>" <link>` and read the `location:` header (`tools/resolve_link.sh`). Strip the
   query string; it carries the sharer's id.
3. **Download with yt-dlp** into `~/UFCR_<n>_<NAME>/ref/ref.mp4` with the reference's own audio
   (`tools/qadd.sh` makes the folders, downloads and queues in one step).
4. **Contact sheet and cut detection.** `tools/contact_sheet.py ref/ref.mp4 work` writes the cut list and segment
   sheets. Check the frames around every cut candidate, then every shot at full size. Check the reference's tags
   and art for content that must not carry over.
5. **Shot map.** For every shot: frames, content, motion, grade, every layer (down to 10-40 % opacity) with its
   blend, text, transitions, faces, creator marks. Measure onsets with `tools/beat_onsets.py` and mark the cuts
   that need snapping. Then write the UFCR swap for each row.
6. **Source assets.** UFCR footage first (fresh clips from the social library), real b-roll and public-domain
   art, Envato, Grok images only as a last resort. Michael only from the clean-run index.
7. **Build.** One staged `build.py` per edit (cache, matte, test frames, render, review), rendering frames in
   Python/OpenCV and piping rgb24 into ffmpeg with the reference audio mapped. Same size, fps and length as the
   reference. A builder agent gets the shared brief plus a per-edit prompt (`docs/AGENT_PROMPTS.md`).
8. **Review.** The builder checks `work/review.png` (reference vs ours per shot). The lead then runs the checklist
   in `docs/WORKFLOW.md`: contact sheets, a face crop of every Michael frame, text over faces, the beat check and
   the handle grep.
9. **Deliver.** The lead copies to `~/Downloads/<NAME>/`, makes a phone copy under 30 MB, uploads with rclone to
   `<remote>:UFCR Back/<NAME>` and sends the owner the link (`tools/deliver.sh`). Deliver in queue order.

## Environment

- **macOS** (the tools use `/System/Library/Fonts` for labels and `videotoolbox` decoding in places; both have
  fallbacks or are easy to change). An 8-core, 16 GB machine runs about three builds at once.
- **ffmpeg** and **ffprobe**, **yt-dlp**, **rclone** (lead only), `curl`, zsh.
- **Main Python venv** (3.12): numpy, opencv-contrib-python-headless, Pillow, scipy, rembg (with the
  `u2net_human_seg` and `birefnet-general-lite` models), onnxruntime; optional psd-tools.
- **MediaPipe venv** (3.12): mediapipe 0.10.21 (it pins numpy 1.x, so it lives apart), numpy, opencv-python.
  Used only by the `clean_*` Michael measuring scripts.
- **Models:** YuNet and SFace ONNX files from the OpenCV Zoo (`$FACE_MODELS`); MediaPipe `face_landmarker.task`
  and `hand_landmarker.task` (`$MP_MODELS`).
- **Footage drive:** the UFCR masters and b-roll (`$FOOTAGE_ROOT/Editor/UFCR_BACK`), read-only in practice.
- **Browser access** (lead): the owner's browser sessions for X search, Envato, Grok and Viggle. Never copy
  cookies or credentials out of it.

## Quick start

```sh
# 1. environments
python3.12 -m venv ~/venvs/ufcr && ~/venvs/ufcr/bin/pip install numpy opencv-contrib-python-headless pillow scipy rembg onnxruntime
python3.12 -m venv ~/venvs/ufcr_mp && ~/venvs/ufcr_mp/bin/pip install mediapipe==0.10.21 opencv-python
brew install ffmpeg yt-dlp rclone

# 2. point the tools at this machine (see tools/config.py for every variable)
export FOOTAGE_ROOT=/Volumes/<drive>
export FACE_MODELS=~/models/face MP_MODELS=~/models/mediapipe
export FACE_PRINT=~/faceprint/michael_ref.npy        # never inside a git repo
export MP_PY=~/venvs/ufcr_mp/bin/python

# 3. one-time: build Michael's face print and check its crop sheet by eye
~/venvs/ufcr/bin/python tools/michael/build_faceprint.py "$FACE_PRINT"

# 4. a new edit
tools/qadd.sh 48A REPTILE "https://www.tiktok.com/t/<id>/" "reptile macro montage -> Florida reptiles"
cd ~/UFCR_48A_REPTILE
~/venvs/ufcr/bin/python ~/ufcr-edit-playbook/tools/contact_sheet.py ref/ref.mp4 work
~/venvs/ufcr/bin/python ~/ufcr-edit-playbook/tools/beat_onsets.py ref/ref.mp4 --cuts-json work/cuts.json
#    write the shot map, fill in templates/edit_brief.md once, brief a builder with docs/AGENT_PROMPTS.md
#    ... build.py renders out/UFCR_48A_REPTILE.mp4 and work/review.png ...

# 5. review and deliver (lead)
~/venvs/ufcr/bin/python ~/ufcr-edit-playbook/tools/michael/review_michael.py out/UFCR_48A_REPTILE.mp4 work/mreview
~/ufcr-edit-playbook/tools/publish_check.sh . -- <reference account name>
RCLONE_REMOTE=<remote> ~/ufcr-edit-playbook/tools/deliver.sh out/UFCR_48A_REPTILE.mp4 UFCR_48A_REPTILE build.py assets/sources.json
```

## Keeping it current

When the owner gives new feedback, add the rule to `docs/RULES.md` (with the date and the reason) and to the
"Owner feedback log" in the filled-in brief, so every later build picks it up.
