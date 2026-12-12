"""Synthesised soundtrack + sound effects for the Go Anything intro (pure Python, no numpy). Writes audio.wav (mono 44.1 kHz)."""
import math, random, wave, struct, array, os
SR = 44100
DUR = 60.0
N = int(SR * DUR)
buf = array.array('d', bytes(8 * N))
random.seed(7)
TAU = 2 * math.pi
ST0, SL = 19.4, 3.6


def add(t0, samples, g=1.0):
    i0 = int(t0 * SR)
    for k, v in enumerate(samples):
        j = i0 + k
        if 0 <= j < N:
            buf[j] += v * g


def note(m):  # midi -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- instruments
def kick(g=1.0):
    n = int(.32 * SR); out = []; ph = 0
    for i in range(n):
        t = i / SR; f = 45 + 95 * math.exp(-t * 28); ph += TAU * f / SR
        out.append(math.sin(ph) * math.exp(-t * 9) * g)
    return out


def hat(g=1.0, dec=60):
    n = int(.06 * SR); out = []; prev = 0
    for i in range(n):
        w = random.uniform(-1, 1); hp = w - prev; prev = w
        out.append(hp * math.exp(-i / SR * dec) * g)
    return out


def pluck(f, dur=.3, dec=9, g=1.0, h2=.45, h3=.15):
    n = int(dur * SR); out = []
    for i in range(n):
        t = i / SR; a = min(1, t / .004) * math.exp(-t * dec)
        out.append(a * g * (math.sin(TAU * f * t) + h2 * math.sin(TAU * 2 * f * t) + h3 * math.sin(TAU * 3 * f * t)))
    return out


def pad(freqs, dur, g=1.0, att=.6, rel=.8):
    n = int((dur + rel) * SR); out = [0.0] * n
    for f in freqs:
        for det in (1.0, 1.004, .997):
            ff = f * det; ph = random.random() * TAU
            for i in range(n):
                t = i / SR
                out[i] += math.sin(ph + TAU * ff * t) + .22 * math.sin(2 * (ph + TAU * ff * t))
    for i in range(n):
        t = i / SR
        env = min(1, t / att) if t < dur else max(0, 1 - (t - dur) / rel)
        out[i] *= env * g / (3 * len(freqs))
    return out


def whoosh(dur=.7, f0=300, f1=4000, g=1.0, peak=.65):
    n = int(dur * SR); out = []; low = band = 0.0
    for i in range(n):
        x = i / n
        fc = f0 * (f1 / f0) ** (x if x < peak else 1 - (x - peak) / (1 - peak) * .6)
        fq = 2 * math.sin(math.pi * min(fc, SR / 6) / SR); q = .55
        w = random.uniform(-1, 1)
        low += fq * band; high = w - low - q * band; band += fq * high
        env = (x / peak) ** 2 if x < peak else (1 - (x - peak) / (1 - peak)) ** 1.6
        out.append(band * env * g)
    return out


def riser(dur=1.2, g=1.0):
    n = int(dur * SR); out = []; low = band = 0.0; ph = 0
    for i in range(n):
        x = i / n; fc = 200 * (25 ** x)
        fq = 2 * math.sin(math.pi * min(fc, SR / 6) / SR)
        w = random.uniform(-1, 1); low += fq * band; high = w - low - .4 * band; band += fq * high
        ph += TAU * (220 + 660 * x * x) / SR
        out.append((band * .8 + .25 * math.sin(ph)) * x * x * g)
    return out


def pop(f=900, g=1.0, dur=.09):
    n = int(dur * SR); out = []; ph = 0
    for i in range(n):
        t = i / SR; ph += TAU * f * (1 + 1.2 * math.exp(-t * 60)) / SR
        out.append(math.sin(ph) * math.exp(-t * 45) * g)
    return out


def tick(g=1.0):
    n = int(.018 * SR); out = []; prev = 0
    for i in range(n):
        w = random.uniform(-1, 1); hp = w - prev; prev = w
        out.append((hp * .7 + math.sin(TAU * 2400 * i / SR) * .5) * math.exp(-i / SR * 260) * g)
    return out


def bell(f, g=1.0, dur=1.8):
    n = int(dur * SR); out = []
    parts = [(1, 1, 3.2), (2.0, .5, 4.5), (3.01, .28, 6), (4.2, .16, 8), (5.4, .08, 10)]
    for i in range(n):
        t = i / SR; a = min(1, t / .002)
        out.append(a * g * sum(am * math.sin(TAU * f * r * t) * math.exp(-t * d) for r, am, d in parts) / 2)
    return out


def thump(g=1.0):
    n = int(.5 * SR); out = []; ph = 0
    for i in range(n):
        t = i / SR; ph += TAU * (38 + 70 * math.exp(-t * 18)) / SR
        out.append(math.sin(ph) * math.exp(-t * 6) * g)
    return out


def blip(f0, f1, g=1.0, dur=.12):
    n = int(dur * SR); out = []; ph = 0
    for i in range(n):
        x = i / n; ph += TAU * (f0 + (f1 - f0) * x) / SR
        sq = 1 if math.sin(ph) > 0 else -1
        out.append(sq * .5 * (1 - x) ** 2 * g)
    return out


# ---------------------------------------------------------------- music (120 bpm, C major, 8 s loop)
BEAT = .5
CH = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 64]]   # Cmaj7 Am7 Fmaj7 G6
ROOT = [36, 33, 29, 31]
MUSIC_ON, MUSIC_OFF = 6.0, 55.4

# pad: soft from 0 s, through to the end
t = 0.0; k = 0
while t < DUR - .5:
    d = 2.0
    g = .16 if t < 6 else .11
    if t >= 56: g = .16
    if t + d > DUR - .2: d = DUR - .2 - t
    add(t, pad([note(m) for m in CH[k % 4]], d, g))
    t += 2.0; k += 1

