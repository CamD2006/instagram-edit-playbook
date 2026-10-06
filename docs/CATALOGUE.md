# Catalogue of edits so far

More than 100 remakes were delivered between 2026-09-29 and 2026-10-05. This is a sample by style, for ideas, not a
complete list. The queue file on the build machine (`~/UFCR_QUEUE.md`) has every entry. Folder names are given so
a builder on that machine can open the build.

## By reference type

| Reference type | UFCR approach | Example folders |
| --- | --- | --- |
| Hype edit of a person (stare, halo, slow push-ins) | Michael from clean runs, the gator shield spinning behind him, Florida flag, event crowds | Q15 HALO, RECREATE |
| Crowd hype / event montage | 11 March ballroom, town hall panel, the queue, flag lineup (group crops), fresh social clips; cuts on onsets | RECREATE2, 37A |
| Matrix / film intro kept, then a drop | Intro frames untouched up to the drop, then Michael as the hero and suited members, UFCR copy on the drop | Q19 INTRO (1A), 28A |
| Scrapbook / paper collage | Torn-paper Florida: gators, flamingos, St Augustine, Flagler College, Michael on a torn arch; poem cards rewritten as original Florida lines | Q20 (2A), Q37, Q38, Q29 COLLAGE |
| Mythic or fantasy collage (statues, tarot cards, sunbursts) | Ringling bronzes, the Castillo, Florida art, sunbursts rebuilt around the shield | Q26 (7A), 21A, 25A |
| Classical paintings slideshow / painting meme | Real public-domain Florida paintings (Remington, Heade, Moran, Homer, Catesby), animated as puppets when the meme needs it | FLHISTORY, 35A |
| History montage with problem imagery | Florida history only (1513 to Apollo 11), real PD images and film, no flags or symbols from the reference | FL_HISTORY_REAL, 9A, 26A |
| War or warrior film montage | Cracker cowboys and Ocala horses for cavalry, Castillo garrison reenactors, De Soto landing, Artemis fire, the shield | 9A, 26A, Q31 CONQUEST |
| Nature flow edit (drone, sunsets, water) | Keys bridges, springs, Paynes Prairie horses, Gulf sunsets; JOIN UFCR title cards | Q23 PATRIOTS NEEDED, NATURE, 30 SUNSET |
| Time-lapse or growth edit | Real time-lapses (orange tree, blooming flowers on black, UF construction), never animated stills | Q25 CAMPUS GROWS |
| Macro / animal edit | Florida reptiles, birds and gators with the reference's stylised grades | 36A, 23A |
| Kinetic typography | Same type motion and layout; copy becomes UFCR > EVERYONE ELSE, BRING A FRIEND, TUESDAYS 6:30 PM | 41A, 45A |
| Text-swap only ("just change the words") | Every reference frame and the audio kept; clean plates, matched type, tracked into each frame | Q36 PATRIOTS GO, Q27 |
| Sticker pop / cut-out stickers on a band | Band and sticker layout kept; shield tile grid, members row, Florida map card, gators, flowers | 40A, Q65 |
| Glitch, VHS, datamosh, weirdcore | Michael's eye, UFCR crowds, Florida landscapes, glitching JOIN UFCR; RGB split and tape damage over everything | 13A, 14A, 38A, Q41 VHS |
| Cyanotype, screen print, halftone, duotone | Same process look on UFCR crowd hands, Old Florida porches, hibiscus; shield photogram at the end | 16A, 42A, Q40 |
| Vintage Hollywood / home-movie / 1950s | 1959 UF homecoming queens, Cypress Gardens skiers, 1960s Florida colour film, vintage ad cards ("Be the Patriot Who Will") | 30A, Q49 HOME MOVIES, 24A |
| Ephemera / phenakistoscope / animation discs | Flamingo disc, Ocala gallop disc spun one slot per step, orange-crate labels, Florida postcards | 17A, 21A |
| Meme with caption and reaction clips | Caption rewritten for UFCR ("Just be UFCR."), reaction stills kept or replaced, celebration clips from UFCR events | 22A, 12A, TACOBELL |
| Chat bubbles / speech bubbles | "What CR club is the best?" answered UFCR; reference bubbles lifted as pixels, never retyped | BEST_CLUB, 27A |
| Dance edit | Viggle template dances of Michael or the Statue of David (clean over exact), or real UFCR and Gator dance footage | Q44 v3, 43A, 44A |
| Game or anime styled edit | All game characters, logos and anime removed; gator head for the mask, Florida props, UFCR copy | Q42 MASK, 34A, 42A |
| Promo for a dated event | Exact date, time and place from the owner, legible end card | Q46 |
| Edits from extremist or esoteric accounts | Form only (cuts, grade, caption style); every frame, voice and word replaced with UF, Florida and UFCR | 3A, 10A, 46A, Q47 |

## Techniques worth reusing

- **Per-shot grade transfer:** Lab mean/std for natural footage; per-channel histogram matching for heavy grades
  (glow, solarised orange, Matrix green); per-frame gradient maps (`shotmatch.gmap_table` / `apply_gmap`) for
  duotones and false colour; luminance plus tint only on faces.
- **Onset-snapped timelines:** a table of reference frames vs ours with the onset and offset noted per row
  (`examples/40A_stickers_build.py`); render at 30 fps when the reference is 15 fps (`examples/36A_reptile_build.py`).
- **Cut-outs:** rembg `u2net_human_seg` for people, BiRefNet-lite for Viggle renders; composite on a matching
  background, then filter until it reads like the reference.
- **Re-lettered creator marks:** same font style, size, place, blend and timing, reading UFCR or
  UFCOLLEGEREPUBLICANS (c) 2026.
- **Repainted signs on moving footage:** ORB homography per frame.
- **Disc and loop tricks:** find a gallop's stride period by silhouette match and spin a disc one slot per step
  (`examples/21A_collage_build.py`).
- **Shared finish:** grain, halation and an RGB split over everything to make mixed sources cohere.
- **Faint layers:** carried over pixel for pixel when they are not content (compression specks, outlines), rebuilt
  with UFCR content when they are.
