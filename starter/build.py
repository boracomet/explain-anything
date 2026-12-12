"""explain-anything starter: one-page Swiss hairline landing with animated isometric SVG scenes.

Copy this folder to <site>/_kaynak/, write content.py (CONTENT = {...}, same keys as below; real copy only), then:
    python3 _kaynak/build.py
It writes <site>/index.html, css/site.css (base.css + page.css + brand), js/site.js and fonts/.
"""
import re, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from iso import Iso, svg, OK, GO, f   # noqa: E402

SITE = os.path.dirname(HERE)

# ============================================================== CONTENT (replace everything)
CONTENT = {
    'lang': 'en',
    'title': 'Brand — one-line promise',
    'desc': 'One or two sentences for search and social cards.',
    'brand': ('Brand', ''),            # (accent part shown in brand colour, rest) e.g. ('Go', ' Anything')
    'logo': '',                        # img path relative to site root, or '' for a text-only logo
    'brand_color': ('#1f4fb8', '#173f96', '#eaf0fb'),   # block colour, ink (text) colour, soft tint
    'repo': '',                        # 'owner/name' shows a GitHub star button; '' hides it
    'nav': [('#how', 'How it works'), ('#features', 'Features'), ('#start', 'Get started')],
    'cta': ('Get started', '#start'),
    'hero': {
        'eyebrow': 'Category · short claim',
        'h1a': 'What it does, plainly.',
        'h1b': 'Why it matters.',
        'lead': '<b>One bold sentence that carries the point.</b> A quieter second sentence with the detail.',
        'buttons': [('Primary action', '#start', True), ('Secondary', '#how', False)],
        'command': ('Or install with one line', 'curl -fsSL https://example.com/install.sh | sh'),   # optional copy box
        'scene': ('pipeline', dict(pal='blue', inputs=['in', 'in', 'in', 'in'], machine='brand', stages=['read', 'work', 'check'],
                                   out='out', pills=['step one · 12', 'step two · ok', 'done · pass'])),
    },
    'specs': [('Label', '12', 'what the number means'), ('Label', '3.4x', 'what the number means'),
              ('Label', '99%', 'what the number means'), ('License', 'MIT', 'free and open source')],
    'showcases': [   # big split rows: art left/right alternates
        dict(id='how', eyebrow='Section label', h='A headline for this row.', body='Two or three sentences with real facts.',
             scene=('race', dict(pal='olive', lanes=[('before', '5.0 s'), ('after', '0.4 s')], pills=['59 / 59 match', '13x faster']))),
        dict(eyebrow='Second row', h='Another true claim.', body='Explain it with a number if there is one.',
             scene=('hub', dict(pal='lilac', center='$ api', names=['One', 'Two', 'Three', 'Four', 'Five']))),
    ],
    'tiles_head': ('Features', 'Everything in one place.', '<b>Short lead.</b> One more line.'),
    'tiles': [   # 3, 6 or 5 + a CTA tile
        dict(tag='Feature', title='First thing', body='One sentence.', scene=('stack', dict(pal='blue', src='source', dest='data.json'))),
        dict(tag='Feature', title='Second thing', body='One sentence.', scene=('steps', dict(pal='sun', labels=['one', 'two', 'three', 'four'], pill='all green'))),
        dict(tag='Feature', title='Third thing', body='One sentence.', scene=('merge', dict(pal='night', label='app', pills=['one binary', '0 deps']))),
    ],
    'steps_head': ('How it works', 'Four steps, one loop.', '<b>Keep it short.</b>'),
    'steps': [('Step one', 'What happens.'), ('Step two', 'What happens.'), ('Step three', 'What happens.'), ('Step four', 'What happens.')],
    'final': dict(id='start', eyebrow='Free and open source', h='Try it on your own project.', lead='<b>Bold line,</b> quiet line.',
                  buttons=[('Primary action', '#', True), ('Docs', '#', False)], quote='',
                  scene=('steps', dict(pal='blue', labels=['plan', 'build', 'check', 'ship'], pill='ready'))),
    'footer': [('Product', [('Docs', '#'), ('Changelog', '#')]), ('Project', [('GitHub', '#'), ('Issues', '#')]),
               ('Company', [('About', '#'), ('Contact', '#')])],
    'footer_note': 'One line about the product.',
    'legal': '© 2026 Brand',
    'wordmark': True,
}

