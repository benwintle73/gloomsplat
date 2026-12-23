"""One-shot effects: blasters, splats, canister, feedback, goo, movement, interface, factory extras.
Musical effects are tuned to D major pentatonic, the key of the score, so play never clashes with the music."""
from dsp import *
PENTA = [62, 64, 66, 69, 71]                                                  # D E F# A B
def scale(i): return PENTA[i % 5] + 12 * (i // 5)

# ---- instruments shared with the score
def marimba(m, r, tau=.22, n=None): f = HZ(m); n = n or N(tau * 5); return modal(n, [f, f * 3.93, f * 9.1], [tau, tau * .28, tau * .1], [1, .22, .05], r, 0, .0016)
def glock(m, r, tau=.9, n=None): f = HZ(m); n = n or N(tau * 4.5); return modal(n, [f, f * 1.003, f * 2.75, f * 5.4], [tau, tau * .8, tau * .3, tau * .08], [.7, .35, .3, .12], r, 0, .0006)
def pluck(m, r, tau=.5, n=None, bright=1.5, pos=.23):
    """nylon string, additive: each harmonic decays faster than the last"""
    f = float(HZ(m)); n = n or N(min(2.5, tau * 5)); t = T(n); y = np.zeros(n)
    for h in range(1, 15):
        if f * h > 7000: break
        y += np.sin(np.pi * h * pos) / h ** bright * np.exp(-t / (tau / (1 + .28 * (h - 1)))) * np.sin(2 * np.pi * f * h * (1 + 2e-5 * h * h) * t)
    return y * env(n, .0025, 99) * 1.3
def sparkle(n, r, t0, t1, lo, hi, count, amp=.3, tau=.22):
    """run of tiny bells on the pentatonic scale"""
    y = np.zeros((n, 2))
    for k in range(count): u = k / max(1, count - 1); put(y, pan(glock(scale(int(round(lo + (hi - lo) * u)) + int(r.integers(0, 2))), r, tau), r.uniform(-.6, .6)), t0 + (t1 - t0) * u + r.uniform(0, .012), amp * r.uniform(.6, 1))
    return y
def boing(f0, f1, sec, wob, r):
    """rubber spring: pitch jumps then wobbles as it settles"""
    n = N(sec); t = T(n); f = f0 + (f1 - f0) * (1 - np.exp(-t / .035)); f = f * (1 + wob * np.sin(2 * np.pi * 21 * t) * np.exp(-t / (sec * .3))); return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(n, .004, sec * .22)

# ---- the two blasters
def blast(i):
    """Big Squeeze: low thump + cork pop + squelch. A soft 2 ms attack and nothing much above 5 kHz, so it is a pop and never a crack"""
    r = rng('blast', i); n = N(.3); j = r.uniform(.94, 1.06); t = T(n)
    thump = sat(tone(glide(n, 230 * j, 68 * j, .02)) * env(n, .002, .055), 1.6)
    pop = bloop(n, 300 * j, 640 * j, .030, .022, .0018) + .5 * bloop(n, 520 * j, 1150 * j, .022, .012, .0018)
    wob = .5 + .5 * np.sin(2 * np.pi * (85 - 130 * t) * t + r.uniform(0, 6)); sq = bp(noise(n, r), 420, 2100, 1) * env(n, .004, .038, .006) * wob
    puff = lp(noise(n, r), 1100) * env(n, .002, .03)
    return finish(soft(sat(norm(thump * .9 + pop * 1.25 + sq * 3 + puff * .7 + droplets(n, 11, r, .02, .16, (480, 1500), decay=.045)), 1.5), 5200), .05)
def bubble(i):
    """Bubble Cannon: one big bloop with a cluster of smaller ones chasing it"""
    r = rng('bubble', i); n = N(.62); y = sat(bloop(n, 105, 300, .13, .1, .006) * 1.2, 1.3) + sat(tone(glide(n, 170, 62, .03)) * env(n, .003, .07), 1.4) * .8 + lp(noise(n, r), 900) * env(n, .004, .05) * .8
    for k in range(9): f = r.uniform(230, 700); y += bloop(n, f, f * r.uniform(1.6, 2.3), r.uniform(.04, .09), r.uniform(.03, .06), .004, .02 + k * .03 + r.uniform(0, .02)) * .75 * (1 - k * .06)
    return finish(soft(y + droplets(n, 10, r, .15, .5, (700, 1900), decay=.12) * .6, 5000), .08)
def bpop(i): r = rng('bpop', i); n = N(.12); f = r.uniform(560, 980); return finish(soft(bloop(n, f, f * 1.9, .028, .014, .0015) + bp(noise(n, r), 900, 3200, 1) * env(n, .0015, .005) * .5, 5000), .03)

# ---- paint on things
def splat(kind, i):
    """slap, then flaps of paint, then drips; the surface underneath rings a little"""
    r = rng('splat', kind, i); n = N(.5); hard = {'mat': 1500, 'hollow': 2600, 'block': 2300, 'body': 1900}[kind]
    y = lp(noise(n, r), hard) * env(n, .002, .024) * 2.2 + tone(glide(n, 190, 82, .02)) * env(n, .002, .04) * .8
    for k in range(3): y += bp(noise(n, r), 300, hard, 1) * env(n, .005, .016, .022 + k * r.uniform(.018, .03)) * 1.1 * .6 ** k
    y += droplets(n, 16, r, .03, .38, (420, 1700), decay=.09) * .55
    if kind == 'hollow': b = r.uniform(165, 215); y += modal(n, [b, b * 1.62, b * 2.71, b * 4.1], [.09, .06, .04, .02], [.9, .6, .4, .2], r, .001, .002) * .55      # big plastic toy box
    if kind == 'block': b = r.uniform(380, 520); y += modal(n, [b, b * 2.6, b * 4.9], [.04, .02, .012], [1, .4, .2], r, .001, .0015) * .6                              # wooden block
    if kind == 'body': y += bloop(n, 210, 420, .07, .05, .004, .01) * .8                                                                                                  # squashy tummy
    return finish(soft(y, 4800), .06)
# ---- the canister
def canpop(i): r = rng('canpop', i); n = N(.42); return finish(soft(bloop(n, 260, 720, .03, .03, .002) * 1.3 + bp(noise(n, r), 500, 2600, 1) * env(n, .003, .012) * .9 + bp(noise(n, r), 1200, 4200, 1) * env(n, .02, .09, .03) * .35 + modal(n, [420, 910, 1500], [.04, .025, .015], [.5, .3, .15], r, .004, .001), 5200), .06)
def shake(i):
    """quick strokes: liquid slosh with the mixing ball knocking at each end"""
    r = rng('shake', i); n = N(.74); y = np.zeros(n)
    for k in range(5):
        at = .02 + k * .13; b = r.uniform(620, 760); y += modal(n, [b, b * 1.7, b * 2.9], [.022, .015, .009], [1, .5, .25], r, at + r.uniform(0, .01), .0012) * (1, .8)[k % 2] * .8; y += bp(noise(n, r), 260, 1300, 1) * env(n, .03, .035, max(0, at - .01)) * 1.4
        for q in range(3): f = r.uniform(280, 620); y += bloop(n, f, f * 1.7, .05, .025, .003, at + .02 + q * .025) * .4
    return finish(soft(y, 4600), .05)
def slam(i): r = rng('slam', i); n = N(.4); b = 330 * r.uniform(.96, 1.04); return finish(soft(tone(glide(n, 200, 80, .018)) * env(n, .0015, .06) + modal(n, [b, b * 1.9, b * 3.3], [.03, .02, .012], [1, .8, .4], r, 0, .001) + 1.6 * lp(noise(n, r), 2400) * env(n, .0015, .012) + bloop(n, 420, 640, .05, .05, .004, .045) * .35, 5000), .05)
def prime(i): r = rng('prime', i); n = N(.3); y = modal(n, [540, 1130, 1900], [.02, .014, .008], [1, .5, .2], r, 0, .001) + modal(n, [720, 1480, 2300], [.022, .014, .008], [1, .5, .2], r, .075, .001); return finish(soft(y + bloop(n, 500, 900, .05, .03, .003, .085) * .5, 4600), .04)
def cell(i): r = rng('cell', i); n = N(.26); f = 210 * (1.06 ** i); return finish(soft(bloop(n, f, f * 2.4, .07, .045, .004) + modal(n, [480, 990], [.02, .012], [.5, .25], r, .055, .001) + lp(noise(n, r), 1400) * env(n, .003, .016) * .6, 4200), .04)
def pump(i): r = rng('pump', i); n = N(.36); u = np.clip(T(n) / .2, 0, 1); return finish(soft(bp(noise(n, r), 300, 1500, 1) * np.sin(np.pi * u) ** 1.5 * .9 + bloop(n, 170, 340, .16, .09, .03) * .7 + modal(n, [410, 860, 1400], [.025, .015, .01], [.9, .4, .2], r, .2, .001), 4200), .05)
def dry(i): r = rng('dry', i); n = N(.2); return finish(soft(bp(noise(n, r), 300, 1500, 1) * env(n, .006, .025) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 62 * T(n)))) + bloop(n, 340, 210, .08, .035, .003) * .9, 3200), .04)
def swap(i): r = rng('swap', i); n = N(.34); return finish(soft(bp(noise(n, r), 250, 1500, 1) * np.sin(np.pi * np.clip(T(n) / .22, 0, 1)) ** 2 + bloop(n, 260, (520, 610)[i], .09, .05, .006, .13) * .7, 3600), .05)
def ads(i): r = rng('ads', i); n = N(.16); a, b = ((300, 430), (430, 300))[i]; return finish(soft(bloop(n, a, b, .07, .03, .008) + bp(noise(n, r), 300, 1200, 1) * env(n, .012, .03), 2600), .04)
def grab(i): r = rng('grab', i); n = N(.2); return finish(soft(bp(noise(n, r), 220, 1400, 1) * env(n, .02, .035) * (.6 + .4 * np.sin(2 * np.pi * 34 * T(n))), 2600), .05)
def lowpaint(i): r = rng('lowp', i); n = N(.12); f = HZ(scale(5 + i)); return finish(soft(bloop(n, f * .8, f, .03, .025, .003), 3600), .03)

