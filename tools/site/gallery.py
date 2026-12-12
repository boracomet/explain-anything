"""Build the explain-anything showcase site (GitHub Pages): python3 tools/site/gallery.py [_site]

Rebuilds every example from its _kaynak/, then writes a gallery where you pick an example and compare
before/after (drag slider on desktop, side by side on phone), plus the intro video and install steps.
"""
import html, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_site'))
REPO = 'boracomet/explain-anything'
SITE_URL = 'https://boracomet.github.io/explain-anything/'
sys.path.insert(0, os.path.join(ROOT, 'starter'))
import build as st  # noqa: E402
E = html.escape

ORDER = ['go-anything', 'dokploy', 'pocketbase', 'caddy', 'ollama', 'hono']


def examples():
    out = []
    for slug in sorted(os.listdir(os.path.join(ROOT, 'examples')), key=lambda s: (ORDER.index(s) if s in ORDER else 99, s)):
        d = os.path.join(ROOT, 'examples', slug)
        if not os.path.exists(os.path.join(d, 'meta.json')):
            continue
        if os.path.exists(os.path.join(d, '_kaynak', 'build.py')):   # examples with a "live" url in meta.json are hosted elsewhere
            subprocess.run([sys.executable, os.path.join(d, '_kaynak', 'build.py')], check=True, stdout=subprocess.DEVNULL)
        out.append(json.load(open(os.path.join(d, 'meta.json'))))
    return out


def copy_example(slug):
    src, dst = os.path.join(ROOT, 'examples', slug), os.path.join(OUT, 'examples', slug)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('_kaynak', '__pycache__', 'meta.json'), dirs_exist_ok=True)


