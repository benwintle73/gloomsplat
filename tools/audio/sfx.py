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
def wetband(n, r, f, bw=260):
    """a resonance that moves: noise folded round the pitch curve f. The heart of every squelch"""
    w = lp(r.standard_normal(n), bw, 2); return w / (np.std(w) + 1e-9) * .35 * np.sin(2 * np.pi * np.cumsum(f * np.ones(n)) / SR)
def flutter(n, r, f0, f1, depth=.7): u = T(n) / (n / SR); w = lp(r.standard_normal(n), 60); return 1 - depth + depth * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * u) / SR + 2.5 * w / (np.std(w) + 1e-9) * .4))
def blast(i):
    """Big Squeeze: rubbery thump + cork pop + the plastic tank ringing + a squirt of paint leaving. A soft 2 ms attack and little above 5 kHz, so it is a pop and never a crack.
    Ten takes: pitch, order and wetness all move, and the tail is down before the next squeeze"""
    r = rng('blast2', i); n = N(.36); j = 2 ** (r.permutation(5)[i % 5] * .012 + r.uniform(-.05, .05)); t = T(n); late = r.uniform(.001, .007)
    thump = sat(tone(glide(n, 235 * j, 72 * j, r.uniform(.017, .024))) * env(n, .002, .058), 1.8) + .45 * sat(tone(glide(n, 400 * j, 150 * j, .018)) * env(n, .002, .034), 1.5)
    pop = bloop(n, 300 * j, r.uniform(600, 690) * j, .030, .024, .0018) + .55 * bloop(n, 520 * j, r.uniform(1050, 1250) * j, .022, .013, .0018, late)
    tank = modal(n, np.array([196, 318, 507, 760]) * j * r.uniform(.96, 1.04, 4), [.045, .034, .022, .013], [.7, .55, .35, .2], r, .001, .0022)
    squirt = wetband(n, r, 620 * j + r.uniform(700, 1100) * np.exp(-((t - .022) / .03) ** 2), 330) * env(n, .006, r.uniform(.034, .046), .005) * flutter(n, r, r.uniform(65, 95), 40)
    hiss = bp(noise(n, r), 900, 3400, 1) * env(n, .003, .02, .003); puff = lp(noise(n, r), 1100) * env(n, .002, .032)
    return finish(soft(sat(norm(thump * .85 + pop * 1.15 + tank * .5 + squirt * 2.6 + hiss * .9 + puff * .7 + droplets(n, 16, r, .02, .22, (480, 1900), decay=.05) * 1.1), 1.6), 5400), .07)
def bubble(i):
    """Bubble Cannon: air sucked in, one fat rubbery BLOOP, then a string of wobbling bubbles chasing it"""
    r = rng('bubble2', i); n = N(.78); j = r.uniform(.93, 1.08); t = T(n); y = sat(bloop(n, 105 * j, 310 * j, .13, .11, .006) * 1.2, 1.4) + .45 * bloop(n, 212 * j, 640 * j, .12, .07, .006) + sat(tone(glide(n, 175, 62, .03)) * env(n, .003, .08), 1.5) * .8 + lp(noise(n, r), 1000) * env(n, .004, .05) * .8
    y += modal(n, np.array([148, 243, 391]) * j, [.09, .06, .035], [.6, .4, .25], r, .002, .003) * .5 + wetband(n, r, glide(n, 420, 980, .06) * j, 240) * env(n, .012, .07, .01) * flutter(n, r, 34, 22) * 1.3
    for k in range(11): f = r.uniform(230, 760); a = .02 + k * .034 + r.uniform(0, .025); q = bloop(n, f, f * r.uniform(1.5, 2.3), r.uniform(.04, .09), r.uniform(.03, .06), .004, a); y += (q * (1 + .4 * np.sin(2 * np.pi * r.uniform(22, 38) * t))) * .7 * (1 - k * .06)
    return finish(soft(y + droplets(n, 16, r, .15, .65, (700, 2200), decay=.14) * .7, 5200), .1)
def bpop(i): r = rng('bpop2', i); n = N(.16); f = r.uniform(520, 1020); return finish(soft(bloop(n, f, f * r.uniform(1.6, 2.1), .028, .015, .0015) + .35 * bloop(n, f * .5, f * .8, .03, .02, .002) + bp(noise(n, r), 900, 3600, 1) * env(n, .0015, .006) * .6 + droplets(n, 6, r, .012, .12, (900, 2600), decay=.03) * .8, 5400), .04)

