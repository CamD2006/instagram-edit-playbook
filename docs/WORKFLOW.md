# Workflow

How an edit goes from a link in a message to a delivered video, and how a lead keeps several of them moving.
Roles: the **owner** sends references and gives feedback; the **lead** keeps the queue, briefs builders, reviews
and delivers; **builders** (people or agents) each build one edit in their own folder.

## 1. The queue

- One file: `~/UFCR_QUEUE.md` (template in `templates/queue.md`). Every request gets a line the moment it
  arrives, with its folder, link id and the owner's words. Download the reference straight away
  (`tools/qadd.sh`), because links and posts disappear.
- **Numbering.** Two sessions once shared the queue, so the owner set two series: one numbered Q-style
  (1, 2, 3 ... then Q14, Q15 ...), the other 1A, 2A, 3A ... up to 100A. Use your series in folder names
  (`~/UFCR_<n>A_<NAME>`) and in every message to the owner. Older folders keep their old names.
- Tell the owner the queue position when they add something.
- **Separate requests stay separate.** Two requests that look alike are two edits, each with its own look.
- A link that can't be fetched (age-gated, private, deleted) stays in the queue as blocked; ask the owner for
  the file or another link.

## 2. Pace

- Several builds can run at once, but **finish and deliver in queue order**: the owner wants a steady stream of
  finished edits, not a burst of half-done ones.
- The head of the queue gets the machine: it runs at normal priority, later items under `nice -n 15`. Review
  time goes to the head first. Deliver each edit on its own as soon as it passes review.
- On an 8-core, 16 GB machine about 3 heavy builds fit at once; when the API was dropping connections a cap of
  6 builds in queue order worked, with parked items resuming as slots freed.
- The owner sometimes sends links much faster than edits finish and asks for overnight work. Keep the queue file
  current so a fresh session can pick up exactly where the last one stopped.

## 3. Owner revisions

- A revision is redone in the same project folder and delivered to the same Dropbox folder as `<NAME>_v2.mp4`,
  `_v3.mp4`, keeping earlier versions.
- "Stop fixing old ones": don't go back and redeliver a delivered edit with fixes unless the owner asks for that
  edit. Carry the lesson forward into the next builds and into `docs/RULES.md`.
- Revision notes go into the queue line (REDO, what changed, delivered as v2).

## 4. Building one edit

1. **Receive the link.** Resolve a `tiktok.com/t/...` short link with `tools/resolve_link.sh` (curl -sI with a
   browser User-Agent; query string stripped). Instagram reels and X posts work directly with yt-dlp.
2. **Download.** `tools/qadd.sh <n> <NAME> <link> "<note>"` makes `ref/ work/ out/ assets/` and saves
   `ref/ref.mp4` with the reference's own audio. Note size, fps, duration. If the reference is variable frame
   rate, decode at a fixed fps.
3. **Read the reference.** Check its description, tags and art for extremist, occult or propaganda sources before
   planning (RULES.md 25). `tools/contact_sheet.py ref/ref.mp4 work` gives the cut list and segment sheets;
   look at the frames around every candidate and the near misses (crossfades, flashes and whip pans are missed;
   strobes fire falsely). Then look at every shot at **full size** (`--frames`), not just thumbnails.
4. **Shot map.** One row per shot: reference frames, what it shows, motion (optical flow: Farneback, or LK plus
   `estimateAffinePartial2D`, for pans and zooms), grade, every layer with its blend and opacity, text and its
   font, transitions, faces and their positions, the creator's marks to re-letter. Then the UFCR swap for each
   row. Run `tools/beat_onsets.py ref/ref.mp4` and note which cuts need snapping.
5. **Source assets** (`docs/SOURCING.md`): UFCR footage first (fresh clips), then real b-roll and public-domain
   art, Envato, and Grok images only as a last resort. Michael frames from the clean-run index only
   (`docs/MICHAEL.md`). Record everything in `assets/sources.json`.
6. **Build.** One `build.py` per edit, in stages so a crash or a dropped session never loses work:
   `cache` (decode each source window to `work/cache/*.npy`), `matte`, `test <frames>` (single frames to
   `work/test/`), `render`, `review`. Read `examples/` first. Methods that worked:
   - decode the reference once to `work/R.npy` (rgb24, memory-mapped);
   - colour per shot: move the new shot's Lab mean/std toward the reference shot, or per-channel histogram
     matching for heavy stylised grades, or a per-frame gradient map from the reference frame (duotones,
     solarised and false-colour looks); on faces match luminance and tint only;
   - grade from a clean reference frame of the same shot when the reference carries big coloured overlays, so
     the overlay colour doesn't bleed into the footage;
   - draw overlays, glowing eyes and the gator shield **after** the grade so they keep their colour;
   - screen blends for double exposures; ORB homography to carry a repainted sign across moving frames;
   - slow motion with `ffmpeg minterpolate` (mci), never frame blends;
   - when the reference is 15 fps or lower, render at 30 fps so cuts can land on onsets;
   - encode by piping rgb24 into ffmpeg with the reference audio mapped:
     `ffmpeg -f rawvideo -pix_fmt rgb24 -s WxH -r FPS -i - -i ref/ref.mp4 -map 0:v -map 1:a -c:v libx264
     -crf 17 -pix_fmt yuv420p -c:a copy -shortest -movflags +faststart out/<NAME>.mp4`
     at the reference's size, fps and length.
