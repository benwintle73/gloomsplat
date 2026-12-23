"""Original score: 'Paint the Town'. D major, 112.5 BPM, light swing. Sixteen bars (A A' B B') = 34.13 s, one grid for every layer.
Layers (audio.js fades them): pad + box = the sad grey factory; pluck, bass, beat, then two lead tunes that take turns (bells, whistle) and brass stabs
arrive as colour comes back; sneak = tiptoe pizzicato and bongos when creatures are close.
Everything is written circularly, so tails wrap round the loop point and there is no seam."""
from sfx import *
BEAT = 25600; BAR = 4 * BEAT; L = 16 * BAR; SW = .22                          # samples. 25600 / 48000 = .5333 s
def at(bar, beat): s = beat * 4; k = int(s); f = s - k; return int(bar * BAR + (k + (SW if k % 2 else 0) + f) * BEAT / 4)   # off-sixteenths lean back
#        bass, chord tones low to high
CH = {'D': (38, (57, 62, 66)), 'A/C#': (37, (57, 61, 64)), 'Bm': (35, (59, 62, 66)), 'G': (43, (59, 62, 67)), 'F#m': (42, (57, 61, 66)), 'A': (45, (57, 61, 64)), 'Em': (40, (59, 64, 67)), 'Gadd9': (43, (57, 59, 62)), 'Asus': (45, (57, 62, 64))}
SONG = ['D', 'A/C#', 'Bm', 'G', 'D', 'F#m', 'G', 'A', 'G', 'A', 'F#m', 'Bm', 'Em', 'Gadd9', 'Asus', 'A']
ROOM = space('hall')
def out(o, wet, lo=60, hi=9000, mono=False):
    """room, gentle bandwidth, light circular compression"""
    x = cfilt(st(o) if o.ndim == 1 else o, cbp(lo, hi, 2)); x = x + cconv(x, ROOM) * wet; x = norm(x); x = comp(np.concatenate([x, x]), -14, 2, .008, .2)[len(x):]; return norm(x.mean(1) if mono else x, .85)
def soft_saw(f, n, r, br, top=14):
    """additive saw with rounded top: harmonic h weighs 1/h, fading past the brightness br (Hz, may be an array)"""
    t = T(n); ph = r.uniform(0, 6.28); return sum(np.sin(2 * np.pi * f * h * t + ph * h) / h / (1 + (f * h / br) ** 4) for h in range(1, top) if f * h < 6000)
def pad():
    r = rng('pad'); o = np.zeros((L, 2))
    for b, c in enumerate(SONG):
        bass, ns = CH[c]; n = BAR + N(1.5); e = gate(n, 1.1, 1.5)
        for m, g in [(bass + 12, .5)] + [(q, .34) for q in ns] + [(ns[1] + 12, .12)]:
            f = float(HZ(m))
            for d in (-1, 0, 1): cadd(o, pan(soft_saw(f * (1 + d * .0032), n, r, 850, 8) * e, d * .7), b * BAR - N(.35), g * .4)
    return out(o, .35, 90, 3200)
def box():
    """music box: a few lonely notes, the hook at half speed with holes in it"""
    r = rng('box'); o = np.zeros((L, 2)); tune = {0: ((0, 78), (1, 81), (3, 83)), 1: ((0, 81), (2, 76)), 2: ((0, 78), (1, 83), (3, 86)), 3: ((0, 83), (2, 79)), 4: ((0, 78), (1, 81), (3, 83)), 5: ((0, 81), (1.5, 78)), 6: ((0, 79), (1, 83), (2, 86)), 7: ((0, 85),), 8: ((0, 83), (1.5, 81), (2, 79)), 9: ((0, 81), (2, 76)), 10: ((0, 78), (1, 81), (2, 85)), 11: ((0, 83),), 12: ((0, 79), (1, 83), (2, 88)), 13: ((0, 86), (1, 83)), 14: ((0, 81), (1, 86), (2, 88)), 15: ((0, 85), (2.5, 81))}
    for b, ns in tune.items():
        for q, m in ns: f = float(HZ(m)); n = N(2.6); y = modal(n, [f, f * 2.0, f * 3.01, f * 5.1], [.75, .35, .18, .05], [1, .16, .08, .04], r, 0, .0016); cadd(o, pan(y, r.uniform(-.25, .25)), at(b, q) + r.integers(0, 700), r.uniform(.75, 1))
        cadd(o, modal(N(2.2), [float(HZ(CH[SONG[b]][1][0]))], [.7], [1], r, 0, .003), at(b, 0), .42)
        if b % 4 == 1: cadd(o, modal(N(2), [float(HZ(CH[SONG[b]][1][2] + 12))], [.6], [1], r, 0, .002), at(b, 3), .3)
    return out(o, .5, 180, 5500, True)