# ============================================================== scenes (parameterised, built on iso.py)
BLOCK = {'blue': 'bs-block bs-block--blue g-brand-block bs-block--gridlines', 'lilac': 'bs-block g-lilac', 'olive': 'bs-block bs-block--olive',
         'clay': 'bs-block bs-block--clay', 'night': 'bs-block bs-block--night g-night-grid', 'sun': 'bs-block g-sun',
         'indigo': 'bs-block bs-block--blue g-brand-block bs-block--gridlines'}   # any palette drawn on the brand colour block


def pipeline(pal, inputs, machine, stages, out, pills, aria=''):
    """Inputs on the left feed a machine with three stage trays; results leave as a highlighted cube (hero)."""
    I = Iso(262, 228, pal)
    o = [I.plate(-130, -125, 130, 125, 10), I.grid(-130, -125, 130, 125)]
    ys = [-105, -55, -5, 45][:len(inputs)]
    for y in ys:
        o.append(I.line((-90, y + 15, 1), (-40, 0, 1), '#fff', sw=1.3))
    o.append(I.line((30, 0, 1), (72, 0, 1), '#fff', sw=1.3))
    for i, (name, y) in enumerate(zip(inputs, ys)):
        o.append(I.box(-122, y, 0, 32, 30, 22)); o.append(I.t_top(-114, y + 10, 22, name, 12, weight=600))
        o.append(I.leds(-118, y + 30, 9, n=2, step=7, delay=i * .3))
        o.append(I.packet((-90, y + 15, 2), (-40, 0, 2), i * .55, dur=2.2))
    o.append(I.box(-40, -40, 0, 70, 80, 40)); o.append(I.t_left(-34, 40, 24, machine, 10.5, weight=600)); o.append(I.leds(-34, 40, 10, n=3, step=7))
    for j, lab in enumerate(stages[:3]):
        yy = -33 + j * 23
        o.append(I.box(-33, yy, 40, 56, 18, 5, top=('#e9fbf1' if j == 2 else '#eef3ff'))); o.append(I.t_top(-28, yy + 12, 45, lab, 9, weight=600))
        px, py = I.p(14, yy + 9, 45)
        o.append(f'<circle class="iv-led" style="--d:{j * .45:.2f}s" cx="{f(px)}" cy="{f(py)}" r="2.6" fill="{OK}"/>')
    gx, gy = I.p(90, 0, 0)
    o.append(f'<ellipse class="g-pulse" cx="{f(gx)}" cy="{f(gy)}" rx="40" ry="20" fill="none" stroke="#fff" stroke-width="1.5"/>')
    o.append(I.box(72, -18, 0, 36, 36, 34, top=GO, left='#d6f4fb', right='#7fd3ea')); o.append(I.t_top(80, -4, 34, out, 13, fill='#fff', weight=700))
    o.append(I.packet((30, 0, 2), (72, 0, 2), .3, dur=1.4, fill=GO, stroke='#fff'))
    for (x, y), txt, d in zip([(22, 26), (330, 80), (350, 372)], pills, [.3, 1.0, 1.7]):
        o.append(I.pill(x, y, txt, d))
    return svg('0 0 520 440', ''.join(o), aria or None, 'art art-hero')