7. **Self-review** (builder): `work/review.png` with the reference frame and ours side by side for every shot
   (mid-shot), labelled with frame ranges; full-size comparisons for every faint layer; then a short report
   (format in `docs/AGENT_PROMPTS.md`).
8. **Lead review** (section 6), fixes, then **delivery** (section 5).

## 5. Delivery (lead only)

`tools/deliver.sh out/<NAME>.mp4 <NAME> build.py assets/sources.json` does all of this:

- `~/Downloads/<NAME>/` with `<NAME>.mp4`, `build.py` and `sources.json` (or `sources.txt`). Check the name
  isn't already taken by another edit first; a collision once overwrote a delivered folder.
- A phone copy `<NAME>_phone.mp4` under 30 MB when the full file is bigger (the script aims for about 27 MB).
- Dropbox through rclone: `rclone copy ~/Downloads/<NAME> "<remote>:UFCR Back/<NAME with spaces>"` and
  `rclone link` for a share link. The remote is configured once with `rclone config`; its config and tokens stay
  out of every repo and message.
- The message to the owner: the edit number and name, the link, one or two lines on what was swapped and any
  compromise. No emoji, no em dashes.
- Sending a file straight to the owner's phone through a chat upload fails above about 5 MB ("Socket is
  closed"): send a preview of 4 MB or less (540 px wide, about 0.8 Mbps for 30 s) and put the full file on Dropbox.
- Update the queue line: DELIVERED, Dropbox folder, versions.

## 6. Lead review checklist

Run before every delivery, on the final file, not on the builder's say-so:

1. **Contact sheets.** `tools/contact_sheet.py out/<NAME>.mp4 work/final` and the builder's `review.png`;
   compare shot by shot with the reference, including faint layers, at full size where in doubt.
2. **Michael, every frame.** `tools/michael/review_michael.py out/<NAME>.mp4 work/mreview`: look at every face crop.
   Eyes open, mouth closed / closed smile / real grin, no "O" or mid-word mouth, no raised-brow talking face.
   Any frame flagged EDGE means his head is cut by the frame edge: fix it.
3. **Text over faces and the shield.** On the same crops and the contact sheets: no caption, logo or text box
   touches his face (forehead to chin) on any frame; no text across the gator shield.
4. **Beat check.** `tools/beat_onsets.py ref/ref.mp4 --fps <out fps> --cuts <our cut frames>` (or detect cuts on
   the output): every cut within 1 frame of a strong onset, or a reason in the report.
5. **Handle and privacy grep.** `tools/publish_check.sh <project> ~/Downloads/<NAME> -- <reference account name>`:
   no creator handle or name in files, scripts, sources or MP4 tags; no emails, tokens or home paths.
6. **Rules pass.** Gator shield (not the eagle) with true colours; no banned clip; no blackletter for UFCR words;
   no foreign or Confederate flags; nothing from an extremist reference; stock watermarks gone; legible copy.
7. **Spec.** Same size, fps, duration and audio as the reference (`ffprobe`).

## 7. Common failure modes

| Problem | Fix |
| --- | --- |
| The API connection drops mid-build ("socket closed", the agent stops) | Builds are staged and cached, so nothing is lost. Resume the same agent if possible; otherwise start a fresh agent with the same brief and tell it to reuse `work/` and `assets/` (list what exists) and continue from the last finished stage. |
| zsh does not word-split unquoted `$vars` (`set -- $spec`, `for x in $list`), so loops silently do nothing | Call yt-dlp once per clip, use arrays (`list=(a b c)`) or `${=var}`. Command substitution `$(...)` does split. |
| yt-dlp: "Sign in to confirm you're not a bot" | Wait an hour and retry. Never use the owner's browser cookies. |
| Brave asks where to save each download, or downloads land as hidden `.com.brave.Browser.*` files in ~/Downloads | Look for the hidden temp file; a finished one is complete (zip or MP4). Don't click through prompts you weren't asked to accept. |
| A wait loop never ends: `until ! pgrep -f build.py` from a shell matches the waiting shell's own command line | Wait on the output file or a log line (`until grep -q OUT.mp4 log`), or on a PID (`while kill -0 $pid`). This once cost an hour of idle renders. |
| The external footage drive throws write I/O errors | Treat it as read-only; write only under your project folder in ~. |
| The machine swaps | At most 2 workers per build, `nice`, stream frames, memory-map `R.npy`, never two rembg processes at once. |
| A delivered folder name collides with another edit | Check `~/Downloads/<NAME>` and the Dropbox folder before delivering; pick a distinct name. |
| Overlay colour bleeds into the graded footage | Grade from a clean reference frame of the same shot. |
| Michael's face goes black under a gradient map | Half-strength grade or the face grade for his shots. |
| Signature colours (glowing eyes, banners, the shield) wash out | Draw them after the grade. |
| Grok silently drops prompts or makes a text-only result | One prompt at a time; confirm an attached image's thumbnail before submitting. |
| Variable-frame-rate reference | Decode at a fixed fps to an npy and work on that. |
| A stock watermark appears after grading | Check every clip graded and inverted before it goes in. |
