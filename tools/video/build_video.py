"""Go Anything — 60 s introduction video (1920x1080). Writes video.html (deterministic, seek(t)) and timeline.json."""
import json, sys, os
SITE = os.path.abspath(os.environ.get('SITE', '.'))   # site folder with _kaynak/art.py, css/site.css and img/
sys.path.insert(0, SITE + '/_kaynak')
import art  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
DUR = 60.0

# scene windows (start, end) in seconds
S = {
    'intro':  (0.0, 6.6),
    'hero':   (6.0, 13.6),
    'langs':  (13.0, 19.4),
    'steps':  (19.0, 37.4),
    'proof':  (37.0, 45.8),
    'agents': (45.4, 51.6),
    'gate':   (51.2, 55.8),
    'outro':  (55.4, 60.0),
}
STEP0, STEPLEN = 19.4, 3.6

STEPS = [
    ('01', 'Record', 'Runs the original on edge cases and your own inputs, and saves what it returns, throws and prints.', 'go-anything record', art.t_record, '#1f4fb8', 'grid-w'),
    ('02', 'Port', 'Profiles a real run and lifts the slow part out. Your agent writes the Go in port/port.go.', 'go-anything go -- &lt;slow command&gt;', art.t_go, '#f2c14e', 'grid-k'),
    ('03', 'Diff', 'Replays every recorded case against the Go port. Byte for byte, case by case.', 'go-anything diff', art.t_diff, '#cdc4f4', 'grid-k'),
    ('04', 'Gate', 'Nothing ships until diff, vet, test and unsafe all pass.', 'go-anything gate', art.t_gate, '#f53003', 'grid-w'),
    ('05', 'Lift', 'A whole CLI or server moves over unit by unit, then app lift leaves a pure Go app.', 'go-anything app lift', art.t_lift, '#161615', 'grid-w'),
]
LANGS = [('TypeScript / JS', 2379), ('Python', 2416), ('C', 1310), ('Rust', 944), ('Ruby', 671), ('PHP', 2244),
         ('Swift', 759), ('Java', 0), ('C#', 0), ('Kotlin', 0), ('PowerShell', 0)]

GOPHER = 'file://' + SITE + '/img/gopher-run.png'
LOGO = 'file://' + SITE + '/img/logo-mark.png'


def step_panels():
    o = []
    for i, (n, name, body, cmd, fn, col, grid) in enumerate(STEPS):
        o.append(f'<div class="panel st-panel {grid}" data-i="{i}" style="background-color:{col}"><div class="artwrap big" data-s="st{i}">{fn()}</div></div>')
    return ''.join(o)


def step_texts():
    o = []
    for i, (n, name, body, cmd, *_ ) in enumerate(STEPS):
        o.append(f'<div class="st-text" data-i="{i}"><div class="st-num mono">{n}<span> / 05</span></div>'
                 f'<h2 class="st-h">{name}</h2><p class="st-b">{body}</p><code class="cmd mono"><i>$</i> {cmd}</code></div>')
    return ''.join(o)


def lang_chips():
    o = []
    for i, (nm, n) in enumerate(LANGS):
        cnt = f'<b class="mono" data-count="{n}">0/{n:,}</b>' if n else '<b class="mono planned">planned</b>'
        o.append(f'<div class="chip{" is-planned" if not n else ""}" data-i="{i}"><span>{nm}</span>{cnt}</div>')
    return ''.join(o)


HTML = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Go Anything — Introduction</title>
<link rel="stylesheet" href="file://{SITE}/css/site.css">
<style>
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:#fdfdfc}}
*{{box-sizing:border-box}}
#stage{{position:relative;width:1920px;height:1080px;overflow:hidden;background:#fdfdfc;font-family:"Timeless Sans","Instrument Sans",sans-serif;color:#161615;
  --blue:#1f4fb8;--ink:#161615;--muted:#6b6b66;--line:#e6e6e1}}
