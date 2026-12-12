---
name: comfy-cubes
description: Build or redesign a landing page in a calm Swiss hairline layout that explains the product with colourful, animated isometric SVG scenes (plates, boxes, packets, pills, check marks), plus an optional 60-second intro video made from the same art. Use when the user asks to redesign a website "in this style", turn a product or URL into an animated isometric landing page, add isometric animations that tell what a product does, make before/after redesign examples, or make a short promo/intro video from such a page.
---

# comfy-cubes

A landing page where every section tells one step of the story with a small animated isometric scene on a coloured block, set in a quiet Swiss layout: off-white ground, 1px hairlines, mono eyebrows, a two-tone lead, big type, a huge wordmark in the footer.

Everything you need is in this folder:

| Path | What it is |
|---|---|
| `starter/build.py` | Generator: `CONTENT` dict → `index.html`, `css/site.css`, `js/site.js`, `fonts/`. Six ready scenes. |
| `starter/iso.py` | Isometric SVG library (`Iso` class, palettes, `box`, `plate`, `grid`, `packet`, `card`, `pill`, `check`, `leds`, face text) plus the Go Anything scenes as worked examples. |
| `starter/base.css`, `starter/page.css` | Design tokens, components, layout, scene animations, full-screen mobile menu, dark theme, reduced motion. |
| `starter/site.js` | Theme toggle, full-screen mobile menu, copy buttons, GitHub stars, reveal on scroll, nav highlighting. |
| `tools/check.js` | Playwright check: no sideways scroll, no JS errors, burger menu works, screenshots at 375/768/1440. |
| `tools/video/` | Recipe for a 60 s 1920×1080 intro video with music and sound effects (worked example from Go Anything). |
| `examples/dokploy/` | Full example: `_kaynak/content.py` is the only hand-written file; `shots/` has the before/after images. |

## Workflow

### 1. Collect the real content first

- For a redesign, open the live site with Playwright and save:
  - `document.body.innerText` and every link;
  - a 1440×900 and a 390×844 screenshot. These are the "before" images.
- Keep only what the site really says: the headline, lead, features, numbers, quotes, install command and links. **Never invent facts, numbers, customers or prices.** Short labels inside the art ("build", "deploy", "s3") are fine. Claims and numbers in the copy must come from the source.
- If the brand is not the user's:
  - mark the page as an unofficial concept in the legal line;
  - use a text logo; don't copy their logo files.
- Write in the site's own language. Keep product names, commands and numbers as they are.

### 2. Plan the story as sections, each with one scene

Order: **hero → fact strip → two big split rows → feature tiles (3 or 6) → 4 steps → final CTA → footer + wordmark**. Give every visual section a scene that *shows* its sentence:

| Scene (`starter/build.py`) | Shows | Good for |
|---|---|---|
| `pipeline` | inputs → machine with 3 stage trays → highlighted output cube | the hero: what goes in, what comes out |
| `race` | two lanes, the second finishes much sooner | speed, before/after, previews/rollbacks |
| `hub` | one centre wired to five satellites, packets flowing | integrations, multi-server, agents, clients |
| `stack` | a source box drops cards onto a growing stack | recording, logs, backups, imports |
| `steps` | four rising steps get ticked, then a flag | process, onboarding, the final CTA |
| `merge` | small blocks collapse into one big block | consolidation, clusters, "one binary" |

If none fits, write a new scene with `Iso`. Copy the closest function, then change the shapes and labels (see *Writing a scene*).

### 3. Build

```bash
mkdir -p <site>/_kaynak && cp -R ~/.claude/skills/comfy-cubes/starter/. <site>/_kaynak/
# write <site>/_kaynak/content.py with CONTENT = {...}  (same keys as CONTENT in build.py; see examples/dokploy)
python3 <site>/_kaynak/build.py
```

- `brand_color` is a triple: block colour, ink colour, soft tint. Hero blocks use the `indigo` palette or `blue`. For another brand hue, add a palette to `PAL` in `iso.py` and an entry to `BLOCK`.
- Spread the colour blocks: blue, sun, lilac, clay, night and olive. Never put the same colour in two neighbouring cells.
- Serve it: `python3 -m http.server <port> -d <site>`. To show the user, use the preview tool, or `preview_start` with a launch config.

### 4. Check, then look

```bash
cd <dir with playwright-core installed> && node ~/.claude/skills/comfy-cubes/tools/check.js http://localhost:<port>/ <outdir>
```

It must print `ok` and `errors none` for phone, tablet and desktop. Then open the screenshots and look at them yourself. When something overflows:
- add `min-width: 0` to grid and flex children;
- check for long `code`;
- check the scene's `max-width`.

For long pages, take viewport-sized chunks. Chrome repeats tiles in `fullPage` shots taller than about 16,000px.

