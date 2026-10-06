# Sourcing

Where footage and images come from, in order of preference: UFCR's own footage, real filmed b-roll, real
public-domain art and archival film, licensed stock (Envato), and generated images only as a last resort.
Record every asset an edit uses in `<project>/assets/sources.json` (file, origin URL or account, licence, what it
is). Never write a reference creator's name there.

## 1. UFCR footage

### Masters on the footage drive (`$FOOTAGE_ROOT/Editor/UFCR_BACK`)

- `source/townhall.mp4`: the town hall. Michael's opening 0-65 s, panel wide around 8450 s, Michael close-up
  8460-8519 s. The UFCR shield is burned into the top-right corner (correct; keep crops off it).
- `source/ufevent.mp4`: the 11 March ballroom event.
- `source/tiktok/20260312_7616254995284888846.mp4` and `20260315_7617599780687973663.mp4`: ballroom crowd
  (the second is a re-encode of the first).
- `source/tiktok/20260312_7616474886411734286.mp4` and `..._7616474119252528397.mp4`: the night flag lineup
  (approved; group crops only).
- `source/x/bigcrowd.mp4`: the queue outside an event (caption burned in below about y 590).
- `archive/uf1959_homecoming.mp4`: 1959 UF homecoming colour film (queens, parade, crowds).
- `broll/uf/`: the Swamp at night with phone lights (`swamp_anthem`), `swamp_crowd`, `gnv_night` city aerial,
  `gnv_drone`, `uf_4k`, `uf_drone`, `uf_timelapse`, `uf_campus_tour`, `gators_arrive` (Gator Walk).
- `assets/logo/`: the gator shield files (see RULES.md 7).

The over-used ones (ballroom crowd, flag lineup, town hall close-up, the queue) go in only with a new moment
and crop.

### The UFCR social library (`$SOCIAL_DIR`, default `~/UFCR_STOCK/ufcr_social`)

162 clips (2026-10-05) from UFCR's own accounts, each with a contact sheet and an `index.json` entry:
source URL, post date, duration, resolution, description, tags, `kind` (raw footage, a UFCR edit with graphics,
another account's video UFCR reposted, a screen recording), Michael ranges, `marks` (burned-in captions or
watermarks to crop), `moments`, `times_used_before`, `fresh`, and `fishback_focus` (an outside political figure
is the subject: skip as a subject). 45 duplicates are listed separately with their primary.

Rules: fresh raw clips first (only about 21 of the 162 are raw); many fresh clips are UFCR's own finished edits,
so crop clean moments and never lift their text or graphics; blur private protesters' faces unless the owner has
confirmed waivers for that specific footage.

**Rebuilding the library** (tools in `tools/social/`, details in `tools/README.md`):

1. **X:** in a browser that can view X, search `from:UFCR filter:videos` (Latest tab), then repeat with
   `filter:media` and the profile's Videos tab. Run `x_collect.js` in the page console and call
   `await window.__c()` until the count stops growing; save the list to `$CRAWL_DIR/xlist.txt`. Then
   `x_download.sh` fetches each post by status URL (`https://x.com/UFCR/status/<id>`) with yt-dlp, one call
   per post, plus its metadata JSON. This got 94 video posts, mostly from August 2025 on.
2. **TikTok** (`@uf.college.republ`): `tt_download.sh` lists the profile with `yt-dlp --flat-playlist` and
   downloads each video. Photo slideshows come down as audio only and are skipped.
3. **Instagram** (`@ufcollegerepublicans`): logged out, only the newest 16 or so reels are visible; collect their
   shortcodes into `$CRAWL_DIR/ig_list.txt` and run `ig_download.sh`. Don't log in with anyone's account.
4. Analyse (`run_all.py`), dedupe (`ref_hash.py` over the local library, `dedupe.py`), look at every sheet and
   write notes (`note.py`), then `build_index.py`. Re-run `build_index.py` whenever edits are added, so
   `times_used_before` stays current.

If yt-dlp hits "confirm you're not a bot" on any site, wait and retry later. Don't use the owner's browser
cookies.

## 2. Real b-roll

### YouTube (yt-dlp)

