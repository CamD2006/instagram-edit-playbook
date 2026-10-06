# Rules

Every hard rule and standing owner preference for UFCR remake edits. Each has a one-line reason. When a new
owner correction comes in, add it here with the date, and carry it into every later build (the owner said
"stop fixing old ones": delivered edits are not redelivered unless the owner asks for that edit by name).

This stream makes UFCR edits only: gator shield, UFCR wording, UFCR.ONLINE. No versions for other
organisations unless the owner names one.

## Match the reference

1. **Keep the reference's structure exactly.** Every cut, shot length, speed ramp, push/pull and camera move,
   framing, colour grade, transition (crossfade, flash, wipe, blur cut), text style and timing, and the
   reference's own audio track, untouched.
   Why: the owner judges these remakes side by side with the reference, frame by frame.

2. **Every layer counts, including faint ones.** List every layer shot by shot from full-size frames, down to
   10-40 % opacity: double exposures, ghosted carry-overs from the previous or next shot, light leaks, bars,
   neon lines, smoke, dust, borders, rings, textures, partial wipes, text marks. Work out each blend from where
   it vanishes (overlay disappears on black and white; multiply shows on white; screen/lighten disappears on
   black) and rebuild it with UFCR/Florida content in the same place, size, opacity, blend and timing.
   Why: an edit came back because it "was supposed to have more layers"; the faint layers are much of the look.

3. **Motion stays motion.** When something in the reference moves on its own (blooming time-lapses, smoke,
   fire, water, animals, a crowd), use real footage of that kind of motion, retimed to the reference's frames.
   Never a still made to move with crossfades or zooms.
   Why: a flowers edit came back because real blooming time-lapses had been replaced with animated stills.

4. **Match the content type.** A stare for a stare, a crowd for a crowd, a cut-out for a cut-out (crisp
   rembg mattes, one figure per cut, full-length figures read best), a painting for a painting (real
   public-domain oils, never cartoon or meme art).
   Why: owner corrections on #19 ("items aren't cut out enough") and on classic paintings.

5. **When sources don't sit together, push a shared look.** Grain, RGB split, glow, chromatic warp, VHS or
   film damage over everything.
   Why: the owner: "when in doubt just add more filters and distortion to the edit, to make it more cohesive."

6. **Cuts land on the beat.** Measure audio onsets (spectral flux, hop of 2.5 ms or less, attack time, low band
   for kicks) with `tools/beat_onsets.py`. Keep a reference cut only when it is within 1 frame of an onset;
   otherwise put it on `floor(onset_s * fps)`. Report the cut-vs-onset table.
   Why: on 22A the owner said "some of the cuts seem to be a frame or two off"; the reference itself was 1-4
   frames off the beat in about 10 places, and we had copied its frames exactly.

## Branding and text

7. **The logo is the gator shield only.** White shield, blue "UFCR", three gold stars, orange gator
   (`UFCR_BACK/assets/logo/ufcr_shield_real.png` preferred, `ufcr_shield.png` lockup, `ufcr_shield_white.png`).
   Never the orange eagle, never `ufcr_full_shield.png`, never a redrawn "seal" version.
   Why: the owner, 2026-09-30: "the current logo is the gator one not the eagle"; a mistaken note once sent
   two sessions rebranding delivered work the wrong way.

8. **Don't recolour the shield carelessly; nothing over it.** Composite it after the grade so it keeps its
   true colours (a gradient map or duotone will otherwise turn it into mud). A deliberate stylised treatment
   (gold foil, photogram, glow) is fine when the reference calls for it, but it must still read as the gator
   shield. No text, caption or graphic across it: put words above or below.
   Why: it is the club's mark; colour shifts and overprinting make it read as a different logo.

9. **Text reads at a glance.** High-contrast display serif or the reference's own non-blackletter face.
   No blackletter or fraktur for UFCR words, even when the reference uses it.
   Why: "JOIN" read as "FOIN", and blackletter invites a bad reading on a political club's promo.

10. **No emoji, no em dashes** in on-screen copy, file names, captions or messages to the owner.
    Why: owner preference.