def plucks():
    """ukulele off-beat strums on the left, marimba broken chords on the right"""
    r = rng('pluck'); o = np.zeros((L, 2))
    for b, c in enumerate(SONG):
        ns = CH[c][1]; uke = [ns[0] + 12, ns[1], ns[2], ns[1] + 12]; pat = ((0, 1, .8), (1, 1, 1), (1.75, 0, .55), (2.25, 1, .5), (3, 1, 1), (3.5, 0, .7)) if b % 4 != 3 else ((0, 1, .8), (1, 1, 1), (2, 1, .7), (2.5, 0, .6), (3, 1, 1), (3.25, 0, .5), (3.75, 1, .6))
        for q, down, g in pat:
            for k, m in enumerate(uke if down else uke[::-1]): cadd(o, pan(pluck(m, r, .17, N(.8), 1.25), -.42), at(b, q) + k * N(.011) + r.integers(0, 150), g * .34)
        for k, m in enumerate([ns[0], ns[2], ns[1] + 12, ns[2], ns[0] + 12, ns[2], ns[1] + 12, ns[0] + 12]):
            if (b % 2 and k in (2, 6)) or (b % 4 == 3 and k > 4): continue
            cadd(o, pan(marimba(m, r, .16), .42), at(b, k * .5) + r.integers(0, 200), (.62, .4, .5, .36)[k % 4])
    return out(o, .16, 130, 7000)
def bass():
    r = rng('bass'); o = np.zeros(L)
    for b, c in enumerate(SONG):
        m = CH[c][0]; nx = CH[SONG[(b + 1) % 16]][0]; m2 = m + 7 if m < 40 else m - 5
        for q, k, d, g in ((0, m, .4, 1), (.75, m, .18, .55), (1.5, m2, .3, .75), (2.5, m + 12 if m < 40 else m, .22, .7), (3, m2, .3, .75), (3.5, nx, .2, .6)):   # the last note steps into the next chord
            n = N(d + .12); t = T(n); f = float(HZ(k)); y = sum(np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * h * 1.6) for h, a in ((1, 1), (2, .55), (3, .3), (4, .16), (5, .08))) * env(n, .006, .32) * np.clip((n / SR - t) / .06, 0, 1); cadd(o, y, at(b, q), g)
    return out(sat(norm(o) * 1.1, 1.3), .04, 48, 2200, True)
def clap(r, k=1.): n = N(.3); y = sum(bp(noise(n, r), 750, 2600, 1) * env(n, .0015, .006 if j < 3 else .05, j * .011 + r.uniform(0, .003)) * (.7, .8, .9, 1)[j] for j in range(4)); return lp(y, 4800) * k
def kick(r): n = N(.34); return tone(glide(n, 150, 56, .024)) * env(n, .002, .085) + lp(noise(n, r), 1300) * env(n, .0015, .008) * .5
def shaker(r, k): n = N(.09); return bp(noise(n, r), 3000, 6500, 1) * env(n, .012, .016) * k
def block(r, f): return modal(N(.16), [f, f * 1.52, f * 2.7], [.028, .018, .01], [1, .5, .2], r, 0, .0012)
def bongo(r, f): n = N(.26); return tone(glide(n, f * 1.35, f, .015)) * env(n, .0015, .06) + bp(noise(n, r), 500, 2200, 1) * env(n, .001, .007) * .7
def beat():
    r = rng('beat'); o = np.zeros((L, 2))
    for b in range(16):
        for q in (0, 1.75, 2) if b % 2 else (0, 2, 2.75): cadd(o, kick(r), at(b, q), .5 if q % 1 == 0 else .32)
        for q in (1, 3): cadd(o, clap(r), at(b, q) + r.integers(0, 200), .8)
        if b % 4 == 2: cadd(o, clap(r, .6), at(b, 3.5), .7)
        for k in range(16): cadd(o, shaker(r, (1, .35, .75, .5)[k % 4]), at(b, k / 4), .30)
        if b % 2: cadd(o, block(r, 720), at(b, 2.5), .3); cadd(o, block(r, 960), at(b, 3.25), .25)
        if b % 8 == 7:
            for k, f in enumerate((210, 210, 260, 310)): cadd(o, bongo(r, f), at(b, 3 + k / 4), .6)
    return out(o, .1, 48, 8000, True)