# ---- feedback. Hits climb the pentatonic scale while you keep landing them (audio.js picks the index)
def hit(i): r = rng('hit'); n = N(.16); m = scale(4 + i); return finish(soft(marimba(m, r, .05, n) + .35 * bloop(n, HZ(m) * .5, HZ(m) * .75, .03, .018, .002), 5200), .04)
def head(i): r = rng('head', i); n = N(.34); y = glock(scale(9 + i), r, .1, n) * .7; put(y, glock(scale(11 + i), r, .1, n), .045, .7); return finish(soft(y, 5200), .06)
def rescue(i):
    """gloom to glow: squashed squeak, a rubbery stretch, POP, then a run of bells and a happy two-note chirp"""
    r = rng('rescue', i); n = N(1.55); y = np.zeros((n, 2)); m = N(.24); u = T(m) / .24; j = 2 ** (i / 12 * .8)
    f = 330 * j * (1 + .9 * u ** 2.2) * (1 + .07 * np.sin(2 * np.pi * 24 * T(m))); sq = sum(np.sin(k * 2 * np.pi * np.cumsum(f) / SR) * a for k, a in ((1, 1), (2, .35), (3, .18))) * gate(m, .03, .04) * (.5 + .5 * u); put(y, lp(sq, 2600), 0, .42)
    put(y, bloop(N(.2), 240 * j, 760 * j, .05, .045, .002), .225, .95); put(y, tone(glide(N(.25), 190, 74, .025)) * env(N(.25), .002, .06), .225, .8); put(y, lp(noise(N(.2), r), 1800) * env(N(.2), .002, .03), .225, .9)
    y += sparkle(n, r, .27, .72, 5 + i, 13 + i, 9, .34, .2)
    for at, a in ((.66, 0), (.80, 5)): m = N(.13); f = HZ(81 + (i % 2) * 2 + a) * (1 + .15 * np.sin(np.pi * np.clip(T(m) / .12, 0, 1)) ** 1.2); put(y, tone(f) * gate(m, .012, .05), at, .22)
    return finish(soft(y, 6000), .3)