def race(pal, lanes, pills, aria=''):
    """Two lanes doing the same job; the second finishes far sooner (before/after, speed claims)."""
    I = Iso(250, 168, pal); c = I.c
    o = [I.plate(-130, -110, 130, 110, 10), I.grid(-130, -110, 130, 110)]
    L = [(-80, lanes[0][0], 4.6, 1, lanes[0][1]), (20, lanes[1][0], .55, 4, lanes[1][1])]
    for y, lab, dur, n, t in L:
        o.append(I.box(-115, y, 0, 210, 44, 8, top='#f3f5ea')); o.append(I.t_left(-108, y + 44, 1.5, lab, 8.5, weight=600))
        o.append(I.line((-100, y + 22, 9), (80, y + 22, 9), c['ink'], sw=1, op=.35))
    for y, lab, dur, n, t in L:
        o.append(I.box(100, y + 4, 0, 26, 36, 30, top='#fff')); o.append(I.t_left(102, y + 40, 12, t, 8, weight=600))
    for y, lab, dur, n, t in L:
        for k in range(n):
            o.append(I.card((-100, y + 22, 9), (88, y + 22, 9), round(k * dur / n, 2), dur=dur))
    o.append(I.pill(24, 26, pills[0], .4)); o.append(I.pill(356, 300, pills[1], 1.2, dot=GO))
    return svg('0 0 520 360', ''.join(o), aria or None, 'art art-wide')


def hub(pal, center, names, aria=''):
    """One centre wired to five satellites; packets flow out (integrations, agents, clients)."""
    I = Iso(260, 168, pal); c = I.c
    o = [I.plate(-125, -110, 125, 110, 10), I.grid(-125, -110, 125, 110)]
    pads = [(-100, -90), (40, -100), (-110, 30), (70, 20), (-20, 70)]
    for x, y in pads:
        o.append(I.line((0, 0, 1), (x + 15, y + 15, 1), c['ink'], sw=1.2, op=.6))
    for i, (x, y) in enumerate(pads):
        o.append(I.box(x, y, 0, 30, 30, 10, top='#fff')); o.append(I.packet((0, 0, 2), (x + 15, y + 15, 2), i * .5, dur=2.5, fill=c['a'], stroke='#fff'))
    o.append(f'<g class="iv-drop" style="--d:0s">{I.box(-25, -25, 0, 50, 50, 40, top=c["ink"])}{I.t_top(-16, -4, 40, center, 11, fill="#fff", weight=600)}</g>')
    for i, (n, (x, y)) in enumerate(zip(names, [(22, 24), (400, 40), (22, 300), (384, 230), (196, 320)])):
        o.append(I.pill(x, y, n, .5 + i * .45, dot=c['a']))
    return svg('0 0 520 360', ''.join(o), aria or None, 'art art-wide')


def stack(pal, src, dest, pill='saved', aria=''):
    """A source box sends cards that stack up as a record (capture, logging, import)."""
    I = Iso(200, 138, pal)
    o = [I.plate(-95, -95, 95, 95), I.grid(-95, -95, 95, 95, 38)]
    o.append(I.line((-30, 10, 1), (30, 10, 1), '#fff', sw=1.3))
    o.append(I.box(-80, -15, 0, 48, 50, 50)); o.append(I.t_left(-76, 35, 30, src, 9, weight=600)); o.append(I.leds(-76, 35, 14, n=3, step=7))
    for k in range(5):
        o.append(f'<g class="iv-drop" style="--d:{k * .55:.2f}s">{I.box(30, -10, k * 11, 46, 40, 9, top="#fff" if k % 2 else "#eef3ff")}</g>')
    o.append(I.t_left(34, 30, 2.5, dest, 7, weight=600))
    for k in range(3):
        o.append(I.card((-30, 10, 2), (26, 10, 2), round(k * .9, 1), dur=2.7))
    o.append(I.pill(22, 30, pill, .5))
    return svg('0 0 400 290', ''.join(o), aria or None)


