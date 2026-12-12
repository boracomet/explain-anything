"""explain-anything video maker: storyboard.json -> video.html (deterministic seek(t)) + audio.wav (+ timeline.json).

    python3 make_video.py storyboard.json OUTDIR
    node render.js OUTDIR            # frames/0000.jpg ... (needs playwright-core + Google Chrome)
    ffmpeg ... (see SKILL.md)        # or: python3 make_video.py storyboard.json OUTDIR --encode out.mp4  after render

Scene types: intro, hero, chips, steps, compare, stats, terminal, quote, outro.
`compare` plays before → after redesigns: each site opens as it was, a sweep turns it into the new page, which then scrolls. Art comes from the starter scenes
(pipeline, race, hub, stack, steps, merge) as ["kind", {kwargs}]. See storyboard.example.json.
"""
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(SKILL, 'starter'))
sys.path.insert(0, HERE)
import build as starter   # noqa: E402  (scenes + palettes)
import sfx                 # noqa: E402

PANEL = {'blue': ('#1f4fb8', 'grid-w'), 'indigo': (None, 'grid-w'), 'lilac': ('#cdc4f4', 'grid-k'), 'olive': ('#7d8a42', 'grid-w'),
         'clay': ('#ff5a36', 'grid-w'), 'night': ('#161615', 'grid-w'), 'sun': ('#f2c14e', 'grid-k')}
DEF = {'intro': 6.0, 'hero': 7.0, 'chips': 6.2, 'stats': 7.5, 'terminal': 6.2, 'quote': 4.6, 'outro': 4.8}
WIPES = ['left', 'up', 'right', 'circle']
esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def art(spec):
    kind, kw = spec
    return starter.SCENES[kind](**kw)


def panel(spec, color):
    bg, grid = PANEL.get(spec[1]['pal'], ('#1f4fb8', 'grid-w'))
    return bg or color, grid


def words(text, cls=''):
    return ' '.join(f'<span class="w{(" " + cls) if cls else ""}">{esc(w)}</span>' for w in text.split())


def plan(sb):
    t = 0.0; out = []
    for i, s in enumerate(sb['scenes']):
        if s.get('dur'): d = s['dur']
        elif s['type'] == 'steps': d = 0.6 + len(s['items']) * s.get('per', 3.6)
        elif s['type'] == 'compare': d = 0.4 + len(s['items']) * s.get('per', 4.4) + (2.9 if s.get('grid') else 0.2)
        else: d = DEF[s['type']]
        out.append(dict(s, i=i, start=round(t, 3), dur=round(d, 3), wipe=s.get('wipe') or WIPES[i % 4]))
        t += d
    return out, round(t, 3)


