"""Isometric SVG helper library (Iso class, palettes, pills, packets, checks) plus the Go Anything scenes as worked examples."""
import math

C = math.cos(math.radians(30))
FONT = 'Geist Mono, ui-monospace, monospace'
GO = '#00add8'      # Go cyan
OK = '#2fbf71'      # match / pass

PAL = {
    # plate top/left/right, ink, face top/left/right, accent, dark pill
    'blue':  dict(pt='#4a76d6', pl='#173f96', pr='#112f73', ink='#0a1e4f', t='rgba(255,255,255,.96)', l='#dce6fb', r='#9db6ee', a='#1f4fb8', pill='#0a1e4f'),
    'lilac': dict(pt='#e0d9fb', pl='#a89ae6', pr='#8a7bd4', ink='#2e2366', t='#ffffff', l='#ece8ff', r='#b9adf0', a='#5b45d6', pill='#2e2366'),
    'olive': dict(pt='#8f9c57', pl='#56622c', pr='#414b1f', ink='#232a0c', t='#ffffff', l='#eef1e3', r='#c5cf9a', a='#56622c', pill='#232a0c'),
    'clay':  dict(pt='#ff7a55', pl='#d8461f', pr='#a52f0f', ink='#5a1606', t='rgba(255,255,255,.96)', l='#ffe1d6', r='#ffa080', a='#f53003', pill='#5a1606'),
    'night': dict(pt='#2a2a28', pl='#1a1a19', pr='#121211', ink='#0e0e0d', t='#f4f4f2', l='#c9c9c4', r='#8d8d88', a='#6b9bff', pill='#f4f4f2'),
    'indigo': dict(pt='#7c7ff5', pl='#3f3fc2', pr='#2f2f99', ink='#16164d', t='rgba(255,255,255,.96)', l='#e3e4ff', r='#aeb0f7', a='#4f52e0', pill='#16164d'),
    'sky':   dict(pt='#8cc3d3', pl='#4f8fa3', pr='#3b7486', ink='#16161a', t='#ffffff', l='#eef7fa', r='#a9d0dc', a='#2a6f84', pill='#16161a'),   # PocketBase hero blue
    'sun':   dict(pt='#f7d47e', pl='#d9a52c', pr='#b8871a', ink='#3b2a05', t='#ffffff', l='#fff3d1', r='#efc25a', a='#b8871a', pill='#3b2a05'),
}


def f(v):
    return f'{v:.1f}'


