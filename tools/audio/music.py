"""Original score: 'Paint the Town'. D major, 112.5 BPM, light swing, played by a small toy band. A (8 bars) B (8) A' (8) = 51.2 s, one grid for every layer.
The hook is a call (toy piano + glockenspiel) with an answer (melodica) in its gaps; B is a longer, dreamier tune; A' repeats A with ornaments and a bigger ending.
Layers (audio.js fades them): pad + box = the grey factory, hinting at the hook; pluck, bass, beat, bells, answer, whistle and brass join as colour comes back; sneak = creatures close.
Every note is rendered on its own with its own velocity, timing, tuning and tone, so nothing repeats exactly. Written circularly, so tails wrap round the loop point."""
from sfx import *
BEAT = 25600; BAR = 4 * BEAT; BARS = 24; L = BARS * BAR; SW = .22              # samples. 25600 / 48000 = .5333 s
def at(bar, beat): s = beat * 4; k = int(s); f = s - k; return int(bar * BAR + (k + (SW if k % 2 else 0) + f) * BEAT / 4)   # off-sixteenths lean back
def human(bar, beat, r, ms=5, lag=0): return at(bar, beat) + int((np.clip(r.normal(), -2, 2) * ms + lag) * SR / 1000)      # a player, not a clock
def vel(g, r, k=.1): return float(np.clip(g * (1 + k * r.normal()), .15, 1.15))
#        bass, chord tones low to high
CH = {'D': (38, (57, 62, 66)), 'Bm': (35, (59, 62, 66)), 'G': (43, (59, 62, 67)), 'F#m': (42, (57, 61, 66)), 'A': (45, (57, 61, 64)), 'A7': (45, (57, 61, 67)), 'Em': (40, (59, 64, 67)), 'Asus': (45, (57, 62, 64)), 'D6': (38, (57, 59, 66))}
A1 = ['D', 'Bm', 'Em', 'A', 'D', 'G', 'A7', 'D']; B1 = ['G', 'A', 'F#m', 'Bm', 'Em', 'G', 'Asus', 'A']; A2 = ['D', 'Bm', 'Em', 'A', 'D', 'G', 'A7', 'D6']
SONG = A1 + B1 + A2; part = lambda b: 'ABC'[b // 8]                            # C = the second A
# (beat, note, length in beats)
HOOK = {0: ((0, 78, .5), (.5, 79, .5), (1, 81, 1.5), (2.5, 83, .5), (3, 81, 1)), 1: ((0, 78, 1), (1, 74, 1.5)), 2: ((0, 76, .5), (.5, 78, .5), (1, 79, 1.5), (2.5, 81, .5), (3, 79, 1)), 3: ((0, 76, 1), (1, 81, 1.5)),
        4: ((0, 78, .5), (.5, 79, .5), (1, 81, 1.5), (2.5, 83, .5), (3, 85, 1)), 5: ((0, 86, 1.5), (1.5, 83, 1.5)), 6: ((0, 81, .5), (.5, 78, .5), (1, 79, .5), (1.5, 76, .5), (2, 78, 1), (3, 76, 1)), 7: ((0, 74, 2.5),)}
SECOND = {8: ((0, 83, 1.5), (1.5, 81, .5), (2, 79, 2)), 9: ((0, 81, 1.5), (1.5, 79, .5), (2, 76, 2)), 10: ((0, 78, 1), (1, 81, 1), (2, 85, 2)), 11: ((0, 83, 1), (1, 78, 2.5)), 12: ((0, 79, 1.5), (1.5, 83, .5), (2, 88, 2)), 13: ((0, 86, 1), (1, 83, 1), (2, 79, 2)), 14: ((0, 81, 1), (1, 83, 1), (2, 86, 2)), 15: ((0, 85, 3),)}
AGAIN = {**{b + 16: v for b, v in HOOK.items()}, 17: ((0, 78, .5), (.5, 76, .5), (1, 74, 1.5)), 19: ((0, 76, .5), (.5, 79, .5), (1, 81, 1.5)), 21: ((0, 86, 1), (1, 88, .5), (1.5, 86, .5), (2, 83, 1)), 22: ((0, 81, .5), (.5, 83, .5), (1, 85, .5), (1.5, 81, .5), (2, 88, 1), (3, 85, 1)), 23: ((0, 86, 2),)}
ANSWER = {1: ((2.5, 69, .5), (3, 71, .5), (3.5, 74, .5)), 2: ((0, 71, .8),), 3: ((2.5, 73, .5), (3, 76, .5), (3.5, 73, .5)), 4: ((0, 74, .8),), 5: ((3, 79, .5), (3.5, 78, .5)), 6: ((0, 76, .8),), 7: ((1.5, 69, .5), (2, 71, .5), (2.5, 74, .5), (3, 78, .9)),
          8: ((0, 71, 3),), 9: ((0, 69, 2), (2.5, 73, 1)), 10: ((0, 69, 3),), 11: ((0, 71, 1), (2, 74, .5), (2.5, 73, .5), (3, 71, 1)), 12: ((0, 71, 3),), 13: ((0, 74, 2), (3, 71, 1)), 14: ((0, 74, 3.4),), 15: ((0, 73, 1), (1.5, 76, .5), (2, 73, .5), (2.5, 76, .5), (3, 81, .9)),
          17: ((2.5, 74, .5), (3, 71, .5), (3.5, 69, .5)), 18: ((0, 71, .8),), 19: ((2.5, 73, .5), (2.75, 74, .25), (3, 76, .5), (3.5, 79, .5)), 20: ((0, 78, .8),), 21: ((3, 74, .5), (3.5, 76, .5)), 22: ((0, 73, .8),), 23: ((1.5, 69, .5), (2, 74, .5), (2.5, 78, .5), (3, 81, .9))}
ROOM = space('hall')
def eq(lo, hi, *peaks):
    """band limits plus gentle body resonances (Hz, dB, width in octaves)"""
    return lambda f: cbp(lo, hi, 2)(f) * np.prod([1 + (db(g) - 1) * np.exp(-(np.log2(f / p) / w) ** 2) for p, g, w in peaks] or [1 + 0 * f], 0)
def out(o, wet, fn, mono=False, thr=-14, ratio=1.8):
    """instrument body, a touch of room (audio.js adds the wide stereo one), light circular compression"""
    x = cfilt(st(o) if o.ndim == 1 else o, fn); x = x + cconv(x, ROOM) * wet; x = norm(x); x = comp(np.concatenate([x, x]), thr, ratio, .012, .22)[len(x):]; return norm(x.mean(1) if mono else x, .85)
def drift(n, r, cents=5): k = max(4, n // 9600 + 3); return 2 ** (np.interp(np.arange(n), np.linspace(0, n, k), r.normal(0, cents, k)) / 1200)    # slow wander in pitch
def soft_saw(f, n, r, br, top=14, dr=0):
    """additive saw with rounded top: harmonic h weighs 1/h, fading past the brightness br (Hz, may be an array)"""
    ph = 2 * np.pi * np.cumsum(f * (drift(n, r, dr) if dr else np.ones(n))) / SR + r.uniform(0, 6.28); f = float(np.mean(f)); return sum(np.sin(ph * h) / h / (1 + (f * h / br) ** 4) for h in range(1, top) if f * h < 6000)

# ---- the players. v = velocity 0..1: louder is also brighter and a hair earlier
def toypiano(m, v, r, tau=.55):
    """little metal rods and a wooden clonk"""
    f = float(HZ(m)) * 2 ** (r.normal(0, 3) / 1200); n = N(tau * 4.5); b = .35 + .65 * v; y = modal(n, [f, f * 1.0025, f * 2.01, f * 3.06, f * 4.65, f * 7.1], [tau, tau * .7, tau * .45, tau * .3, tau * .14, .03], [.7, .4, .34 * b, .2 * b, .16 * b * b, .06 * b * b], r, 0, .0011 - .0005 * v)
    return (y + bp(noise(n, r), 260, 900, 1) * env(n, .0015, .012) * .5) * v
def bell(m, v, r, tau=.5):
    f = float(HZ(m)) * 2 ** (r.normal(0, 2) / 1200); n = N(tau * 4.5); return modal(n, [f, f * 1.004, f * 2.76, f * 5.4], [tau, tau * .8, tau * .3, tau * .08], [.7, .4, .3 * v, .13 * v * v], r, 0, .0012 - .0006 * v) * v
def wood(m, v, r, tau=.17):
    """marimba: soft or firm mallet, resonator tube blooming a moment later"""
    f = float(HZ(m)) * 2 ** (r.normal(0, 3) / 1200); n = N(tau * 6); y = modal(n, [f, f * 3.95, f * 9.2], [tau * r.uniform(.9, 1.15), tau * .3, tau * .1], [.8, .30 * v, .08 * v * v], r, 0, .0024 - .0013 * v); return (y + np.sin(2 * np.pi * f * T(n)) * env(n, .014, tau * 1.3) * .35 + lp(noise(n, r), 700) * env(n, .001, .006) * .35 * v) * v
def uke(m, v, r, tau=.2):
    """nylon string: plucked at a slightly different spot each time, two polarisations beating gently"""
    f = float(HZ(m)) * 2 ** (r.normal(0, 4) / 1200); n = N(.95); t = T(n); y = np.zeros(n); pos = r.uniform(.16, .3); br = 1.75 - .6 * v
    for h in range(1, 13):
        if f * h > 6500: break
        a = np.sin(np.pi * h * pos) / h ** br; k = tau * r.uniform(.85, 1.2) / (1 + .3 * (h - 1)); y += a * (np.exp(-t / k) * np.sin(2 * np.pi * f * h * (1 + 3e-5 * h * h) * t) + .5 * np.exp(-t / (k * 1.9)) * np.sin(2 * np.pi * f * h * 1.0012 * t))
    return (y * env(n, .002, 99) + bp(noise(n, r), 900, 2600, 1) * env(n, .001, .005) * .22 * v) * v
def upright(m, v, d, r, slide=0):
    """round plucked bass: finger thump, slow bloom, warm second and third harmonic so small speakers still carry it"""
    n = N(d + .14); t = T(n); f = float(HZ(m)) * (1 + (2 ** (slide / 12) - 1) * np.exp(-t / .035)) * drift(n, r, 3); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(ph * h + r.uniform(0, .5)) * a * np.exp(-t * (1.1 + h * 1.5)) for h, a in ((1, .85), (2, .7), (3, .42 * (.6 + .6 * v)), (4, .22 * v), (5, .12 * v), (6, .07 * v)))
    return (y * env(n, .009, .5) * np.clip((n / SR - t) / .08, 0, 1) + bp(noise(n, r), 90, 420, 1) * env(n, .003, .018) * .6) * v
def reed(m, d, v, r, vib=.007, bright=1.):
    """toy melodica: two reeds a few cents apart, breath behind the note, vibrato that arrives late, small scoop into pitch"""
    n = N(d); t = T(n); f = float(HZ(m)) * (1 - .018 * np.exp(-t / .03)) * (1 + vib * np.sin(2 * np.pi * 5.3 * t + r.uniform(0, 6)) * np.clip((t - .22) / .3, 0, 1)); e = gate(n, .022, min(.07, d * .4)) * (.82 + .18 * np.exp(-t / .12)); y = 0
    for c in (-3.5, 3.5): ph = 2 * np.pi * np.cumsum(f * 2 ** (c / 1200)) / SR + r.uniform(0, 6); y = y + sum(np.sin(ph * h) * a for h, a in ((1, .8), (2, .42 * bright), (3, .46 * bright), (4, .16 * bright), (5, .2 * bright * v), (6, .06), (7, .07 * bright * v)) if h * HZ(m) < 5500)
    return (y * .5 + bp(noise(n, r), 500, 1900, 1) * .10) * e * v
def ocarina(m, d, v, r, prev=None):
    """breathy whistle with a chiff on the tongue and a glide from the note before"""
    n = N(d); t = T(n); h0 = float(HZ(m)); f = h0 * ((HZ(prev) / h0 if prev else .97) ** np.exp(-t / .022)) * drift(n, r, 3) * (1 + .007 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .28) / .35, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; e = gate(n, .03, .1) * (.8 + .2 * np.exp(-t / .2)); w = noise(n, r)
    return (np.sin(ph) + .16 * np.sin(2 * ph) + .09 * np.sin(3 * ph) + bp(w, h0 * .85, h0 * 1.3, 1) * .3 + bp(w, h0 * 1.6, h0 * 2.6, 1) * env(n, .004, .02) * .8) * e * v
def horn(m, sec, r, v=.8):
    """soft toy trumpet: brightness follows the breath"""
    n = N(sec); t = T(n); f = float(HZ(m)) * (1 - .022 * np.exp(-t / .025)); br = 480 + 1900 * v * np.exp(-t / .13); return sum(soft_saw(f * 2 ** (c / 1200), n, r, br, 12, 3) for c in (-4, 1, 5)) * .7 * gate(n, .02, min(.09, sec * .4)) * v
# ---- percussion, every hit different
def clap(r, k=1.):
    """a few people, not one machine: seven hands spread over 25 ms"""
    n = N(.32); y = np.zeros(n)
    for j in range(7): c = r.uniform(850, 1700); y += bp(noise(n, r), c * .7, c * 1.5, 1) * env(n, .0012, r.uniform(.006, .014), max(0, r.normal(.012, .007))) * r.uniform(.5, 1)
    return lp(y + bp(noise(n, r), 700, 2300, 1) * env(n, .004, .045, .014) * .55, 4600) * k
def kick(r, v=1.): n = N(.36); return (tone(glide(n, r.uniform(135, 160), r.uniform(55, 60), .026)) * env(n, .003, .09) + .5 * tone(glide(n, 260, 118, .02)) * env(n, .002, .03) + lp(noise(n, r), 900) * env(n, .002, .01) * .6) * v
def shaker(r, v): n = N(.12); d = r.uniform(.014, .024); return (bp(noise(n, r), 2600, 5600, 1) * env(n, d, .014) + bp(noise(n, r), 3200, 6200, 1) * env(n, .006, .009, d * 1.5) * .7) * v
def brush(r, v, swish=False):
    """brushed snare: a tap with wires, or a round-the-drum swish"""
    n = N(.42 if swish else .24); w = bp(noise(n, r), 900, 4200, 1); return w * gate(n, .16, .2) ** 1.5 * .5 * v if swish else (w * env(n, .003, .045) * .8 + tone(glide(n, 215, 172, .02)) * env(n, .002, .035) * .5) * v
def snap(r, v): n = N(.12); return (bp(noise(n, r), 1300, 2900, 1) * env(n, .001, .009) + modal(n, [r.uniform(1450, 1600)], [.012], [.7], r)) * v
def block(r, f, v=1.): f = f * r.uniform(.985, 1.015); return modal(N(.18), [f, f * 1.52, f * 2.7], [.03, .018, .01], [1, .5 * v, .25 * v], r, 0, .0012) * v
def bongo(r, f, v=1.): n = N(.28); f = f * r.uniform(.98, 1.02); return (tone(glide(n, f * (1.2 + .2 * v), f, .016)) * env(n, .0015, .065) + bp(noise(n, r), 450, 1900, 1) * env(n, .001, .008) * .7 * v) * v
def tamb(r, v): n = N(.2); return bp(noise(n, r), 3000, 6500, 1) * env(n, .002, .03) * (.6 + .4 * np.sin(2 * np.pi * 55 * T(n))) * v

# ---- the layers
def pad():
    """harmonium: five drifting voices a note, slow breath"""
    r = rng('pad'); o = np.zeros((L, 2))
    for b, c in enumerate(SONG):
        bass, ns = CH[c]; n = BAR + N(1.5); e = gate(n, 1.1, 1.5)
        for m, g in [(bass + 12, .5)] + [(q, .34) for q in ns] + [(ns[1] + 12, .13)] + ([(ns[2] + 12, .08)] if part(b) == 'B' else []):
            for d in (-1, -.4, .3, 1): cadd(o, pan(soft_saw(float(HZ(m)) * (1 + d * .0034), n, r, 800, 8, 4) * e, d * .8), b * BAR - N(.35), g * .3)
    return out(o, .2, eq(90, 2900))
def box():
    """music box remembering bits of the hook"""
    r = rng('box'); o = np.zeros(L); tune = {0: ((0, 78), (1, 81), (3, 81)), 1: ((0, 78), (2, 74)), 2: ((0, 76), (1, 79), (3, 79)), 3: ((0, 76), (2, 81)), 4: ((0, 78), (1, 81), (3, 85)), 5: ((0, 86),), 6: ((0, 81), (1, 79), (2, 78)), 7: ((0, 74),), 8: ((0, 83), (2, 79)), 9: ((0, 81), (2, 76)), 10: ((0, 78), (1, 81), (2, 85)), 11: ((0, 83),), 12: ((0, 79), (2, 88)), 13: ((0, 86), (1, 83)), 14: ((0, 81), (2, 86)), 15: ((0, 85),), 16: ((0, 78), (.5, 79), (1, 81), (2.5, 83), (3, 81)), 17: ((0, 78), (1, 74)), 18: ((0, 76), (1, 79)), 19: ((1, 81),), 20: ((0, 78), (1, 81), (3, 85)), 21: ((0, 86), (1.5, 83)), 22: ((0, 81), (2, 76)), 23: ((0, 74), (2, 81), (3, 86))}
    for b, ns in tune.items():
        for q, m in ns: f = float(HZ(m)) * 2 ** (r.normal(0, 5) / 1200); v = vel(.8, r, .15); n = N(2.8); y = modal(n, [f, f * 1.0018, f * 2.0, f * 3.01, f * 5.1], [.8, .55, .35, .18, .05], [.7, .4, .17 * v, .09 * v, .05 * v], r, 0, .0012); cadd(o, y + bp(noise(n, r), 1500, 3000, 1) * env(n, .001, .003) * .15, human(b, q, r, 9), v)
        cadd(o, wood(CH[SONG[b]][1][0], .5, r, .5), human(b, 0, r, 7), .55)
    return out(o, .3, eq(170, 5200, (900, 2, .6)), True)
def plucks():
    """ukulele (left) and marimba (right)"""
    r = rng('pluck'); o = np.zeros((L, 2)); strum = {'A': ((0, 1, .75), (1, 1, .95), (1.75, 0, .5), (2.25, 0, .45), (3, 1, .95), (3.5, 0, .65)), 'B': ((0, 1, .8), (1.5, 0, .5), (2, 1, .6), (3, 0, .5)), 'C': ((0, 1, .85), (.75, 0, .4), (1, 1, 1), (1.5, 0, .5), (2.25, 0, .5), (2.5, 1, .6), (3, 1, 1), (3.5, 0, .7), (3.75, 0, .45))}
    for b, c in enumerate(SONG):
        ns = CH[c][1]; u = [ns[0] + 12, ns[1], ns[2], ns[1] + 12]; P = part(b)
        for q, down, g in strum[P] if b % 8 != 7 else ((0, 1, .9), (.5, 0, .5), (1, 1, .9), (2, 1, .8), (2.5, 0, .5), (2.75, 0, .5), (3, 1, .95)):
            t0 = human(b, q, r, 6); gap = r.uniform(.009, .017) * (1 if down else .75); v = vel(g, r)
            for k, m in enumerate(u if down else u[:0:-1]): cadd(o, pan(uke(m, v * r.uniform(.8, 1), r), -.5 + .06 * k), t0 + int(k * gap * SR), .32)
        run = {'A': (0, 2, 4, 2, 3, 2, 4, 3), 'B': (0, 4, 2, 5, 4, 2, 5, 4), 'C': (0, 2, 4, 5, 3, 2, 4, 5)}[P]; tones = [ns[0], ns[1], ns[2], ns[0] + 12, ns[1] + 12, ns[2] + 12]
        for k, i in enumerate(run):
            if P == 'A' and b % 2 and k in (2, 6): continue
            cadd(o, pan(wood(tones[i], vel((.8, .5, .62, .48)[k % 4], r), r), .5 - .05 * i), human(b, k * .5, r, 5), .62)
            if P == 'C' and k in (3, 7): cadd(o, pan(wood(tones[i], .35, r), .3), human(b, k * .5 + .25, r, 5), .5)
    return out(o, .08, eq(130, 6500, (290, 2.5, .5), (520, 2, .5), (2600, 1.5, .7)))
def bass():
    r = rng('bass'); o = np.zeros(L)
    for b, c in enumerate(SONG):
        m = CH[c][0]; nx = CH[SONG[(b + 1) % BARS]][0]; hi = m + 7 if m < 40 else m - 5; up = m + 12 if m < 40 else m; walk = nx + (1 if nx < up else -1) * (2 if (nx + 2) % 12 in (1, 2, 4, 6, 7, 9, 11) else 1); P = part(b)
        line = {'A': ((0, m, .5, .95), (.75, m, .16, .45), (1.5, hi, .35, .75), (2.5, up, .25, .65), (3, hi, .35, .75), (3.5, walk, .24, .55)), 'B': ((0, m, 1.0, .9), (2, hi, .7, .7), (3.5, walk, .24, .5)), 'C': ((0, m, .4, 1), (.75, up, .16, .5), (1, hi, .3, .6), (1.5, hi, .3, .75), (2, m, .35, .8), (2.75, up, .16, .5), (3, hi, .35, .75), (3.5, walk, .24, .6))}[P]
        for i, (q, k, d, g) in enumerate(line): cadd(o, upright(k, vel(g, r, .08), d, r, -2 if i == 0 and b % 4 == 0 else 0), human(b, q, r, 4, 4), 1)
    return out(o, .03, eq(45, 1900, (110, 2, .8), (240, 1.5, .7)), True, -16, 2.2)
def beat():
    r = rng('beat'); o = np.zeros(L); add = lambda x, b, q, g=1., ms=4, lag=0: cadd(o, x, human(b, q, r, ms, lag), g)
    for b in range(BARS):
        P = part(b); fill = b % 8 == 7; half = b % 8 == 3
        for q, v in {'A': ((0, .5), (1.75, .28), (2, .45)) if b % 2 else ((0, .5), (2, .46), (2.75, .28)), 'B': ((0, .48), (2.5, .34)), 'C': ((0, .52), (.75, .26), (2, .48), (2.75, .3))}[P]: add(kick(r, vel(v, r, .06)), b, q)
        for q in (1, 3):
            if P == 'B': add(brush(r, vel(.8, r)), b, q, .8); add(brush(r, .8, True), b, q - 1 + .1, .55)
            elif not (fill and q == 3): add(clap(r, vel(.85, r)), b, q, 1, 5, 3); add(brush(r, .5), b, q, .5)
        if P == 'C' and not fill: add(clap(r, .5), b, 3.5, 1, 6)
        if P == 'A' and b % 4 == 1: add(snap(r, .7), b, 2.5, .5)
        for k in range(16):
            if P == 'B' and k % 2: continue
            add(shaker(r, vel((1, .3, .7, .42)[k % 4], r, .15)), b, k / 4, .34, 5)
        for q, v in (((.5, .15), (2.25, .22), (3.75, .25)) if P != 'B' else ((1.75, .2),)): add(brush(r, vel(v, r)), b, q, .8, 6)                             # ghost notes
        for q, f in (((2.5, 720), (3.25, 960)) if b % 2 else ((1.5, 860),)) if P != 'B' else ((0, 640), (1.5, 860), (3, 640)): add(block(r, f, vel(.7, r)), b, q, .38)
        if P == 'C': [add(tamb(r, vel(.5, r)), b, q, .28) for q in (.5, 1.5, 2.5, 3.5)]
        if half: add(bongo(r, 250, .6), b, 3.5, .5); add(bongo(r, 310, .7), b, 3.75, .5)
        if fill:
            for q, f, v in {7: ((2.5, 310, .5), (3, 260, .7), (3.25, 260, .5), (3.5, 210, .8), (3.75, 185, .7)), 15: ((3, 210, .6), (3.25, 250, .7), (3.5, 310, .8), (3.75, 310, .6)), 23: ((2, 210, .6), (2.25, 210, .5), (2.5, 250, .7), (3, 310, .8), (3.25, 250, .6), (3.5, 310, .9), (3.75, 370, .9))}[b]: add(bongo(r, f, v), b, q, .75)
            add(clap(r, .8), b, 3.5)
    return out(o, .08, eq(45, 7000), True, -12, 2)
def bells():
    """the hook: toy piano and glockenspiel together, never quite together"""
    r = rng('bells'); o = np.zeros(L)
    for b, ns in {**HOOK, **SECOND, **AGAIN}.items():
        for q, m, d in ns:
            v = vel(.95 if q in (0, 1) else .78, r, .08); second = 8 <= b < 16; cadd(o, toypiano(m, v, r, .4 + .12 * d), human(b, q, r, 5), .8); cadd(o, bell(m + (0 if second or m > 83 else 12), v * .8, r, .35 + .15 * d), human(b, q, r, 5, 5), .28 if m <= 83 and not second else .5); cadd(o, wood(m - 12, v * .8, r), human(b, q, r, 6, 3), .5)
            if second and d >= 2:                                                                                                                                    # long notes in B ripple
                for k in range(1, 4): cadd(o, wood(m - 12 if k % 2 else m, .3 + .05 * k, r), human(b, q + k * .5, r, 6), .5)
        if b in (17, 19): cadd(o, toypiano(ns[0][1] + 1 if b == 19 else ns[0][1] - 2, .4, r, .1), at(b, 0) - N(.055), .5)                                             # grace notes second time round
    return out(o, .12, eq(230, 7000, (1100, 1.5, .8)), True)
def answer():
    """melodica: the cheeky reply in the gaps, a low harmony through B"""
    r = rng('answer'); o = np.zeros(L)
    for b, ns in ANSWER.items():
        for q, m, d in ns: s = d * BEAT / SR * (.72 if d <= .5 else .95); v = vel(.62 if 8 <= b < 15 else .85, r, .07); cadd(o, reed(m, s, v, r), human(b, q, r, 6, 4), .8)
    return out(o, .16, eq(220, 4600, (700, 2, .5), (1500, 2, .5)), True)
def whistle():
    """two kids whistling: a slow counter-tune under A, the B tune itself, then thirds"""
    r = rng('whistle'); o = np.zeros(L); A = {0: ((0, 74, 2), (2.5, 78, 1.5)), 1: ((0, 78, 1.5), (1.5, 76, .5), (2, 74, 2)), 2: ((0, 71, 2), (2.5, 76, 1.5)), 3: ((0, 76, 1.5), (1.5, 74, .5), (2, 73, 2)), 4: ((0, 74, 2), (2.5, 81, 1.5)), 5: ((0, 79, 1.5), (1.5, 81, .5), (2, 83, 2)), 6: ((0, 76, 2), (2, 73, 2)), 7: ((0, 74, 3),)}
    C = {b + 16: tuple((q, {86: 83, 85: 81, 83: 79, 81: 78, 79: 76, 78: 74, 76: 73, 74: 69, 88: 85}[m], d) for q, m, d in HOOK[b]) for b in range(7)}; C[23] = ((0, 78, 1), (1, 81, 2.5))
    for who, (cents, lag, g) in enumerate(((0, 0, .8), (7, 17, .4))):
        prev = None
        for b, ns in {**A, **SECOND, **C}.items():
            for q, m, d in ns: cadd(o, ocarina(m + cents / 100, d * BEAT / SR * .97 + .03, vel(.85, r, .07), r, prev if q and q % 1 else None), human(b, q, r, 7, lag), g); prev = m
    return out(o, .2, eq(220, 4800), True)
def brass():
    """toy trumpets: stabs in A, held swells in B, a proper ta-da at the end"""
    r = rng('brass'); o = np.zeros(L)
    for b, c in enumerate(SONG):
        ns = CH[c][1]; P = part(b); pat = ((0, 1.8, .45), (2.5, .16, .6), (3, .4, .7)) if P == 'B' and b % 2 else ((1.5, .3, .6),) if P == 'B' else {0: ((1.5, .2, .8), (2, .3, .9)), 1: ((1.5, .3, .8),), 2: ((1.5, .2, .8), (2, .3, .9)), 3: ((0, .45, .8), (2.5, .15, .7), (3, .2, .9))}[b % 4]
        if b == 15: pat = ((0, .5, .7), (1.5, .2, .7), (2, .2, .75), (2.5, .2, .8), (3, .5, .95))
        if b == 23: pat = ((0, .3, .9), (.75, .16, .7), (1, .75, 1))
        for q, d, v in pat:
            for k, m in enumerate((ns[0], ns[1], ns[2], ns[0] + 12)): cadd(o, horn(m, d * r.uniform(.92, 1.06), r, vel(v, r, .06)), human(b, q, r, 5, 3), .3)
    return out(o, .12, eq(130, 3900, (900, 2, .7)), True)
def sneak():
    """creatures about: tiptoe pizzicato, a low clown clarinet, bongos and blocks"""
    r = rng('sneak'); o = np.zeros(L)
    for b, c in enumerate(SONG):
        bs, ns = CH[c]; P = part(b); lo = bs + 12
        for q, m in (((0, lo), (.5, ns[0]), (1.5, ns[1]), (2, lo), (2.5, ns[2]), (3, ns[1]), (3.5, ns[0])) if b % 2 == 0 else ((0, lo), (.5, ns[2]), (1, ns[1]), (1.5, ns[0]), (2.5, lo), (3, ns[0]), (3.5, lo))): cadd(o, uke(m, vel(.9 if q % 1 == 0 else .65, r), r, .08), human(b, q, r, 5), .8)
        if P != 'B' or b % 2: [cadd(o, reed(m - 12, .13, vel(.7, r), r, 0, .9), human(b, q, r, 5), .55) for q, m in (((0, lo), (1, lo + 7), (2, lo), (2.5, lo - 1), (3, lo - 2)) if b % 4 != 3 else ((0, lo), (.5, lo + 2), (1, lo + 4), (1.5, lo + 5), (2, lo + 7)))]
        for q, f, g in ((.0, 185, .7), (.75, 250, .45), (1.5, 250, .65), (2.25, 250, .35), (2.5, 185, .65), (3, 300, .55), (3.75, 250, .4)) if P != 'C' else ((0, 185, .8), (.5, 250, .4), (.75, 300, .5), (1.5, 250, .7), (2, 185, .6), (2.25, 250, .4), (2.5, 185, .6), (3, 300, .7), (3.25, 300, .4), (3.5, 250, .6), (3.75, 210, .5)): cadd(o, bongo(r, f, vel(g, r)), human(b, q, r, 4), .75)
        for q in ((1, 3) if b % 2 else (1, 2.75, 3)): cadd(o, block(r, 640 if q == 1 else 840, vel(.7, r)), human(b, q, r, 4), .36)
        if P == 'C': [cadd(o, shaker(r, vel((.8, .4)[k % 2], r)), human(b, k / 2, r, 5), .4) for k in range(8)]
    return out(o, .08, eq(70, 6000, (300, 1.5, .6)), True)
LAYERS = dict(m_pad=pad, m_box=box, m_pluck=plucks, m_bass=bass, m_beat=beat, m_bells=bells, m_answer=answer, m_whistle=whistle, m_brass=brass, m_sneak=sneak)
def fill(i):
    """one bar of hands and drums that lands on the next downbeat (audio.js starts it on a bar line and rests the drummer underneath)"""
    r = rng('fill', i); y = np.zeros(BAR + N(.9)); q0 = lambda q: at(0, q) / SR
    for q, k, f, v in (((0, 'k', 0, .8), (0, 'c', 0, .7), (.5, 'b', 310, .6), (.75, 'b', 310, .5), (1, 'c', 0, .8), (1.5, 'b', 250, .7), (1.75, 'b', 250, .5), (2, 'k', 0, .8), (2, 'b', 210, .8), (2.5, 'b', 210, .6), (2.75, 'b', 185, .7), (3, 'c', 0, .9), (3.5, 'c', 0, 1)),
                       ((0, 'k', 0, .8), (.5, 'w', 640, .8), (.75, 'w', 760, .8), (1, 'c', 0, .8), (1.25, 'w', 860, .8), (1.5, 'w', 960, .9), (2, 'k', 0, .8), (2, 'r', 0, .7), (2.25, 'r', 0, .5), (2.5, 'r', 0, .7), (2.75, 'r', 0, .6), (3, 'r', 0, .8), (3.25, 'r', 0, .7), (3.5, 'c', 0, 1)),
                       ((0, 'c', 0, .8), (.5, 'c', 0, .5), (.75, 'c', 0, .7), (1.5, 'c', 0, .8), (2, 'k', 0, .8), (2, 'b', 185, .7), (2.25, 'b', 210, .7), (2.5, 'b', 250, .7), (2.75, 'b', 280, .8), (3, 'b', 310, .8), (3.25, 'b', 340, .8), (3.5, 'b', 370, .9), (3.75, 'c', 0, .7)))[i % 3]:
        put(y, {'k': lambda: kick(r, v * .7), 'c': lambda: clap(r, v), 'b': lambda: bongo(r, f, v), 'w': lambda: block(r, f, v) * .7, 'r': lambda: brush(r, v)}[k](), q0(q) + r.uniform(0, .008), .8)
    put(y, kick(r, .7), BAR / SR, .8); put(y, clap(r, .7), BAR / SR, .6); put(y, tamb(r, .8), BAR / SR, .5)
    for k, m in enumerate((69, 71, 74, 76, 78)): put(y, toypiano(m, .5 + .08 * k, r, .2), q0(2.75 + k * .25), .45)
    return finish(soft(y, 6500), .3)
# ---- jingles
def arrange(sec, ev, r, wet=.3, tail=1.5):
    """ev: (seconds, kind, note(s), length, gain)"""
    o = np.zeros((N(sec), 2)); low = lambda m, d: upright(m, .95, d, r)
    play = {'bell': lambda m, d: bell(m, .9, r, .6), 'toy': lambda m, d: toypiano(m, .9, r), 'mar': lambda m, d: wood(m, .85, r, .24), 'horn': lambda m, d: horn(m, d, r) * .6, 'reed': lambda m, d: reed(m, d, .8, r), 'uke': lambda m, d: uke(m, .9, r, .28) * .6, 'bass': low, 'kick': lambda m, d: kick(r), 'clap': lambda m, d: clap(r), 'brush': lambda m, d: brush(r, .7), 'bongo': lambda m, d: bongo(r, m, .8), 'pad': lambda m, d: soft_saw(float(HZ(m)), N(d), r, 1100, 8) * gate(N(d), .25, min(1.8, d * .5)) * .5}
    for t, k, ms, d, g in ev:
        for j, m in enumerate(ms if isinstance(ms, (tuple, list)) else (ms,)): put(o, pan(play[k](m, d), r.uniform(-.35, .35) if k in ('bell', 'horn', 'uke', 'mar', 'pad', 'toy', 'reed', 'bongo') else 0), t + (j * .012 if k == 'uke' else 0) + r.uniform(0, .007), g)
    return finish(soft(clip(norm(comp(o + conv(o, ROOM) * wet, -14, 2, .008, .2), 1.05)), 7000), tail)
def complete():
    """14 s ending: drum pick-up, the hook with the whole band, a cheeky rest, and a big ringing D"""
    r = rng('complete'); B = BEAT / SR; ev = [(k * B / 2, 'bongo', f, 0, .8) for k, f in enumerate((210, 250, 310, 370))] + [(k * B / 2, 'mar', m, 0, .4) for k, m in enumerate((69, 71, 73, 76))]; t0 = 2 * B
    tune = {0: HOOK[0], 1: ((0, 78, 1), (1, 74, 1)), 2: HOOK[4], 3: ((0, 86, .5), (.5, 88, .5), (1, 86, .5), (1.5, 83, .5), (2, 81, .5), (2.5, 83, .5), (3, 85, .5), (3.5, 88, .5))}; reply = ((1, 2.5, 69), (1, 3, 71), (1, 3.5, 74), (2, 0, 78))
    for i, cs in enumerate((('D', 'D'), ('Bm', 'G'), ('D', 'D'), ('G', 'A'))):
        for h, c in enumerate(cs):
            t = t0 + (i * 4 + h * 2) * B; bs, ns = CH[c]; hi = tuple(m + 12 for m in ns); ev += [(t, 'bass', bs, .45, .9), (t + 1.5 * B, 'bass', bs, .2, .6), (t, 'kick', 0, 0, .6), (t + B, 'clap', 0, 0, .6), (t + B, 'brush', 0, 0, .3), (t, 'horn', ns, .3, .3), (t + 1.5 * B, 'horn', ns, .2, .26), (t + .5 * B, 'uke', hi, 0, .4), (t + B, 'uke', hi, 0, .45)]
        for q, m, d in tune[i]: ev += [(t0 + (i * 4 + q) * B, k, m - o, d, g) for k, o, g in (('toy', 0, .5), ('bell', 0, .4), ('mar', 12, .45))]
    ev += [(t0 + (i * 4 + q) * B, 'reed', m, .26, .4) for i, q, m in reply]; e = t0 + 16 * B; ev += [(e, 'horn', (50, 57, 62, 66, 69), .28, .34), (e, 'kick', 0, 0, .8), (e, 'clap', 0, 0, .7), (e, 'bell', 86, 0, .6)]; e += 1.5 * B
    ev += [(e, 'kick', 0, 0, .9), (e, 'clap', 0, 0, .7), (e, 'bass', 38, 2.2, 1), (e, 'horn', (50, 57, 62, 66, 69, 74), 1.5, .34), (e, 'uke', (62, 66, 69, 74, 78, 81), 0, .5), (e, 'pad', (50, 57, 62, 66, 69), 3.4, .34)] + [(e + .06 * k, 'bell', m, 0, .32) for k, m in enumerate((74, 78, 81, 86, 90, 86, 81, 86))]
    return arrange(13.8, ev, r, .26, 1.6)
def stage(): return arrange(2.8, [(0, 'toy', 78, 0, .6), (.13, 'toy', 79, 0, .6), (.27, 'toy', 81, 0, .7), (.27, 'uke', (62, 66, 69, 74), 0, .6), (.27, 'bass', 38, .9, .6), (.27, 'clap', 0, 0, .3), (.67, 'toy', 83, 0, .6), (.8, 'toy', 81, 0, .65), (.8, 'bell', 86, 0, .4), (.8, 'clap', 0, 0, .35)], rng('stage'))   # the first five notes of the hook
def wave():
    """here they come: a playful toy fanfare, not a threat"""
    q = .1333; return arrange(2.9, [(k * q, 'kick', 0, 0, .35 + .1 * k) for k in range(4)] + [(4 * q, 'horn', (50, 57, 62), .2, .5), (5.5 * q, 'horn', (52, 59, 64), .16, .5), (7 * q, 'horn', (54, 61, 66), .2, .5), (8.5 * q, 'horn', (57, 62, 66, 69), .62, .5), (8.5 * q, 'kick', 0, 0, .9), (8.5 * q, 'clap', 0, 0, .5), (8.5 * q, 'bass', 38, .7, .7), (10 * q, 'bell', 81, 0, .4), (11 * q, 'bell', 86, 0, .4)], rng('wave'))