def flood(i=0):
    """a zone blooms: airy rush, harp run up four octaves, warm major-ninth swell, long bell shimmer"""
    r = rng('flood', i); n = N(5.6); t = T(n); y = np.zeros((n, 2)); rush = np.exp(-((t - .85) / .42) ** 2)
    for c in (0, 1): w = noise(n, r); y[:, c] += (bp(w, 250, 900, 1) * rush + bp(w, 800, 2400, 1) * np.exp(-((t - 1.0) / .3) ** 2) * .4) * .7
    for k in range(20): put(y, pan(pluck(scale(k - 3), r, .7), -.7 + 1.4 * k / 19), .12 + .9 * (k / 19) ** .85, .30)
    e = np.clip((t - .25) / .85, 0, 1) ** 2 * np.exp(-np.maximum(0, t - 1.15) / 1.25)
    for m, g in ((38, .8), (50, .8), (57, .5), (62, .5), (66, .45), (69, .35), (76, .25), (81, .12)):
        for d in (-1, 1): ph = r.uniform(0, 6); y += pan(sum(np.sin(2 * np.pi * HZ(m) * (1 + d * .0016) * h * t + ph) / h ** 1.7 for h in (1, 2, 3)) * e, d * .5) * g * .16
    put(y, tone(glide(N(.9), 130, 52, .06)) * env(N(.9), .006, .25), 1.02, .8); y += sparkle(n, r, 1.05, 2.9, 14, 8, 16, .22, .5) + sparkle(n, r, 1.2, 2.2, 7, 16, 9, .16, .4)
    return finish(soft(clip(norm(y + conv(y, space('hall')) * .28, 1.15)), 6500), 1.2)