class Iso:
    def __init__(self, ox, oy, pal, k=1.0):
        self.ox, self.oy, self.k, self.c, self.pal = ox, oy, k, PAL[pal], pal

    def p(self, x, y, z=0):
        return (self.ox + (x - y) * C * self.k, self.oy + (x + y) * 0.5 * self.k - z * self.k)

    def pts(self, *xyz):
        return ' '.join(f'{f(a)},{f(b)}' for a, b in (self.p(*q) for q in xyz))

    def poly(self, pts, fill, stroke=None, sw=1):
        s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
        return f'<polygon points="{pts}" fill="{fill}"{s}/>'

    def box(self, x, y, z, w, d, h, top=None, left=None, right=None, stroke='ink', sw=1):
        c = self.c
        top = top or c['t']; left = left or c['l']; right = right or c['r']
        st = c['ink'] if stroke == 'ink' else stroke
        return (self.poly(self.pts((x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)), left, st, sw)
                + self.poly(self.pts((x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)), right, st, sw)
                + self.poly(self.pts((x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)), top, st, sw))

    def plate(self, x0, y0, x1, y1, th=8):
        c = self.c
        return self.box(x0, y0, -th, x1 - x0, y1 - y0, th, c['pt'], c['pl'], c['pr'], stroke=None)

    def grid(self, x0, y0, x1, y1, step=40, op=.16):
        o = []
        for g in range(x0 + step, x1, step):
            a, b = self.p(g, y0), self.p(g, y1)
            o.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="#fff" stroke-opacity="{op}"/>')
        for g in range(y0 + step, y1, step):
            a, b = self.p(x0, g), self.p(x1, g)
            o.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="#fff" stroke-opacity="{op}"/>')
        return ''.join(o)

    def t_top(self, x, y, z, txt, size=11, fill=None, weight=500, anchor='start'):
        px, py = self.p(x, y, z)
        return (f'<text transform="matrix({C:.3f} 0.5 {-C:.3f} 0.5 {f(px)} {f(py)})" font-family="{FONT}" '
                f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill or self.c["ink"]}">{txt}</text>')

    def t_left(self, x, y, z, txt, size=9.5, fill=None, anchor='start', weight=500):
        px, py = self.p(x, y, z)
        return (f'<text transform="matrix({C:.3f} 0.5 0 1 {f(px)} {f(py)})" font-family="{FONT}" font-size="{size}" '
                f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill or self.c["ink"]}">{txt}</text>')

    def t_right(self, x, y, z, txt, size=9.5, fill=None, anchor='start'):
        px, py = self.p(x, y, z)
        return (f'<text transform="matrix({C:.3f} -0.5 0 1 {f(px)} {f(py)})" font-family="{FONT}" font-size="{size}" '
                f'font-weight="500" text-anchor="{anchor}" fill="{fill or self.c["ink"]}">{txt}</text>')

    def leds(self, x, y, z, n=3, step=6, colors=(OK, '#f5b400', OK), delay=0.0):
        o = []
        for i in range(n):
            px, py = self.p(x + i * step, y, z)
            o.append(f'<circle class="iv-led" style="--d:{delay + i * .37:.2f}s" cx="{f(px)}" cy="{f(py)}" r="2.4" fill="{colors[i % len(colors)]}"/>')
        return ''.join(o)

    def line(self, a, b, stroke, dash=True, sw=1.5, op=1):
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        d = ' class="g-dash" stroke-dasharray="4 5"' if dash else ''
        return (f'<line{d} x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" stroke-width="{sw}" '
                f'stroke-opacity="{op}" stroke-linecap="round"/>')

    def packet(self, a, b, delay, fill='#fff', stroke=None, size=6, dur=None):
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        s = size
        st = f' stroke="{stroke}" stroke-width="1"' if stroke else ''
        du = f';animation-duration:{dur}s' if dur else ''
        return (f'<g class="iv-pkt" style="--d:{delay}s;--tx:{f(x2 - x1)}px;--ty:{f(y2 - y1)}px{du}">'
                f'<polygon points="{f(x1)},{f(y1 - s * .55)} {f(x1 + s)},{f(y1)} {f(x1)},{f(y1 + s * .55)} {f(x1 - s)},{f(y1)}" fill="{fill}"{st}/></g>')

    def card(self, a, b, delay, dur=None):
        """A tiny file card travelling from a to b."""
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        du = f';animation-duration:{dur}s' if dur else ''
        ink = self.c['ink']
        return (f'<g class="iv-pkt" style="--d:{delay}s;--tx:{f(x2 - x1)}px;--ty:{f(y2 - y1)}px{du}">'
                f'<rect x="{f(x1 - 8)}" y="{f(y1 - 20)}" width="16" height="20" rx="2" fill="#fff" stroke="{ink}"/>'
                f'<path d="M{f(x1 - 4)},{f(y1 - 13)} h8 M{f(x1 - 4)},{f(y1 - 9)} h6 M{f(x1 - 4)},{f(y1 - 5)} h8" stroke="{ink}" stroke-opacity=".5"/></g>')

    def pill(self, x, y, txt, delay=0.4, dot=OK, w=None, dark=False):
        w = w or (len(txt) * 6.4 + 34)
        bg = self.c['pill'] if dark else '#fff'
        fg = '#fff' if dark else self.c['ink']
        if self.pal == 'night' and not dark:
            bg, fg = '#f4f4f2', '#0e0e0d'
        return (f'<g class="iv-pop" style="--d:{delay}s"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="26" rx="13" fill="{bg}"/>'
                f'<circle cx="{f(x + 14)}" cy="{f(y + 13)}" r="4" fill="{dot}"/>'
                f'<text x="{f(x + 24)}" y="{f(y + 17)}" font-family="{FONT}" font-size="10.5" fill="{fg}">{txt}</text></g>')

    def check(self, cx, cy, r=9, cls='iv-pop', delay=0.0):
        return (f'<g class="{cls}" style="--d:{delay:.2f}s"><circle cx="{f(cx)}" cy="{f(cy)}" r="{r}" fill="#fff" stroke="{self.c["ink"]}"/>'
                f'<path d="M{f(cx - r * .45)},{f(cy)} l{f(r * .33)},{f(r * .35)} l{f(r * .6)},{f(-r * .7)}" fill="none" stroke="#1f8a52" '
                f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>')


def svg(vb, body, label=None, cls='art'):
    role = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="{vb}"{role}>{body}</svg>'


# ------------------------------------------------------------------ hero (520x440)

def hero():
    """Source languages feed the record / diff / gate machine; matching cases leave as Go."""
    I = Iso(262, 228, 'blue'); c = I.c
    o = [I.plate(-130, -125, 130, 125, 10), I.grid(-130, -125, 130, 125)]
    srcs = [('ts', -105), ('py', -55), ('c', -5), ('rb', 45)]
    for _, y in srcs:
        o.append(I.line((-90, y + 15, 1), (-40, 0, 1), '#fff', sw=1.3))
    o.append(I.line((30, 0, 1), (72, 0, 1), '#fff', sw=1.3))
    for i, (name, y) in enumerate(srcs):
        o.append(I.box(-122, y, 0, 32, 30, 22))
        o.append(I.t_top(-114, y + 10, 22, name, 12, weight=600))
        o.append(I.leds(-118, y + 30, 9, n=2, step=7, delay=i * .3))
    for i, (_, y) in enumerate(srcs):
        o.append(I.packet((-90, y + 15, 2), (-40, 0, 2), i * .55, dur=2.2))
    # the machine
    o.append(I.box(-40, -40, 0, 70, 80, 40))
    o.append(I.t_left(-34, 40, 24, 'go-anything', 10.5, weight=600))
    o.append(I.leds(-34, 40, 10, n=3, step=7))
    for j, lab in enumerate(['record', 'diff', 'gate']):
        yy = -33 + j * 23
        o.append(I.box(-33, yy, 40, 56, 18, 5, top=('#e9fbf1' if j == 2 else '#eef3ff')))
        o.append(I.t_top(-28, yy + 12, 45, lab, 9, weight=600))
        px, py = I.p(14, yy + 9, 45)
        o.append(f'<circle class="iv-led" style="--d:{j * .45:.2f}s" cx="{f(px)}" cy="{f(py)}" r="2.6" fill="{OK}"/>')
    # Go output
    gx, gy = I.p(90, 0, 0)
    o.append(f'<ellipse class="g-pulse" cx="{f(gx)}" cy="{f(gy)}" rx="40" ry="20" fill="none" stroke="#fff" stroke-width="1.5"/>')
    o.append(I.box(72, -18, 0, 36, 36, 34, top=GO, left='#d6f4fb', right='#7fd3ea'))
    o.append(I.t_top(80, -4, 34, 'go', 14, fill='#fff', weight=700))
    o.append(I.packet((30, 0, 2), (72, 0, 2), .3, dur=1.4, fill=GO, stroke='#fff'))
    o.append(I.packet((30, 0, 2), (72, 0, 2), 1.0, dur=1.4, fill=GO, stroke='#fff'))
    o.append(I.pill(22, 26, 'record · 3,422', .3))
    o.append(I.pill(330, 80, 'diff · 3,422 / 3,422', 1.0))
    o.append(I.pill(350, 372, 'gate · pass', 1.7))
    return svg('0 0 520 440', ''.join(o), 'TypeScript, Python, C and Ruby code flowing through record, diff and gate into a Go port', 'art art-hero')


# ------------------------------------------------------------------ showcases (520x360)

def prettier():
    """Two lanes formatting the same 59 files: Node is slow, the Go port is quick."""
    I = Iso(250, 168, 'olive'); c = I.c
    o = [I.plate(-130, -110, 130, 110, 10), I.grid(-130, -110, 130, 110)]
    lanes = [(-80, 'prettier · node', 4.6, 1, '5.01 s'), (20, 'prettier-go', .55, 4, '0.36 s')]
    for y, lab, dur, n, t in lanes:
        o.append(I.box(-115, y, 0, 210, 44, 8, top='#f3f5ea'))
        o.append(I.t_left(-108, y + 44, 1.5, lab, 8.5, weight=600))
        o.append(I.line((-100, y + 22, 9), (80, y + 22, 9), c['ink'], sw=1, op=.35))
    # finish stacks
    for y, lab, dur, n, t in lanes:
        o.append(I.box(100, y + 4, 0, 26, 36, 30, top='#fff'))
        o.append(I.t_left(102, y + 40, 12, t, 8, weight=600))
    for y, lab, dur, n, t in lanes:
        for k in range(n):
            o.append(I.card((-100, y + 22, 9), (88, y + 22, 9), round(k * dur / n, 2), dur=dur))
    o.append(I.pill(24, 26, '59 / 59 files match', .4, w=156))
    o.append(I.pill(356, 300, '13.8x faster', 1.2, dot=GO, w=112))
    return svg('0 0 520 360', ''.join(o), 'Prettier on Node and its Go port formatting the same 59 files; the Go lane finishes far sooner', 'art art-wide')


def laravel():
    """Routes leave the PHP app one at a time and come up in Laravel Go; requests go to both."""
    I = Iso(260, 176, 'clay'); c = I.c
    o = [I.plate(-125, -110, 125, 110, 10), I.grid(-125, -110, 125, 110)]
    # client at the front
    o.append(I.line((-10, 70, 1), (-70, 10, 1), '#fff', sw=1.3))
    o.append(I.line((10, 70, 1), (60, 10, 1), '#fff', sw=1.3))
    # PHP app
    o.append(I.box(-110, -60, 0, 64, 70, 46))
    o.append(I.t_left(-104, 10, 30, 'php', 11, weight=600))
    o.append(I.leds(-104, 10, 14, n=3, step=7))
    for k in range(3):
        o.append(f'<g class="g-out" style="--d:{k * 1.3:.1f}s">{I.box(-100, -50, 46 + k * 12, 44, 50, 10, top="#ffe1d6")}</g>')
    # Laravel Go
    o.append(I.box(40, -60, 0, 64, 70, 46, top='#fff'))
    o.append(I.t_left(46, 10, 30, 'laravel go', 9.5, weight=600))
    o.append(I.leds(46, 10, 14, n=3, step=7, delay=.4))
    for k in range(3):
        o.append(f'<g class="g-in" style="--d:{k * 1.3:.1f}s">{I.box(50, -50, 46 + k * 12, 44, 50, 10, top=GO, left="#d6f4fb", right="#7fd3ea")}</g>')
    # client
    o.append(I.box(-14, 62, 0, 30, 30, 18))
    o.append(I.t_top(-10, 72, 18, 'GET', 8, weight=600))
    o.append(I.packet((-10, 70, 2), (-70, 10, 2), 0, dur=2.2))
    o.append(I.packet((10, 70, 2), (60, 10, 2), .6, dur=1.2, fill=GO, stroke='#fff'))
    o.append(I.packet((10, 70, 2), (60, 10, 2), 1.4, dur=1.2, fill=GO, stroke='#fff'))
    o.append(I.pill(24, 26, '58 / 58 match', .3, w=122))
    o.append(I.pill(350, 300, '0% left in PHP', 1.4, dot=GO, w=130))
    return svg('0 0 520 360', ''.join(o), 'Route blocks moving from a PHP app into a Laravel Go app while requests reach both', 'art art-wide')


# ------------------------------------------------------------------ command tiles (400x290)

def t_go():
    """Profile: the hottest bar of a flame graph is lifted out and turned into Go."""
    I = Iso(196, 140, 'sun'); c = I.c
    o = [I.plate(-95, -95, 95, 95), I.grid(-95, -95, 95, 95, 38)]
    bars = [(-80, 140, 0), (-80, 100, 1), (-60, 60, 2), (-50, 30, 3)]
    for x, w, k in bars:
        top = '#fff' if k < 3 else '#ffd36b'
        cls = ' class="g-hot"' if k == 3 else ''
        o.append(f'<g{cls}>{I.box(x, -10, k * 14, w, 30, 14, top=top)}</g>')
    o.append(I.t_left(-76, 20, 4, 'main()', 8))
    o.append(I.t_left(-46, 20, 46, 'hot loop', 8, weight=600))
    o.append(I.line((-20, 5, 58), (55, -70, 20), c['ink'], sw=1.2))
    o.append(I.box(45, -85, 0, 34, 34, 22, top=GO, left='#d6f4fb', right='#7fd3ea'))
    o.append(I.t_top(52, -73, 22, 'go', 12, fill='#fff', weight=700))
    o.append(I.packet((-20, 5, 58), (55, -70, 24), .2, dur=2.2, fill=GO, stroke=c['ink']))
    o.append(I.pill(22, 228, 'profile → port', .7, w=122))
    return svg('0 0 400 290', ''.join(o))


def t_record():
    """The original runs; every case it returns lands on the recording."""
    I = Iso(200, 138, 'blue'); c = I.c
    o = [I.plate(-95, -95, 95, 95), I.grid(-95, -95, 95, 95, 38)]
    o.append(I.line((-30, 10, 1), (30, 10, 1), '#fff', sw=1.3))
    o.append(I.box(-80, -15, 0, 48, 50, 50))
    o.append(I.t_left(-76, 35, 30, 'original', 9, weight=600))
    o.append(I.leds(-76, 35, 14, n=3, step=7))
    for k in range(5):
        o.append(f'<g class="iv-drop" style="--d:{k * .55:.2f}s">{I.box(30, -10, k * 11, 46, 40, 9, top="#fff" if k % 2 else "#eef3ff")}</g>')
    o.append(I.t_left(34, 30, 2.5, 'cases.jsonl', 7, weight=600))
    for k in range(3):
        o.append(I.card((-30, 10, 2), (26, 10, 2), round(k * .9, 1), dur=2.7))
    o.append(I.pill(22, 30, 'returns · throws · prints', .5))
    return svg('0 0 400 290', ''.join(o))


def t_diff():
    """Each recorded case is replayed against the port; matches tick in one by one."""
    I = Iso(200, 150, 'lilac'); c = I.c
    o = [I.plate(-95, -95, 95, 95), I.grid(-95, -95, 95, 95, 38)]
    for i in range(4):
        x = -80 + i * 40
        o.append(I.box(x, -70, 0, 30, 28, 18))
        o.append(I.box(x, 20, 0, 30, 28, 18, top='#fff', left='#d6f4fb', right='#7fd3ea'))
    o.append(I.t_left(-80, -42, 2, 'original', 7.5, weight=600))
    o.append(I.t_left(-80, 48, 2, 'go port', 7.5, weight=600))
    for i in range(4):
        x = -65 + i * 40
        o.append(I.line((x, -40, 9), (x, 18, 9), c['ink'], sw=1, op=.4))
        px, py = I.p(x, -10, 24)
        o.append(I.check(px, py, 8, delay=.4 + i * .5))
    o.append(I.pill(236, 30, '3,422 / 3,422', 2.4, w=118))
    return svg('0 0 400 290', ''.join(o))


def t_gate():
    """The gate: a boom that lifts only when every check passes."""
    I = Iso(200, 150, 'clay'); c = I.c
    o = [I.plate(-95, -95, 95, 95), I.grid(-95, -95, 95, 95, 38)]
    o.append(I.box(-80, -12, 0, 160, 24, 3, top='#ffd2c2', stroke=None))
    o.append(I.box(-18, -40, 0, 14, 14, 58))
    px, py = I.p(-11, -33, 52)
    ex, ey = I.p(-11, 60, 52)
    o.append(f'<g class="g-boom" style="transform-origin:{f(px)}px {f(py)}px">'
             f'<line x1="{f(px)}" y1="{f(py)}" x2="{f(ex)}" y2="{f(ey)}" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
             f'<line x1="{f(px)}" y1="{f(py)}" x2="{f(ex)}" y2="{f(ey)}" stroke="{c["ink"]}" stroke-width="7" stroke-linecap="round" stroke-dasharray="10 10" stroke-opacity=".85"/></g>')
    o.append(I.box(-18, 40, 0, 14, 14, 30))
    o.append(I.card((-80, 0, 4), (80, 0, 4), 0, dur=3.2))
    checks = ['diff', 'vet', 'test', 'unsafe']
    for i, lab in enumerate(checks):
        o.append(I.pill(22, 22 + i * 32, lab, .2 + i * .35, w=len(lab) * 6.4 + 34))
    o.append(I.pill(270, 228, 'gate · pass', 1.8, w=108, dark=True))
    return svg('0 0 400 290', ''.join(o))


def t_lift():
    """Many small units collapse into one Go binary."""
    I = Iso(200, 156, 'night'); c = I.c
    o = [I.plate(-95, -95, 95, 95), I.grid(-95, -95, 95, 95, 38, .07)]
    small = [(-80, -80), (-80, 40), (45, -80), (45, 45), (-80, -20), (45, -18)]
    for i, (x, y) in enumerate(small):
        o.append(f'<g class="g-merge" style="--d:{i * .25:.2f}s">{I.box(x, y, 0, 30, 30, 16)}</g>')
    o.append(f'<g class="g-grow">{I.box(-28, -28, 0, 56, 56, 64, top=GO, left="#2a2a28", right="#1a1a19", stroke="#5c5c58")}'
             f'{I.t_top(-18, -6, 64, "app", 13, fill="#fff", weight=700)}{I.leds(-22, 28, 20, n=3, step=7)}</g>')
    o.append(I.pill(22, 30, 'one Go binary', .9, dot=GO, w=120))
    o.append(I.pill(262, 228, '0% fallback', 1.8, w=104))
    return svg('0 0 400 290', ''.join(o))


TILES = [t_go, t_record, t_diff, t_gate, t_lift]


# ------------------------------------------------------------------ install (520x360)

def agents():
    """One CLI wired into five coding agents through MCP."""
    I = Iso(260, 168, 'lilac'); c = I.c
    o = [I.plate(-125, -110, 125, 110, 10), I.grid(-125, -110, 125, 110)]
    pads = [(-100, -90), (40, -100), (-110, 30), (70, 20), (-20, 70)]
    for x, y in pads:
        o.append(I.line((0, 0, 1), (x + 15, y + 15, 1), c['ink'], sw=1.2, op=.6))
    for i, (x, y) in enumerate(pads):
        o.append(I.box(x, y, 0, 30, 30, 10, top='#fff'))
        o.append(I.packet((0, 0, 2), (x + 15, y + 15, 2), i * .5, dur=2.5, fill=c['a'], stroke='#fff'))
    o.append(f'<g class="iv-drop" style="--d:0s">{I.box(-25, -25, 0, 50, 50, 40, top=c["ink"], left="#ece8ff", right="#b9adf0")}'
             f'{I.t_top(-16, -4, 40, "$ mcp", 11, fill="#fff", weight=600)}</g>')
    o.append(I.t_left(-21, 25, 18, 'go-anything', 7.5, weight=600))
    names = [('Claude Code', 22, 24), ('Codex', 400, 40), ('Cursor', 22, 300), ('Gemini CLI', 384, 230), ('OpenCode', 196, 320)]
    for i, (n, x, y) in enumerate(names):
        o.append(I.pill(x, y, n, .5 + i * .45, dot=c['a']))
    return svg('0 0 520 360', ''.join(o), 'The go-anything CLI connected to Claude Code, Codex, Cursor, Gemini CLI and OpenCode', 'art art-wide')


# ------------------------------------------------------------------ CTA (500x330)

def steps():
    """Record, port, diff, gate: each step ticks, then the flag says pass."""
    I = Iso(250, 196, 'blue'); c = I.c
    o = [I.plate(-110, -110, 110, 110, 10), I.grid(-110, -110, 110, 110)]
    st = [('record', -90, 20), ('port', -50, 40), ('diff', -10, 60), ('gate', 30, 80)]
    for i, (lab, x, h) in enumerate(st):
        o.append(f'<g class="g-rise" style="--d:{i * .45:.2f}s">{I.box(x, -30, 0, 40, 70, h)}{I.t_left(x + 5, 40, h - 12, lab, 9, weight=600)}</g>')
    for i, (lab, x, h) in enumerate(st):
        px, py = I.p(x + 20, 5, h)
        o.append(I.check(px, py - 2, 8, delay=.5 + i * .45))
    fx, fy = I.p(50, -5, 80)
    o.append(f'<g class="iv-pop" style="--d:2.2s"><line x1="{f(fx)}" y1="{f(fy)}" x2="{f(fx)}" y2="{f(fy - 54)}" stroke="{c["ink"]}" stroke-width="1.6"/>'
             f'<path class="g-flag" d="M{f(fx)},{f(fy - 54)} l40,9 l-40,11 z" fill="#fff" stroke="{c["ink"]}"/>'
             f'<text x="{f(fx + 4)}" y="{f(fy - 41)}" font-family="{FONT}" font-size="8" font-weight="600" fill="{c["ink"]}">pass</text></g>')
    o.append(I.pill(20, 24, 'until gate does', 2.6, w=128))
    return svg('0 0 500 330', ''.join(o), 'Four rising steps, record, port, diff and gate, each ticked, topped by a pass flag', 'art art-cta')


# ------------------------------------------------------------------ Pursae promo (520x400)

PURSAE_MARK = ('<path d="M14 59C13.2 50 12.6 38 13 28C13.5 15.5 22.6 7 34 7C45.6 7 55 16 55 27C55 38.5 45.6 47 34 47L27.5 47C22.5 47 18.6 50.6 14 59Z" '
               'fill="#fff" stroke="#16171A" stroke-width="4.2" stroke-linejoin="round"/>'
               '<ellipse cx="30" cy="24.5" rx="3.1" ry="4.1" fill="#16171A"/><ellipse cx="41.5" cy="24.5" rx="3.1" ry="4.1" fill="#16171A"/>')


def pursae():
    """One Pursae binary; a WordPress-style dashboard rises from it, a database sits beside it, plugins pop up in sandboxes."""
    I = Iso(262, 236, 'night'); c = I.c
    o = [I.plate(-130, -120, 130, 120, 10), I.grid(-130, -120, 130, 120, 40, .07)]
    # database (PostgreSQL / SQLite)
    dx, dy = I.p(-95, 55, 0)
    for k in range(3):
        y0 = dy - k * 14
        o.append(f'<path d="M{f(dx - 22)},{f(y0)} v-12 a22,10 0 0 1 44,0 v12 a22,10 0 0 1 -44,0z" fill="#c9c9c4" stroke="#0e0e0d"/>'
                 f'<ellipse cx="{f(dx)}" cy="{f(y0 - 12)}" rx="22" ry="10" fill="#f4f4f2" stroke="#0e0e0d"/>')
    o.append(I.line((-75, 45, 1), (-45, 20, 1), '#6b9bff', sw=1.4))
    # sandboxed plugins
    plugs = [('store', 55, -95), ('seo', 75, -35), ('forum', 30, 60)]
    for i, (lab, x, y) in enumerate(plugs):
        a = I.pts((x - 6, y - 6, 0), (x + 36, y - 6, 0), (x + 36, y + 36, 0), (x - 6, y + 36, 0))
        o.append(f'<polygon class="g-dash" points="{a}" fill="none" stroke="#6b9bff" stroke-width="1.3" stroke-dasharray="4 5"/>')
        o.append(f'<g class="iv-pop" style="--d:{.6 + i * .6:.1f}s">{I.box(x, y, 0, 30, 30, 16, top="#f4f4f2")}{I.t_top(x + 4, y + 13, 16, lab, 8, weight=600)}</g>')
    # the binary
    o.append(I.box(-45, -35, 0, 90, 70, 44, top='#f4f4f2'))
    o.append(I.t_left(-39, 35, 28, 'pursae', 11, weight=600))
    o.append(I.leds(-39, 35, 12, n=3, step=7))
    # dashboard rising from the binary
    x0, x1, yy, z0, z1 = -40, 40, 5, 52, 140
    scr = [I.box(x0, yy - 6, z0, x1 - x0, 6, z1 - z0, top='#2a2a28', left='#f4f4f2', right='#8d8d88')]
    face = lambda xa, xb, za, zb, fill: I.poly(I.pts((xa, yy, za), (xb, yy, za), (xb, yy, zb), (xa, yy, zb)), fill)
    scr.append(face(x0 + 3, x0 + 22, z0 + 4, z1 - 4, '#1d2327'))
    for k in range(6):
        scr.append(face(x0 + 6, x0 + 18, z1 - 16 - k * 11, z1 - 12 - k * 11, '#6b9bff' if k == 2 else '#8c8f94'))
    scr.append(face(x0 + 25, x1 - 3, z1 - 12, z1 - 4, '#1d2327'))
    for k in range(4):
        scr.append(face(x0 + 28, x1 - 8 - (k % 2) * 14, z1 - 24 - k * 16, z1 - 16 - k * 16, '#dcdcde'))
    o.append(f'<g class="g-rise" style="--d:0s">{"".join(scr)}</g>')
    # floating Pursae mark
    lx, ly = I.p(0, 0, 44)
    o.append(f'<g class="iv-bob"><circle cx="{f(lx + 120)}" cy="{f(ly - 150)}" r="26" fill="#f4f4f2" stroke="#0e0e0d"/>'
             f'<g transform="translate({f(lx + 104)} {f(ly - 167)}) scale(.5)">{PURSAE_MARK}</g></g>')
    o.append(I.pill(22, 24, '18 plugins built in', .4))
    o.append(I.pill(22, 352, 'PostgreSQL · SQLite', 1.1))
    o.append(I.pill(372, 330, 'Wasm sandbox', 1.8, dot='#6b9bff'))
    return svg('0 0 520 400', ''.join(o), 'Pursae', 'art art-wide')


# ------------------------------------------------------------------ ohmyGO promo (520x360)

def ohmygo():
    """Go files are scanned: warnings pop up, then tick green; the score flips to 100/100 and the gate passes."""
    I = Iso(250, 176, 'sun'); c = I.c
    o = [I.plate(-130, -110, 130, 110, 10), I.grid(-130, -110, 130, 110)]
    files = [('main.go', -60), ('users.go', -20), ('store.go', 20)]
    for i, (lab, y) in enumerate(files):
        o.append(I.box(-100, y, 0, 110, 30, 6, top='#fff'))
        o.append(I.t_top(-92, y + 18, 6, lab, 9, weight=600))
        for j in range(2):
            px, py = I.p(-30 + j * 26, y + 15, 6)
            d = .4 + i * .5 + j * .25
            o.append(f'<g class="g-warn" style="--d:{d:.2f}s"><line x1="{f(px)}" y1="{f(py)}" x2="{f(px)}" y2="{f(py - 22)}" stroke="{c["ink"]}" stroke-width="1.4"/>'
                     f'<path d="M{f(px)},{f(py - 22)} l14,4 l-14,5z" fill="{"#e5484d" if j == 0 else "#f5b400"}" stroke="{c["ink"]}"/></g>')
            o.append(f'<g class="g-ok" style="--d:{d:.2f}s"><circle cx="{f(px)}" cy="{f(py - 10)}" r="7" fill="#fff" stroke="{c["ink"]}"/>'
                     f'<path d="M{f(px - 3)},{f(py - 10)} l2.4,2.6 l4.4,-5" fill="none" stroke="#1f8a52" stroke-width="2" stroke-linecap="round"/></g>')
    # scanner sweeping the files
    a, b = I.p(-100, -70, 0), I.p(10, -70, 0)
    beam = I.poly(I.pts((-100, -70, 0), (-100, 56, 0), (-100, 56, 34), (-100, -70, 34)), 'rgba(255,255,255,.45)', c['ink'], .8)
    o.append(f'<g class="g-scan" style="--tx:{f(b[0] - a[0])}px;--ty:{f(b[1] - a[1])}px">{beam}</g>')
    # the gate
    o.append(I.box(55, -30, 0, 50, 60, 44, top=GO, left='#d6f4fb', right='#7fd3ea'))
    o.append(I.t_left(60, 30, 26, 'ohmygo', 10, weight=600))
    o.append(I.leds(60, 30, 12, n=3, step=7))
    o.append(I.line((14, 0, 1), (54, 0, 1), c['ink'], sw=1.2))
    o.append(I.pill(22, 24, 'audit · 18 rules', .3))
    o.append(f'<g class="g-swap-a">{I.pill(360, 300, "score 70/100", 0, dot="#e5484d").replace("iv-pop", "g-static")}</g>')
    o.append(f'<g class="g-swap-b">{I.pill(360, 300, "score 100/100", 0).replace("iv-pop", "g-static")}</g>')
    o.append(I.pill(372, 40, 'gate · pass', 2.2, dark=True))
    return svg('0 0 520 360', ''.join(o), 'ohmyGO', 'art art-wide')