# ---- paint on things
def splat(kind, i):
    """slap, a wet sweep as the blob spreads, flaps that peel and fold, stretchy strings, then drips; the surface underneath rings a little"""
    r = rng('splat2', kind, i); n = N(.68); t = T(n); hard = {'mat': 1700, 'hollow': 2700, 'block': 2500, 'body': 2000}[kind]; big = r.uniform(.8, 1.25); fat = r.uniform(.85, 1.2)
    y = lp(noise(n, r), hard) * env(n, .002, .020 * fat) * 2.1 + sat(tone(glide(n, 205 / fat, 80 / fat, .02)) * env(n, .002, .05), 1.5) * .85 + .4 * tone(glide(n, 420 / fat, 190 / fat, .015)) * env(n, .002, .025)
    y += wetband(n, r, 360 + r.uniform(700, 1150) * np.exp(-t / r.uniform(.028, .05)), 300) * env(n, .003, .05 * fat, .004) * flutter(n, r, r.uniform(48, 75), 24) * 2.1                       # the spreading squelch
    at = .02
    for k in range(int(r.integers(3, 6))): at += r.uniform(.018, .042); f = r.uniform(420, 1100); y += wetband(n, r, f * (1 + r.choice([-.45, .6]) * np.clip((t - at) / .05, 0, 1)), 380) * env(n, .006, .017, at) * 1.7 * .74 ** k   # flaps
    for k in range(int(r.integers(1, 4))): f = r.uniform(260, 520); y += bloop(n, f, f * r.choice([.6, 1.8]), r.uniform(.05, .1), .035, .008, r.uniform(.05, .2)) * .42                                # strings letting go
    y += droplets(n, int(26 * big), r, .02, .55, (420, 2300), decay=.11) * .75
    if kind == 'hollow': b = r.uniform(158, 222); y += modal(n, [b, b * 1.62, b * 2.71, b * 4.1], [.11, .07, .045, .02], [.9, .6, .4, .2], r, .001, .002) * .6       # big plastic toy box
    if kind == 'block': b = r.uniform(370, 530); y += modal(n, [b, b * 2.6, b * 4.9], [.045, .022, .012], [1, .4, .2], r, .001, .0015) * .6                            # wooden block
    if kind == 'body': f = r.uniform(180, 240); y += (bloop(n, f, f * 2.1, .07, .06, .004, .008) + .5 * boing(f * 1.9, f * 1.2, n / SR, .16, r)) * .75                   # squashy tummy that jiggles
    return finish(soft(sat(norm(y), 1.3), 5000), .1)
# ---- the canister
def canpop(i):
    """twist, POP, and a fizzy sigh"""
    r = rng('canpop2', i); n = N(.52); j = r.uniform(.92, 1.09); t = T(n); y = bloop(n, 250 * j, 740 * j, .03, .034, .002, .03) * 1.4 + .5 * bloop(n, 130 * j, 300 * j, .04, .05, .003, .03) + modal(n, [420 * j, 910 * j, 1500 * j], [.04, .025, .015], [.5, .3, .15], r, .034, .001)
    for k in range(3): y += modal(n, [r.uniform(700, 900), 1700], [.008, .005], [.5, .2], r, k * .009, .001)
    return finish(soft(y + bp(noise(n, r), 500, 2600, 1) * env(n, .003, .014, .03) + bp(noise(n, r), 1200, 4200, 1) * env(n, .02, .1, .05) * .4 * flutter(n, r, 30, 18, .5) + droplets(n, 9, r, .09, .45, (600, 1700), decay=.1) * .6, 5200), .08)
def shake(i):
    """a hand shaking a full canister: thick slosh to and fro, the mixing ball knocking at each end, never quite in time"""
    r = rng('shake2', i); n = N(.78); y = np.zeros(n); t = T(n); j = r.uniform(.92, 1.08); at = .02
    for k in range(5):
        v = r.uniform(.75, 1) * (1, .82)[k % 2]; b = r.uniform(600, 780) * j; y += modal(n, [b, b * 1.7, b * 2.9, b * 4.3], [.024, .016, .009, .005], [1, .5, .25, .12 * v], r, at + r.uniform(0, .008), .0012) * v * .8 + modal(n, [215 * j, 345 * j], [.04, .025], [.5, .3], r, at, .002) * v
        up = k % 2; y += wetband(n, r, (380 + 520 * (np.clip((t - at) / .11, 0, 1) if up else 1 - np.clip((t - at) / .11, 0, 1))) * j, 300) * env(n, .035, .035, max(0, at - .015)) * 1.9 * v
        for q in range(4): f = r.uniform(260, 700); y += bloop(n, f, f * r.uniform(1.4, 1.9), .05, .025, .003, at + .02 + q * .02) * .36
        at += r.uniform(.118, .142)
    return finish(soft(y, 4800), .06)