#  the hook, 3+3+2 feel. (beat, note)
HOOK = {0: ((0, 78), (.5, 81), (1.5, 83), (2.5, 81)), 1: ((0, 76), (.5, 81), (1.5, 85), (2.5, 81)), 2: ((0, 78), (.5, 83), (1.5, 86), (2.5, 85), (3.5, 83)), 3: ((0, 83), (1, 81), (2, 79)), 4: ((0, 78), (.5, 81), (1.5, 83), (2.5, 81)), 5: ((0, 81), (.5, 85), (1.5, 88), (2.5, 85)), 6: ((0, 86), (1, 83), (1.5, 86), (2.5, 88)), 7: ((0, 85), (1.5, 83), (2, 81)),
        8: ((0, 83), (1, 86), (2, 88), (3, 86)), 9: ((0, 85), (1.5, 81)), 10: ((0, 81), (1, 85), (2, 90)), 11: ((0, 86), (1.5, 83)), 12: ((0, 88), (.5, 86), (1.5, 83), (2.5, 79)), 13: ((0, 81), (1, 83), (2, 86)), 14: ((0, 86), (.5, 88), (1.5, 90), (2.5, 88)), 15: ((0, 88), (1, 85), (2, 81))}
def bells():
    r = rng('bells'); o = np.zeros(L)
    for b, ns in HOOK.items():
        for q, m in ns: cadd(o, glock(m, r, .42), at(b, q) + r.integers(0, 150), .8); cadd(o, marimba(m - 12, r, .16), at(b, q), .55)
    return out(o, .28, 250, 7500, True)
def whistle():
    """ocarina answer tune: long, singable, lower than the bells"""
    r = rng('whistle'); o = np.zeros(L); tune = {0: ((0, 78, 1.5), (1.5, 76, .5), (2, 74, 2)), 1: ((0, 76, 2.5), (3, 73, 1)), 2: ((0, 74, 1.5), (1.5, 76, .5), (2, 78, 2)), 3: ((0, 79, 1), (1, 78, 1), (2, 74, 1.5)), 4: ((0, 78, 1.5), (1.5, 79, .5), (2, 81, 2)), 5: ((0, 85, 1.5), (1.5, 81, 1.5)), 6: ((0, 83, 1), (1, 81, 1), (2, 79, 1), (3, 78, 1)), 7: ((0, 76, 3),),
        8: ((.5, 74, .5), (1, 79, 1), (2, 83, 1.5)), 9: ((.5, 76, .5), (1, 81, 1), (2, 85, 1.5)), 10: ((0, 85, 1.5), (1.5, 81, .5), (2, 78, 1.5)), 11: ((0, 78, 1), (1, 81, 1), (2, 83, 2)), 12: ((0, 83, 1.5), (1.5, 81, .5), (2, 79, 2)), 13: ((0, 78, 1), (1, 79, 1), (2, 81, 2)), 14: ((0, 81, 1.5), (1.5, 83, .5), (2, 81, 1.5)), 15: ((0, 76, 3),)}
    for b, ns in tune.items():
        for q, m, d in ns:
            n = N(d * BEAT / SR + .05); t = T(n); h0 = float(HZ(m)); f = h0 * (1 - .025 * np.exp(-t / .035)) * (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .25) / .3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; e = gate(n, .035, .09) * (.85 + .15 * np.exp(-t / .2)); cadd(o, (np.sin(ph) + .14 * np.sin(2 * ph) + .06 * np.sin(3 * ph) + bp(noise(n, r), h0 * .8, h0 * 1.9, 1) * .22) * e, at(b, q), .8)
    return out(o, .38, 220, 5000, True)