# ---- goo (what the Glooms throw)
def windup(i):
    """goo being squeezed up for a throw: a gurgle that climbs and tightens for one second (audio.js stretches it to the real wind-up)"""
    r = rng('windup', i); n = N(1.); t = T(n); u = t; j = r.uniform(.93, 1.07); f = 125 * j * (1 + 1.5 * u ** 1.6); w = .5 + .5 * np.sin(2 * np.pi * np.cumsum(9 + 15 * u) / SR)
    y = sat(tone(f) * (.45 + .55 * w) + .35 * tone(2 * f) * w, 1.4) * (.35 + .65 * u) + bp(noise(n, r), 250, 1100, 1) * w * (.3 + .7 * u) * .7
    for k in range(9): fr = r.uniform(240, 380) * (1 + k * .11); y += bloop(n, fr, fr * 1.8, .06, .03, .004, .06 + k * .1) * .4
    return finish(soft(y * gate(n, .06, .05), 3000), .04)
def goo_launch(i): r = rng('gl', i); n = N(.4); j = r.uniform(.9, 1.1); return finish(soft(sat(bloop(n, 120 * j, 340 * j, .11, .07, .008) * 1.3, 1.5) + bp(noise(n, r), 250, 1100, 1) * env(n, .02, .05) * (.5 + .5 * np.sin(2 * np.pi * 38 * T(n))) * 2.4 + bloop(n, 300 * j, 700 * j, .07, .04, .003, .06) * 1.1, 3200), .06)
def goo_whoosh(i): r = rng('gw', i); n = N(.42); t = T(n); e = np.exp(-((t - .16) / .07) ** 2); f = 420 * (1 - .35 * np.clip((t - .08) / .2, 0, 1)); return finish(soft(bp(noise(n, r), 260, 1300, 1) * e * 1.6 + tone(f * (1 + .06 * np.sin(2 * np.pi * 19 * t))) * e * .55, 3000), .08)
def goo_splat(i): r = rng('gs', i); n = N(.55); y = lp(noise(n, r), 1000) * env(n, .003, .035) * 2 + tone(glide(n, 150, 70, .03)) * env(n, .003, .06) + droplets(n, 10, r, .04, .4, (300, 1000), (.01, .025), .1) * 1.3 + bp(noise(n, r), 350, 1300, 1) * env(n, .003, .03) * 1.6 + bloop(n, 420, 190, .16, .07, .02, .05) * .6; return finish(soft(y, 2800), .08)
# ---- Glows (rescued friends)
def glow_land(i): r = rng('gland', i); y = np.zeros(N(.6)); put(y, boing(230 + 20 * i, 420 + 30 * i, .45, .12, r), 0, .6); put(y, lp(noise(N(.1), r), 800) * env(N(.1), .003, .02), 0, 1.); put(y, glock(scale(10 + i), r, .12), .07, .3); return finish(soft(y, 4200), .1)
def glow_hop(i): r = rng('ghop', i); return finish(soft(boing(250 + 25 * i, 470 + 35 * i, .22, .06, r), 2600), .05)
def glow_bye(i):
    """a friend pops away: pop, confetti patter, three falling bells"""
    r = rng('gbye', i); n = N(1.2); y = np.zeros((n, 2)); put(y, bloop(N(.2), 280, 900, .04, .04, .002), 0, 1.); put(y, lp(noise(N(.2), r), 2000) * env(N(.2), .002, .03), 0, 1.)
    for k in range(26): at = .03 + r.exponential(.18); put(y, pan(bp(noise(N(.03), r), 1100, 3000, 1) * env(N(.03), .002, .005), r.uniform(-.8, .8)), min(1.1, at), .5 * r.uniform(.3, 1))
    return finish(soft(y + sparkle(n, r, .06, .3, 12 + i, 9 + i, 4, .35, .2), 5000), .3)
