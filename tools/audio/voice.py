"""Invented babble. An additive voice: every harmonic of a moving pitch is weighted by a moving mouth shape, so it is clean, soft and never says words.
Three creatures (0 tiny squeaker, 1 round middle one, 2 big wobbly one) and Dot the robot guide."""
from dsp import *
V = {'a': (800, 1250, 2600), 'e': (520, 1850, 2600), 'i': (310, 2250, 2950), 'o': (480, 880, 2500), 'u': (330, 720, 2350), 'm': (260, 950, 2200)}
WHO = [dict(f=500, s=1.38, w=.012, tilt=.8), dict(f=325, s=1.12, w=.018, tilt=.7), dict(f=185, s=.92, w=.035, tilt=.5)]
def smoothing(x, sec): k = np.hanning(N(sec) + 2)[1:-1]; k /= k.sum(); return S.fftconvolve(np.pad(x, (len(k), len(k)), 'edge'), k, 'same')[len(k):-len(k)]
def say(syl, who, r, wob=(0, 5)):
    """syl: (consonant, vowel, vowel2, seconds, pitch from, pitch to, gap after, level); pitch is a ratio of the creature's own note"""
    W = WHO[who]; n = N(sum(s[3] + s[6] for s in syl) + .06); f0 = np.full(n, float(W['f'] * syl[0][4])); amp = np.zeros(n); br = np.zeros(n); F = [np.zeros(n) for _ in range(3)]; i = N(.01); pops = np.zeros(n)
    for q in range(3): F[q][:] = V[syl[0][1]][q]
    for c, v, v2, d, p0, p1, gap, lv in syl:
        m = N(d); u = np.arange(m) / m; e = i + m; f0[i:] = W['f'] * p1; f0[i:e] = W['f'] * p0 * (p1 / p0) ** (.5 - .5 * np.cos(np.pi * u)); start = {'b': 'u', 'w': 'u', 'y': 'i', 'n': 'm', 'm': 'm'}.get(c, v); c0 = N({'b': .02, 'w': .07, 'y': .06, 'n': .055, 'm': .06}.get(c, .001))
        for q in range(3): F[q][i:] = V[v2][q]; F[q][i:e] = V[v][q] + (V[v2][q] - V[v][q]) * u ** 1.5; F[q][i:i + c0] = V[start][q]
        a = np.sin(np.pi / 2 * np.clip(u * d / {'b': .012, 'h': .045}.get(c, .022), 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((1 - u) * d / min(.07, d * .5), 0, 1)) ** 2; a[:c0] *= .45 if c and c in 'nm' else 1; amp[i:e] = a * lv
        if c == 'h': j = max(0, i - N(.02)); k = min(n, i + N(.05)); br[j:k] += np.hanning(k - j) * lv
        if c == 'b': m2 = min(N(.02), n - i); pops[i:i + m2] += lp(noise(m2, r), 900) * env(m2, .002, .005) * lv
        i = e + N(gap)
    t = T(n); F = [np.clip(smoothing(q, .03), 200, None) * W['s'] for q in F]; f0 = smoothing(f0, .016) * (1 + W['w'] * np.sin(2 * np.pi * 6.2 * t + r.uniform(0, 6)) + wob[0] * np.sin(2 * np.pi * wob[1] * t)); ph = 2 * np.pi * np.cumsum(f0) / SR; y = np.zeros(n); amp = smoothing(amp, .006)
    for k in range(1, int(5200 / f0.min()) + 1): f = k * f0; g = sum(a / (1 + ((f - q) / b) ** 2) for q, a, b in zip(F, (1, .5, .16), (150, 190, 280))) + (.22 if k == 1 else .03); y += g * k ** -W['tilt'] * np.clip((5600 - f) / 1200, 0, 1) * np.sin(k * ph + .4 * k)
    return finish(soft(y * amp + bp(noise(n, r), 700, 2600, 1) * (br * .8 + amp * .035) + pops * .5, 5000), .03)
def bark(kind, who, i):
    r = rng('bark', kind, who, i); slow = (1, 1.12, 1.35)[who]; pick = lambda s: str(r.choice(list(s))); J = lambda x: x * r.uniform(.94, 1.06); up = r.uniform(.96, 1.06); wob = (0, 5)
    if kind == 'spot':      # startled squeak: "wa-EEP?!"
        a = [('w', 'a', 'a', J(.09), .95, 1.15, .015, .75), ('', pick('ie'), 'i', J(.2), 1.35, 1.85, 0, 1)]
    elif kind == 'taunt':   # cheeky "nya-nya-nyee!"
        a = [(pick('nyb'), pick('ai'), 'a', J(.13), 1.0, 1.25, .025, .8), (pick('nyb'), 'a', pick('ae'), J(.13), 1.25, 1.0, .03, .8), (pick('wyb'), pick('ae'), 'i', J(.26), 1.1, 1.6, 0, 1)]
    elif kind == 'giggle':  # throw warning: a clear, rising "hee-hee-hee-hee-HEE", the most distinct call of all
        p = r.uniform(1.12, 1.2); a = [('h', 'i', pick('ie'), J(.075), p * (1 + .07 * k), p * (.96 + .07 * k), .035, .75 + .06 * k) for k in range(4)] + [('h', 'i', 'i', J(.17), p * 1.32, p * 1.5, 0, 1)]
    elif kind == 'flank':   # sneaky snicker, low and breathy
        a = [('h', 'e', 'e', J(.07), .95 - .05 * k, .88 - .05 * k, .04, .6 + .07 * k) for k in range(4)] + [('n', 'u', 'u', J(.16), .7, .85, 0, .7)]
    elif kind == 'cover':   # scurry: a tumble of tiny syllables
        a = [(pick('bnw'), pick('uai'), pick('ua'), J(.06), 1.15 + .1 * (k % 2), 1.05 + .1 * (k % 2), .018, .65 + .05 * k) for k in range(6)]
    elif kind == 'reload':  # scooping goo, slurpy muttering
        a = [(pick('bmw'), pick('ou'), pick('oua'), J(.1), J(.8), J(.95), .02, .7) for _ in range(3)] + [('w', 'u', 'o', J(.24), .65, 1.2, 0, .85)]
    elif kind == 'hurt':    # silly yelp: "yow-ee!"
        a = [(pick('yw'), 'a', 'o', J(.11), 1.6, 1.25, .01, 1), ('', 'i', 'i', J(.09), 1.3, 1.5, 0, .8)] if i % 2 else [(pick('bw'), 'o', 'i', J(.18), 1.2, 1.7, 0, 1)]
    elif kind == 'mandown': # gasp: a friend just changed colour. "hhh-OOoh?!"
        a = [('h', 'a', 'a', J(.1), 1.1, 1.35, .05, .6), ('w', 'u', 'o', J(.34), 1.0, 1.7, 0, 1)]
    elif kind == 'lost':    # puzzled hum: "hmmm? moo-wah?"
        a = [('m', 'm', 'u', J(.3), .9, 1.12, .1, .8), ('m', 'u', 'u', J(.12), 1.0, .95, .02, .8), ('w', 'a', 'a', J(.2), .95, 1.4, 0, .9)]
    elif kind == 'dizzy':   # round and round
        a = [('w', 'o', 'a', J(.26), 1.2, 1.25, 0, .9), ('w', 'a', 'o', J(.26), 1.2, 1.05, 0, .9), ('w', 'o', 'u', J(.3), 1.05, .8, 0, .8)]; wob = (.13, 6.5)
    elif kind == 'cheer':   # rescued! "wa-ha-heee!"
        a = [(pick('wy'), 'a', 'a', J(.12), 1.0, 1.25, .02, .85), (pick('hb'), 'a', 'a', J(.11), 1.25, 1.5, .02, .9), (pick('hwy'), pick('ie'), 'i', J(.36), 1.5, 2.0 if who else 1.75, 0, 1)]
    elif kind == 'hum':     # contented tune on the score's own notes
        up = 1.; o = (12, 0, -12)[who]; q = lambda m: float(HZ(m + o)) / WHO[who]['f']; a = [('m', 'm', 'u' if k == 3 else 'm', .34 if k == 3 else .2, q(m), q(m), .02, .8) for k, m in enumerate(((62, 66, 69, 66), (69, 66, 64, 62), (66, 69, 71, 69))[i % 3])]
    return say([(c, v, v2, d * slow, p * up, q * up, g * slow, l) for c, v, v2, d, p, q, g, l in a], who, r, wob)
KINDS = ('spot', 'taunt', 'giggle', 'flank', 'cover', 'reload', 'hurt', 'mandown', 'lost', 'dizzy', 'cheer', 'hum')
def dot(i):
    """Dot: one short robot syllable. A few soft partials through a snapping mouth filter; pitch steps to the scale"""
    r = rng('dot', i); d = (.075, .085, .1, .09)[i % 4]; n = N(d + .03); m = (74, 76, 78, 81, 71, 74, 78, 69, 76, 74, 81, 78)[i % 12]; f = HZ(m) * (1 + .02 * np.sign(np.sin(2 * np.pi * 31 * T(n)))) * (1 + (.10, -.08, .0, .18)[i % 4] * np.clip(T(n) / d, 0, 1)); v = V['oaeiua'[i % 6]]; ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum((sum(a / (1 + ((k * HZ(m) - q * 1.2) / 260) ** 2) for q, a in zip(v, (1, .6, .2))) + (.6 if k == 1 else 0)) / k ** .8 * np.sin(k * ph) for k in range(1, 7) if k * HZ(m) < 4500); e = np.clip(T(n) / .006, 0, 1) * np.clip((d - T(n)) / .02, 0, 1); return finish(soft(y * smoothing(e, .004), 4200), .01)