def slam(i):
    """full canister home: squashy thunk, click of the collar, paint settling"""
    r = rng('slam2', i); n = N(.5); b = 330 * r.uniform(.93, 1.07); y = sat(tone(glide(n, 205, 78, .018)) * env(n, .0015, .07), 1.6) + modal(n, [b, b * 1.9, b * 3.3], [.035, .022, .012], [1, .8, .4], r, 0, .001) + 1.6 * lp(noise(n, r), 2400) * env(n, .0015, .013) + modal(n, [980, 1720], [.012, .008], [.5, .3], r, r.uniform(.045, .06), .001)
    return finish(soft(y + bloop(n, 400, 640, .05, .05, .004, .06) * .4 + wetband(n, r, glide(n, 700, 380, .08), 240) * env(n, .02, .07, .05) * .8 + droplets(n, 8, r, .08, .4, (450, 1300), decay=.09) * .5, 5000), .07)
def prime(i): r = rng('prime2', i); n = N(.36); j = r.uniform(.93, 1.07); g = r.uniform(.065, .085); y = modal(n, np.array([540, 1130, 1900]) * j, [.022, .014, .008], [1, .5, .2], r, 0, .001) + modal(n, np.array([720, 1480, 2300]) * j, [.024, .014, .008], [1, .5, .2], r, g, .001) + modal(n, [230 * j], [.04], [.6], r, g, .002); return finish(soft(y + bloop(n, 480 * j, 930 * j, .05, .035, .003, g + .01) * .6 + wetband(n, r, 900 * j, 300) * env(n, .015, .03, .02) * .6, 4800), .05)
def cell(i): r = rng('cell2', i); n = N(.34); f = 205 * (1.075 ** i); return finish(soft(bloop(n, f, f * 2.4, .07, .05, .004) + .4 * bloop(n, f * 2, f * 4.6, .06, .03, .004) + modal(n, [480, 990, 1650], [.022, .013, .007], [.6, .3, .15], r, .055, .001) + lp(noise(n, r), 1400) * env(n, .003, .016) * .6 + wetband(n, r, glide(n, f * 2, f * 4, .06), 220) * env(n, .015, .035, .02) * .9 + droplets(n, 6, r, .09, .28, (600, 1500), decay=.06) * .5, 4600), .06)
def pump(i): r = rng('pump2', i); n = N(.44); j = r.uniform(.92, 1.08); u = np.clip(T(n) / .2, 0, 1); return finish(soft(bp(noise(n, r), 300, 1700, 1) * np.sin(np.pi * u) ** 1.5 * .8 + wetband(n, r, (320 + 520 * u) * j, 260) * np.sin(np.pi * u) ** 1.5 * 1.2 + bloop(n, 170 * j, 350 * j, .16, .09, .03) * .8 + modal(n, np.array([410, 860, 1400]) * j, [.028, .016, .01], [.9, .4, .2], r, .2, .001) + droplets(n, 6, r, .22, .38, (500, 1300), decay=.05) * .5, 4400), .06)
def dry(i): r = rng('dry', i); n = N(.2); return finish(soft(bp(noise(n, r), 300, 1500, 1) * env(n, .006, .025) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 62 * T(n)))) + bloop(n, 340, 210, .08, .035, .003) * .9, 3200), .04)
def swap(i): r = rng('swap', i); n = N(.34); return finish(soft(bp(noise(n, r), 250, 1500, 1) * np.sin(np.pi * np.clip(T(n) / .22, 0, 1)) ** 2 + bloop(n, 260, (520, 610)[i], .09, .05, .006, .13) * .7, 3600), .05)
def ads(i): r = rng('ads', i); n = N(.16); a, b = ((300, 430), (430, 300))[i]; return finish(soft(bloop(n, a, b, .07, .03, .008) + bp(noise(n, r), 300, 1200, 1) * env(n, .012, .03), 2600), .04)
def grab(i): r = rng('grab', i); n = N(.2); return finish(soft(bp(noise(n, r), 220, 1400, 1) * env(n, .02, .035) * (.6 + .4 * np.sin(2 * np.pi * 34 * T(n))), 2600), .05)
def lowpaint(i): r = rng('lowp', i); n = N(.12); f = HZ(scale(5 + i)); return finish(soft(bloop(n, f * .8, f, .03, .025, .003), 3600), .03)

