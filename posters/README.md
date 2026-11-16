# Photo playbook: posters, carousels and letterhead

How UFCR / FCR still graphics are made: IG posts (4:5), stories, squares, carousels, signs and press
statements. Every design is plain HTML/CSS rendered to an image by headless Google Chrome, then finished
with print effects in Python (grain, halftone, line screen, stickers, torn edges, duotone).

## What's here

| Path | Contents |
| --- | --- |
| `docs/PLAYBOOK.md` | House style, what makes the posted UFCR posters work, AI tells to avoid, craft numbers, engine API, gotchas. **Read first.** |
| `docs/SKILL.md` | The short job checklist (set up, get art, treat it, build, render, review, deliver) and the hard rules. |
| `refs/NOTES.md` | Moves learned from reference posters. Learn from references; never copy one. |
| `engine/` | `render.py` (HTML -> finished PNG/JPG with grain, `--safe` IG crop overlay), `fx.py` (halftone, linescreen, sticker, torn, grunge, duotone, bw), `cutout.py` (subject cutout), `facecrop.py`, `commons.py` (Wikimedia Commons search/download for PD/CC photos), `get_fonts.py` + `fonts.css` (the Google Fonts library), `poster.js`. |
| `jobs/<job>/build/` | The real build scripts and HTML pages from delivered jobs (election watch, Justice for Juan carousel, Stand Up, Sneako signs, GBM posters, CRA flag, straw poll, UF Patriot posts...). Copy the closest one to start a new job. |
| `letterhead/` | FCR press-release / statement letterhead builders (`ucf_statement.py`, `uwf_statement.py`, `cra*.py`, `fr_*`, `fut_*`) and `render.sh` (1350x1688). |

Images, cutouts, logos, fonts and renders are **not** in git (`.gitignore` blocks them), so pages render
with missing art until you add your own into each job's `assets/` and `build/fx/`. Paths written as
`/Users/YOU/...` or `/Volumes/FOOTAGE/...` need pointing at your machine.

## Setup (macOS)

```sh
brew install --cask google-chrome
python3 -m pip install pillow numpy opencv-python-headless rembg onnxruntime
python3 posters/engine/get_fonts.py          # downloads the font library into posters/fonts/
```

## Make a poster

```sh
cd posters
mkdir -p jobs/<job>/{assets,build/fx,out}
# put the org logo in brand/<org>/ and the photos in jobs/<job>/assets/
python3 engine/commons.py search "University of Florida Century Tower"      # find PD/CC photos
python3 engine/cutout.py jobs/<job>/assets/x.jpg jobs/<job>/assets/cut_x.png
# write jobs/<job>/build/prep.py (treat art with engine/fx.py) and build/v01.html (copy the closest past job)
python3 engine/render.py jobs/<job>/build/v01.html jobs/<job>/out/Name_V01 --grain .045 --safe
```

Look at every render at full size and fix it until it would pass next to the posted UFCR posters.
Each version is a distinct style, one strong idea, three type levels at most, real event facts only,
the org logo on every version, and no photoreal AI fakes of real people.

## Letterhead / statements

```sh
cd posters/letterhead
python3 uwf_statement.py      # writes uwf_statement.html
./render.sh uwf_statement     # -> out/uwf_statement.png (1350x1688)
```

Headline line 1 is sized by `#fitline data-fit=<px>`; lines marked `.same` copy that size. Layout
offsets live in the `V` dict (`by` brush top, `ly` logos top, `ty` text top).

Run `tools/publish_check.sh posters` before every push.