def layer(s, color):
    T, i = s['type'], s['i']
    eb = f'<div class="eyebrow">{esc(s.get("eyebrow", ""))}</div>' if s.get('eyebrow') else ''
    if T == 'intro':
        return (f'<section class="layer" id="s{i}" data-type="intro"><div class="hair h" style="top:140px"></div><div class="hair h" style="top:940px"></div>'
                f'<div class="hair v" style="left:120px"></div><div class="hair v" style="left:1800px"></div>'
                f'<div class="tag eyebrow"><span class="typed" data-text="{esc(s.get("eyebrow", "Introduction"))}"></span><i class="cur"></i></div>'
                f'<div class="sub">{s.get("sub", "")}</div></section>')
    if T == 'hero':
        bg, grid = panel(s['art'], color)
        return (f'<section class="layer" id="s{i}" data-type="hero"><div class="copy">{eb}<h1>{words(s["h1a"])}<br>{words(s["h1b"], "b")}</h1>'
                f'<p class="lead">{s.get("lead", "")}</p></div><div class="panel {grid}" style="background-color:{bg}"><div class="artwrap" data-s="{i}">{art(s["art"])}</div></div></section>')
    if T == 'chips':
        chips = ''.join(f'<div class="chip{"" if v else " is-planned"}"><span>{esc(n)}</span><b class="mono" data-count="{esc(v)}">{esc(v) or "soon"}</b></div>'
                        for n, v in s['items'])
        return (f'<section class="layer grid-w" id="s{i}" data-type="chips" style="background-color:{color}">{eb}<h2>{s["title"]}</h2>'
                f'<div class="chips">{chips}</div><div class="cube"><span>{esc(s.get("center", "go"))}</span><i class="ring"></i></div></section>')
    if T == 'steps':
        texts, panels, prog = [], [], []
        for k, it in enumerate(s['items']):
            bg, grid = panel(it['art'], color)
            cmd = f'<code class="cmd mono"><i>$</i> {esc(it["cmd"])}</code>' if it.get('cmd') else ''
            texts.append(f'<div class="st-text"><div class="st-num mono">{k + 1:02d}<span> / {len(s["items"]):02d}</span></div><h2 class="st-h">{esc(it["title"])}</h2>'
                         f'<p class="st-b">{it.get("body", "")}</p>{cmd}</div>')
            panels.append(f'<div class="panel st-panel {grid}" style="background-color:{bg}"><div class="artwrap big" data-s="{i}.{k}">{art(it["art"])}</div></div>')
            prog.append(f'<div>{esc(it["title"].lower())}<i></i></div>')
        return (f'<section class="layer" id="s{i}" data-type="steps"><div class="left">{"".join(texts)}<div class="prog" style="grid-template-columns:repeat({len(prog)},1fr)">{"".join(prog)}</div></div>'
                f'{"".join(panels)}</section>')
    if T == 'compare':
        n = len(s['items']); texts, cards, names, tiles = [], [], [], []
        cubes = ''.join(f'<i class="cp-cube">{CUBE}</i>' for _ in range(6))
        for k, it in enumerate(s['items']):
            texts.append(f'<div class="cp-text"><div class="st-num mono">{k + 1:02d}<span> / {n:02d}</span></div><h2 class="cp-name">{esc(it["name"])}</h2>'
                         f'<div class="cp-host mono">{esc(it.get("host", ""))}</div><p class="cp-note">{it.get("note", "")}</p></div>')
            cards.append(f'<div class="cp-card"><div class="cp-bar"><i></i><i></i><i></i><span class="cp-url mono"><b class="u0">{esc(it.get("host", ""))}</b>'
                         f'<b class="u1">{esc(s.get("after_label", "after"))} · {esc(it["name"].lower())}</b></span></div>'
                         f'<div class="cp-view"><img class="cp-after" src="{it["after"]}" alt=""><div class="cp-before"><img src="{it["before"]}" alt=""></div>'
                         f'<div class="cp-sweep"></div>{cubes}</div><span class="cp-tag t0 mono">Before</span><span class="cp-tag t1 mono">After</span></div>')
            names.append(f'<div>{esc(it["name"])}<i></i></div>')
            if s.get('grid'):
                tiles.append(f'<div class="cp-tile"><img src="{it.get("tile") or it["before"]}" alt=""><span class="mono">{esc(it["name"])}</span></div>')
        grid = f'<div class="cp-grid"><h2>{s["grid"]}</h2>{"".join(tiles)}</div>' if s.get('grid') else ''
        return (f'<section class="layer" id="s{i}" data-type="compare"><div class="cp-left">{eb}{"".join(texts)}'
                f'<div class="prog cp-list" style="grid-template-columns:repeat({n},1fr)">{"".join(names)}</div></div>{"".join(cards)}{grid}</section>')
    if T == 'stats':
        n = len(s['items']); w = (1680 - (n - 1) * 40) // n; cards = []
        for k, it in enumerate(s['items']):
            bg, grid = panel(it['art'], color)
            cards.append(f'<div class="pcard" style="left:{120 + k * (w + 40)}px;width:{w}px"><div class="art-a {grid}" style="background-color:{bg}"><div class="artwrap" data-s="{i}.{k}">{art(it["art"])}</div></div>'
                         f'<div class="st"><div class="lab">{esc(it["label"])}</div><div class="big"><span class="num" data-to="{esc(it["value"])}" data-from="{esc(it.get("from", ""))}">{esc(it["value"])}</span>'
                         f' <small>{esc(it.get("unit", ""))}</small></div><div class="note">{it.get("note", "")}</div></div></div>')
        return f'<section class="layer" id="s{i}" data-type="stats"><div class="head">{eb}<h2>{s["title"]}</h2></div>{"".join(cards)}</section>'
    if T == 'terminal':
        bg, grid = panel(s['art'], color)
        lines = json.dumps(s['lines']).replace('"', '&quot;')
        return (f'<section class="layer" id="s{i}" data-type="terminal"><div class="copy">{eb}<h2>{s["title"]}</h2><div class="term"><div class="th"><i></i><i></i><i></i></div>'
                f'<pre class="tty" data-lines="{lines}"></pre></div></div><div class="panel {grid}" style="background-color:{bg}"><div class="artwrap" data-s="{i}">{art(s["art"])}</div></div></section>')
    if T == 'quote':
        bg, grid = panel(s['art'], color)
        a, b = s['text']
        return (f'<section class="layer" id="s{i}" data-type="quote"><div class="copy">{eb}<blockquote>{words(a)}<br>{words(b, "b")}</blockquote>'
                f'<div class="by">{esc(s.get("by", ""))}</div></div><div class="panel {grid}" style="background-color:{bg}"><div class="artwrap" data-s="{i}">{art(s["art"])}</div></div></section>')
    if T == 'outro':
        return (f'<section class="layer" id="s{i}" data-type="outro"><div class="wm"></div><div class="meta"><div class="url">{esc(s.get("url", ""))}</div>'
                f'<div class="lic">{esc(s.get("note", ""))}</div></div><div class="runner"></div></section>')
    raise SystemExit('unknown scene type ' + T)