# ---- feedback. Hits climb the pentatonic scale while you keep landing them (audio.js picks the index)
def hit(i): r = rng('hit'); n = N(.16); m = scale(4 + i); return finish(soft(marimba(m, r, .05, n) + .35 * bloop(n, HZ(m) * .5, HZ(m) * .75, .03, .018, .002), 5200), .04)
def head(i): r = rng('head', i); n = N(.34); y = glock(scale(9 + i), r, .1, n) * .7; put(y, glock(scale(11 + i), r, .1, n), .045, .7); return finish(soft(y, 5200), .06)
def rescue(i):
    """gloom to glow: a squashed squeak that stretches like toffee, a fat rubbery POP with a burst of paint, then the toy band answers: a warm chord, bells dancing up and a happy little 'oo-wee!'"""
    r = rng('rescue2', i); n = N(1.75); y = np.zeros((n, 2)); m = N(.24); u = T(m) / .24; j = 2 ** ((0, 2, -1, 4, 1, 3, -2)[i % 7] / 12); wob = r.uniform(20, 28)
    f = 320 * j * (1 + r.uniform(.8, 1.1) * u ** 2.2) * (1 + .07 * np.sin(2 * np.pi * wob * T(m))); sq = sum(np.sin(k * 2 * np.pi * np.cumsum(f) / SR) * a / (1 + ((k * f - (700 + 1300 * u)) / 700) ** 2) for k, a in enumerate((1.6, 1.2, 1.2, 1, .8, .6), 1)) * gate(m, .03, .04) * (.5 + .5 * u); put(y, lp(sq, 3000), 0, .42); put(y, wetband(m, r, 500 + 900 * u, 300) * gate(m, .06, .03) * u, 0, .9)
    p = N(.3); put(y, bloop(p, 235 * j, 780 * j, .05, .05, .002), .225, .95); put(y, .5 * bloop(p, 470 * j, 1500 * j, .04, .022, .002), .228, .8); put(y, sat(tone(glide(p, 200, 72, .025)) * env(p, .002, .075), 1.5), .225, .85); put(y, lp(noise(p, r), 2200) * env(p, .002, .032), .225, .9); put(y, wetband(p, r, glide(p, 1300, 420, .05), 320) * env(p, .004, .05), .23, 1.1)
    for c in (-.7, .7): put(y, pan(droplets(N(.6), 14, r, 0, .5, (600, 2200), decay=.12), c), .25, .55)
    root = (62, 66, 69, 62, 64, 66, 69)[i % 7]; ch = {62: (50, 62, 66, 69), 66: (47, 62, 66, 71), 69: (50, 62, 69, 74), 64: (45, 64, 69, 73)}[root]
    for k, q in enumerate(ch): put(y, pan(marimba(q, r, .34, N(1.5)) + .3 * pluck(q + 12, r, .3, N(1.5)), (-.4, -.1, .15, .4)[k]), .245 + k * .014, .34)
    y += sparkle(n, r, .30, .72, (5, 7, 6, 8, 5, 9, 4)[i % 7], (13, 14, 12, 15, 15, 13, 14)[i % 7], (9, 7, 10, 8, 11, 7, 9)[i % 7], .3, .24)
    for at, a, d in (((.64, 0, .12), (.78, 5, .2)), ((.62, 5, .1), (.74, 0, .1), (.86, 7, .18)), ((.66, 2, .26),))[i % 3]:                                                                       # 'oo-wee!'
        m = N(d + .05); f = HZ(78 + (i % 2) * 3 + a) * (.9 + .16 * np.sin(np.pi * np.clip(T(m) / d, 0, 1)) ** .8) * (1 + .012 * np.sin(2 * np.pi * 7 * T(m))); put(y, (tone(f) + .22 * tone(f * 2) + bp(noise(m, r), 900, 2600, 1) * .12) * gate(m, .018, .06), at, .2)
    return finish(soft(y + conv(y, space('hall')) * .10, 6200), .35)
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
def goo_splat(i):
    """thicker and lower than paint: a dull slap, a long gloopy slide, fat bubbles"""
    r = rng('gs2', i); n = N(.72); t = T(n); y = lp(noise(n, r), 1000) * env(n, .003, .035) * 1.9 + tone(glide(n, 155, 68, .03)) * env(n, .003, .07) + droplets(n, 13, r, .04, .5, (280, 1000), (.01, .025), .12) * 1.3 + bp(noise(n, r), 350, 1300, 1) * env(n, .003, .03) * 1.3 + bloop(n, r.uniform(380, 460), 185, .16, .08, .02, .05) * .6
    return finish(soft(y + wetband(n, r, 260 + r.uniform(450, 700) * np.exp(-t / .07), 220) * env(n, .006, .09, .01) * flutter(n, r, 30, 14) * 1.7, 2900), .1)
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
