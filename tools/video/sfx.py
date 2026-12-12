"""explain-anything sound kit: dependency-free synth for music and sound effects (mono 44.1 kHz WAV)."""
import math, random, wave, array

SR = 44100
TAU = 2 * math.pi
random.seed(7)


class Mix:
    def __init__(self, dur):
        self.dur = dur; self.n = int(SR * dur); self.buf = array.array('d', bytes(8 * self.n))

    def add(self, t0, samples, g=1.0):
        i0 = int(t0 * SR); n = self.n; buf = self.buf
        for k, v in enumerate(samples):
            j = i0 + k
            if 0 <= j < n:
                buf[j] += v * g

    def save(self, path, fade_out=.5):
        buf = self.buf
        for i in range(self.n):
            t = i / SR
            buf[i] = math.tanh(buf[i] * min(1, t / .3) * min(1, (self.dur - t) / fade_out) * 1.2)
        pk = max(abs(v) for v in buf) or 1
        out = array.array('h', (int(v / pk * .89 * 32767) for v in buf))
        w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()


def note(m):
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



CH = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 64]]   # Cmaj7 Am7 Fmaj7 G6
ROOT = [36, 33, 29, 31]


def music(mx, on, off, breaks=(), arp=(), bpm=120):
    """Pad over the whole piece; kick, hats and bass from `on` to `off`; silence drums in `breaks`; 16th arp in `arp` windows."""
    beat = 60 / bpm; bar = 4 * beat
    t = 0.0; k = 0
    while t < mx.dur - .5:
        d = min(bar, mx.dur - .2 - t)
        mx.add(t, pad([note(m) for m in CH[k % 4]], d, .16 if (t < on or t >= off) else .11))
        t += bar; k += 1
    mx.add(off, pad([note(36), note(48), note(55), note(64), note(71)], max(1, mx.dur - off - .2), .18, att=.3, rel=.4))
    for b in range(int(on / beat), int(off / beat)):
        tb = b * beat
        if any(a <= tb < z for a, z in breaks):
            continue
        ch = int(tb // bar) % 4
        mx.add(tb, kick(), .42); mx.add(tb + beat / 2, hat(), .10)
        if b % 2 == 1:
            mx.add(tb, hat(dec=25), .07)
        for e in range(2):
            m = ROOT[ch] + (12 if (b * 2 + e) % 4 == 3 else 0)
            mx.add(tb + e * beat / 2, pluck(note(m), .24, 11, h2=.6, h3=.3), .20)
    for a, z in arp:
        s = int(a / (beat / 2))
        while s * beat / 2 < z:
            ts = s * beat / 2; ch = int(ts // bar) % 4; seq = CH[ch] + [CH[ch][1] + 12]
            mx.add(ts, pluck(note(seq[s % 5] + 12), .22, 14, h2=.2, h3=.05), .045); s += 1