.mono{{font-family:"Geist Mono",ui-monospace,monospace}}
.layer{{position:absolute;inset:0;visibility:hidden;background:#fdfdfc}}
.hair{{position:absolute;background:var(--line)}}
.hair.h{{left:0;right:0;height:1px;transform-origin:left}}
.hair.v{{top:0;bottom:0;width:1px;transform-origin:top}}
.grid-w{{background-image:linear-gradient(to right,rgba(255,255,255,.10) 1px,transparent 1px),linear-gradient(to bottom,rgba(255,255,255,.10) 1px,transparent 1px);background-size:36px 36px}}
.grid-k{{background-image:linear-gradient(to right,rgba(0,0,0,.08) 1px,transparent 1px),linear-gradient(to bottom,rgba(0,0,0,.08) 1px,transparent 1px);background-size:36px 36px}}
.panel{{position:absolute;top:0;bottom:0;right:0;width:1000px;display:grid;place-items:center;overflow:hidden}}
.artwrap svg{{width:100%;height:auto;display:block;overflow:visible}}
.artwrap.big{{width:860px}}
.eyebrow{{font-family:"Geist Mono",monospace;font-size:20px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}}
.w{{display:inline-block;will-change:transform}}
/* header */
#hdr{{position:absolute;left:0;right:0;top:0;height:84px;border-bottom:1px solid var(--line);background:#fdfdfc;z-index:20;visibility:hidden}}
#hdr .sec{{position:absolute;left:400px;top:30px;font-size:19px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}}
#hdr .gh{{position:absolute;right:56px;top:21px;display:flex;align-items:center;gap:12px;height:42px;padding:0 18px;border:1px solid var(--line);border-radius:10px;font-size:18px}}
#hdr .bar{{position:absolute;left:0;bottom:-1px;height:3px;background:var(--blue);width:0}}
/* logo (shared, moves from centre to header) */
#logo{{position:absolute;left:0;top:0;z-index:30;display:flex;align-items:center;gap:.22em;font-weight:600;letter-spacing:-.05em;white-space:nowrap;transform-origin:0 0;font-size:200px;line-height:1}}
#logo img{{height:.92em;width:auto;margin-right:.08em}}
#logo .go{{color:var(--blue)}}
#logo .ch{{display:inline-block}}
/* intro */
#intro .tag{{position:absolute;left:0;right:0;top:300px;text-align:center}}
#intro .tag .cur{{display:inline-block;width:.6em;height:1.1em;background:var(--blue);vertical-align:-4px;margin-left:4px}}
#intro .sub{{position:absolute;left:0;right:0;top:700px;text-align:center;font-size:40px;color:var(--muted);letter-spacing:-.01em}}
#intro .sub b{{color:var(--ink);font-weight:500}}
/* hero */
#hero .copy{{position:absolute;left:120px;top:250px;width:760px}}
#hero h1{{margin:28px 0 0;font-size:108px;line-height:1;letter-spacing:-.045em;font-weight:500}}
#hero h1 .b{{color:var(--blue)}}
#hero .lead{{margin-top:44px;font-size:30px;line-height:1.4;color:var(--muted)}}
#hero .lead b{{color:var(--ink);font-weight:500}}
#hero .panel{{top:84px;background:#1f4fb8}}
#hero .artwrap{{width:900px}}
/* langs */
#langs{{background:#1f4fb8;color:#fff}}
#langs .grid-w{{position:absolute;inset:0}}
#langs h2{{position:absolute;left:120px;top:170px;margin:0;font-size:86px;letter-spacing:-.04em;font-weight:500;line-height:1}}
#langs h2 .n{{font-family:"Geist Mono",monospace;color:#7fd3ea}}
#langs .eyebrow{{position:absolute;left:120px;top:128px;color:rgba(255,255,255,.7)}}
.chips{{position:absolute;left:120px;top:360px;width:1680px;display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}
.chip{{height:132px;border:1px solid rgba(255,255,255,.35);border-radius:14px;background:rgba(255,255,255,.08);padding:22px 26px;display:flex;flex-direction:column;justify-content:space-between}}
.chip span{{font-size:34px;font-weight:500;letter-spacing:-.02em}}
.chip b{{font-size:22px;color:#b9f0ff;font-weight:500}}
.chip.is-planned{{border-style:dashed;background:transparent}}
.chip.is-planned span{{color:rgba(255,255,255,.65)}}
.chip b.planned{{color:rgba(255,255,255,.5)}}
#gocube{{position:absolute;left:960px;top:640px;width:260px;height:260px;margin:-130px 0 0 -130px;border-radius:40px;background:#00add8;color:#fff;display:grid;place-items:center;font:700 120px "Geist Mono",monospace;box-shadow:0 0 0 2px #fff inset}}
#gocube .ring{{position:absolute;inset:-2px;border:3px solid #fff;border-radius:40px}}
/* steps */
#steps .left{{position:absolute;left:120px;top:84px;bottom:0;width:740px}}
.st-text{{position:absolute;left:0;top:200px;width:720px}}
.st-num{{font-size:30px;color:var(--blue)}}
.st-num span{{color:var(--muted)}}
.st-h{{margin:18px 0 0;font-size:150px;line-height:.95;letter-spacing:-.05em;font-weight:500}}
.st-b{{margin:34px 0 0;font-size:32px;line-height:1.4;color:var(--muted);max-width:680px}}
.cmd{{display:inline-block;margin-top:40px;font-size:24px;padding:16px 22px;border:1px solid var(--line);border-radius:12px;background:#f4f4f1;color:var(--ink)}}
.cmd i{{font-style:normal;color:var(--muted)}}
.prog{{position:absolute;left:0;bottom:90px;width:720px;display:grid;grid-template-columns:repeat(5,1fr);gap:10px}}
.prog div{{font-family:"Geist Mono",monospace;font-size:17px;color:var(--muted);padding-top:16px;position:relative}}
.prog div::before{{content:"";position:absolute;left:0;right:0;top:0;height:4px;background:var(--line)}}
.prog div i{{position:absolute;left:0;top:0;height:4px;background:var(--blue);width:0}}
#steps .panel{{top:84px;width:1000px}}
/* proof */
#proof .head{{position:absolute;left:120px;top:140px}}
#proof h2{{margin:14px 0 0;font-size:76px;letter-spacing:-.04em;font-weight:500;line-height:1}}
.pcard{{position:absolute;top:340px;width:820px;height:700px;border:1px solid var(--line);overflow:hidden;background:#fdfdfc}}
.pcard .art-a{{height:430px;display:grid;place-items:center;overflow:hidden}}
.pcard .art-a .artwrap{{width:600px}}
.pcard .st{{padding:28px 36px}}
.pcard .lab{{font-family:"Geist Mono",monospace;font-size:18px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}}
.pcard .big{{font-family:"Geist Mono",monospace;font-size:96px;letter-spacing:-.04em;color:var(--blue);line-height:1;margin-top:14px}}
.pcard .big small{{font-size:36px;color:var(--muted);letter-spacing:0}}
.pcard .note{{font-size:24px;color:var(--muted);margin-top:14px}}
.pcard .note b{{color:var(--ink);font-weight:500}}
/* agents */
#agents .copy{{position:absolute;left:120px;top:220px;width:780px}}
#agents h2{{margin:22px 0 0;font-size:96px;line-height:1;letter-spacing:-.045em;font-weight:500}}
.term{{margin-top:56px;border-radius:16px;background:#161615;color:#e9e9e4;padding:0;overflow:hidden;font-family:"Geist Mono",monospace;font-size:22px;line-height:1.7}}
.term .th{{display:flex;gap:9px;padding:16px 20px;border-bottom:1px solid rgba(255,255,255,.1)}}
.term .th i{{width:13px;height:13px;border-radius:50%;background:#3a3a38}}
.term pre{{margin:0;padding:22px 26px;white-space:pre-wrap;font:inherit;min-height:250px}}
.term .p{{color:#8d8d88}}
.term .ok{{color:#2fbf71}}
#agents .panel{{top:84px;background:#cdc4f4}}
/* gate */
#gate .panel{{top:84px;background:#1f4fb8}}
#gate .copy{{position:absolute;left:120px;top:260px;width:800px}}
#gate blockquote{{margin:26px 0 0;font-size:100px;line-height:1.02;letter-spacing:-.045em;font-weight:500}}
#gate blockquote .b{{color:var(--blue)}}
#gate .by{{margin-top:40px;font-size:28px;color:var(--muted)}}
/* outro */
#outro .wm{{position:absolute;left:0;right:0;top:330px;text-align:center;font-size:330px;line-height:.9;letter-spacing:-.06em;font-weight:600;white-space:nowrap}}
#outro .wm .is-go{{color:var(--blue)}}
#outro .wm span{{display:inline-block}}
#outro .meta{{position:absolute;left:0;right:0;top:760px;text-align:center}}
#outro .url{{font-family:"Geist Mono",monospace;font-size:38px;color:var(--ink)}}
#outro .lic{{margin-top:22px;font-size:26px;color:var(--muted)}}
#runner{{position:absolute;left:0;top:0;width:72px;height:84px;background:url({GOPHER}) 0 0/576px 84px no-repeat;image-rendering:pixelated;transform-origin:50% 100%}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0;z-index:50;pointer-events:none}}
</style></head><body>
<div id="stage">

<section class="layer" id="intro">
  <div class="hair h" style="top:140px"></div><div class="hair h" style="top:940px"></div>
  <div class="hair v" style="left:120px"></div><div class="hair v" style="left:1800px"></div>
  <div class="tag eyebrow"><span id="typed"></span><i class="cur"></i></div>
  <div class="sub"><b>Rewrite your app in Go,</b> checked against the original at every step.</div>
</section>

<section class="layer" id="hero">
  <div class="copy">
    <div class="eyebrow">Migrate to Go · checked case by case</div>
    <h1><span class="w">Rewrite</span> <span class="w">your</span> <span class="w">app</span> <span class="w">in</span> <span class="w">Go.</span><br><span class="w b">Prove</span> <span class="w b">it</span> <span class="w b">behaves</span> <span class="w b">the</span> <span class="w b">same.</span></h1>
    <p class="lead"><b>Go Anything records what your code does,</b> then replays every case against the Go port. Nothing ships until the outputs match.</p>
  </div>
  <div class="panel grid-w"><div class="artwrap" data-s="hero">{art.hero()}</div></div>
</section>

<section class="layer" id="langs">
  <div class="grid-w"></div>
  <div class="eyebrow">Languages</div>
  <h2>Bring code from <span class="n">11</span> languages.</h2>
  <div class="chips">{lang_chips()}</div>
  <div id="gocube"><span>go</span><i class="ring"></i></div>
</section>

<section class="layer" id="steps">
  <div class="left">{step_texts()}
    <div class="prog">{''.join(f'<div>{s[1].lower()}<i></i></div>' for s in STEPS)}</div>
  </div>
  {step_panels()}
</section>

<section class="layer" id="proof">
  <div class="head"><div class="eyebrow">Real projects, measured</div><h2>Same output. Byte for byte.</h2></div>
  <div class="pcard" id="pc1" style="left:120px"><div class="art-a" style="background:#8f9c57"><div class="artwrap" data-s="pr">{art.prettier()}</div></div>
    <div class="st"><div class="lab">Prettier → Go</div><div class="big"><span id="cnt1">1.0</span>x <small>faster</small></div><div class="note"><b>59 / 59 files</b> formatted the same · 5,007 ms → 363 ms</div></div></div>
  <div class="pcard" id="pc2" style="left:980px"><div class="art-a" style="background:#ff7a55"><div class="artwrap" data-s="lv">{art.laravel()}</div></div>
    <div class="st"><div class="lab">Laravel → Laravel Go</div><div class="big"><span id="cnt2">100</span>% <small>left in PHP</small></div><div class="note"><b>58 / 58 requests</b> match · 2.4x to 12.9x by route</div></div></div>
</section>

<section class="layer" id="agents">
  <div class="copy">
    <div class="eyebrow">Install</div>
    <h2>Works with your coding agent.</h2>
    <div class="term"><div class="th"><i></i><i></i><i></i></div><pre id="tty"></pre></div>
  </div>
  <div class="panel grid-k"><div class="artwrap" style="width:900px" data-s="ag">{art.agents()}</div></div>
</section>

<section class="layer" id="gate">
  <div class="copy">
    <div class="eyebrow">Free and open source</div>
    <blockquote><span class="w">“You</span> <span class="w">shall</span> <span class="w">not</span> <span class="w">pass…</span><br><span class="w b">until</span> <span class="w b">gate</span> <span class="w b">does.”</span></blockquote>
    <div class="by">— Gondalf the Gopher</div>
  </div>
  <div class="panel grid-w"><div class="artwrap" style="width:880px" data-s="gt">{art.steps()}</div></div>
</section>

<section class="layer" id="outro">
  <div class="wm" id="wm"><span class="is-go">G</span><span class="is-go">o</span><span>&nbsp;</span><span>A</span><span>n</span><span>y</span><span>t</span><span>h</span><span>i</span><span>n</span><span>g</span></div>
  <div class="meta"><div class="url">github.com/boracomet/go-anything</div><div class="lic">Free and open source · MIT or Apache-2.0</div></div>
  <div id="runner"></div>
</section>

<header id="hdr"><div class="sec mono" id="sec"></div>
  <div class="gh"><svg width="22" height="22" viewBox="0 0 16 16"><path fill="#161615" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg><span class="mono">boracomet/go-anything</span></div>
  <div class="bar" id="bar"></div></header>
<div id="logo"><img src="{LOGO}" alt=""><span class="go"><span class="ch">G</span><span class="ch">o</span></span><span><span class="ch">A</span><span class="ch">n</span><span class="ch">y</span><span class="ch">t</span><span class="ch">h</span><span class="ch">i</span><span class="ch">n</span><span class="ch">g</span></span></div>
<div id="flash"></div>
</div>
<script>window.S={json.dumps(S)};window.STEP0={STEP0};window.STEPLEN={STEPLEN};window.DUR={DUR};</script>
<script src="video.js"></script>
</body></html>'''

open(os.path.join(OUT, 'video.html'), 'w').write(HTML)
json.dump({'S': S, 'STEP0': STEP0, 'STEPLEN': STEPLEN, 'DUR': DUR, 'nsteps': len(STEPS)}, open(os.path.join(OUT, 'timeline.json'), 'w'))
print('ok')