def steps(pal, labels, pill, aria=''):
    """Four rising steps, each ticked, topped by a flag (process, onboarding, CTA)."""
    I = Iso(250, 196, pal); c = I.c
    o = [I.plate(-110, -110, 110, 110, 10), I.grid(-110, -110, 110, 110)]
    st = list(zip(labels, [-90, -50, -10, 30], [20, 40, 60, 80]))
    for i, (lab, x, h) in enumerate(st):
        o.append(f'<g class="g-rise" style="--d:{i * .45:.2f}s">{I.box(x, -30, 0, 40, 70, h)}{I.t_left(x + 5, 40, h - 12, lab, 9, weight=600)}</g>')
    for i, (lab, x, h) in enumerate(st):
        px, py = I.p(x + 20, 5, h); o.append(I.check(px, py - 2, 8, delay=.5 + i * .45))
    fx, fy = I.p(50, -5, 80)
    o.append(f'<g class="iv-pop" style="--d:2.2s"><line x1="{f(fx)}" y1="{f(fy)}" x2="{f(fx)}" y2="{f(fy - 54)}" stroke="{c["ink"]}" stroke-width="1.6"/>'
             f'<path class="g-flag" d="M{f(fx)},{f(fy - 54)} l40,9 l-40,11 z" fill="#fff" stroke="{c["ink"]}"/></g>')
    o.append(I.pill(20, 24, pill, 2.6))
    return svg('0 0 500 330', ''.join(o), aria or None, 'art art-cta')


def merge(pal, label, pills, aria=""):
    """Many small units collapse into one big block (consolidation, single binary, migration done)."""
    I = Iso(200, 156, pal)
    o = [I.plate(-95, -95, 95, 95), I.grid(-95, -95, 95, 95, 38, .07)]
    for i, (x, y) in enumerate([(-80, -80), (-80, 40), (45, -80), (45, 45), (-80, -20), (45, -18)]):
        o.append(f'<g class="g-merge" style="--d:{i * .25:.2f}s">{I.box(x, y, 0, 30, 30, 16)}</g>')
    o.append(f'<g class="g-grow">{I.box(-28, -28, 0, 56, 56, 64, top=GO, left="#2a2a28", right="#1a1a19", stroke="#5c5c58")}'
             f'{I.t_top(-18, -6, 64, label, 13, fill="#fff", weight=700)}{I.leds(-22, 28, 20, n=3, step=7)}</g>')
    o.append(I.pill(22, 30, pills[0], .9, dot=GO)); o.append(I.pill(262, 228, pills[1], 1.8))
    return svg('0 0 400 290', ''.join(o), aria or None)


SCENES = dict(pipeline=pipeline, race=race, hub=hub, stack=stack, steps=steps, merge=merge)


def scene(spec):
    kind, kw = spec
    return SCENES[kind](**kw), BLOCK[kw['pal']]


# ============================================================== page
GH = ('<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>')
STAR = '<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2-6.2 3.2L7 14.2 2 9.3l6.9-1z"/></svg>'
MENU = '<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
MOON = '<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
ARROW = '<svg class="i i-dir" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def btns(items):
    return ''.join(f'<a class="bs-btn bs-btn--lg{" bs-btn--brand" if p else ""}" href="{h}">{x}</a>' for x, h, p in items)


def logo(C, cls='g-logo'):
    img = f'<img src="{C["logo"]}" width="25" height="32" alt="">' if C['logo'] else ''
    a, b = C['brand']
    return f'<a class="{cls}" href="#top" aria-label="{a}{b} home">{img}<i class="g-logo-t"><span>{a}</span>{b}</i></a>'