`yt-dlp -f 'bv*[height<=1080]+ba/b' --merge-output-format mp4 -o '<dir>/<id>.mp4' <url>`, one call per clip.
Keep a contact sheet per folder (`tools/contact_sheet.py clip.mp4 dir --grid 24`). Libraries on the build
machine: `~/UFCR_STOCK/yt*`, `yt_fl*`, `yt_q<nn>` folders (named after the edit that first needed them).

Check every clip for burned-in marks at full size, after grading and inverted. Marks caught so far, so you know
what to look for: stock-site watermarks (iStock, Shutterstock, Creatorflow, videohive, SassePhoto, NatureFootage,
ACES, HDworldmedia), news bugs (AP), YouTube "Subscribe" buttons in the first seconds, app map overlays, place
captions, channel marks late in a clip, and embossed logos only visible when inverted. When a build samples random
times from a stock clip, keep a SAFE time window per clip that avoids its marked stretch.

Time-lapses of flowers, clouds and growth on black backgrounds key cleanly for "motion stays motion" shots.

### Public domain and CC0 images and film

- **Wikimedia Commons** API, generic User-Agent (`UFCR-edit/1.0`). Keep only Public domain or CC0, record the
  licence, drop CC BY and BY-SA (two early edits used CC BY files with credit; from then on PD/CC0 only).
  Good searches: "Mark Catesby NGA", Audubon plates, USFWS Florida panther, de Bry 1591 Florida map and
  engravings, Remington's 1895 Florida cracker cowboys, Heade, Moran, Winslow Homer, Catlin.
- **Library of Congress:** photochroms, glass negatives, Keystone stereographs (1926 UF campus and R.O.T.C., a
  1929 Gainesville street), Carol Highsmith photographs. The item pages rate-limit hard (429) and the search JSON
  sometimes returns 403; take full-size images straight from the image server:
  `https://tile.loc.gov/image-services/iiif/master:<path with colons>u/full/!3000,3000/0/default.jpg`
  (the path comes from the search result's `image_url`).
- **NARA, NASA, Florida Memory, HABS drawings:** archival film and photos (NASA launches are public domain).
- **The Met open access** (CC0): objects such as rapiers and morions for props.
- Black-and-white sources can be hand-tinted from the reference shot's own colours.

## 3. Envato, never Pexels

Envato Elements through the owner's logged-in account in their Brave browser. Never Pexels ("pexels has the
worst stuff"). Brave saves downloads in `~/Downloads` under a hidden temp name `.com.brave.Browser.XXXXXX`; a
complete file is a normal zip (`unzip -l` to check, then copy it out). An "Automatically licensed" toast confirms
the licence. Brave may also ask where to save each download; route around that rather than clicking through
prompts you weren't asked to accept. Envato Photos has real night and neon shots; Envato Fonts has period faces.

## 4. Grok Imagine (images only, last resort)

Allowed only for still assets that real material can't provide (cards, surreal photos, illustrations, cartoon
stills); never video, never history. It runs in the owner's browser, logged in as UF College Republicans.

- Go to grok.com/imagine, choose Image mode, set the aspect first (the button left of the mic: 2:3, 3:2, 4:3,
  1:1, 9:16, 16:9), insert the prompt with `execCommand('insertText')` (the first insert after navigating is
  dropped; insert again), and submit. Submit one prompt at a time and save each result as soon as it renders;
  back-to-back prompts silently drop.
- For a reference image, attach it through the `input[type=file]` inside the composer form and confirm the
  thumbnail appeared before submitting.
- Getting results out: post ids come from `a[href*="/imagine/post/"]`. Fetch
  `https://imagine-public.x.ai/imagine-public/images/<post id>.jpg` in-page with `fetch()` (credentials omitted),
  read it to base64 with FileReader, click the page for focus, and copy 2-3 images at a time through
  `navigator.clipboard.writeText('name|base64...')`, then `pbpaste` and decode. (Plain curl of the same URL
  started returning 404 for fresh images on 2026-10-05.)
- Ask for blank labels and plain black or white backgrounds so elements key cleanly and can be re-lettered.
  "Server failed to respond" clears after reloading /imagine.
- Classic-painting replacements must look like real museum oils ("museum masterpiece", named painter styles),
  never cartoon art. For history, use real art instead.

## 5. Viggle (AI dances)

For references with a dancing figure: Michael "at least some", or a statue (the Statue of David needed a fig
leaf to pass the filter). The owner's account is logged in in their browser; free plan, about 5-6 generations a
day, output kept 7 days, never buy or upgrade.

