# Poster Master — playbook

The bar is the **posted UFCR posters** (`~/ufcr-website/assets/images/events/*.jpg`), not the INVADE BRAZIL set.
The user's own words: "the invade brazil ones were not peak — the UFCR posters that get posted are peak."
Before any new job, open 3–4 of them and match their density, layering and finish.

## What makes the UFCR posters work (study notes, 2026-10-28)
- **Real imagery, treated hard**: B&W cutouts (classical statues, real people) as halftone or line-screen.
  The image is never shown as a plain stock photo.
- **Layers overlap**: the subject sits over the type, a sticker sits over the subject, and a tape bar crosses everything.
  It looks pasted up, not arranged.
- **Type**:
  - Giant condensed caps (Anton-class) with a black stroke and a hard 8–10px offset shadow, or extended wide caps (FRAC).
  - Small grotesk info set as a list ("6:30 PM — / TUESDAY — / THE SWAMP").
  - Stacked repeats ("WEEKLY MEETINGS" ×4) and an index number ("01").
- **Grounds**:
  - Photocopy grunge (dark).
  - A flat brand-colour field with a halftone dot fade (Knock Doors).
  - A photographic sunset gradient (FRAC).
  - Off-white paper (Chauvin).
- **Devices**:
  - A black disc behind the subject.
  - A red halftone dot ring.
  - Circular text on a ring.
  - White die-cut sticker outlines.
  - Rotated black tape bars.
  - A rotated white date box with a hard shadow.
- **Logo** is always present, bottom-right or worked into the scene (shield on the door).
- **Info is minimal**: date, time, room, one perk. No paragraphs, emoji, pill buttons, glossy chrome or neon.

## AI tells to avoid (from research)
- **Look**: glossy chrome or 3D text, glow, purple/pink gradients used as decoration, pill chips, starbursts, emoji.
- **Composition**: everything centred, or every element at the same visual weight.
- **Fonts**: Montserrat, Poppins or Bebas by default.
- **Effects**: uniform digital noise, five effects stacked, mushy AI imagery.
- **Typesetting**: widows, default tracking on display caps.
- **What to do instead**:
  - Flat ink colours and one treatment done well.
  - One dominant element at 3–10× the size of the next.
  - Specific copy.
  - Grain that sits in the ink.
  - Controlled imperfection: tilt, misregistration, tape.

## Craft numbers (1080×1350 IG feed)
- **Margins**: 56–72px. The profile grid shows a centred 3:4 crop, so keep text more than ~100px from the left and right edges.
  `render.py --safe` draws the crop.
- **Story (1080×1920)**: keep the top 250px and bottom 340px clear.
- **Hierarchy**: hero : support : info ≈ 300 : 64 : 26px, with three levels at most. Info text at least 24px.
- **Tracking**:
  - Heavy display caps: −0.02 to −0.05em.
  - Small-caps labels: +0.1 to +0.4em.
- **Leading**: stacked display caps 0.78–0.9.
- **Tight numerals**: watch "11" collisions and kern them by hand.
- **Grain**: 0.03–0.06 amount at size 1.6–1.8. Finer grain smears on IG.

## Engine (`engine/`)
| file | what |
|---|---|
| `render.py page.html out/NAME [--grain .045] [--safe] [--size WxH]` | Headless Chrome at 2× (isolated profile per run), Lanczos down, luminance grain, writes .png + .jpg |
| `fx.py` | Treatments: `bw`, `halftone`, `linescreen`, `photocopy`, `duotone`, `sticker`, `shadow`, `torn`, `grunge`, `grain`, `riso`. CLI: `python3 fx.py halftone in.png out.png cell=9 angle=45 ink=#111` |
| `cutout.py in out.png` | Subject cutout via Apple Vision (offline, PyObjC). Excellent on statues, animals, people, buildings |
| `commons.py search "q"` / `get "File:X.jpg" out.jpg 2400` | Wikimedia Commons real photos with their licence shown. Prefer PD/CC0, then CC BY |
| `fonts.css` / `get_fonts.py` | 109 Google fonts. Family name = file stem (e.g. `'Inter-800'`, `'Archivo-w125-900'`, `'Kanit-Italic-900'`). Run get_fonts.py to add more, then regenerate fonts.css |
| `poster.js` | `data-fit="W"` sizes a display word to exactly W px wide. Don't give the element a fixed width |