def page(C):
    H = C['hero']
    cmd = (f'<div class="g-prompt"><div class="g-prompt-head"><span class="bs-label">{H["command"][0]}</span>'
           f'<button class="bs-btn g-copy" type="button" data-copy="#hero-cmd">Copy</button></div><p id="hero-cmd">{H["command"][1]}</p></div>') if H.get('command') else ''
    hero_art, hero_blk = scene(H['scene'])
    nav = ''.join(f'<a href="{h}">{x}</a>' for h, x in C['nav'])
    star = (f'<a class="p-gh" href="https://github.com/{C["repo"]}" aria-label="Star on GitHub">{GH}'
            f'<span class="p-gh-n">{STAR}<b data-stars data-repo="{C["repo"]}"></b></span></a>') if C['repo'] else ''
    specs = ''.join(f'<div><span class="bs-label">{l}</span><b>{v}</b><span>{d}</span></div>' for l, v, d in C['specs'])
    rows = []
    for i, s in enumerate(C['showcases']):
        art, blk = scene(s['scene'])
        art_cell = f'<div class="{blk} g-art-cell">{art}</div>'
        copy = (f'<div class="bs-cell bs-stack g-copy-cell"><span class="bs-label">{s["eyebrow"]}</span><h3 class="bs-h2">{s["h"]}</h3>'
                f'<p class="bs-body">{s["body"]}</p></div>')
        sid = f' id="{s["id"]}"' if s.get('id') else ''
        rows.append(f'<div class="bs-grid bs-grid-2 g-split reveal"{sid}>{art_cell + copy if i % 2 == 0 else copy + art_cell}</div>')
    tiles = []
    for i, t in enumerate(C['tiles']):
        art, blk = scene(t['scene'])
        tiles.append(f'<article class="bs-tile reveal"><div class="bs-tile-media {blk}">{art}</div><div class="bs-tile-body">'
                     f'<div class="p-tile-tag"><span class="num">{i + 1:02d}</span><span class="bs-label">{t["tag"]}</span></div>'
                     f'<h3 class="bs-tile-title">{t["title"]}</h3><p class="bs-body">{t["body"]}</p></div></article>')
    steps_html = ''.join(f'<li class="reveal"><span class="num">{i + 1:02d}</span><h3>{h}</h3><p class="bs-body">{b}</p></li>' for i, (h, b) in enumerate(C['steps']))
    F = C['final']; f_art, f_blk = scene(F['scene'])
    quote = f'<p class="g-quote">{F["quote"]}</p>' if F.get('quote') else ''
    foot = ''.join(f'<div><span class="bs-label">{h}</span>' + ''.join(f'<a href="{u}">{x}</a>' for x, u in links) + '</div>' for h, links in C['footer'])
    a, b = C['brand']
    wm = f'<div class="p-wordmark" aria-hidden="true"><span class="is-go">{a}</span>{b}</div>' if C['wordmark'] else ''
    th, tl, tlead = C['tiles_head']; sh, sl, slead = C['steps_head']
    return f'''<!DOCTYPE html>
<html lang="{C["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C["title"]}</title>
<meta name="description" content="{C["desc"]}">
<meta name="theme-color" content="{C["brand_color"][0]}">
<link rel="icon" href="{C.get('favicon') or 'data:,'}">
<link rel="stylesheet" href="css/site.css">
<script>try{{var t=localStorage.getItem('site-theme');if(t)document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
</head>
<body>
<a class="g-skip" href="#main">Skip to content</a>
<header class="bs-topbar">
  <div class="bs-topbar-inner">
    {logo(C)}
    <nav class="bs-topnav" aria-label="Main">{nav}</nav>
    <div class="p-nav-cta">
      <button id="theme-toggle" class="bs-btn bs-btn--ghost bs-btn--icon" type="button" aria-label="Switch to dark theme">{MOON}</button>
      {star}
      <a class="bs-btn bs-btn--brand g-hide-sm" href="{C["cta"][1]}">{C["cta"][0]}</a>
      <button class="bs-btn bs-btn--ghost bs-btn--icon g-burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mnav" data-burger>{MENU}</button>
    </div>
  </div>
  <nav class="g-mnav" id="mnav" aria-label="Main" hidden><div class="g-mnav-links">{nav}<a href="{C["cta"][1]}">{C["cta"][0]}</a></div></nav>
</header>
<div class="bs-frame bs-frame--full" id="top">
<main id="main">
  <section class="p-hero">
    <div class="p-hero-copy">
      <span class="bs-label">{H["eyebrow"]}</span>
      <h1 class="bs-display">{H["h1a"]}<br><span class="p-accent">{H["h1b"]}</span></h1>
      <p class="bs-lead">{H["lead"]}</p>
      <div class="bs-row">{btns(H["buttons"])}</div>
      {cmd}
    </div>
    <div class="p-hero-art {hero_blk}">{hero_art}</div>
  </section>
  <div class="p-specs" style="grid-template-columns:repeat({len(C["specs"])},minmax(0,1fr))">{specs}</div>
  <section class="p-section">{''.join(rows)}</section>
  <section class="p-section" id="features">
    <div class="p-head"><div><span class="bs-label">{th}</span><h2 class="bs-h1">{tl}</h2></div><p class="bs-lead">{tlead}</p></div>
    <div class="bs-grid g-tiles">{''.join(tiles)}</div>
  </section>
  <section class="p-section">
    <div class="p-head"><div><span class="bs-label">{sh}</span><h2 class="bs-h1">{sl}</h2></div><p class="bs-lead">{slead}</p></div>
    <ol class="g-loop">{steps_html}</ol>
  </section>
  <section class="p-section g-cta" id="{F["id"]}">
    <div class="p-hero-copy"><span class="bs-label">{F["eyebrow"]}</span><h2 class="bs-h1 g-cta-h">{F["h"]}</h2><p class="bs-lead">{F["lead"]}</p>
      <div class="bs-row">{btns(F["buttons"])}</div>{quote}</div>
    <div class="g-cta-art {f_blk}">{f_art}</div>
  </section>
</main>
<footer>
  <div class="p-footer"><div>{logo(C)}<p class="bs-body">{C["footer_note"]}</p></div>{foot}</div>
  <div class="g-legal"><span>{C["legal"]}</span><a href="#top">Back to top ↑</a></div>
  {wm}
</footer>
</div>
<script src="js/site.js" defer></script>
</body>
</html>
'''