11. **Don't invent stats.** Only claims the owner or the press has made (see `docs/SOURCING.md`, cleared claims).
    Why: anything false on screen is a liability for the club.

12. **Standard copy.** JOIN UFCR, PATRIOTS NEEDED, TUESDAYS AT 6:30 PM, UFCR.ONLINE are the usual lines; use
    the owner's exact words when given.

## Michael (the club president)

13. **Verified by face print, never guessed.** Score > 0.45 against the print means Michael; real Michael
    scores 0.6-0.9. Look-alikes from hair and suit have been wrong before.
    Why: an edit was rejected because "those photos aren't even of michael".

14. **Every frame flattering.** A score above 0.45 only proves identity. Check every frame of every Michael
    shot at full size: eyes open, mouth closed or closed smile or a real grin. Reject an "O" or mid-word mouth,
    raised-brow talking faces, blinks, half-closed eyes, eyes looking down.
    Why: the owner asked to "make him look hotter"; slowed talking windows stretched bad frames into five edits.

15. **Use the clean-run index.** Pick windows from `michael_clean_runs.json` (`docs/MICHAEL.md`). Slow or hold
    a clean run; never slow a talking window, and never widen a run past its start or end.
    Why: he talks through nearly all footage; only a handful of runs are clean on every frame.

16. **Nothing over his face; whole head in frame.** No logo, shield, caption or text box may touch his face box
    (forehead to chin) on any frame. Crops are centred on faces and never cut his head with the frame edge.
    Why: owner rule from the CHARTERED edit; lead review found captions over his face.

17. **Clean mattes only.** Check any person matte on a contact sheet for other people before using it.
    Why: the owner flagged "the guy behind him is cutting out with him".

18. **No props that read badly.** No cigarettes on Michael, nothing that reads as a salute.

## Copyright, creators and privacy

19. **No trace of the source creator.** Crop or paint out burned-in watermarks and handles (find static text
    with a temporal median), never name the source account in on-screen text, file names, script comments,
    docstrings, queue entries or this repo. Call it "the reference". A creator's name mark is not dropped
    silently: re-letter it for UFCR in the same font style, size, position, blend and timing (for example
    "UFCOLLEGEREPUBLICANS (c) 2026", "UFCR", "UFCR.ONLINE").
    Why: owner rule; one reference account the owner sends from is personal and must never be tied to UFCR.

20. **Never transcribe lyrics or dialogue.** If a reference's subtitle or speech bubble is kept, lift it as
    pixels from the reference frame; never retype it. Don't quote song lyrics anywhere (reports included).
    Check for explicit lyrics when extending or splicing audio.
    Why: copyright.

21. **Stock watermarks out.** Check every stock clip at full size, after grading, and inverted (an embossed
    mark can be invisible until inverted). Known marked clips are listed in `docs/SOURCING.md`.
    Why: a Shutterstock mark shipped once and the edit had to be redone.

22. **Private people.** In protest or counter-protest footage, blur private students' faces (YuNet, held
    between detections) and never add names or organisation labels to them, unless the owner confirms the
    people signed waivers. Never put identifying details of private people in files or docs.
    Why: the club's edits are about conduct, not about targeting individual students.

23. **No personal identifiers in requests or files.** Never put the owner's email or any personal identifier
    in HTTP headers (User-Agent), URLs or files. Use a generic User-Agent such as `UFCR-edit/1.0` for
    Wikimedia and LoC, and a stock browser string for X and TikTok. Strip query strings from share links.
    Why: two old fetch scripts carried the owner's email in their User-Agent and had to be scrubbed.

24. **Never touch ufcr.online.** Edits only show the text UFCR.ONLINE. Builders don't change the website, its
    repository, its deployments or its database.
    Why: the owner directs website work separately.

## Content that never carries over