# ---- Pip
def splatted(i): r = rng('ouch', i); n = N(.6); t = T(n); y = goo_splat(20 + i); y = np.pad(y, (0, max(0, n - len(y))))[:n]; w = 1 + .16 * np.sin(2 * np.pi * 11 * t) * np.exp(-t / .2); return finish(soft(y + tone(glide(n, 480, 270, .12) * w) * env(n, .006, .12, .03) * .55, 3000), .1)
def lowglow(i=0): r = rng('low'); n = N(.4); y = marimba(57, r, .12, n); put(y, marimba(54, r, .12, n), .13, .8); return finish(soft(y, 1800), .1)
def step(kind, i):
    r = rng('step', kind, i); n = N(.2); lo, top = {'mat': (95, 750), 'hollow': (150, 1300), 'block': (180, 1500)}[kind]; j = r.uniform(.9, 1.1)
    y = tone(glide(n, lo * 1.8 * j, lo * j, .015)) * env(n, .004, .022) * .55 + bp(noise(n, r), 220, top * 1.5, 1) * env(n, .005, .018) * 2 + bp(noise(n, r), 200, top, 1) * env(n, .006, .014, .05 * j) * .5
    if kind != 'mat': b = {'hollow': 240, 'block': 460}[kind] * j; y += modal(n, [b, b * 2.1], [.035, .015], [.5, .2], r, .001, .002)
    return finish(soft(y, 2200), .04)
def jump(i): r = rng('jump', i); return finish(soft(boing(170 + 12 * i, 360 + 25 * i, .38, .09, r), 2400), .08)
def land(i): r = rng('land', i); y = boing(260 + 14 * i, 125, .34, .13, r) * .6; n = len(y); return finish(soft(y * 1.5 + tone(glide(n, 170, 70, .02)) * env(n, .003, .05) * .7 + bp(noise(n, r), 250, 1200, 1) * env(n, .003, .03) * 1.8, 2400), .08)
def slimed(i=0):
    """out of energy: slide whistle down, one fat blorp, three bubbles. Silly, never sad"""
    r = rng('slimed'); n = N(2.1); y = np.zeros((n, 2)); m = N(.85); u = T(m) / .85; f = 880 * (.24 ** u) * (1 + .03 * np.sin(2 * np.pi * 7 * T(m))); put(y, (tone(f) + .15 * tone(2 * f)) * gate(m, .03, .08), 0, .55); put(y, splat('body', 40), .84, .9); put(y, goo_splat(40), .84, .9)
    for at, a, b in ((1.12, 160, 330), (1.4, 220, 470), (1.6, 300, 620)): put(y, pan(bloop(N(.3), a, b, .1, .06, .005), r.uniform(-.4, .4)), at, .5)
    return finish(soft(y, 4000), .2)