GALLERY_CSS = '''
/* ---- explain-anything gallery ---- */
:root, [data-theme="light"] { --blue: #4f52e0; --blue-ink: #3a3cc4; --blue-soft: #eeeeff; --focus: #4f52e0; }
.g-brand-block { background-color: var(--blue); }
.g-logo-t { font-style: normal; }
.bs-display, .bs-h1, .bs-h2 { hyphens: manual; }
.gx-tabs { display: flex; flex-wrap: wrap; gap: 8px; padding: 0 var(--space-12) var(--space-8); }
.gx-tab { display: inline-flex; align-items: center; gap: 10px; height: 40px; padding: 0 16px; border: var(--hairline) solid var(--line); border-radius: 999px; background: var(--ground); color: var(--ink); font: inherit; font-size: var(--text-sm); cursor: pointer; transition: background .2s, border-color .2s; }
.gx-tab:hover { background: var(--surface-sunken); }
.gx-tab[aria-selected="true"] { border-color: var(--ink); background: var(--ink); color: var(--ink-inverse); }
.gx-tab i { width: 10px; height: 10px; border-radius: 50%; background: var(--c); box-shadow: 0 0 0 1px rgba(0,0,0,.15); }
.gx-view { border-top: var(--hairline) solid var(--line); }
.gx-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--space-4); padding: var(--space-6) var(--space-12); border-bottom: var(--hairline) solid var(--line); }
.gx-bar h3 { margin: 0; font-size: var(--text-2xl, 28px); letter-spacing: -0.03em; font-weight: 500; }
.gx-bar p { margin: 4px 0 0; color: var(--ink-muted); font-size: var(--text-sm); }
.gx-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.gx-seg { display: inline-flex; border: var(--hairline) solid var(--line); border-radius: 10px; overflow: hidden; }
.gx-seg button { height: 36px; padding: 0 14px; border: 0; background: var(--ground); color: var(--ink-muted); font: inherit; font-size: var(--text-sm); cursor: pointer; }
.gx-seg button[aria-pressed="true"] { background: var(--surface-sunken); color: var(--ink); }
.gx-stage { padding: var(--space-8) var(--space-12) var(--space-10); background: var(--surface-sunken); }
.gx-cmp { position: relative; aspect-ratio: 1440 / 900; border: var(--hairline) solid var(--line); border-radius: 12px; overflow: hidden; background: #000; --pos: 50%; user-select: none; touch-action: pan-y; }
.gx-cmp img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: top; display: block; pointer-events: none; }
.gx-cmp .gx-before { clip-path: inset(0 calc(100% - var(--pos)) 0 0); }
.gx-cmp .gx-line { position: absolute; top: 0; bottom: 0; left: var(--pos); width: 2px; margin-left: -1px; background: #fff; box-shadow: 0 0 0 1px rgba(0,0,0,.25); pointer-events: none; }
.gx-cmp .gx-knob { position: absolute; top: 50%; left: var(--pos); width: 44px; height: 44px; margin: -22px 0 0 -22px; border-radius: 50%; background: #fff; box-shadow: 0 2px 10px rgba(0,0,0,.25); display: grid; place-items: center; pointer-events: none; font: 600 16px/1 var(--font-mono); color: #161615; }
.gx-cmp input { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: ew-resize; margin: 0; }
.gx-cmp input:focus-visible ~ .gx-knob { outline: 3px solid var(--focus); outline-offset: 2px; }
.gx-tag { position: absolute; top: 14px; padding: 6px 10px; border-radius: 999px; font: 500 12px/1 var(--font-mono); letter-spacing: .08em; text-transform: uppercase; background: rgba(0,0,0,.65); color: #fff; pointer-events: none; }
.gx-tag.l { left: 14px; } .gx-tag.r { right: 14px; background: rgba(255,255,255,.9); color: #161615; }
.gx-phones { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-6); max-width: 900px; margin: 0 auto; }
.gx-phones figure { margin: 0; }
.gx-phones figcaption { font: 500 12px/1 var(--font-mono); letter-spacing: .1em; text-transform: uppercase; color: var(--ink-muted); margin-bottom: 10px; }
.gx-phones img { width: 100%; display: block; border: var(--hairline) solid var(--line); border-radius: 14px; background: #fff; }
.gx-scenes { display: flex; flex-wrap: wrap; gap: 6px; margin-top: var(--space-5); align-items: center; font-size: var(--text-sm); color: var(--ink-muted); }
.gx-scenes code { font-size: 12px; }
.gx-cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--hairline); background: var(--line); border-top: var(--hairline) solid var(--line); }
.gx-card { background: var(--ground); padding: var(--space-5); display: flex; flex-direction: column; gap: 10px; color: inherit; text-decoration: none; border: 0; font: inherit; text-align: left; cursor: pointer; min-width: 0; }
.gx-card:hover { background: var(--surface-sunken); }
.gx-card img { width: 100%; height: auto; aspect-ratio: 1440 / 900; object-fit: cover; object-position: top; border: var(--hairline) solid var(--line); border-radius: 8px; }
.gx-card b { font-weight: 500; }
.gx-card span { font-size: var(--text-xs); color: var(--ink-muted); font-family: var(--font-mono); }
.gx-video { padding: var(--space-10) var(--space-12) var(--space-12); }
.gx-video video { width: 100%; display: block; border-radius: 12px; border: var(--hairline) solid var(--line); background: #000; aspect-ratio: 16 / 9; }
@media (max-width: 1000px) { .gx-cards { grid-template-columns: repeat(2, minmax(0, 1fr)); } .gx-cards > :last-child:nth-child(odd) { grid-column: 1 / -1; } }
@media (max-width: 760px) {
  .gx-tabs, .gx-bar, .gx-stage, .gx-video { padding-inline: var(--space-5); }
  .gx-phones { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
}
@media (max-width: 480px) { .gx-cards { grid-template-columns: 1fr; } }
'''


