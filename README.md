# comfy-cubes

A Claude Code skill that builds or redesigns landing pages in a calm Swiss hairline layout and tells the product's story with colourful, animated isometric SVG scenes. It can also make a 60-second intro video from the same art.

![Before and after: dokploy.com](examples/dokploy/shots/before-after-desktop.png)

![Before and after on a phone, with the full-screen menu](examples/dokploy/shots/before-after-phone.png)

## Install

```bash
git clone https://github.com/boracomet/comfy-cubes.git ~/.claude/skills/comfy-cubes
```

Then ask Claude Code something like *"redesign https://example.com in the comfy-cubes style"* or *"make an animated isometric landing page for my project"*.

## What you get

- **`starter/`**: a Python generator with no dependencies. One `content.py` turns into `index.html`, `css/site.css`, `js/site.js` and fonts. It includes:
  - six reusable scenes: `pipeline`, `race`, `hub`, `stack`, `steps`, `merge`;
  - a dark theme;
  - a full-screen mobile menu;
  - reveal on scroll;
  - a GitHub star button;
  - reduced-motion support.
- **`starter/iso.py`**: the isometric SVG library (`Iso.box`, `plate`, `grid`, `packet`, `card`, `pill`, `check`, `leds`, text on box faces) and six palettes: blue, lilac, olive, clay, night, sun and indigo.
- **`tools/check.js`**: a Playwright check at 375, 768 and 1440px for sideways scroll, JS errors and the burger menu, with screenshots.
- **`tools/video/`**: the recipe for a deterministic 1920×1080 intro video:
  - frames rendered with Playwright;
  - synthesised music and sound effects in pure Python;
  - `ffmpeg` for the encode.
- **`examples/dokploy/`**: a full redesign. `_kaynak/content.py` is the only hand-written file, and `shots/` holds the before/after images.

## Example: Dokploy

`examples/dokploy` is an **unofficial concept redesign** of [dokploy.com](https://dokploy.com). All copy and numbers come from the live site. To rebuild and check it:

```bash
python3 examples/dokploy/_kaynak/build.py
python3 -m http.server 8080 -d examples/dokploy
node tools/check.js http://localhost:8080/ /tmp    # needs: npm i playwright-core, and Google Chrome
```

## Fonts

- **Bundled:** Instrument Sans and Geist Mono, both under the SIL Open Font License.
- **Not bundled:** the pages ask for Timeless Sans first. If it isn't present, they fall back to Instrument Sans. To use it, drop your own licensed copy into `starter/fonts/`.

## License

MIT