## Job layout
`jobs/<job>/assets` (sources and cutouts) · `build/prep.py` (treated art → `build/fx/`, one `want('vNN')` block per version) ·
`build/vNN.html` · `out/` (finals).
HTML references `../../../engine/fonts.css`, `../../../brand/<org>/...`, `fx/...`.
Brand kits live in `brand/` (`ufcr/shield.png`; `ucfgop/seal_w.png` with black outline, for light or dark grounds; `seal_b.png` without).

## Workflow that worked (UCF GOP watch party, 10 versions in one session)
1. **Gather facts**: date, time, room, perk, the org's handle and logo. Ask for the logo; IG avatars are only 100px.
2. **Choose ten distinct styles** so the set never repeats a look:
   - grunge statue (UF-CR)
   - flat field + sticker (Knock Doors)
   - sunset collage (FRAC)
   - broadcast map
   - Chauvin repeat stack
   - newspaper
   - matchday
   - Kruger bars
   - neo-Swiss
   - black-gold invite
3. **Source and treat the art**: Commons → cutout → bw → halftone or line-screen, or a sticker.
4. **Render, then review**. Look at every render. The usual fixes:
   - a cutout's flat bottom edge (mask-fade it)
   - type hidden by the subject
   - fallback fonts
   - collisions
   - low-contrast text on stripes
5. **Deliver each version as it finishes**: rclone to `<remote>:UFCR/<Job>/` + SendUserFile, then a contact sheet at the end.

## Gotchas
- `fonts.css` URLs are relative to the CSS file (`../fonts/`), not to the page.
- Headless Chrome can hang if runs share a profile, so render.py uses a temp `--user-data-dir`.
- swiftc on this machine fails (duplicate SwiftBridging modulemap), so Vision is used through PyObjC.
- Specificity: `.map .state path` beats `.map .fl`. Use `path.fl`.
- A halftoned black body shows as a solid black block. Fade it with a CSS `-webkit-mask` gradient.

## Style catalogue (research 2026-10-28 — free fonts in the library → what they imitate)
| style | traits | fonts here | built example |
|---|---|---|---|
| UF-CR grunge statue | photocopy ground, disc, line-screen statue, stroked condensed caps, repeat stacks | Anton, Inter | v01 |
| Flat field + sticker cutouts | brand field, halftone dots, die-cut B&W people, tape bar, date box | Anton, Barlow Condensed | v02 |
| Sunset collage (FRAC) | gradient sky, sun disc, ring text, halftone + colour cutouts, torn paper, extended caps | Archivo-w125-900 | v03 |
| Broadcast / decision desk | dark grid, scanlines, map, chyron, LIVE dot, mono clock | Big Shoulders, Barlow Condensed, Space Mono | v04 |
| Line-screen + repeat (Chauvin) | off-white, red repeat stack, engraved portrait vignette | Inter | v05 |
| Newspaper broadsheet | blackletter nameplate, Didone headline, halftone photo, columns, rules | UnifrakturMaguntia, Bodoni Moda, Newsreader | v06 |
| Sports matchday | diagonal slashes, name behind subject, scoreboard, italic heavy | Kanit Italic, Space Mono | v07 |
| Kruger agitprop | B&W photo, red bars, white Futura oblique | Jost Italic 800 | v08 |
| Neo-Swiss | paper, giant cropped numerals, 6-col grid, one red accent | Inter Tight, Inter | v09 |
| Luxury invite | black/gold, serif + italic, thin frames, tracked caps | Gloock, Instrument Serif, Jost | v10 |
| Brutalist | system type, boxes, primaries | Space Mono, Archivo | — |
| Acid / Y2K | wide techno type, flat silver (never glossy) | Unbounded, Syncopate, Michroma | — |
| Constructivist | 15–45° diagonals, wedges, red/black/cream, photomontage | Rubik Mono One, Tektur | — |
| Bauhaus | circle/square/triangle, primaries on cream | Syne, Jost | — |
| Risograph | 2–3 spot inks overprinted, misregistration (`fx.riso`) | Fraunces, Inter | — |
| Punk zine / xerox | threshold photo (`fx.photocopy`), ransom letters, marker | Special Elite, Permanent Marker | — |
| Retro 70s | soft chunky serif, earth tones, stripes | Fraunces, Shrikhand, Young Serif | — |
| Woodtype show print | full-width stacked lines, two inks on kraft | Ultra, Alfa Slab One, Staatliches | — |
| Blackletter revival | one gothic word + plain grotesk | Pirata One, Grenze Gotisch | — |
| Cinematic one-sheet | graded still, condensed billing block | Six Caps, League Gothic, Cormorant | — |
| Streetwear drop | box logo, mono metadata, product flash photo | Archivo Black, Space Mono | — |
| Editorial cover | masthead behind head, cover lines | Instrument Serif, DM Serif Display | — |
Riso inks: pink #FF48B0, blue #0078BF, yellow #FFE800, red #F15060, teal #00838A, green #00A95C, federal blue #3D5588, orange #FF6C2F.
Image prompts (Grok): name the film stock, lens and light ("Tri-X pushed, direct flash", "Portra 400, overcast"), ask for natural skin, leave room for the headline, no text. Then always halftone, duotone or grain the result.