# intro bass swell / final chord
add(55.4, pad([note(36), note(48), note(55), note(64), note(71)], 4.2, .18, att=.3, rel=.4))

# drums + bass from 6 s
for b in range(int(MUSIC_ON / BEAT), int(MUSIC_OFF / BEAT)):
    tb = b * BEAT
    brk = 17.4 <= tb < 19.0           # break before the steps drop
    bar = int(tb // 2) % 4
    if not brk:
        add(tb, kick(), .42)
        add(tb + BEAT / 2, hat(), .10)
        if 19.0 <= tb < 37.0:
            add(tb + BEAT / 4, hat(dec=90), .045); add(tb + 3 * BEAT / 4, hat(dec=90), .045)
        if b % 2 == 1:
            add(tb, hat(dec=25), .07)  # open-ish hat on 2 and 4
    # bass eighths
    if not brk:
        r = ROOT[bar]
        for e in range(2):
            m = r + (12 if (b * 2 + e) % 4 == 3 else 0)
            add(tb + e * BEAT / 2, pluck(note(m), .24, 11, h2=.6, h3=.3), .20)
# arp during steps and proof
for s in range(int(19.4 / .25), int(45.4 / .25)):
    ts = s * .25
    bar = int(ts // 2) % 4
    seq = CH[bar] + [CH[bar][1] + 12]
    m = seq[s % 5] + 12
    add(ts, pluck(note(m), .22, 14, g=1, h2=.2, h3=.05), .045)
# lighter arp in agents/gate
for s in range(int(45.4 / .5), int(55.2 / .5)):
    ts = s * .5; bar = int(ts // 2) % 4
    add(ts, pluck(note(CH[bar][s % 4] + 12), .3, 10, h2=.2, h3=0), .05)

# ---------------------------------------------------------------- sound effects (synced to video.js)
# intro
for i in range(12):
    add(.45 + i * .075, tick(), .16)                              # typing "Introduction"
add(1.40, thump(), .55); add(1.42, bell(note(84)), .12)              # gopher lands
for i in range(10):
    add(1.50 + i * .065, pop(700 + i * 55), .10)                   # letters pop
add(2.85, whoosh(.6, 400, 2500), .10)                              # subtitle
add(4.7, riser(1.2), .18)
WH = [5.75, 6.3, 12.95, 18.7, 37.0, 45.35, 51.15, 55.3] + [ST0 + i * SL - .2 for i in range(1, 5)]
for w in WH:
    add(w, whoosh(.7, 250, 5000), .32)
for i in range(10):
    add(6.8 + i * .085, pop(500 + (i % 5) * 80, dur=.07), .07)      # hero words
for i in range(11):
    add(14.0 + i * .11, pop(800 + i * 40), .09)                    # language chips
for i in range(14):
    add(14.3 + i * .09, tick(), .05)                               # counters
add(17.2, riser(.6), .14)
add(17.75, thump(), .5); add(17.8, bell(note(79)), .10)             # go cube
add(18.25, bell(note(91), dur=1.2), .06)
add(19.0, thump(), .25)
# steps
for i in range(5):
    add(ST0 + i * SL + .05, pop(420, dur=.12), .10)
for i in range(4):
    add(ST0 + 2 * SL - .35 + .4 + i * .5, blip(900, 1500, dur=.09), .07)   # diff checks
add(ST0 + 3 * SL + .3, blip(300, 180, dur=.15), .08)                 # gate boom
add(ST0 + 3 * SL + 1.45, bell(note(88), dur=1.0), .07)              # gate pass
# proof
add(37.6, thump(), .3); add(37.9, thump(), .25)
tt = 38.6
while tt < 40.6:
    add(tt, tick(), .07); tt += .05 + (tt - 38.6) * .06
add(40.6, bell(note(84), dur=1.4), .1)
tt = 39.2
while tt < 41.2:
    add(tt, tick(), .06); tt += .06 + (tt - 39.2) * .06
add(41.2, bell(note(88), dur=1.4), .1)
# agents terminal
random.seed(3)
tt = 46.5
while tt < 47.9:
    add(tt, tick(), .09); tt += random.uniform(.035, .07)
tt = 48.2
while tt < 48.7:
    add(tt, tick(), .09); tt += random.uniform(.035, .06)
add(48.72, tick(), .14)
add(49.0, bell(note(84), dur=.9), .08); add(49.4, bell(note(88), dur=1.1), .08)
# gate
for i in range(7):
    add(51.8 + i * .12, pop(520 + i * 30, dur=.07), .07)
add(51.6 + 2.2, bell(note(91), dur=1.5), .09)                        # flag: pass
# outro
for i in range(11):
    add(55.7 + i * .05, pop(600 + i * 40, dur=.06), .07)
A, B, n = 56.9, 59.3, 10
for j in range(n):
    tj = A + j * (B - A) / (n - 1)
    add(tj, blip(400 + j * 60, 900 + j * 60, dur=.08), .06)          # gopher hops
add(59.3, bell(note(84), dur=1.6), .2); add(59.32, bell(note(91), dur=1.4), .12)

# ---------------------------------------------------------------- master
# fade in/out, soft clip, normalise
for i in range(N):
    t = i / SR
    g = min(1, t / .3) * min(1, (DUR - t) / .5)
    v = buf[i] * g
    buf[i] = math.tanh(v * 1.2)
pk = max(abs(v) for v in buf) or 1
out = array.array('h', (int(v / pk * .89 * 32767) for v in buf))
w = wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio.wav'), 'wb')
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('peak', pk)