25. **Extremist or offensive references: keep the form, never the symbols.** Some references come from
    accounts that use extremist, occult or propaganda material. Keep only the form (cuts, grade, caption style,
    layout, interview framing) and replace every frame, voice and word. Check the reference's tags and art
    before planning swaps. Past cases, handled this way:
    - 1930s youth-organisation camp film with an interview of a former member: every frame, the interviewee's
      voice and the caption words replaced with UF and Florida archival student life, UFCR footage and
      Michael's own words.
    - WWII German soldier footage, a solstice card, Third Reich sculpture film, Futurist propaganda posters:
      replaced with American and Florida history, UF and UFCR.
    - Runic watermarks and rune-like marks on an end portrait: replaced with the gator shield.
    - A tribute to a 1920s warlord (banner, religious thangka, saber card): only the oil-painting look,
      glitch transitions and title-card layout kept; content became Michael, Florida reenactors and the shield.
    - An ancestry/DNA montage, Marxist and Soviet imagery, occult pentagrams, Norse and pagan symbols, a
      leftist philosophy collage: none of the content kept (the philosophy one became Federalist and
      Declaration text).
    Why: none of this can appear in a College Republicans edit in any form.

26. **No foreign flags, no Confederate imagery.** Replace with Florida, US or UFCR equivalents (Florida flag,
    US flag, UFCR flag card). A Confederate-themed history reference was redone as Florida history only.
    Why: owner rule; the club is not carrying anyone else's flag.

27. **No game or anime characters.** Replace a video game's characters and logos too, not just the text; no
    anime stills or Japanese text when the owner says so.
    Why: owner corrections on game and anime references.

28. **Native American figures with respect.** A portrait in a history montage is fine; comic meme figures,
    snack gags or UFCR banner carriers are not (Osceola was swapped for Gov. Broward in one edit).
    Why: lead-review rule, flagged to the owner.

29. **Outside political figures.** No shots where a specific outside figure is the subject; crowds at their
    events are fine, and so is the night flag lineup with a group crop. Never centre a campaign shirt or poster
    in a crowd shot. The social index marks such clips with `fishback_focus: true`; skip them as subjects.
    Why: owner rule from the CHARTERED edit.

## Footage limits

30. **The banned clip.** Never use `ALACHUA_GOP/source/ufcr/ufcr_linedance_at_bbq.mp4` (members line dancing on
    bleachers at a county party BBQ). Leave it out of every shot pool and search.
    Why: the owner called it old and embarrassing to the current chapter.

31. **Clip-reuse limits.** Pick fresh clips first (`times_used_before == 0` in the social index). The over-used
    clips (11 March ballroom crowd, night flag lineup, town hall close-up, the queue) only with a new moment and
    a new crop. Don't lift text or graphics from UFCR's own finished edits; crop clean moments only.
    Why: the owner noticed the same clips coming back ("I just wanna make sure we're not getting too excessive").

32. **Real footage when asked for real.** When the owner asks for "real videos", use filmed footage (archival
    film, reenactments, NASA, UFCR's own clips), not generated images.

## AI tools

33. **Grok: images only, last resort.** Grok Imagine may make still image assets (cards, surreal photos,
    illustrations, cartoon stills) when real material can't provide them. No Grok video. Never for historical
    subjects: use real public-domain art and film. Record each asset in `sources.json` as "generated with
    Grok Imagine (UFCR account)".
    Why: the owner said Grok history images "look really bad", and on 2026-10-05 limited Grok to images.

34. **Viggle for dances only, clean over exact.** When a reference has a dancing figure, Viggle can make
    Michael or a statue dance. A clean built-in template beats an exact match that mattes badly ("I'd rather
    we have a slightly different dance that cuts out properly"). Free plan only: never buy or upgrade.
    Crop or remove the viggle.ai watermark. Workflow in `docs/SOURCING.md`.

## Process

35. **Builders never deliver.** No copying to ~/Downloads, no Dropbox, no messages. The lead reviews and delivers.
36. **Shared machine.** Never kill other processes (no pkill/killall). Heavy work under `nice -n 5`, at most
    2 worker processes, stream frames instead of holding whole videos in RAM, never two rembg processes at once.
37. **Work in your own project folder** under ~. The external footage drive is read-only in practice.
38. **Separate requests stay separate.** Two look-alike requests are two edits with their own looks.