def main():
    C = CONTENT
    if os.path.exists(os.path.join(HERE, 'content.py')):   # a site's own copy lives in content.py (CONTENT = {...})
        import content
        C = content.CONTENT
    blue, ink, soft = C['brand_color']
    brand = (f'\n/* brand */\n:root, [data-theme="light"] {{ --blue: {blue}; --blue-ink: {ink}; --blue-soft: {soft}; --focus: {blue}; }}\n'
             f'.g-brand-block {{ background-color: var(--blue); }}\n'
             '.g-logo-t { font-style: normal; }\n'
             '.bs-display, .bs-h1, .bs-h2, .g-cta-h { hyphens: manual; }\n'
             '@media (max-width: 1000px) { .p-specs { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; } }\n'
             '@media (max-width: 420px) { .p-specs { grid-template-columns: 1fr !important; } }\n')
    for d in ('css', 'js', 'fonts'):
        os.makedirs(os.path.join(SITE, d), exist_ok=True)
    css = open(os.path.join(HERE, 'base.css')).read() + '\n' + open(os.path.join(HERE, 'page.css')).read() + brand
    # Timeless Sans is not bundled: drop @font-face rules for missing files so the page makes no 404 requests
    css = re.sub(r'@font-face\s*\{[^}]*\}', lambda m: m.group(0) if not (f := re.search(r"fonts/([^'\")]+)", m.group(0)))
                 or os.path.exists(os.path.join(HERE, 'fonts', f.group(1))) else '', css)
    open(os.path.join(SITE, 'css/site.css'), 'w').write(css)
    shutil.copy(os.path.join(HERE, 'site.js'), os.path.join(SITE, 'js/site.js'))
    for fn in os.listdir(os.path.join(HERE, 'fonts')):
        shutil.copy(os.path.join(HERE, 'fonts', fn), os.path.join(SITE, 'fonts', fn))
    open(os.path.join(SITE, 'index.html'), 'w').write(page(C))
    print('wrote', os.path.join(SITE, 'index.html'))


if __name__ == '__main__':
    main()