### 5. Before/after (for redesigns)

Put the before and after screenshots side by side, with mono uppercase captions "Before · site.com" and "After · comfy-cubes". The page must load each image from a real `file://` HTML page, not `setContent`: `file://` images do not load in `about:blank`. Make a desktop pair and a phone triple (before / after / after with the menu open). `examples/dokploy/shots` shows the format.

## Writing a scene

```python
I = Iso(ox, oy, 'blue')                      # origin of the plate in the viewBox; palette from PAL
o = [I.plate(-130, -110, 130, 110, 10), I.grid(-130, -110, 130, 110)]
o.append(I.box(x, y, z, w, d, h, top='#fff'))                   # every box gets the ink stroke
o.append(I.t_left(x + 5, y + d, h - 12, 'label', 9, weight=600)) # text on the left face; t_top / t_right also exist
o.append(I.packet((x1, y1, 2), (x2, y2, 2), delay, dur=2.2))     # diamond travelling along a dashed I.line
o.append(I.pill(px, py, 'record · 3,422', delay))                # white pill with a green dot, in viewBox px
return svg('0 0 520 360', ''.join(o), 'aria label', 'art art-wide')
```

Rules that keep scenes calm and readable:
- One plate with a grid per scene; 3–8 boxes; at most 3–4 pills. Labels on box faces stay at 6 characters or fewer, and a pill reads like CLI output ("gate · pass").
- At most one highlighted output cube (`top=GO` cyan, or the brand colour). Everything else uses white faces with the palette's left/right shades.
- Every animation loops. Stagger with `--d`. Available classes:
  - `iv-pop`: pill fades in, stays, fades out over 7 s.
  - `iv-drop`: block falls in.
  - `iv-led`: blinking LED.
  - `iv-pkt`: packet or card travels.
  - `g-dash`: dashed line marches.
  - `g-rise`: block rises.
  - `g-pulse`: ring pulses.
  - `g-flag`: flag waves.
  - `g-merge` / `g-grow`: blocks shrink into one.
  - `g-hot`: bar bobs.
  - `g-boom`: gate arm lifts.
  - `g-out` / `g-in`: blocks move across.
  - `g-warn` / `g-ok`: a warning flips to a tick.
  - `g-scan`: scanning beam.
  - `g-swap-a` / `g-swap-b`: text swap.

  To add a class, write the keyframes in `page.css` and give it a reduced-motion fallback.
- Under `prefers-reduced-motion` everything stops in a readable state. Keep that block working.
- The SVG text uses Geist Mono. The art stays LTR on RTL pages.

## Layout rules (Swiss hairline)

- Ground `#fdfdfc` with 1px `--line` hairlines. Grids are built as `gap: 1px` on a line-coloured background, never with borders on every cell.
- Eyebrow: mono, uppercase, wide letter spacing, muted. Headings: big, tight tracking (`-0.04em`). The second line of the h1 is in the brand ink colour.
- Lead paragraphs are two-tone: `<b>` carries the point in ink, the rest is muted.
- Numbers in the fact strip are mono, in brand ink.
- Below 1080px the nav becomes a burger that opens a **full-screen** menu: large rows with hairline separators, the page locked behind it, closed by Escape, a link click or a resize.
- The footer has columns, a legal row, then a huge wordmark: brand part in the accent colour, the rest in ink.
- No sideways scroll at 375px. `html, body { overflow-x: clip }` is already in place, but fix the cause rather than relying on it.

## Intro video (optional)

`tools/video/` is a worked example (Go Anything). To adapt it:
1. `build_video.py` writes a 1920×1080 `video.html` with scene layers built from the same `iso.py` scenes.
2. `video.js` exposes a deterministic `seek(t)`:
   - it pauses every CSS animation and sets each one's `currentTime` from a scene-local clock;
   - it drives your own transitions: clip-path wipes, a logo that moves into the header, word-by-word rises, counters, typing.
3. `render.js` screenshots 1800 frames at 30 fps.
4. `audio.py` synthesises the music and sound effects with no dependencies:
   - music: pad, kick, hats, bass and arp at 120 bpm;
   - effects: whooshes at cuts, pops, ticks and bells, placed at the same timestamps as `video.js`.
5. Encode:
   ```bash
   ffmpeg -framerate 30 -i frames/%04d.jpg -i audio.wav -filter_complex "[1:a]aecho=0.8:0.6:70|140:0.18|0.10,pan=stereo|c0=c0|c1=c0[a]" -map 0:v -map "[a]" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest out.mp4
   ```

Tips for the video:
- Keep elements `visibility: hidden`, not `display: none`, so their animations exist.
- Hold one-shot reveals once shown.
- Check a contact sheet (`ffmpeg -vf fps=1/3,scale=480:-1,tile=4x5`) before you hand the video over.