def respawn(i=0):
    r = rng('respawn'); n = N(1.8); y = sparkle(n, r, .05, .55, 0, 10, 10, .4, .35); put(y, bloop(N(.4), 180, 520, .16, .12, .01), 0, .6)
    for m in (62, 66, 69, 74): put(y, marimba(m, r, .35), .62, .4)
    return finish(soft(y + conv(y, space('yard')) * .2, 5500), .5)

# ---- interface
def ui(k):
    r = rng('ui', k); y = np.zeros((N(1.3 if k in ('objective', 'checkpoint') else .4), 2)); seq = {'hover': ((0, 74, .5),), 'click': ((0, 69, 1), (.055, 76, .8)), 'objective': ((0, 69, .8), (.11, 74, .9), (.22, 78, 1)), 'checkpoint': ((0, 74, .7), (.09, 78, .8), (.18, 81, .9), (.27, 86, 1)), 'use': ((0, 57, 1), (.08, 62, 1), (.16, 69, 1))}[k]
    for at, m, g in seq: put(y, marimba(m, r, .06 if k == 'hover' else .14), at, g); put(y, glock(m + 12, r, .25), at, g * (0 if k == 'hover' else .14))
    return finish(soft(y, 5000), .1)
# ---- the factory, one-shots
def toot(i):
    """toy train a long way off: two soft wooden-whistle chords"""
    r = rng('toot', i); n = N(2.4); y = np.zeros((n, 2)); ch = ((69, 74, 78), (71, 74, 78))[i % 2]
    for at, d in ((0, .22), (.32, .62)): m = N(d); e = gate(m, .04, .1); x = sum(tone(HZ(k) * (1 - .02 * np.exp(-T(m) / .03))) + .12 * tone(HZ(k) * 2 * np.ones(m)) for k in ch) * e + bp(noise(m, r), 700, 1800, 1) * e * .5; put(y, x, at, .3)
    return finish(soft(y * .3 + conv(y, space('hall')) * .8, 1900), .6)
def chime(i):
    r = rng('chime', i); n = N(4.2); y = np.zeros((n, 2))
    for k in range(int(r.integers(4, 8))): put(y, pan(glock(scale(int(r.integers(5, 12))), r, r.uniform(.8, 1.3)), r.uniform(-.7, .7)), .02 + k * r.uniform(.11, .3), r.uniform(.25, .6))
    return finish(soft(y + conv(y, space('yard')) * .3, 4500), 1.)
def bird(i):
    """small round chirps, kept under 4 kHz"""
    r = rng('bird', i); n = N(1.3); y = np.zeros(n); f0 = r.uniform(1600, 2300); at = .02; kind = i % 4
    for k in range((3, 5, 2, 4)[kind]):
        d = (.10, .055, .2, .08)[kind] * r.uniform(.9, 1.1); m = N(d); u = T(m) / d; f = f0 * ((1 + .28 * np.sin(np.pi * u)), (1.25 - .3 * u), (1 + .07 * np.sin(2 * np.pi * 14 * T(m)) + .12 * u), (.9 + .3 * u))[kind] * (1 - .03 * k); put(y, tone(f) * gate(m, d * .3, d * .5), at, r.uniform(.7, 1)); at += d + r.uniform(.03, .09)
    y = st(y) * .5 + conv(y, space('yard')) * .5; return finish(soft(y, 4000), .3)
def toy(i):
    """something bouncy somewhere in the factory"""
    r = rng('toy', i); y = np.zeros((N(1.6), 2)); put(y, (boing(200, 420, .5, .12, r), boing(330, 180, .5, .15, r), marimba(62, r, .15), bloop(N(.4), 200, 520, .12, .08, .01))[i % 4], 0)
    if i % 4 == 2: put(y, marimba(69, r, .15), .14); put(y, marimba(66, r, .15), .28)
    return finish(soft(y * .4 + conv(y, space('hall')) * .6, 2600), .5)
def clunk(i=0): r = rng('clunk'); n = N(1.8); y = st(tone(glide(n, 140, 58, .03)) * env(n, .003, .16) + lp(noise(n, r), 900) * env(n, .003, .05) + modal(n, [196, 330, 510], [.2, .12, .07], [.5, .35, .2], r, 0, .003)); return finish(soft(y + conv(y, space('yard')) * .3 + sparkle(n, r, .12, .5, 3, 12, 8, .3, .35), 5000), .4)
