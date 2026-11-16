---
name: poster-master
description: Design pro social-media posters/flyers (IG 4:5, story, square) that look made by a top graphic designer, not AI — UFCR house style (halftone/line-screen cutouts, stickers, tape bars, grunge) plus 10+ other styles, rendered with the local HTML→Chrome engine and print fx. Use for any "make a poster/flyer/graphic for <event>", "N versions of a graphic", or poster assignments.
---

# poster-master

Home: `/Volumes/FOOTAGE/Editor/poster-master`. **Read `docs/PLAYBOOK.md` first.** It covers:
- the house style
- the AI tells to avoid
- craft numbers
- the engine API
- gotchas

The reference standard is the posted UFCR posters in `~/ufcr-website/assets/images/events/`. Open a few before designing.

## Quick start for a new job
1. **Set up the job.** `mkdir -p jobs/<job>/{assets,build/fx,out}`. Put the org logo in `brand/<org>/`. If you only have a JPG, key it to PNG (see `brand/ucfgop`). Ask for the logo if you don't have it.
2. **Get the art.**
   - Find and download: `python3 engine/commons.py search "..."` then `get "File:..." assets/x.jpg`. Use real photos (PD/CC).
   - Cut out the subject: `python3 engine/cutout.py assets/x.jpg assets/cut_x.png`.
3. **Treat the art.** Write `build/prep.py`; copy it from `jobs/ucfgop-election-watch/build/prep.py`. It uses `fx.bw`, `halftone`, `linescreen`, `sticker`, `torn`, `grunge`, `duotone`.
4. **Build a page.** Write `build/vNN.html`. The ten worked examples in `jobs/ucfgop-election-watch/build/v01–v10.html` each use a different style; start from the closest one.
5. **Render.** `python3 engine/render.py build/vNN.html out/<Name>_VNN --grain .045 [--safe]`.
6. **Review.** Look at every render, fix it, and re-render until it would pass next to the UFCR posts.
7. **Deliver.** Send each version as it is approved, one at a time:
   - `rclone copyto out/X.jpg "<remote>:UFCR/<Job Folder>/X.jpg"`
   - SendUserFile
   - At the end, a contact sheet.

## Rules
- **Learn from references; never recreate them.** Sam's feedback (2026-11-03): the posted UFCR posters and any reference he sends are for learning, not templates. Before designing:
  - Read `refs/NOTES.md`.
  - Pick 2–3 *moves* from different references.
  - Build a new layout around this job's own idea.
  - Run a side-by-side test: if a version could pass as a remake of one reference or past post, redo it.
  - When Sam sends a new reference, add its moves to `refs/NOTES.md` first.
- Use only real event facts. Never invent speakers or perks. Keep "free food" as "free food", not "dinner".
- Every version is a distinct style. Use one strong idea per poster and three type levels at most.
- Put the org logo on every version.
- Don't make photoreal AI fakes of real people. Use real photos, or obviously graphic treatments.
