<p align="center"><img src="media/og.png" alt="explain-anything: turn any site into a calm, animated story" width="100%"></p>

# explain-anything

A Claude Code skill that explains any product the same way. It redesigns the product's landing page in a calm Swiss hairline layout and tells the story section by section with colourful, animated isometric SVG scenes. It also produces before/after shots and a 60-second intro video with sound, made from the same art.

**[Live gallery: pick an example and compare before → after](https://boracomet.github.io/explain-anything/)**

## Intro video

[![Watch the 60-second intro video](media/video-poster.jpg)](https://boracomet.github.io/explain-anything/#video)

Every example opens as it was, then moves into its redesign. The skill made this video itself from [`media/storyboard.json`](media/storyboard.json) with `tools/video/make_video.py`. You can download it as [mp4](media/explain-anything-intro.mp4).

## Examples

Six real sites. **Go Anything** is where this style started: it is live at go-anything.com. The other five are **unofficial concept redesigns**. Every redesign keeps the site's own copy and numbers; only the layout and the story change. Each one also passes the checks at 375, 768 and 1440 px.

| | Before → after | |
|---|---|---|
| **Go Anything** | ![Go Anything before and after](examples/go-anything/shots/before-after-desktop.png) | [live](https://go-anything.com/) · [before (archive)](https://web.archive.org/web/20261204084948/https://go-anything.com/) |
| **Dokploy** | ![Dokploy before and after](examples/dokploy/shots/before-after-desktop.png) | [live](https://boracomet.github.io/explain-anything/examples/dokploy/) · [original](https://dokploy.com/) |
| **PocketBase** | ![PocketBase before and after](examples/pocketbase/shots/before-after-desktop.png) | [live](https://boracomet.github.io/explain-anything/examples/pocketbase/) · [original](https://pocketbase.io/) |
| **Caddy** | ![Caddy before and after](examples/caddy/shots/before-after-desktop.png) | [live](https://boracomet.github.io/explain-anything/examples/caddy/) · [original](https://caddyserver.com/) |
| **Ollama** | ![Ollama before and after](examples/ollama/shots/before-after-desktop.png) | [live](https://boracomet.github.io/explain-anything/examples/ollama/) · [original](https://ollama.com/) |
| **Hono** | ![Hono before and after](examples/hono/shots/before-after-desktop.png) | [live](https://boracomet.github.io/explain-anything/examples/hono/) · [original](https://hono.dev/) |

<details><summary>On a phone (Dokploy)</summary>

![Before and after on a phone, with the full-screen menu](examples/dokploy/shots/before-after-phone.png)

</details>

## Install

```bash
git clone https://github.com/boracomet/explain-anything.git ~/.claude/skills/explain-anything
```

Then ask Claude Code something like *"redesign https://example.com in the explain-anything style"*, *"make an animated isometric landing page for my project"* or *"make a 1-minute intro video for this page"*.

## How it works

1. **Read.** It opens the real site and keeps only the site's own copy, numbers, commands and links.
2. **Plan.** Each section gets one isometric scene that shows what its sentence says.
3. **Build.** One `content.py` file becomes `index.html`, the CSS, the JS and the fonts. Nothing needs installing.
4. **Check.** At 375, 768 and 1440 px there is no sideways scroll, no JS error, and the menu works.
5. **Ship.** It makes before/after shots, an intro video and, if wanted, a gallery page.

## What's inside

| Path | What it is |
|---|---|
| `starter/` | The generator. It has six scenes (`pipeline`, `race`, `hub`, `stack`, `steps`, `merge`), dark theme, full-screen mobile menu, reveal on scroll, a GitHub star button and reduced-motion support. |
| `starter/iso.py` | The isometric SVG library (`box`, `plate`, `grid`, `packet`, `card`, `pill`, `check`, `leds`, text on box faces) and its palettes: blue, lilac, olive, clay, night, sun and indigo. |
| `tools/check.js` | Playwright check at 375, 768 and 1440 px for sideways scroll, JS errors and the burger menu. |
| `tools/shots.js` | Before/after screenshots and comparison images. `--compose` redoes only the comparison images. |
| `tools/video/` | `make_video.py`: turns a storyboard into a 1920×1080 video with synthesised music and sound effects. Scene types: intro, hero, chips, steps, compare (before → after), stats, terminal, quote, outro. |
| `tools/site/` | `gallery.py` builds the GitHub Pages gallery. `og.py` and `og.js` render the OG image. |
| `examples/<slug>/` | One redesign each. `_kaynak/content.py` is the hand-written file, `shots/` holds the images and `meta.json` feeds the gallery. |

### Make a video

```bash
python3 tools/video/make_video.py media/storyboard.json out/
node tools/video/render.js out/            # needs: npm i playwright-core, and Google Chrome
python3 tools/video/make_video.py media/storyboard.json out/ --encode intro.mp4   # needs ffmpeg
```

### Rebuild the gallery

```bash
python3 tools/site/gallery.py _site
python3 -m http.server 8080 -d _site
```

On every push to `main`, [`.github/workflows/pages.yml`](.github/workflows/pages.yml) runs the same build and deploys it to GitHub Pages.

## Fonts

- **Bundled:** Instrument Sans and Geist Mono, both under the SIL Open Font License.
- **Not bundled:** the pages ask for Timeless Sans first and fall back to Instrument Sans. To use it, drop your own licensed copy into `starter/fonts/`.

## License

MIT. The example redesigns are unofficial concepts; their copy belongs to each site.