def horn(m, sec, r): n = N(sec); f = float(HZ(m)); t = T(n); br = 500 + 1500 * np.exp(-t / .12); return sum(soft_saw(f * (1 + d), n, r, br, 12) for d in (-.0025, .0025)) * gate(n, .018, .06)
def brass():
    """soft toy-band stabs, mostly on the and-of-two"""
    r = rng('brass'); o = np.zeros(L)
    for b, c in enumerate(SONG):
        ns = CH[c][1]; pat = {0: ((1.5, .2), (2, .3)), 1: ((1.5, .3),), 2: ((1.5, .2), (2, .3)), 3: ((0, .5), (2.5, .15), (3, .2))}[b % 4] if b < 14 else ((0, .5), (1.5, .2), (2, .9)) if b == 14 else ((0, .3), (1.5, .2), (2, .2), (2.5, .2), (3, .5))
        for q, d in pat:
            for m in (ns[0], ns[1], ns[2], ns[0] + 12): cadd(o, horn(m, d, r), at(b, q), .3)
    return out(o, .22, 120, 4200, True)
def sneak():
    """creatures about: tiptoe pizzicato in octaves, bongos, wood blocks"""
    r = rng('sneak'); o = np.zeros(L)
    for b, c in enumerate(SONG):
        bs, ns = CH[c]; seq = ((0, bs + 12), (.5, ns[0]), (1.5, ns[1]), (2, bs + 12), (2.5, ns[2]), (3, ns[1]), (3.5, ns[0])) if b % 2 == 0 else ((0, bs + 12), (.5, ns[2]), (1, ns[1]), (1.5, ns[0]), (2.5, bs + 12), (3, ns[0]), (3.5, bs + 12))
        for q, m in seq: cadd(o, pluck(m, r, .09, N(.5), 1.35), at(b, q), .9 if q % 1 == 0 else .65)
        for q, f, g in ((.0, 185, .6), (.75, 250, .4), (1.5, 250, .55), (2.25, 250, .3), (2.5, 185, .55), (3, 300, .45), (3.75, 250, .35)): cadd(o, bongo(r, f * r.uniform(.98, 1.02)), at(b, q), g * .8)
        for q in ((1, 3) if b % 2 else (1, 2.75, 3)): cadd(o, block(r, 640 if q == 1 else 840), at(b, q), .32)
    return out(o, .14, 70, 6000, True)
LAYERS = dict(m_pad=pad, m_box=box, m_pluck=plucks, m_bass=bass, m_beat=beat, m_bells=bells, m_whistle=whistle, m_brass=brass, m_sneak=sneak)
# ---- jingles
def arrange(sec, ev, r, wet=.3, tail=1.5):
    """ev: (seconds, kind, note(s), length, gain)"""
    o = np.zeros((N(sec), 2)); low = lambda m, d: sum(np.sin(2 * np.pi * float(HZ(m)) * h * T(N(d))) * a for h, a in ((1, 1), (2, .5), (3, .25))) * gate(N(d), .008, .1) * np.exp(-T(N(d)) / .8)
    play = {'bell': lambda m, d: glock(m, r, .6), 'mar': lambda m, d: marimba(m, r, .24), 'horn': lambda m, d: horn(m, d, r) * .6, 'uke': lambda m, d: pluck(m, r, .3, N(1.4), 1.25) * .6, 'bass': low, 'kick': lambda m, d: kick(r), 'clap': lambda m, d: clap(r), 'pad': lambda m, d: soft_saw(float(HZ(m)), N(d), r, 1100, 8) * gate(N(d), .25, min(1.8, d * .5)) * .5}
    for t, k, ms, d, g in ev:
        for j, m in enumerate(ms if isinstance(ms, (tuple, list)) else (ms,)): put(o, pan(play[k](m, d), r.uniform(-.35, .35) if k in ('bell', 'horn', 'uke', 'mar', 'pad') else 0), t + (j * .012 if k == 'uke' else 0), g)
    return finish(soft(clip(norm(comp(o + conv(o, ROOM) * wet, -14, 2, .008, .2), 1.05)), 7000), tail)