def page(exs):
    a, b = 'explain', '-anything'
    hero = st.pipeline('indigo', ['url', 'txt', 'img', 'css'], 'skill', ['read', 'draw', 'check'], 'site', ['real copy only', '6 scenes', 'before → after'],
                       aria='A website flowing through the explain-anything skill into a redesigned site')
    tabs = ''.join(f'<button class="gx-tab" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}" style="--c:{E(x["accent"])}"><i></i>{E(x["name"])}</button>' for i, x in enumerate(exs))
    cards = ''.join(f'<button class="gx-card" type="button" data-i="{i}"><img src="examples/{x["slug"]}/shots/after-desktop.png" alt="{E(x["name"])} redesign" loading="lazy" width="1440" height="900">'
                    f'<b>{E(x["name"])}</b><span>{E(x["url"].split("//")[1].strip("/"))} → explain-anything</span></button>' for i, x in enumerate(exs))
    data = json.dumps([{k: x.get(k) for k in ('slug', 'name', 'url', 'tagline', 'scenes', 'live', 'before_url', 'before_label', 'source')} for x in exs])
    steps = [('Read', 'Opens the real site and keeps only its own copy, numbers, commands and links.'),
             ('Plan', 'Each section gets one isometric scene that shows what its sentence says.'),
             ('Build', 'One content.py becomes the page, styles, script and fonts. No dependencies.'),
             ('Check', 'No sideways scroll, no JS errors and a working menu at 375, 768 and 1440 px.')]
    loop = ''.join(f'<li><span class="num">{i + 1:02d}</span><h3>{h}</h3><p class="bs-body">{t}</p></li>' for i, (h, t) in enumerate(steps))
    final = st.steps('indigo', ['read', 'plan', 'build', 'ship'], 'explained', aria='Four steps ticked, topped by a flag')
    GH = st.GH; STAR = st.STAR; MENU = st.MENU; MOON = st.MOON
    has_video = os.path.exists(os.path.join(ROOT, 'media', 'explain-anything-intro.mp4'))
    video = (f'''<section class="p-section" id="video"><div class="p-head"><div><span class="bs-label">Intro video</span><h2 class="bs-h1">One minute, made by the skill.</h2></div>
    <p class="bs-lead"><b>tools/video/make_video.py</b> turns a storyboard.json into a 1920×1080 video with music and sound effects, from the same isometric scenes.</p></div>
    <div class="gx-video"><video controls preload="metadata" playsinline poster="media/video-poster.jpg" src="media/explain-anything-intro.mp4"></video></div></section>''') if has_video else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>explain-anything — calm, animated landing pages (a Claude Code skill)</title>
