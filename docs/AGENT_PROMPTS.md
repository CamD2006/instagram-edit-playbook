# Briefing a builder

A builder (a person or a Claude agent) gets two things: the shared brief (`templates/edit_brief.md`, filled in
for this machine and saved somewhere every builder can read) and a per-edit prompt. The per-edit prompt is short
and specific; the brief carries the standing rules so they don't drift between prompts.

The lead writes the per-edit prompt after looking at the reference: download it, run
`tools/contact_sheet.py`, look at the shots, and check the reference's tags and art for content that must not
carry over.

## Template

```text
You are building edit <NUM>, a UFCR (UF College Republicans) remake of a <TikTok / Instagram> reference edit.
First read the shared brief: <path to edit_brief.md>. Follow every rule in it, especially: <the sections that
matter most for this edit, e.g. every layer counts, motion stays motion, Michael checks, cuts on the beat>.

**Project:** ~/UFCR_<NUM>_<NAME>. The reference is ref/ref.mp4 (<W>x<H>, <fps> fps, <frames> frames, <s> s, with
audio). Contact sheet: work/<sheet>. Rough cuts: <list>. Measure the shots properly yourself.

**What the reference is:** <one line on the overall style>. Shot by shot:
- <shot or segment>: <what it shows, grade, motion>;
- ...
- <the creator's mark or watermark, where and when>.
<Faint layers you noticed: partial overlays, waveform lines, ghosted carry-overs, borders.>
<Content that must not carry over, said neutrally: flags, symbols, propaganda, game characters.>

**The UFCR remake:** keep the structure, timing, grades, motion and every layer; swap the content:
- **<shot>:** <UFCR / Florida replacement, real footage, which source to try first>;
- ...
- **Text:** <exact copy: JOIN UFCR / PATRIOTS NEEDED / TUESDAYS AT 6:30 PM / UFCR.ONLINE>, in <font guidance;
  never blackletter>, never across the shield or over Michael's face.
- **End / creator mark:** replaced by <the gator shield / a re-lettered UFCR mark> in the same <glow, blur-in,
  fade, position, size>.
<Sourcing: which folders and libraries to use first; fresh clips from the social library; Grok only for
<named elements> if nothing real fits; no Pexels.>
<Michael: needed or not; if needed, clean runs from the index only.>

**Cuts:** measure the audio onsets (brief: "Cuts on the beat"). Keep reference cuts within 1 frame of an onset and
snap the rest to floor(onset_s * fps). <Frame duration at this fps. Whether rendering at a higher fps is allowed.>

**Output:** out/UFCR_<NUM>_<NAME>.mp4 (<W>x<H>, <fps> fps, reference audio copied unchanged), build.py (no source
account names anywhere), assets/sources.json, and work/review.png comparing reference and ours for every shot.

Stability: heavy steps under nice -n 5, at most 2 worker processes, keep tool outputs small, write build.py in
stages with caches so a dropped connection loses nothing. No emoji or em dashes in on-screen text or files.
Never put the owner's email or any personal identifier in HTTP headers, URLs or files. Never kill other
processes. Don't deliver anywhere.

When done, report: the output path, the shot list (reference frames, what the reference shows, what you used with
source file and timestamp), the cut-vs-onset table, every layer and how you rebuilt it, and any compromises or
things you could not match.
```

## Writing tips

- Describe the reference concretely, shot by shot, with frame numbers. The builder will still measure it, but a
  good description stops them missing a layer.