CUBE = '''<svg viewBox="0 0 54 54" width="44" height="44"><path d="M27 4 50 16 27 28 4 16Z" fill="#fff" stroke="#161615" stroke-width="2" stroke-linejoin="round"/><path d="M4 16 27 28v22L4 38Z" fill="var(--accent)" stroke="#161615" stroke-width="2" stroke-linejoin="round"/><path d="M50 16 27 28v22l23-12Z" fill="#161615" fill-opacity=".55" stroke="#161615" stroke-width="2" stroke-linejoin="round"/></svg>'''
CSS = open(os.path.join(HERE, 'video.css')).read()


def html(sb, scenes, dur):
    color = sb.get('color', '#1f4fb8')
    a, b = sb['brand']
    logo_img = f'<img src="{sb["logo"]}" alt="">' if sb.get('logo') else ''
    chars = lambda s, cls: ''.join(f'<span class="ch {cls}">{esc(c) if c != " " else "&nbsp;"}</span>' for c in s)
    runner = sb.get('runner')
    css = CSS.replace('{{COLOR}}', color).replace('{{RUNNER}}', runner or '')
    head = (f'<header id="hdr"><div class="sec mono" id="sec"></div>'
            + (f'<div class="gh"><span class="mono">{esc(sb["badge"])}</span></div>' if sb.get('badge') else '') + '<div class="bar" id="bar"></div></header>')
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{esc(a + b)} — video</title>
<link rel="stylesheet" href="css/site.css"><style>{css}</style></head><body><div id="stage">
{"".join(layer(s, color) for s in scenes)}
{head}
<div id="logo">{logo_img}<span class="go">{chars(a, "")}</span><span>{chars(b, "")}</span></div>
</div>
<script>window.SB={json.dumps({"scenes": [{k: s[k] for k in ("i", "type", "start", "dur", "wipe", "label", "eyebrow") if k in s} | ({"n": len(s["items"]), "per": s.get("per", 3.6)} if s["type"] == "steps" else {"n": len(s["items"]), "per": s.get("per", 4.4), "grid": bool(s.get("grid"))} if s["type"] == "compare" else {}) for s in scenes], "dur": dur, "brand": [a, b], "runner": bool(runner)})};</script>
<script src="engine.js"></script></body></html>'''


def audio(scenes, dur, out, nbrand=10):
    mx = sfx.Mix(dur)
    first = next((s for s in scenes if s['type'] != 'intro'), scenes[0])
    last = next((s for s in scenes if s['type'] == 'outro'), None)
    on, off = first['start'], (last['start'] if last else dur - 1)
    breaks = [(s['start'] - 1.6, s['start']) for s in scenes if s['type'] in ('steps', 'compare') and s['start'] > on + 2]
    arp = [(s['start'], s['start'] + s['dur']) for s in scenes if s['type'] in ('steps', 'stats', 'compare')]
    sfx.music(mx, on, off, breaks, arp)
    for s in scenes:
        S, D, T = s['start'], s['dur'], s['type']
        if s['i'] > 0 and T != 'outro':
            mx.add(S - .05, sfx.whoosh(.7, 250, 5000), .32)
        if T == 'intro':
            n = len(s.get('eyebrow', 'Introduction'))
            for k in range(n):
                mx.add(S + .45 + k * (.9 / n), sfx.tick(), .16)
            mx.add(S + 1.40, sfx.thump(), .55); mx.add(S + 1.42, sfx.bell(sfx.note(84)), .12)
            for k in range(nbrand):
                mx.add(S + 1.50 + k * .065, sfx.pop(700 + k * 55), .10)
            mx.add(S + 2.85, sfx.whoosh(.6, 400, 2500), .10)
            mx.add(S + D - 1.9, sfx.riser(1.2), .18)
            mx.add(S + D - .85, sfx.whoosh(.7, 250, 5000), .3)
        elif T == 'hero':
            for k in range(len((s['h1a'] + ' ' + s['h1b']).split())):
                mx.add(S + .8 + k * .085, sfx.pop(500 + (k % 5) * 80, dur=.07), .07)
        elif T == 'chips':
            for k in range(len(s['items'])):
                mx.add(S + 1.0 + k * .11, sfx.pop(800 + k * 40), .09)
            for k in range(14):
                mx.add(S + 1.3 + k * .09, sfx.tick(), .05)
            mx.add(S + D - 2.0, sfx.riser(.7), .14)
            mx.add(S + D - 1.25, sfx.thump(), .5); mx.add(S + D - 1.2, sfx.bell(sfx.note(79)), .10)
        elif T == 'steps':
            for k in range(len(s['items'])):
                ts = S + .4 + k * s.get('per', 3.6)
                if k: mx.add(ts - .2, sfx.whoosh(.7, 250, 5000), .3)
                mx.add(ts + .05, sfx.pop(420, dur=.12), .10)
                mx.add(ts + 1.2, sfx.blip(900, 1500, dur=.09), .06)
        elif T == 'compare':
            per = s.get('per', 4.4); n = len(s['items'])
            mx.add(S + .02, sfx.thump(), .5)
            for k in range(n):
                ts = S + .4 + k * per
                if k: mx.add(ts - .4, sfx.whoosh(.7, 250, 5000), .3)
                mx.add(ts + .15, sfx.pop(380, dur=.12), .09)
                mx.add(ts + .45, sfx.blip(700, 1100, dur=.08), .05)
                mx.add(ts + .55, sfx.riser(.75), .13)
                mx.add(ts + 1.25, sfx.whoosh(.9, 300, 7000), .36)
                for j in range(6):
                    mx.add(ts + 1.3 + j * .06 + .25, sfx.pop(900 + j * 120, dur=.05), .05)
                mx.add(ts + 2.05, sfx.thump(), .4)
                mx.add(ts + 2.08, sfx.bell(sfx.note(84 + [0, 4, 7, 12, 7, 4][k % 6]), dur=1.6), .13)
                mx.add(ts + 2.12, sfx.bell(sfx.note(91 + [0, 4, 7, 5, 0, 4][k % 6]), dur=1.2), .06)
                tt = ts + 2.5
                while tt < ts + per - .5:
                    mx.add(tt, sfx.tick(), .035); tt += .18
            if s.get('grid'):
                G = S + .4 + n * per
                mx.add(G - .35, sfx.whoosh(.7, 250, 5000), .3)
                for k in range(n):
                    mx.add(G + .05 + k * .1, sfx.pop(620 + k * 70), .1)
                mx.add(G + .75, sfx.bell(sfx.note(84), dur=1.8), .12); mx.add(G + .78, sfx.bell(sfx.note(88), dur=1.6), .08)
        elif T == 'stats':
            for k in range(len(s['items'])):
                mx.add(S + .6 + k * .3, sfx.thump(), .28)
                a = S + 1.6 + k * .6; tt = a
                while tt < a + 2.0:
                    mx.add(tt, sfx.tick(), .07); tt += .05 + (tt - a) * .06
                mx.add(a + 2.0, sfx.bell(sfx.note(84 + 4 * k), dur=1.4), .1)
        elif T == 'terminal':
            t = S + 1.1
            for ln in s['lines']:
                if ln.startswith('$'):
                    d = min(1.4, len(ln) * .02); k = t
                    while k < t + d:
                        mx.add(k, sfx.tick(), .09); k += .045
                    t += d + .3
                else:
                    if ln.startswith('✓'): mx.add(t, sfx.bell(sfx.note(84), dur=.9), .08)
                    t += .4
        elif T == 'quote':
            n = len((s['text'][0] + ' ' + s['text'][1]).split())
            for k in range(n):
                mx.add(S + .6 + k * .12, sfx.pop(520 + k * 30, dur=.07), .07)
            mx.add(S + 2.8, sfx.bell(sfx.note(91), dur=1.5), .09)
        elif T == 'outro':
            mx.add(S - .1, sfx.whoosh(.7, 250, 5000), .3)
            for k in range(12):
                mx.add(S + .3 + k * .05, sfx.pop(600 + k * 40, dur=.06), .07)
            mx.add(S + D - .7, sfx.bell(sfx.note(84), dur=1.6), .2); mx.add(S + D - .68, sfx.bell(sfx.note(91), dur=1.4), .12)
    mx.save(out)


def main():
    sbp, out = sys.argv[1], sys.argv[2]
    sb = json.load(open(sbp)); os.makedirs(out, exist_ok=True)
    sbdir = os.path.dirname(os.path.abspath(sbp)); os.makedirs(os.path.join(out, 'img'), exist_ok=True)
    for i, sc in enumerate(sb['scenes']):   # copy compare screenshots next to the page
        if sc['type'] != 'compare': continue
        for k, it in enumerate(sc['items']):
            for key in ('before', 'after', 'tile'):
                if it.get(key):
                    dst = f'img/{i}_{k}_{key}' + os.path.splitext(it[key])[1]
                    shutil.copy(os.path.join(sbdir, it[key]), os.path.join(out, dst)); it[key] = dst
    scenes, dur = plan(sb)
    css_dir = os.path.join(out, 'css'); os.makedirs(css_dir, exist_ok=True)
    open(os.path.join(css_dir, 'site.css'), 'w').write(open(os.path.join(SKILL, 'starter/base.css')).read() + open(os.path.join(SKILL, 'starter/page.css')).read())
    shutil.copytree(os.path.join(SKILL, 'starter/fonts'), os.path.join(out, 'fonts'), dirs_exist_ok=True)
    shutil.copy(os.path.join(HERE, 'engine.js'), out)
    for k in ('logo', 'runner'):   # copy local images next to the page
        if sb.get(k) and os.path.exists(os.path.join(os.path.dirname(sbp), sb[k])):
            shutil.copy(os.path.join(os.path.dirname(sbp), sb[k]), out); sb[k] = os.path.basename(sb[k])
    open(os.path.join(out, 'video.html'), 'w').write(html(sb, scenes, dur))
    json.dump({'dur': dur, 'scenes': scenes}, open(os.path.join(out, 'timeline.json'), 'w'), indent=1, default=str)
    audio(scenes, dur, os.path.join(out, 'audio.wav'), len((sb['brand'][0] + sb['brand'][1]).replace(' ', '')))
    print(f'wrote {out}/video.html and audio.wav · {dur:.1f} s · {len(scenes)} scenes')
    if '--encode' in sys.argv:
        mp4 = sys.argv[sys.argv.index('--encode') + 1]
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', os.path.join(out, 'frames/%04d.jpg'), '-i', os.path.join(out, 'audio.wav'),
                        '-filter_complex', '[1:a]aecho=0.8:0.6:70|140:0.18|0.10,pan=stereo|c0=c0|c1=c0[a]', '-map', '0:v', '-map', '[a]',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                        '-movflags', '+faststart', '-shortest', mp4], check=True)
        print('encoded', mp4)


if __name__ == '__main__':
    main()