<meta name="description" content="A Claude Code skill that turns any site into a calm Swiss hairline landing page with animated isometric scenes, before/after shots and an intro video.">
<meta name="theme-color" content="#4f52e0">
<meta property="og:type" content="website"><meta property="og:site_name" content="explain-anything"><meta property="og:url" content="{SITE_URL}">
<meta property="og:title" content="explain-anything — turn any site into a calm, animated story">
<meta property="og:description" content="A Claude Code skill: Swiss hairline layout, colourful isometric scenes, before/after shots and an intro video.">
<meta property="og:image" content="{SITE_URL}media/og.png"><meta property="og:image:width" content="1280"><meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE_URL}media/og.png">
<link rel="canonical" href="{SITE_URL}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M16 3 29 10 16 17 3 10Z' fill='%23fff' stroke='%23161615' stroke-width='2'/%3E%3Cpath d='M3 10 16 17v12L3 22Z' fill='%234f52e0' stroke='%23161615' stroke-width='2'/%3E%3Cpath d='M29 10 16 17v12l13-7Z' fill='%23161615'/%3E%3C/svg%3E">
<link rel="stylesheet" href="css/site.css">
<script>try{{var t=localStorage.getItem('site-theme');if(t)document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
</head>
<body>
<a class="g-skip" href="#main">Skip to content</a>
<header class="bs-topbar"><div class="bs-topbar-inner">
  <a class="g-logo" href="#top" aria-label="explain-anything home"><i class="g-logo-t"><span>{a}</span>{b}</i></a>
  <nav class="bs-topnav" aria-label="Main"><a href="#examples">Examples</a>{'<a href="#video">Video</a>' if has_video else ''}<a href="#how">How it works</a><a href="#install">Install</a></nav>
  <div class="p-nav-cta">
    <button id="theme-toggle" class="bs-btn bs-btn--ghost bs-btn--icon" type="button" aria-label="Switch to dark theme">{MOON}</button>
    <a class="p-gh" href="https://github.com/{REPO}" aria-label="Star on GitHub">{GH}<span class="p-gh-n">{STAR}<b data-stars data-repo="{REPO}"></b></span></a>
    <a class="bs-btn bs-btn--brand g-hide-sm" href="#install">Install</a>
    <button class="bs-btn bs-btn--ghost bs-btn--icon g-burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mnav" data-burger>{MENU}</button>
  </div></div>
  <nav class="g-mnav" id="mnav" aria-label="Main" hidden><div class="g-mnav-links"><a href="#examples">Examples</a>{'<a href="#video">Video</a>' if has_video else ''}<a href="#how">How it works</a><a href="#install">Install</a><a href="https://github.com/{REPO}">GitHub</a></div></nav>
</header>
<div class="bs-frame bs-frame--full" id="top"><main id="main">
  <section class="p-hero">
    <div class="p-hero-copy">
      <span class="bs-label">A Claude Code skill</span>
      <h1 class="bs-display">Turn any site into<br><span class="p-accent">a calm, animated story.</span></h1>
      <p class="bs-lead"><b>explain-anything redesigns a landing page in a Swiss hairline layout</b> and explains every section with a colourful isometric scene. Real copy only.</p>
      <div class="bs-row"><a class="bs-btn bs-btn--lg bs-btn--brand" href="#examples">See the examples</a><a class="bs-btn bs-btn--lg" href="https://github.com/{REPO}">{GH} GitHub</a></div>
      <div class="g-prompt"><div class="g-prompt-head"><span class="bs-label">Install the skill</span><button class="bs-btn g-copy" type="button" data-copy="#clone">Copy</button></div>
        <p id="clone">git clone https://github.com/{REPO}.git ~/.claude/skills/explain-anything</p></div>
    </div>
    <div class="p-hero-art bs-block bs-block--blue g-brand-block bs-block--gridlines">{hero}</div>
  </section>
  <div class="p-specs" style="grid-template-columns:repeat(4,minmax(0,1fr))">
    <div><span class="bs-label">Examples</span><b>{len(exs)}</b><span>real sites, before and after</span></div>
    <div><span class="bs-label">Scenes</span><b>6</b><span>pipeline, race, hub, stack, steps, merge</span></div>
    <div><span class="bs-label">Checked at</span><b>3</b><span>375, 768 and 1440 px, every build</span></div>
    <div><span class="bs-label">License</span><b>MIT</b><span>free and open source</span></div>
  </div>
  <section class="p-section" id="examples">
    <div class="p-head"><div><span class="bs-label">Examples</span><h2 class="bs-h1">Pick a site. <br>See what it became.</h2></div>
      <p class="bs-lead"><b>Drag the handle to compare.</b> Every redesign keeps the site's own words and numbers; only the layout and the story change. Unofficial concepts.</p></div>
    <div class="gx-tabs" role="tablist" aria-label="Examples">{tabs}</div>
    <div class="gx-view">
      <div class="gx-bar"><div><h3 id="gx-name"></h3><p id="gx-tag"></p></div>
        <div class="gx-actions"><div class="gx-seg" role="group" aria-label="Device"><button type="button" data-mode="desktop" aria-pressed="true">Desktop</button><button type="button" data-mode="phone" aria-pressed="false">Phone</button></div>
          <a class="bs-btn bs-btn--brand" id="gx-live" href="#">Open the redesign ↗</a><a class="bs-btn" id="gx-orig" href="#" rel="noopener">Original site ↗</a></div></div>
      <div class="gx-stage">
        <div class="gx-cmp" id="gx-cmp"><img id="gx-after" alt=""><img class="gx-before" id="gx-before" alt=""><span class="gx-tag l">Before</span><span class="gx-tag r">After</span>
          <div class="gx-line"></div><input type="range" min="0" max="100" value="50" aria-label="Before and after: drag to compare"><div class="gx-knob">⇆</div></div>
        <div class="gx-phones" id="gx-phones" hidden><figure><figcaption>Before</figcaption><img id="gx-pb" alt=""></figure><figure><figcaption>After</figcaption><img id="gx-pa" alt=""></figure><figure><figcaption>After · menu</figcaption><img id="gx-pm" alt=""></figure></div>
        <div class="gx-scenes" id="gx-scenes"></div>
      </div>
    </div>
    <div class="gx-cards">{cards}</div>
  </section>
  {video}
  <section class="p-section" id="how"><div class="p-head"><div><span class="bs-label">How it works</span><h2 class="bs-h1">Four steps, one content file.</h2></div>
    <p class="bs-lead"><b>Ask Claude Code to redesign a URL in the explain-anything style.</b> The skill reads, plans, builds and checks.</p></div><ol class="g-loop">{loop}</ol></section>
  <section class="p-section g-cta" id="install">
    <div class="p-hero-copy"><span class="bs-label">Install</span><h2 class="bs-h1 g-cta-h">One clone. Then just ask.</h2>
      <p class="bs-lead"><b>Clone it into your skills folder,</b> then say “redesign example.com in the explain-anything style”.</p>
      <div class="g-prompt"><div class="g-prompt-head"><span class="bs-label">Terminal</span><button class="bs-btn g-copy" type="button" data-copy="#clone2">Copy</button></div>
        <p id="clone2">git clone https://github.com/{REPO}.git ~/.claude/skills/explain-anything</p></div>
      <div class="bs-row"><a class="bs-btn bs-btn--lg bs-btn--brand" href="https://github.com/{REPO}">View on GitHub</a><a class="bs-btn bs-btn--lg" href="https://github.com/{REPO}/blob/main/SKILL.md">Read SKILL.md</a></div></div>
    <div class="g-cta-art bs-block bs-block--blue g-brand-block bs-block--gridlines">{final}</div>
  </section>
</main>
<footer>
  <div class="g-legal"><span>explain-anything · MIT · example redesigns are unofficial concepts; their copy belongs to each site.</span><a href="#top">Back to top ↑</a></div>
  <div class="p-wordmark" aria-hidden="true"><span class="is-go">{a}</span>{b}</div>
</footer></div>
<script>window.GX={data};</script>
<script src="js/site.js" defer></script>
<script src="js/gallery.js" defer></script>
</body></html>
'''


GALLERY_JS = r'''(function () {
  var X = window.GX, cur = 0, mode = 'desktop';
  var $ = function (id) { return document.getElementById(id); };
  var cmp = $('gx-cmp'), range = cmp.querySelector('input');
  function show(i, quiet) {
    cur = i; var x = X[i], base = 'examples/' + x.slug + '/';
    document.querySelectorAll('.gx-tab').forEach(function (t) { t.setAttribute('aria-selected', String(+t.getAttribute('data-i') === i)); });
    $('gx-name').textContent = x.name; $('gx-tag').textContent = x.tagline;
    $('gx-after').src = base + 'shots/after-desktop.png'; $('gx-after').alt = x.name + ' after: explain-anything redesign';
    $('gx-before').src = base + 'shots/before-desktop.png'; $('gx-before').alt = x.name + ' before: ' + x.url;
    $('gx-pb').src = base + 'shots/before-phone.png'; $('gx-pa').src = base + 'shots/after-phone.png'; $('gx-pm').src = base + 'shots/after-phone-menu.png';
    $('gx-pb').alt = x.name + ' before, phone'; $('gx-pa').alt = x.name + ' after, phone'; $('gx-pm').alt = x.name + ' after, phone menu open';
    $('gx-live').href = x.live || base; $('gx-orig').href = x.before_url || x.url;
    $('gx-orig').textContent = x.before_label || 'Original site ↗';
    $('gx-scenes').innerHTML = 'Scenes: ' + x.scenes.map(function (s) { return '<code>' + s + '</code>'; }).join(' ') +
      (x.source ? ' · <a class="bs-link" href="' + x.source + '">source</a>' : x.live ? '' : ' · <a class="bs-link" href="https://github.com/boracomet/explain-anything/blob/main/examples/' + x.slug + '/_kaynak/content.py">content.py</a>');
    if (!quiet) try { history.replaceState(null, '', '#' + x.slug); } catch (e) {}
  }
  function setMode(m) {
    mode = m; cmp.hidden = m !== 'desktop'; $('gx-phones').hidden = m !== 'phone';
    document.querySelectorAll('.gx-seg button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-mode') === m)); });
  }
  range.addEventListener('input', function () { cmp.style.setProperty('--pos', range.value + '%'); });
  document.addEventListener('click', function (e) {
    var t = e.target.closest('.gx-tab, .gx-card'); if (t) { show(+t.getAttribute('data-i')); if (t.classList.contains('gx-card')) document.getElementById('examples').scrollIntoView({ behavior: 'smooth' }); return; }
    var s = e.target.closest('.gx-seg button'); if (s) setMode(s.getAttribute('data-mode'));
  });
  document.querySelector('.gx-tabs').addEventListener('keydown', function (e) {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    var n = (cur + (e.key === 'ArrowRight' ? 1 : X.length - 1)) % X.length; show(n);
    document.querySelector('.gx-tab[data-i="' + n + '"]').focus();
  });
  var start = 0, h = location.hash.slice(1);
  X.forEach(function (x, i) { if (x.slug === h) start = i; });
  if (matchMedia('(max-width: 620px)').matches) setMode('phone');
  show(start, true);
  if (h && start) document.getElementById('examples').scrollIntoView();
})();
'''


def drop_missing_fonts(css, fonts_dir):
    """Remove @font-face rules whose font file is not present (Timeless Sans is not bundled), so pages make no 404 requests."""
    import re
    def keep(m):
        f = re.search(r"url\(['\"]?(?:\.\./)?fonts/([^'\")]+)", m.group(0))
        return m.group(0) if not f or os.path.exists(os.path.join(fonts_dir, f.group(1))) else ''
    return re.sub(r'@font-face\s*\{[^}]*\}', keep, css)


def main():
    exs = examples()
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'css')); os.makedirs(os.path.join(OUT, 'js')); os.makedirs(os.path.join(OUT, 'media'))
    open(os.path.join(OUT, 'css/site.css'), 'w').write(open(ROOT + '/starter/base.css').read() + open(ROOT + '/starter/page.css').read() + GALLERY_CSS)
    shutil.copy(ROOT + '/starter/site.js', OUT + '/js/site.js')
    open(os.path.join(OUT, 'js/gallery.js'), 'w').write(GALLERY_JS)
    shutil.copytree(ROOT + '/starter/fonts', OUT + '/fonts')
    for fn in ('og.png', 'explain-anything-intro.mp4', 'video-poster.jpg'):
        if os.path.exists(os.path.join(ROOT, 'media', fn)):
            shutil.copy(os.path.join(ROOT, 'media', fn), os.path.join(OUT, 'media', fn))
    for x in exs:
        copy_example(x['slug'])
    open(os.path.join(OUT, 'index.html'), 'w').write(page(exs))
    for root, _, files in os.walk(OUT):
        for f in files:
            if f.endswith('.css'):
                fp = os.path.join(root, f); fd = os.path.join(os.path.dirname(root), 'fonts')
                css = open(fp).read()
                open(fp, 'w').write(drop_missing_fonts(css, fd))
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    print('gallery:', OUT, '·', len(exs), 'examples')


if __name__ == '__main__':
    main()