- Name the replacement for every element, including the creator's mark and any faint layer.
- Say what must not carry over, neutrally and specifically ("the runic marks on the end portrait become the
  gator shield"), without repeating slogans or names from the reference.
- Give the exact on-screen words. The owner's own wording wins.
- For a revision, quote the owner's feedback verbatim and say exactly what changes and what stays.
- For a resumed or restarted build after a dropped connection, list what already exists in `work/` and
  `assets/` and say which stage to continue from.

## Report format the lead expects

1. Output path, size, fps, duration (`ffprobe` line).
2. Shot list table: reference frames | reference shows | ours | source file and timestamp.
3. Layers: each faint layer, its blend and opacity, what replaced it.
4. Cut-vs-onset table from `tools/beat_onsets.py`, with kept and snapped cuts.
5. Michael frames used (index ids and windows), if any.
6. Assets added (with licences) and anything generated.
7. Compromises and anything not matched.

## A real example (anonymised)

This is the prompt that built 36A, with the brief path generalised and the creator's mark not named.

```text
You are building edit 36A, a UFCR (UF College Republicans) remake of a TikTok reference edit. First read the
shared brief: <path to edit_brief.md>. Follow every rule in it, especially these sections: hard rules, every layer
counts, moving elements must be real footage, Grok (image only, last resort), Privacy, Michael checks, text
legibility and cuts on the beat.

**Project:** ~/UFCR_36A_EDIT. The reference is ref/ref.mp4 (1920x1080, 15 fps, 295 frames, 19.67 s, with audio).
A contact sheet with every 4th frame is at work/contact.png. My rough cut detection (frame-diff above 25) found
cuts at 0, 34/35, 53/54, 57-68 (rapid), 75, 77, 80, 95, 114, 117/118, 136-138, 144, 153/154, 172-188 (rapid),
195-200, 215, 234, 237/238, 244, 257/258, 263, 272/273. Measure the shots properly yourself.

**What the reference is:** a macro reptile montage with stylised grades. The sequence plays twice, then ends on the
creator's mark:
- a dark close-up of a reptile eye whose iris glows red, then green;
- a gecko foot with blue-striped toes on black;
- a white line-art / sketch treatment of toe pads on a surface;
- a green-tinted sketch of a gecko head with a lens-flare sweep;
- a gecko with its mouth open on a branch (gold grade), then a high-contrast version;
- an extreme close-up of a gecko licking its eye;
- a posterised cyan and pink chameleon;
- the creator's glowing two-letter mark on black (about 276-294).
There is a faint audio-waveform line at the bottom centre of several shots (for example frames 0-35 and 40-52).
Carry it as a layer.

**The UFCR remake:** keep the structure, timing, grades, motion and every layer, and swap the content for Florida
reptiles, all real footage:
- **Glowing eye:** an American alligator eye at night, or a Florida reptile eye, with the same red-to-green iris glow.
- **Foot shot:** a gator foot or claw, or a Florida anole or house-gecko foot, on black.
- **Sketch shots:** the same line-art and green sketch treatments applied to Florida anole or gecko footage.
- **Open mouth:** an alligator gaping, or a Florida anole or gecko with its mouth open.
- **Eye lick:** a gecko licking its eye. Mediterranean or Indo-Pacific house geckos and tokays live in Florida, so
  real gecko macro footage is fine.
- **Chameleon:** the Florida green anole is the natural swap, since it changes colour too. Give it the same
  posterised cyan/pink treatment.
- **End:** the creator's mark is replaced by the UFCR gator shield (never the eagle) in the same glow, blur-in and
  fade, plus a small legible "JOIN UFCR" under it, never touching the shield.
Source real footage from YouTube (yt-dlp; if it hits the bot check, try other clips or the shared stock folders
~/UFCR_STOCK and earlier edit asset folders). Don't use Pexels. Crop out or avoid any creator handles or watermarks
in the sources. No Michael is needed, since the reference has no person. If you do add him, the Michael checks apply.

**Cuts:** measure the audio onsets (the brief's "Cuts on the beat" section). Keep reference cuts that sit within 1
frame of an onset and snap the rest. The video is 15 fps, so one frame is 66.7 ms: be exact. You may render at
30 fps if that lets cuts land closer to the beat, but keep the same duration and frame size, and copy the reference
audio unchanged.

**Output:** out/UFCR_36A_REPTILE.mp4 (1920x1080, reference audio copied bit-for-bit), build.py (no source account
names; the reference creator's handle must not appear anywhere), assets/sources.json, and work/review.png comparing
reference and ours for every shot.

Stability: run heavy steps under nice -n 5, keep tool outputs small (print summaries, never big dumps), write
build.py in small steps. No emoji or em dashes in any on-screen text or files. Never put the owner's email or any
personal identifier in HTTP headers, URLs or files. Don't deliver anywhere. When done, report the output path, the
shot list (reference vs ours with sources), the cut-vs-onset table and any compromises.
```

The result is `examples/36A_reptile_build.py`: rendered at 30 fps with onset-snapped anchors, the creator's mark
replaced by a glowing shield.