## Real people / face-wall posters (added 2026-10-28, V11–V15)
- **Who goes on**: only people actually on the ballot. The user rejected Trump and Vance for a midterm poster ("who is in the midterms").
  Verify nominees with a web search on the day. Leave out anyone UFCR is publicly against (Ashley Moody, 2026-10) unless told otherwise.
- **Getting faces**:
  - `jobs/ucfgop-election-watch/build/getfaces.py` batch-picks official portraits from Commons. It prefers PD and "official", in portrait orientation.
  - Members of Congress have public-domain official photos.
  - Gage Skidmore shots are CC BY-SA, which requires a credit.
- **Treating faces**: `build/faces.py` normalises every cutout to head and shoulders, then writes `bw_`, `ht_` and `st_` variants plus a WHO table (name, office, state).
- **Layouts that worked**:
  - Fairey "HOPE" posterize (`fx.posterize`, 4 inks)
  - Faces pinned to their states on a map
  - Die-cut sticker pile with name tags
  - Movie ensemble one-sheet with a billing block
  - Trading-card set colour-coded by office
- **Sticker piles**: z-order so earlier and upper stickers sit on top, or the name tags get covered.
- **V16–V20 (more styles)**:
  - Risograph: blue halftone face grid with red overprinted using multiply.
  - Punk xerox zine: `fx.photocopy` faces, ransom letters. Avoid blackletter in ransom; its H reads as S.
  - Constructivist: Rodchenko wedge from the speaker's mouth. Work out the text angle from the wedge's axis.
  - Bauhaus: faces multiplied into primary shapes.
  - '70s: sepia duotone, rounded TV frames, concentric stripes.

## "More professional" (user feedback 2026-10-28 after V11–V20)
For the set the user called professional (V21–24), the rules were:
- Real colour portraits with one shared grade (`pro.py`: saturation ×0.82, light contrast, warm, lifted blacks).
- **Face-aligned crops** (`engine/facecrop.py`, Apple Vision face box): every face the same size, eyes on the same line.
- Portrait bottoms fade into the background at one height, which hides each source photo's uneven crop. Overlap people so a front figure hides another's edge; a vignette mask ghosts.
- Restrained type: Inter Tight 800 headline with tight tracking, Instrument Serif italic accent, small tracked caps labels, thin rules and info cells.
- No textures or gimmicks, grain ≤ 0.025, navy/red/gold or paper/ink palettes, strict grid.
- Wording: don't call a partisan flyer a "Sample Ballot" (it imitates an official document). Use "The Republican Ticket".
- Swap source photos with props (Tuberville's football).

## Homemade candidate flyer — "Sobotka" (user likes it, 2026-11-03)
Reference is the Frank Sobotka "RE-ELECT" flyer from The Wire: a union-hall Word document printed on an office printer. It reads as sincere and funny precisely because nobody designed it.
Built example (too literal, see refs/NOTES.md): `jobs/ufcr-vote-today/build/v04.html`. Take the moves; don't copy the file.
- **Ground**: pure white, no texture, grain ≤ .01, no frames, no colour except the clip-art and the photo.
- **Type**: everything centred, black, one line per idea, and every line changes font and size:
  - Wide fat serif: `Superclarendon` 900 (system font, call it by name), e.g. "GET OUT AND".
  - Condensed fat serif (Bernard MT stand-in): Superclarendon in `display:inline-block;transform:scaleX(.6–.66)`. Use it for the name and the big lines.
  - Small connectors: `Copperplate` 700 (system font), e.g. "FOR", "AND", the slogan, the org line at the bottom.
  - `.ln` needs `display:flex;justify-content:center`, because scaleX doesn't shrink the layout box and a long line otherwise runs off the right.
- **Middle row**: three items.
  - Left: a clip-art seal (SVG ring text in Times bold, thin circle, pale-pink star, faint org logo).
  - Centre: a low-res photo. Downscale to ~150px, JPEG q≈28, upscale, then add a thumbtack.
  - Right: Word clip-art (an SVG flag with a fat black checkmark).
- **Density**: about 9 lines filling the page, with tight, slightly uneven gaps. Don't add a grid, rules or design polish; polish kills it.