def complete():
    """14 s ending: marimba pick-up, the hook with the whole band, a cheeky rest, and a big ringing D"""
    r = rng('complete'); B = BEAT / SR; ev = [(k * B / 2, 'mar', m, 0, .5) for k, m in enumerate((69, 71, 73, 76))]; t0 = 2 * B; mel = (('D', ((0, 78), (.5, 81), (1.5, 83))), ('G', ((0, 83), (.5, 86), (1.5, 83))), ('D', ((0, 81), (.5, 78), (1.5, 81))), ('A', ((0, 85), (.5, 88), (1.5, 85))), ('Bm', ((0, 86), (.5, 83), (1.5, 86))), ('G', ((0, 88), (.5, 86), (1.5, 83))), ('A', ((0, 85), (.5, 86), (1, 88), (1.5, 90))))
    for i, (c, tune) in enumerate(mel):  # two beats each
        t = t0 + i * 2 * B; bs, ns = CH[c]; hi = tuple(m + 12 for m in ns); ev += [(t, 'bass', bs, .45, .8), (t + 1.5 * B, 'bass', bs, .2, .5), (t, 'kick', 0, 0, .8), (t + B, 'clap', 0, 0, .55), (t, 'horn', ns, .3, .34), (t + 1.5 * B, 'horn', ns, .2, .28), (t + .5 * B, 'uke', hi, 0, .4), (t + B, 'uke', hi, 0, .45)] + [(t + q * B, 'bell', m, 0, .5) for q, m in tune] + [(t + q * B, 'mar', m - 12, 0, .5) for q, m in tune]
    e = t0 + 14 * B; ev += [(e, 'horn', (50, 57, 62, 66, 69), .28, .34), (e, 'kick', 0, 0, .9), (e, 'clap', 0, 0, .6), (e, 'bell', 86, 0, .6)]; e += 2 * B
    ev += [(e, 'kick', 0, 0, 1), (e, 'bass', 38, 2.2, .9), (e, 'horn', (50, 57, 62, 66, 69, 74), 1.5, .34), (e, 'uke', (62, 66, 69, 74, 78, 81), 0, .5), (e, 'pad', (50, 57, 62, 66, 69), 3.6, .34)] + [(e + .06 * k, 'bell', m, 0, .32) for k, m in enumerate((74, 78, 81, 86, 90, 86, 81, 86))]
    return arrange(e + 4.2, ev, r, .3, 2.2)
def stage(): return arrange(2.8, [(0, 'mar', 62, 0, .6), (.13, 'mar', 66, 0, .6), (.27, 'mar', 69, 0, .6), (.4, 'bell', 74, 0, .5), (.4, 'uke', (62, 66, 69, 74), 0, .5), (.67, 'bell', 78, 0, .5), (.8, 'bell', 81, 0, .55), (.4, 'bass', 38, .9, .5)], rng('stage'))
def wave():
    """here they come: a playful toy fanfare, not a threat"""
    q = .1333; return arrange(2.9, [(k * q, 'kick', 0, 0, .35 + .1 * k) for k in range(4)] + [(4 * q, 'horn', (50, 57, 62), .2, .5), (5.5 * q, 'horn', (52, 59, 64), .16, .5), (7 * q, 'horn', (54, 61, 66), .2, .5), (8.5 * q, 'horn', (57, 62, 66, 69), .62, .5), (8.5 * q, 'kick', 0, 0, .9), (8.5 * q, 'clap', 0, 0, .5), (8.5 * q, 'bass', 38, .7, .7), (10 * q, 'bell', 81, 0, .4), (11 * q, 'bell', 86, 0, .4)], rng('wave'))