- Uploaded motion videos are ignored; use built-in templates (search the template name on the home page, open
  it, press its MIX button to preload the motion; "Hugo Dance" worked).
- Character image: one clean full-body figure on a flat light-grey canvas, nothing else in the picture (stray
  hands made Viggle paint a black leg). A solo Michael matte frame works.
- Wait about 10-15 minutes, open the result and download. In Brave the file lands as a `.com.brave.Browser.*`
  temp file in `~/Downloads`; it is a complete MP4 once the download finishes.
- Matte at Viggle's native 25 fps and map time in the build (minterpolate smeared the hands). BiRefNet-lite
  (rembg `birefnet-general-lite`, CPU, about 12 s a frame) is clean where u2net_human_seg drops arms.
- Templates can hide hard cuts: find them with a background frame diff, then time-warp each shot so the cut
  lands on a beat.
- The viggle.ai watermark stays put within a shot: build a per-shot median plate, keep what differs from the
  plate inside the watermark box minus the letter strokes, then inpaint the strokes. Or crop it out.

## 6. Florida and UF subjects that worked

UF and Gainesville: Century Tower (by day, and lit blue at night), the Swamp at night with phone lights, Gator
Walk, the Gator Chomp, UF drumline, UF bikes, 1959 homecoming film (queens, giant orange stage), 1931 Gators
and a 1931 pep-rally crowd, 1950s Florida universities film, 1926 UF campus stereographs, HABS drawings of Floyd
Hall, UF construction time-lapses, Paynes Prairie wild horses and bison, prairie sunset, Devil's Millhopper,
Micanopy, Gainesville drone footage.

Florida nature: alligators (eyes, feet, Everglades), anoles (green anole colour change) and house geckos,
flamingos, osprey, herons, Florida panther, Ocala thoroughbred gallops, Ichetucknee and Silver Springs, spring
caustics, Weeki Wachee, the Keys bridges, Gulf sunsets, storm clouds, live oaks with Spanish moss, palmettos,
orange trees and orange blossoms, hibiscus, coreopsis (the state wildflower), magnolia, passionflower,
bird of paradise, bougainvillea.

Florida history and places: Castillo de San Marcos (coquina walls, cannon, garrison reenactors), St Augustine
(the Great Cross, lighthouse, city gate, Change of Flags reenactment, conquistador statues on US 1), the Nao
Trinidad galleon, Flagler College dining hall, Ca' d'Zan and the Ringling courtyard bronzes, Vizcaya, Coral
Castle, Bok Tower, Cypress Gardens skiers, Silver Springs glass-bottom boats, 1960s Florida colour film, cracker
cowboys (Remington 1895) and cattle drives, Fort Jefferson, Olustee and Natural Bridge monuments, the Overseas
Railroad, the old capitol, antique maps (de Bry 1591, Cary 1806, the USGS National Atlas outline of Florida),
Catesby and Audubon plates, Moran's "Ponce de Leon in Florida", Apollo 11, the shuttle, Artemis I (NASA, public
domain), Blue Angels at NAS Pensacola, the Vehicle Assembly Building.

Florida culture: Publix subs, boiled peanuts, orange juice, orange-crate labels, vintage Florida postcards,
1950s-60s Florida home movies.

For classical-statue shots use real statues (the Ringling bronzes, Highsmith photos); Christ of the Abyss reads as
rock once graded.

## 7. Claims cleared for on-screen text

From the owner's own posts and press; don't add others without a source:
- Largest candidate event at UF in a decade (11 March 2026, UFCR statement).
- UF banned the club 48 hours later; it won back campus after a 6-month ban (Independent Florida Alligator,
  14 Sep 2026).
- Directly chartered by the Republican Party of Florida (the only CR chapter in Florida with a direct charter,
  per the owner's caption); chartered by the Alachua County GOP (28 Aug 2026).
- Meetings Tuesdays at 6:30 PM; UFCR.ONLINE.

No member counts or rankings unless the owner provides them.

## 8. Rival campus groups

When a reference shows a rival campus's groups, use the real current UF chapters' logos, never invented ones (the
owner asked for "the proper logos of the UF equivalent groups"). UF GatorConnect (gatorconnect.ufl.edu) has an
org search whose results carry profile picture ids.
