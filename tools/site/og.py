"""Render media/og.png (1280x640) for the repo and the gallery: python3 tools/site/og.py && node tools/site/og.js"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'starter'))
import build as st  # noqa: E402

OUT = os.path.join(ROOT, 'media', '_og'); os.makedirs(OUT + '/css', exist_ok=True)
open(OUT + '/css/site.css', 'w').write(open(ROOT + '/starter/base.css').read() + open(ROOT + '/starter/page.css').read())
os.makedirs(OUT + '/fonts', exist_ok=True)
for fn in os.listdir(ROOT + '/starter/fonts'):
    open(OUT + '/fonts/' + fn, 'wb').write(open(ROOT + '/starter/fonts/' + fn, 'rb').read())
hero = st.pipeline('indigo', ['url', 'txt', 'img', 'css'], 'skill', ['read', 'draw', 'check'], 'site', ['real copy only', '6 scenes', 'before → after'])
mini = [st.race('olive', [('before', 'dark'), ('after', 'calm')], ['same copy', 'new story']),
        st.hub('lilac', '$ ship', ['pages', 'video', 'og', 'before', 'after']),
        st.steps('sun', ['read', 'plan', 'build', 'ship'], 'explained')]
tiles = ''.join(f'<div class="t {c}">{m}</div>' for m, c in zip(mini, ['olive', 'lilac', 'sun']))
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="css/site.css"><style>
html,body{{margin:0;width:1280px;height:640px;overflow:hidden;background:#fdfdfc}}
.og{{position:relative;width:1280px;height:640px;display:grid;grid-template-columns:600px 1fr;font-family:"Timeless Sans","Instrument Sans",sans-serif;color:#161615}}
.l{{padding:64px 56px;display:flex;flex-direction:column;border-right:1px solid #e6e6e1}}
.eb{{font:500 15px/1 "Geist Mono",monospace;letter-spacing:.14em;text-transform:uppercase;color:#6b6b66}}
h1{{margin:26px 0 0;font-size:60px;line-height:1;letter-spacing:-.05em;font-weight:600;white-space:nowrap}}
h1 em{{font-style:normal;color:#9a9a94;font-weight:500}}
h1 span{{color:#4f52e0}}
p{{margin:28px 0 0;font-size:25px;line-height:1.38;color:#6b6b66;letter-spacing:-.01em}}
p b{{color:#161615;font-weight:500}}
.cmd{{margin-top:auto;font:500 15px/1 "Geist Mono",monospace;padding:16px 18px;border:1px solid #e6e6e1;border-radius:10px;background:#f4f4f1;color:#161615}}
.cmd i{{font-style:normal;color:#6b6b66}}
.r{{display:grid;grid-template-rows:1fr 168px}}
.hero{{background:#4f52e0;display:grid;place-items:center;overflow:hidden;background-image:linear-gradient(to right,rgba(255,255,255,.10) 1px,transparent 1px),linear-gradient(to bottom,rgba(255,255,255,.10) 1px,transparent 1px);background-size:28px 28px}}
.hero svg{{width:560px;height:auto;margin-top:12px}}
.row{{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:#e6e6e1;border-top:1px solid #e6e6e1}}
.t{{display:grid;place-items:center;overflow:hidden}} .t svg{{width:230px;height:auto}}
.olive{{background:#7d8a42}} .lilac{{background:#cdc4f4}} .sun{{background:#f2c14e}}
</style></head><body><div class="og">
<div class="l"><div class="eb">A Claude Code skill</div><h1><em>boracomet/</em><span>explain</span>-anything</h1>
<p><b>Turn any site into a calm, animated story.</b> Swiss hairline layout, colourful isometric scenes, before/after shots and an intro video.</p>
<div class="cmd"><i>$</i> git clone github.com/boracomet/explain-anything</div></div>
<div class="r"><div class="hero">{hero}</div><div class="row">{tiles}</div></div>
</div></body></html>'''
open(OUT + '/og.html', 'w').write(html)
print(OUT + '/og.html')
