"""Level 2, Candy Kingdom: 'Sugar Waltz' and everything only this level needs. Same toy band, new tune, G major, 3/4 at 156 a minute with swung eighths; A (16 bars) B (16) A' (16) = 55.2 s.
The giant Gloom gets its own 4/4 gallop on the same beat: tuba and drum, then xylophone and snare, then trumpets, one layer per phase. G major shares its notes with the pentatonic effects of level 1.
usage: python candy.py [sheet ...] -> assets/audio/candy"""
import sys, os, json
import sfx, voice, build
from ambience import *; from voice import say
BT = 18400; BR = 3 * BT; NB = 48; LL = NB * BR; B4 = 4 * BT; LB = 16 * B4
def warp(q): i = int(q + 1e-6); f = q - i; return i + (f * 1.24 if f < .5 else .62 + (f - .5) * .76)                      # the lilt: off-beats sit late
def on(b, q, r=None, ms=5, lag=0, bar=BR): return int(b * bar + warp(q) * BT) + (0 if r is None else int((np.clip(r.normal(), -2, 2) * ms + lag) * SR / 1000))
CH = {'G': (43, (59, 62, 67)), 'D/F': (42, (57, 62, 66)), 'Em': (40, (59, 64, 67)), 'C': (48, (60, 64, 67)), 'Am': (45, (60, 64, 69)), 'D7': (38, (57, 60, 66)), 'G7': (43, (59, 62, 65)), 'A7': (45, (57, 61, 67)), 'Bm': (47, (59, 62, 66)), 'G/D': (38, (59, 62, 67)), 'B7': (47, (57, 63, 66)), 'E7': (40, (56, 62, 64))}
A1 = ['G', 'G', 'Em', 'Em', 'C', 'D7', 'G', 'D7', 'G', 'G7', 'C', 'A7', 'G/D', 'D7', 'G', 'D7']; B1 = ['C', 'C', 'G', 'G', 'A7', 'A7', 'D/F', 'D7', 'C', 'C', 'Bm', 'Em', 'Am', 'Am', 'D7', 'D7']; A2 = A1[:14] + ['G', 'G']
SONG = A1 + B1 + A2; part = lambda b: 'ABC'[b // 16]
TUNE = {0: ((0, 79, 1), (1, 83, .5), (1.5, 81, .5), (2, 79, 1)), 1: ((0, 86, 2), (2, 83, 1)), 2: ((0, 88, 1), (1, 86, .5), (1.5, 83, .5), (2, 79, 1)), 3: ((0, 83, 1.5),), 4: ((0, 84, 1), (1, 88, 1), (2, 84, 1)), 5: ((0, 81, 1), (1, 86, 1), (2, 81, 1)), 6: ((0, 83, .5), (.5, 84, .5), (1, 83, .5), (1.5, 81, .5), (2, 79, 1)), 7: ((0, 81, 1),),
        8: ((0, 79, 1), (1, 83, .5), (1.5, 81, .5), (2, 79, 1)), 9: ((0, 86, 1), (1, 89, 1), (2, 86, 1)), 10: ((0, 88, 1.5), (1.5, 86, .5), (2, 84, 1)), 11: ((0, 85, 1), (1, 88, 1), (2, 91, 1)), 12: ((0, 91, 1), (1, 86, .5), (1.5, 83, .5), (2, 79, 1)), 13: ((0, 84, .5), (.5, 83, .5), (1, 81, 1), (2, 78, 1)), 14: ((0, 79, 1),)}
SWEET = {16: ((0, 88, 3),), 17: ((0, 91, 2), (2, 88, 1)), 18: ((0, 86, 3),), 19: ((0, 83, 2), (2, 86, 1)), 20: ((0, 85, 2), (2, 88, 1)), 21: ((0, 91, 2), (2, 88, 1)), 22: ((0, 90, 3),), 23: ((0, 86, 2), (2, 84, 1)), 24: ((0, 84, 1), (1, 88, 1), (2, 91, 1)), 25: ((0, 88, 3),), 26: ((0, 86, 1), (1, 90, 1), (2, 86, 1)), 27: ((0, 83, 3),), 28: ((0, 84, 2), (2, 81, 1)), 29: ((0, 88, 2), (2, 84, 1)), 30: ((0, 81, 1), (1, 84, 1), (2, 86, 1)), 31: ((0, 90, 2.5),)}
AGAIN = {**{b + 32: v for b, v in TUNE.items()}, 33: ((0, 86, 1), (1, 88, .5), (1.5, 86, .5), (2, 83, 1)), 45: ((0, 84, .5), (.5, 86, .5), (1, 88, .5), (1.5, 86, .5), (2, 90, 1)), 46: ((0, 91, 1), (1, 86, 1), (2, 83, 1)), 47: ((0, 79, 1), (2, 91, .5))}
REPLY = {1: ((2, 67, .5), (2.5, 69, .5)), 2: ((0, 71, .8),), 3: ((1.5, 71, .5), (2, 74, .5), (2.5, 76, .5)), 4: ((0, 79, .8),), 7: ((1, 69, .5), (1.5, 72, .5), (2, 74, .5), (2.5, 78, .5)), 8: ((0, 74, .8),), 11: ((0, 69, 1), (1, 73, 1), (2, 76, 1)), 12: ((0, 74, 1),), 14: ((1, 71, .5), (1.5, 74, .5), (2, 79, 1)), 15: ((0, 78, .5), (.5, 76, .5), (1, 74, 1), (2, 72, .9)),
         16: ((0, 72, 3),), 17: ((0, 76, 2), (2, 72, 1)), 18: ((0, 74, 3),), 19: ((1, 71, .5), (1.5, 74, .5), (2, 71, 1)), 20: ((0, 73, 3),), 21: ((0, 76, 3),), 22: ((1, 69, .5), (1.5, 74, .5), (2, 78, 1)), 23: ((0, 72, 2),), 24: ((0, 72, 3),), 25: ((1, 76, 1), (2, 79, 1)), 26: ((0, 74, 3),), 27: ((0, 71, 1), (1, 76, 1), (2, 79, 1)), 28: ((0, 76, 3),), 29: ((0, 72, 3),), 30: ((0, 72, 3),), 31: ((0, 74, .5), (.5, 76, .5), (1, 78, .5), (1.5, 81, .5), (2, 84, .9))}
REPLY.update({b + 32: v for b, v in REPLY.items() if b < 14}); REPLY.update({46: ((0, 74, 1), (1, 71, 1), (2, 74, 1)), 47: ((0, 71, 1), (2, 79, .5))})
def tuba(m, sec, r, v=.8, fall=0):
    """round, daft brass: a slow lip, a little burp of brightness at the front, pitch scooping up into the note"""
    n = N(sec); t = T(n); f = float(HZ(m)) * (1 - .05 * np.exp(-t / .03)) * 2 ** (-fall * np.clip(t / sec, 0, 1) ** 2 / 12) * drift(n, r, 4); br = 300 + 900 * v * np.exp(-t / .09); return sat(soft_saw(f, n, r, br, 16) * gate(n, .022, min(.08, sec * .4)) * (.75 + .25 * np.exp(-t / .1)), 1.3) * v
def ding_(r, v): return modal(N(1.), [2093, 2093 * 1.504, 2093 * 2.02], [.35, .2, .1], [.5, .3, .15], r, 0, .001) * v     # triangle, kept small
def clink(r, m, v=1.): f = float(HZ(m)); return modal(N(.5), [f, f * 2.32, f * 4.25], [.13, .06, .025], [.8, .35, .12], r, 0, .001) * v
def crash(r, sec=1.2): n = N(sec); return (bp(noise(n, r), 1800, 5600, 1) * env(n, .004, sec * .22) + modal(n, [487, 731, 1123, 1689], [.3, .25, .2, .15], [.2, .2, .16, .12], r, 0, .003)) * .9
def snare(r, v): n = N(.2); return (bp(noise(n, r), 800, 4000, 1) * env(n, .002, .032) * 1.1 + tone(glide(n, 240, 185, .015)) * env(n, .002, .04) * .7) * v

# ---- the waltz, same ten seats as the factory band
def pad():
    """accordion asleep under a blanket of sugar"""
    r = rng('c_pad'); o = np.zeros((LL, 2)); b = 0
    while b < NB:
        k = 2 if b + 1 < NB and SONG[b + 1] == SONG[b] else 1; bs, ns = CH[SONG[b]]; n = k * BR + N(.9); e = gate(n, .5, .9)
        for m, g in [(bs + 12 if bs < 46 else bs, .45)] + [(q, .34) for q in ns] + [(ns[2] + 12, .10)]:
            for d in (-1, -.35, .35, 1): x = soft_saw(float(HZ(m)) * (1 + d * .0032), n, r, 900, 8, 3) * e * (1 + .10 * np.sin(2 * np.pi * 4.6 * T(n) + d)); cadd(o, pan(x, d * .8), b * BR - N(.2), g * .3)
        b += k
    return out(o, .2, eq(90, 2900))
def box():
    """glass jars and a music box, half remembering the waltz"""
    r = rng('c_box'); o = np.zeros(LL); full = {**TUNE, **SWEET, **AGAIN}
    for b in range(NB):
        for q, m, d in full.get(b, ()):
            if q % 1 or (b % 4 == 2 and q == 1): continue
            v = vel(.8 if q == 0 else .55, r, .15); n = N(2.); f = float(HZ(m)) * 2 ** (r.normal(0, 5) / 1200); cadd(o, modal(n, [f, f * 1.002, f * 2.0, f * 3.01], [.65, .45, .28, .14], [.7, .4, .15 * v, .08 * v], r, 0, .0013), on(b, q, r, 9), v)
        for q in (1, 2): cadd(o, clink(r, CH[SONG[b]][1][q % 3] + 12, .5), on(b, q, r, 8), .4)
        cadd(o, wood(CH[SONG[b]][1][0], .5, r, .4), on(b, 0, r, 7), .55)
    return out(o, .3, eq(170, 5200, (900, 2, .6)), True)
def plucks():
    """oom (marimba) pah-pah (ukulele), with sugar runs"""
    r = rng('c_pluck'); o = np.zeros((LL, 2))
    for b, c in enumerate(SONG):
        bs, ns = CH[c]; P = part(b); cadd(o, pan(wood(bs + 12 if bs < 46 else bs, vel(.9, r), r, .22), .35), on(b, 0, r), .75); u = [ns[0] + 12, ns[1], ns[2], ns[1] + 12]
        for q, g in ((1, .9), (2, .7)) if P != 'B' else ((1, .55), (2, .65)):
            for k, m in enumerate(u if q == 1 else u[:0:-1]): cadd(o, pan(uke(m, vel(g, r) * r.uniform(.8, 1), r, .15), -.5 + .06 * k), on(b, q, r, 6) + int(k * .011 * SR), .34)
        if P == 'C' or b % 4 == 3: [cadd(o, pan(wood(m, vel(.5 + .06 * i, r), r), .5 - .05 * i), on(b, i * .5, r, 5), .55) for i, m in enumerate((ns[0], ns[1], ns[2], ns[0] + 12, ns[1] + 12, ns[2] + 12)) if i or P == 'C']
        elif P == 'B': [cadd(o, pan(uke(m + 12, vel(.45, r), r, .25), .1 * i), on(b, i * .5, r, 6), .34) for i, m in enumerate((ns[0], ns[1], ns[2], ns[1] + 12, ns[2], ns[1]))]
    return out(o, .08, eq(130, 6500, (290, 2.5, .5), (520, 2, .5), (2600, 1.5, .7)))
def bass():
    r = rng('c_bass'); o = np.zeros(LL)
    for b, c in enumerate(SONG):
        m = CH[c][0]; m = m - 12 if m > 46 else m; nx = CH[SONG[(b + 1) % NB]][0]; nx = nx - 12 if nx > 46 else nx; alt = b % 2 and SONG[b - 1] == c; root = m + 7 if alt and m < 41 else m - 5 if alt else m
        cadd(o, upright(root, vel(.95, r, .07), .62, r, -2 if b % 8 == 0 else 0), on(b, 0, r, 4, 3))
        if b % 4 == 3 or part(b) == 'C' and b % 2: cadd(o, upright(root + (4 if b % 3 else 7), vel(.55, r), .24, r), on(b, 1.5, r, 4)); cadd(o, upright(nx + (2 if nx < root else -1), vel(.65, r), .26, r), on(b, 2.5, r, 4))
    return out(o, .03, eq(45, 1900, (110, 2, .8), (240, 1.5, .7)), True, -16, 2.2)
def beat():
    """boom, brush, brush: and a triangle, spoons, claps when it gets going"""
    r = rng('c_beat'); o = np.zeros(LL); add = lambda x, b, q, g=1., ms=5: cadd(o, x, on(b, q, r, ms), g)
    for b in range(NB):
        P = part(b); add(kick(r, vel(.5 if P != 'B' else .42, r, .06)), b, 0); fill_ = b % 16 == 15
        for q in (1, 2):
            add(brush(r, vel(.75 if q == 1 else .55, r)), b, q, .85)
            if P != 'B' and not fill_ and (P == 'C' or q == 1): add(clap(r, vel(.6 if q == 1 else .42, r)), b, q, .8)
        for q in (0, .5, 1, 1.5, 2, 2.5): add(shaker(r, vel(.75 if q % 1 == 0 else .45, r, .15)), b, q, .32)
        if b % 2 == 0: add(ding_(r, vel(.6, r)), b, 0, .16)
        if P == 'B': add(brush(r, .7, True), b, .1, .5)
        elif b % 4 == 1: add(block(r, 760, .7), b, 1.5, .4); add(block(r, 980, .7), b, 2.5, .4)
        elif b % 4 == 3 and not fill_: add(block(r, 860, .7), b, .5, .38); add(block(r, 1020, .6), b, 1.5, .38); add(snap(r, .8), b, 2, .5)
        if P == 'C': add(tamb(r, .5), b, 1, .3); add(tamb(r, .4), b, 2, .3)
        if fill_: [add(bongo(r, f, v), b, q, .8) for q, f, v in ((0, 210, .6), (.5, 250, .6), (1, 250, .7), (1.5, 310, .7), (2, 310, .8), (2.5, 370, .9))]
    return out(o, .08, eq(45, 7000), True, -12, 2)
def bells():
    """the waltz tune: celesta, with toy piano a breath behind"""
    r = rng('c_bells'); o = np.zeros(LL)
    for b, ns in {**TUNE, **SWEET, **AGAIN}.items():
        for q, m, d in ns:
            v = vel(.95 if q == 0 else .76, r, .08); cadd(o, bell(m, v, r, .3 + .12 * d), on(b, q, r, 5), .75); cadd(o, toypiano(m - 12, v * .8, r, .35), on(b, q, r, 5, 5), .5); cadd(o, wood(m - 12, v * .7, r), on(b, q, r, 5), .4)
            if d >= 2 and 16 <= b < 32: [cadd(o, bell(m + (4 if m in (84, 91, 83, 88) else 3) * (k % 2) - 12, .35, r, .25), on(b, q + k * .5, r, 6), .5) for k in range(1, int(d * 2))]
        if b in (32, 40): cadd(o, bell(ns[0][1] - 1, .4, r, .1), on(b, 0) - N(.06), .5)
    return out(o, .14, eq(230, 6500, (1100, 1.5, .8)), True)
def answer():
    r = rng('c_answer'); o = np.zeros(LL)
    for b, ns in REPLY.items():
        for q, m, d in ns: s = d * BT / SR * (.75 if d <= .5 else .95); cadd(o, reed(m, s, vel(.6 if 16 <= b < 31 else .85, r, .07), r), on(b, q, r, 6, 4), .8)
    return out(o, .16, eq(220, 4600, (700, 2, .5), (1500, 2, .5)), True)
def whistle():
    """whistling while stirring: long lines over A, the B tune in full, thirds at the end"""
    r = rng('c_whistle'); o = np.zeros(LL); prev = None; A = {0: ((0, 74, 3),), 1: ((0, 79, 2), (2, 78, 1)), 2: ((0, 76, 3),), 3: ((0, 79, 3),), 4: ((0, 76, 2), (2, 79, 1)), 5: ((0, 78, 3),), 6: ((0, 74, 3),), 7: ((0, 78, 2.5),), 8: ((0, 74, 3),), 9: ((0, 77, 3),), 10: ((0, 76, 3),), 11: ((0, 79, 3),), 12: ((0, 79, 2), (2, 74, 1)), 13: ((0, 72, 3),), 14: ((0, 71, 2.5),)}
    TH = {79: 74, 83: 79, 81: 78, 86: 83, 88: 84, 84: 81, 89: 83, 85: 81, 91: 88, 78: 74, 90: 86}; C = {b: tuple((q, TH[m], d) for q, m, d in v) for b, v in AGAIN.items()}
    for b, ns in sorted({**A, **SWEET, **C}.items()):
        for q, m, d in ns:
            for c, lag, g in ((0, 0, .8), (7, 16, .35)): cadd(o, ocarina(m + c / 100, d * BT / SR * .97 + .03, vel(.85, r, .07), r, prev if q else None), on(b, q, r, 7, lag), g)
            prev = m
    return out(o, .2, eq(220, 4800), True)
def brass():
    """toy trumpets on pah-pah, swelling through B, ta-da at the end"""
    r = rng('c_brass'); o = np.zeros(LL)
    for b, c in enumerate(SONG):
        ns = CH[c][1]; P = part(b); pat = ((0, 2.6, .45),) if P == 'B' and b % 2 == 0 else ((2, .4, .6),) if P == 'B' else ((1, .28, .75), (2, .28, .65)) if b % 2 == 0 else ((1, .28, .75), (2, .2, .6), (2.5, .2, .8))
        if b == 31: pat = ((0, .3, .7), (.5, .3, .75), (1, .3, .8), (1.5, .3, .85), (2, .8, .95))
        if b == 47: pat = ((0, .5, .9), (2, .5, 1))
        for q, d, v in pat: [cadd(o, horn(m, d * BT / SR * 1.05, r, vel(v, r, .06)), on(b, q, r, 5, 3), .3) for m in (ns[0], ns[1], ns[2], ns[0] + 12)]
    return out(o, .12, eq(130, 3900, (900, 2, .7)), True)
def sneak():
    """creatures in the candy: tiptoe strings, a clown clarinet, spoons"""
    r = rng('c_sneak'); o = np.zeros(LL)
    for b, c in enumerate(SONG):
        bs, ns = CH[c]; lo = bs + 12 if bs < 46 else bs; P = part(b)
        for q, m in ((0, lo), (.5, ns[0]), (1, ns[1]), (1.5, ns[2]), (2, ns[1]), (2.5, ns[0])) if b % 2 == 0 else ((0, lo), (1, ns[2]), (1.5, ns[1]), (2, ns[0])): cadd(o, uke(m, vel(.9 if q % 1 == 0 else .6, r), r, .08), on(b, q, r), .8)
        if P != 'B' or b % 2: [cadd(o, reed(m - 12, .14, vel(.7, r), r, 0, .9), on(b, q, r), .6) for q, m in (((0, lo), (1, lo + 7), (2, lo + 6)) if b % 4 != 3 else ((0, lo), (.5, lo + 2), (1, lo + 4), (1.5, lo + 5), (2, lo + 7)))]
        for q, f, g in ((0, 185, .75), (1, 250, .5), (1.5, 300, .4), (2, 250, .55)) if b % 2 == 0 else ((0, 185, .7), (.5, 250, .4), (1, 300, .55), (2, 210, .6), (2.5, 250, .5)): cadd(o, bongo(r, f, vel(g, r)), on(b, q, r, 4), .75)
        for q in (1, 2): cadd(o, block(r, 640 if q == 1 else 840, vel(.65, r)), on(b, q, r, 4), .34)
    return out(o, .08, eq(70, 6000, (300, 1.5, .6)), True)

# ---- the giant Gloom's gallop: 16 bars of 4/4, G major, straight and daft
BSONG = ['G', 'G', 'D7', 'D7', 'G', 'G7', 'C', 'A7', 'Em', 'B7', 'C', 'G', 'A7', 'A7', 'D7', 'D7']; ob = lambda b, q, r, ms=4, lag=0: int(b * B4 + q * BT + (np.clip(r.normal(), -2, 2) * ms + lag) * SR / 1000)
def boss0():
    """a tuba that thinks it is terribly grand, a big soft drum and stomping feet"""
    r = rng('boss0'); o = np.zeros(LB)
    for b, c in enumerate(BSONG):
        R = CH[c][0]; R = R - 12 if R > 46 else R; third = R + (3 if c == 'Em' else 4); fifth = R + 7; nx = CH[BSONG[(b + 1) % 16]][0]; nx = nx - 12 if nx > 46 else nx
        line = ((0, R, .7, 1), (1, fifth, .22, .7), (1.5, fifth, .22, .7), (2, R + 12, .5, .95), (3, fifth, .3, .75), (3.5, third, .3, .75)) if b % 4 == 0 else ((0, R, .4, .95), (.5, R, .2, .6), (1, third, .4, .8), (2, fifth, .4, .85), (3, fifth, .4, .8)) if b % 4 == 1 else ((0, R, .4, 1), (1, R + 12, .4, .8), (2, R, .4, .9), (3, fifth, .3, .8), (3.5, R + 5, .3, .7)) if b % 4 == 2 else ((0, R, .4, .95), (1, fifth, .3, .8), (1.5, third, .3, .75), (2, nx + 3, .4, .8), (2.5, nx + 2, .4, .85), (3, nx + 1, .8, .95))
        if b == 15: line = ((0, R, .4, 1), (1, R, .4, .9), (2, R + 12, 1.6, 1))
        for q, m, d, v in line: cadd(o, tuba(m, d * BT / SR * 1.1, r, vel(v, r, .05), 5 if b == 15 and q == 2 else 0), ob(b, q, r), .9)
        for q, v in ((0, .85), (2, .7), (3.5, .35)) if b % 2 else ((0, .85), (2, .7)): cadd(o, kick(r, vel(v, r)), ob(b, q, r), .75)
        for q in (1, 3): cadd(o, clap(r, vel(.8, r)), ob(b, q, r), .9); cadd(o, brush(r, .6), ob(b, q, r), .6)
        for m in CH[c][1]: [cadd(o, reed(m, .13, vel(.55, r), r, 0, .8), ob(b, q, r), .3) for q in (.5, 1.5, 2.5) + ((3.5,) if b % 2 else ())]          # the off-beat 'pah'
    return out(o, .10, eq(45, 5200, (240, 1.5, .7), (620, 2, .6)), True, -12, 2)
def boss1():
    """phase two: xylophone running in circles, a galloping snare, cowbell"""
    r = rng('boss1'); o = np.zeros(LB)
    for b, c in enumerate(BSONG):
        ns = CH[c][1]; t = [ns[0] + 12, ns[1] + 12, ns[2] + 12, ns[0] + 24, ns[1] + 24]; run = (0, 1, 2, 3, 4, 3, 2, 1) if b % 2 == 0 else (4, 3, 2, 3, 2, 1, 0, 1)
        for k, i in enumerate(run): v = vel(.95 if k % 2 == 0 else .65, r); cadd(o, wood(t[i], v, r, .13), ob(b, k / 2, r), .8); cadd(o, toypiano(t[i], v * .6, r, .15), ob(b, k / 2, r), .3)
        for q in range(4): [cadd(o, snare(r, vel(v, r)), ob(b, q + f, r, 3), .55) for f, v in ((0, .35 if q % 2 == 0 else .9), (.5, .45), (.75, .5))]
        for q in (0, 1, 2, 3): cadd(o, block(r, 560, vel(.8, r)), ob(b, q, r), .3)
        if b % 4 == 3: [cadd(o, bongo(r, f, .8), ob(b, 2 + k / 2, r), .8) for k, f in enumerate((210, 250, 310, 370))]
        if b % 8 == 0: cadd(o, crash(r), ob(b, 0, r), .35)
    return out(o, .10, eq(110, 6000), True, -12, 2)
GALLOP = {0: ((0, 79, .5), (.5, 79, .25), (.75, 79, .25), (1, 83, .5), (1.5, 81, .5), (2, 79, .5), (2.5, 83, .5), (3, 86, 1)), 1: ((0, 88, .5), (.5, 86, .5), (1, 83, .5), (1.5, 79, .5), (2, 83, 1.5)), 2: ((0, 78, .5), (.5, 78, .25), (.75, 78, .25), (1, 81, .5), (1.5, 79, .5), (2, 78, .5), (2.5, 81, .5), (3, 84, 1)), 3: ((0, 86, .5), (.5, 84, .5), (1, 81, .5), (1.5, 78, .5), (2, 81, 1.5)),
          4: ((0, 79, .5), (.5, 79, .25), (.75, 79, .25), (1, 83, .5), (1.5, 86, .5), (2, 91, 1), (3, 86, 1)), 5: ((0, 89, 1), (1, 86, .5), (1.5, 83, .5), (2, 89, 1.5)), 6: ((0, 88, .5), (.5, 88, .25), (.75, 88, .25), (1, 84, .5), (1.5, 88, .5), (2, 91, 1.5)), 7: ((0, 90, .5), (.5, 91, .5), (1, 88, .5), (1.5, 85, .5), (2, 81, 1.5)),
          8: ((0, 83, 1), (1, 88, 1), (2, 91, 1), (3, 88, 1)), 9: ((0, 87, 1), (1, 90, 1), (2, 87, 1.5)), 10: ((0, 88, .5), (.5, 86, .5), (1, 84, .5), (1.5, 88, .5), (2, 91, 1.5)), 11: ((0, 91, .5), (.5, 88, .5), (1, 86, .5), (1.5, 83, .5), (2, 79, 1.5)), 12: ((0, 81, .5), (.5, 81, .25), (.75, 81, .25), (1, 85, .5), (1.5, 81, .5), (2, 88, 1.5)), 13: ((0, 85, .5), (.5, 85, .25), (.75, 85, .25), (1, 88, .5), (1.5, 85, .5), (2, 91, 1.5)), 14: ((0, 90, .5), (.5, 88, .5), (1, 86, .5), (1.5, 84, .5), (2, 81, .5), (2.5, 84, .5), (3, 86, .5), (3.5, 88, .5)), 15: ((0, 90, .5), (1, 90, .5), (2, 93, 1.4))}
def boss2():
    """phase three: trumpets take the tune, bells double it, tambourine on everything"""
    r = rng('boss2'); o = np.zeros(LB)
    for b, ns in GALLOP.items():
        for q, m, d in ns: v = vel(.9, r, .06); s = d * BT / SR * .92; cadd(o, horn(m - 12, s, r, v), ob(b, q, r), .55); cadd(o, horn(m - 12 - (3 if m % 12 in (2, 7) else 4), s, r, v * .7), ob(b, q, r), .3); cadd(o, bell(m, v * .7, r, .25), ob(b, q, r), .32)
        for k in range(8): cadd(o, tamb(r, vel(.8 if k % 2 else .5, r)), ob(b, k / 2, r), .35)
        if b % 4 == 0: cadd(o, crash(r), ob(b, 0, r), .35)
        if b % 4 == 3: n = N(.42); cadd(o, tone(600 * (2.2 ** (np.clip(T(n) / .4, 0, 1) * (1 if b % 8 == 3 else -1))) * (1 + .02 * np.sin(2 * np.pi * 8 * T(n)))) * gate(n, .04, .08), ob(b, 2.9, r), .22)   # slide whistle
    return out(o, .12, eq(130, 5600, (900, 2, .7)), True, -12, 2)
LAYERS = dict(m_pad=pad, m_box=box, m_pluck=plucks, m_bass=bass, m_beat=beat, m_bells=bells, m_answer=answer, m_whistle=whistle, m_brass=brass, m_sneak=sneak, m_boss0=boss0, m_boss1=boss1, m_boss2=boss2)

# ---- jingles
def fill(i):
    """one waltz bar of hands and drums into the next downbeat"""
    r = rng('c_fill', i); y = np.zeros(BR + N(.9)); s = lambda q: on(0, q) / SR
    for q, k, f, v in (((0, 'k', 0, .8), (0, 'c', 0, .7), (.5, 'b', 310, .7), (1, 'c', 0, .8), (1.5, 'b', 250, .7), (2, 'b', 210, .8), (2.5, 'c', 0, 1)), ((0, 'k', 0, .8), (0, 'w', 640, .8), (.5, 'w', 760, .8), (1, 'w', 860, .9), (1.5, 'w', 960, .9), (2, 'r', 0, .8), (2.25, 'r', 0, .6), (2.5, 'r', 0, .9)), ((0, 'b', 185, .7), (.5, 'b', 210, .7), (1, 'b', 250, .8), (1.5, 'b', 280, .8), (2, 'b', 310, .9), (2.5, 'b', 370, .9)))[i % 3]:
        put(y, {'k': lambda: kick(r, v * .7), 'c': lambda: clap(r, v), 'b': lambda: bongo(r, f, v), 'w': lambda: block(r, f, v) * .7, 'r': lambda: brush(r, v)}[k](), s(q) + r.uniform(0, .006), .8)
    put(y, kick(r, .7), BR / SR, .8); put(y, clap(r, .7), BR / SR, .6); put(y, ding_(r, .8), BR / SR, .3)
    for k, m in enumerate((74, 76, 78)): put(y, bell(m, .6, r, .2), s(1.5 + k * .5), .4)
    return finish(soft(y, 6500), .3)
def complete():
    """14 s: the waltz with everybody in, one cheeky tuba, and a great sugary G"""
    r = rng('c_complete'); B = BT / SR; W = lambda b, q: (b * 3 + warp(q)) * B; ev = [(W(0, k / 2), 'bongo', f, 0, .8) for k, f in enumerate((185, 210, 250, 280, 310, 370))]; tb = []
    tune = {1: TUNE[0], 2: TUNE[1], 3: TUNE[2], 4: ((0, 83, 1), (1, 86, .5), (1.5, 88, .5)), 5: TUNE[10], 6: TUNE[11], 7: ((0, 91, 1), (1, 86, .5), (1.5, 83, .5), (2, 79, 1)), 8: AGAIN[45]}; cs = (None, 'G', 'G', 'Em', 'Em', 'C', 'A7', 'G/D', 'D7')
    for b in range(1, 9):
        bs, ns = CH[cs[b]]; bs = bs - 12 if bs > 46 else bs; hi = tuple(m + 12 for m in ns); tb.append((W(b, 0), bs, .3)); ev += [(W(b, 0), 'kick', 0, 0, .6), (W(b, 1), 'clap', 0, 0, .5), (W(b, 2), 'clap', 0, 0, .35), (W(b, 1), 'brush', 0, 0, .35), (W(b, 2), 'brush', 0, 0, .3), (W(b, 1), 'uke', hi, 0, .42), (W(b, 2), 'uke', hi, 0, .36), (W(b, 1), 'horn', ns, .2, .28), (W(b, 2), 'horn', ns, .2, .24)]
        for q, m, d in tune[b]: ev += [(W(b, q), k, m - o, d, g) for k, o, g in (('bell', 0, .5), ('toy', 0, .4), ('mar', 12, .45))] + [(W(b, q), 'horn', m - 12, d * B * .8, .26)] * (b > 4)
    e = W(9, 0); ev += [(e, 'horn', (55, 59, 62, 67, 71), .28, .34), (e, 'kick', 0, 0, .8), (e, 'clap', 0, 0, .7), (e, 'bell', 91, 0, .6)]; tb += [(e, 43, .3), (e + B, 38, .28), (e + 2 * B, 43, .28)]; e += 3 * B
    ev += [(e, 'kick', 0, 0, .9), (e, 'clap', 0, 0, .7), (e, 'bass', 43, 2.2, .8), (e, 'horn', (55, 59, 62, 67, 71, 74), 1.5, .34), (e, 'uke', (62, 67, 71, 74, 79, 83), 0, .5), (e, 'pad', (43, 55, 59, 62, 67), 2.2, .34)] + [(e + .06 * k, 'bell', m, 0, .32) for k, m in enumerate((74, 79, 83, 86, 91, 86, 83, 86))]; tb.append((e, 31, 1.4))
    y = np.zeros(N(13.8)); [put(y, tuba(m, d, r, .9), t, .5) for t, m, d in tb]; x = arrange(13.8, ev, r, .26, 1.6); return finish(clip(norm(x + st(soft(y, 2500)) * .5, 1.05)), 1.6)
def stage():
    B = BT / SR; return arrange(2.8, [(warp(q) * B, k, m, 0, g) for q, m, k, g in ((0, 79, 'bell', .6), (1, 83, 'bell', .6), (1.5, 81, 'bell', .5), (2, 79, 'bell', .6), (3, 86, 'bell', .75), (3, 91, 'toy', .4), (0, 67, 'mar', .5), (1, 71, 'mar', .4), (2, 67, 'mar', .4), (3, 74, 'mar', .6))] + [(3 * B, 'uke', (62, 67, 71, 74), 0, .6), (3 * B, 'bass', 43, .9, .6), (3 * B, 'clap', 0, 0, .3), (4 * B, 'clap', 0, 0, .3), (5 * B, 'clap', 0, 0, .35)], rng('c_stage'))
def bosswave():
    """something enormous this way waddles: four tuba steps, a cymbal, an over-proud fanfare"""
    B = BT / SR; r = rng('c_wave'); y = np.zeros(N(4.)); [put(y, tuba(m, .3 if k < 4 else .9, r, .9, 0 if k < 4 else 4) + 0, k * B, .8) for k, m in enumerate((31, 33, 35, 36, 38))]; [put(y, kick(r, .8), k * B, .7) for k in range(5)]; put(y, crash(r, 1.6), 4 * B, .5)
    x = arrange(4., [((5 + q) * B, 'horn', ns, d, .5) for q, ns, d in ((0, (55, 59, 62), .15), (.5, (55, 59, 62), .15), (1, (59, 62, 67), .3), (2, (62, 67, 71), .8))] + [(7 * B, 'clap', 0, 0, .5), (7 * B, 'kick', 0, 0, .8)], r); return finish(norm(st(soft(y, 4000)) * .9 + x * .8), .3)
def phase(i):
    """another layer of grey falls off: slide whistle up, drum roll, splash cymbal"""
    r = rng('c_phase', i); B = BT / SR; n = N(2.6); y = np.zeros(n); m = N(4 * B); u = T(m) / (4 * B); put(y, (tone(330 * 3.4 ** (u ** 1.3) * (1 + .02 * np.sin(2 * np.pi * 7 * T(m)))) + .1 * noise(m, r)) * gate(m, .05, .05) * (.4 + .6 * u), 0, .4)
    for k in range(16): put(y, snare(r, .25 + .045 * k), k * B / 4, .8)
    put(y, crash(r, 1.4), 4 * B, .7); put(y, kick(r, .9), 4 * B); [put(y, bell(m + 2 * i, .8, r, .4), 4 * B + .05 * k, .35) for k, m in enumerate((79, 83, 86, 91))]; return finish(soft(y, 6000), .4)

# ---- new sounds of the level
def pad_bounce(i):
    """a wobbly jelly trampoline: squash, BOI-OI-OING, and a wet jiggle left behind"""
    r = rng('padb', i); n = N(.95); t = T(n); j = 2 ** ((0, 2, -1, 3, 1, -2)[i % 6] / 12); at = .045; u = np.maximum(0, t - at); f = (150 + 330 * (1 - np.exp(-u / .07))) * j * (1 + .24 * np.sin(2 * np.pi * r.uniform(10, 13) * u) * np.exp(-u / .22)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * env(n, .008, .24, at) + sat(tone(glide(n, 190 * j, 70, .03)) * env(n, .003, .07), 1.5) * .9 + bloop(n, 300 * j, 130 * j, .05, .04, .004) * .6
    return finish(soft(y + wetband(n, r, f * 1.7, 260) * env(n, .02, .16, .03) * flutter(n, r, 13, 9) * 1.5 + droplets(n, 8, r, .1, .6, (400, 1300), decay=.15) * .4, 4200), .15)
def machine_on(i):
    """crank, a hundred gumballs tumbling through glass, then the shop bell"""
    r = rng('mach', i); n = N(2.7); y = np.zeros((n, 2))
    for k in range(5): put(y, modal(N(.1), [420 + 30 * k, 980], [.02, .01], [.8, .3], r), k * .075, .6)
    t0 = .38
    for k in range(70): a = t0 + 1.35 * r.beta(1.3, 2.); f = r.uniform(520, 1500) * (1 - .15 * (a - t0)); put(y, pan(modal(N(.12), [f, f * 1.83, f * 2.9], [.022, .012, .006], [.8, .35, .15], r, 0, .0013) + .5 * bloop(N(.12), f * .5, f * .62, .02, .02, .002), r.uniform(-.7, .7)), a, .55 * r.uniform(.3, 1))
    m = N(1.5); put(y, bp(noise(m, r), 250, 1100, 1) * gate(m, .15, .9) * .5, t0, .6)
    for a, q in ((1.42, 79), (1.56, 83), (1.70, 86 + (0, 2, 5)[i % 3])): put(y, bell(q, .9, r, .45), a, .5); put(y, wood(q - 12, .8, r), a, .5)
    put(y, bloop(N(.3), 220, 700, .06, .06, .003), 1.7, .5); return finish(soft(y + conv(y, space('yard')) * .12, 5600), .4)
def target_hit(i): r = rng('tgt', i); n = N(.6); m = scale(5 + i); y = bell(m, .9, r, .14)[:n]; y = np.pad(y, (0, n - len(y))); return finish(soft(y * .8 + modal(n, [HZ(m) / 2, HZ(m) * 1.48], [.09, .05], [.6, .25], r, 0, .0015) + lp(noise(n, r), 1800) * env(n, .002, .015) + bloop(n, 280, 560, .04, .03, .003) * .5, 5200), .1)
def target_done(i=0):
    r = rng('tgtd'); n = N(1.7); y = np.zeros((n, 2)); [put(y, bell(m, .9, r, .4), k * .075, .5) for k, m in enumerate((79, 83, 86, 91))]; [put(y, horn(m, s, r, .8), a, .4) for a, s, ns in ((.0, .10, (62, 67)), (.15, .10, (62, 67)), (.3, .5, (62, 67, 71, 74))) for m in ns]; put(y, clap(r, .8), .3, .6); return finish(soft(y + sparkle(n, r, .3, .8, 8, 15, 8, .2, .25), 5600), .4)
def gate_open(i=0):
    """a gingerbread gate: biscuit cracks, a long sugary creak downwards, a soft floury thud, bells"""
    r = rng('gate'); n = N(3.6); t = T(n); y = np.zeros((n, 2)); m = N(1.9); u = T(m) / 1.9; f = 150 * (1 + .5 * u + .12 * np.sin(2 * np.pi * 2.3 * u)); w = np.sign(np.sin(2 * np.pi * np.cumsum(17 + 14 * u) / SR)) * .5 + .5; creak = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in range(1, 7)) * smoothing_(w, .004) * gate(m, .1, .2); put(y, lp(creak, 1500), .15, .28); put(y, bp(noise(m, r), 120, 600, 1) * gate(m, .2, .3), .15, 1.2)
    for k in range(26): put(y, pan(bp(noise(N(.05), r), 700, 3000, 1) * env(N(.05), .001, .007), r.uniform(-.7, .7)), .02 + 1.8 * r.random() ** 1.4, r.uniform(.3, 1) * .8)
    b = N(.8); put(y, sat(tone(glide(b, 130, 48, .05)) * env(b, .004, .18), 1.5) + lp(noise(b, r), 700) * env(b, .004, .07) * 1.5, 2.05, 1.); return finish(soft(y + sparkle(n, r, 2.1, 2.9, 5, 15, 12, .28, .4) + conv(y, space('hall')) * .15, 5200), .5)
def smoothing_(x, sec): return voice.smoothing(x, sec)
def sweet(i):
    """golden sweet n of ten: each a step up the scale; the tenth is a little party"""
    r = rng('sweet', i); n = N(2.4 if i > 8 else 1.4); y = np.zeros((n, 2)); put(y, bloop(N(.2), 380, 900, .04, .04, .003), 0, .7); [put(y, bell(scale(4 + i + k), .9, r, .4), .05 + a, .6) for k, a in ((0, 0), (2, .09), (4, .18))]; y += sparkle(n, r, .24, .7, 8 + i // 2, 14 + i // 3, 7, .2, .3)
    if i > 8: [put(y, horn(m, s, r, .85), a, .35) for a, s in ((.45, .12), (.62, .12), (.8, .7)) for m in (62, 67, 71, 74)]; y += sparkle(n, r, .8, 1.8, 15, 8, 14, .2, .4); put(y, clap(r, 1.), .8, .5)
    return finish(soft(y, 6000), .4)
def ring(i):
    """a goo wave rolling outwards: a rubbery whoomph that spreads and thins"""
    r = rng('ring', i); n = N(1.5); t = T(n); return finish(soft(wetband(n, r, 170 + 330 * np.exp(-t / .5), 240) * env(n, .05, .4) * flutter(n, r, 16, 8, .6) * 2 + bp(noise(n, r), 200, 1000, 1) * env(n, .12, .35) + tone(glide(n, 120, 70, .3)) * env(n, .03, .2) * .7 + droplets(n, 12, r, .1, 1.1, (260, 800), (.01, .025), .4) * .5, 2600), .3)
def slam(i):
    """tons of jelly sitting down: a deep soft WHUMP, a slap, the whole floor wobbling, crumbs"""
    r = rng('bslam', i); n = N(1.3); t = T(n); j = r.uniform(.94, 1.06); y = sat(tone(glide(n, 170 * j, 44 * j, .05)) * env(n, .005, .2), 2.) * 1.1 + sat(tone(glide(n, 330 * j, 110 * j, .035)) * env(n, .004, .08), 1.6) * .6 + lp(noise(n, r), 900) * env(n, .005, .06) * 2.2 + bp(noise(n, r), 400, 1800, 1) * env(n, .004, .03)
    return finish(soft(y + wetband(n, r, 230 + 160 * np.exp(-t / .1), 200) * env(n, .03, .25, .03) * flutter(n, r, 9, 6) * 1.5 + droplets(n, 14, r, .1, .9, (300, 1200), decay=.25) * .5, 3000), .25)
# the giant Gloom's voice: a huge mouth, always more surprised than cross
voice.WHO.append(dict(f=92, s=.66, w=.03, tilt=.42)); BIG = 3
def huge(syl, r, wob=(0, 5), breath=1.3, glow=0, top=3600):
    x = say(syl, BIG, r, wob, breath, glow); n = len(x) + N(.25); t = T(n); y = np.zeros(n); put(y, x, 0); put(y, x, .017, .45); e = follow(np.pad(x, (0, n - len(x))), .01, .06); return y * (1 + .22 * np.sin(2 * np.pi * 27 * t)) + bp(noise(n, r), 90, 380, 1) * e * 1.2 + sat(y * .8, 1.6) * .3, top
def big(x): y, top = x; return finish(soft(sat(norm(y), 1.25), top), .12)
def b_wake(i): r = rng('bwake', i); return big(huge([('h', 'a', 'a', .30, .85, 1.05, .10, .5), ('w', 'u', 'o', .55, .9, 1.5, .06, .9), ('b', 'o', 'a', .16, 1.3, 1.5, .03, .9), ('w', 'a', 'u', .75, 1.6, .7, 0, 1)] if i % 2 == 0 else [('m', 'm', 'o', .5, .7, 1.0, .08, .7), ('w', 'a', 'o', .3, 1.2, 1.6, .04, 1), ('w', 'o', 'u', .8, 1.5, .65, 0, 1)], r))
def b_slam(i):
    """long breath in, rising and rising: 'hoooOOOUUP'. One second, then the stomp"""
    r = rng('bws', i); y, top = huge([('h', 'u', 'o', .92, .75, 2.3 * r.uniform(.95, 1.05), 0, 1)], r, (.02, 9), 2.2); t = T(len(y)); return big((y * (.35 + .65 * np.clip(t / .85, 0, 1)) + tone(110 * 3.2 ** np.clip(t / .95, 0, 1)) * gate(len(y), .1, .15) * .25, top))
def b_volley(i):
    """cheeks filling with goo: five quick 'blub's climbing in steps, unmistakably busy"""
    r = rng('bwv', i); y, top = huge([('b', 'u', 'o', .11, 1.15 + .2 * k, 1.35 + .2 * k, .075, .75 + .06 * k) for k in range(5)], r); n = len(y); [put(y, bloop(N(.12), 240 + 60 * k, 480 + 90 * k, .05, .03, .004), .02 + k * .185, .5) for k in range(5)]; return big((y, top))
def b_hop(i):
    """'hup... HUP!': two squashes on creaking springs, falling then leaping"""
    r = rng('bwh', i); y, top = huge([('h', 'a', 'u', .20, 1.7, .95, .16, .8), ('h', 'a', 'o', .16, 1.1, 1.3, .06, .8), ('y', 'i', 'i', .26, 1.7, 3.0, 0, 1)], r, (0, 5), 1.); put(y, boing(320, 130, .4, .2, r), .02, .55); put(y, boing(130, 520, .4, .12, r), .58, .6); return big((y, top))
def b_hit(i): r = rng('bhit', i); a = [[('w', 'o', 'u', .2, 1.7, 1.0, 0, 1)], [('b', 'a', 'o', .13, 1.5, 1.8, .02, 1), ('w', 'o', 'o', .14, 1.6, 1.1, 0, .8)], [('h', 'i', 'a', .22, 2.2, 1.3, 0, 1)], [('y', 'a', 'o', .24, 1.4, 1.9, 0, 1)]][i % 4]; return big(huge([(c, v, w, d * r.uniform(.9, 1.1), p * r.uniform(.92, 1.08), q, g, l) for c, v, w, d, p, q, g, l in a], r))
def b_phase(i):
    """stumble: 'whoa-oa-oa-oa', a plop on the bottom, a tiny burp"""
    r = rng('bph', i); y, top = huge([('w', 'o', 'a', .3, 1.3, 2.1, 0, 1), ('w', 'a', 'o', .3, 2.0, 1.5, 0, .95), ('w', 'o', 'u', .45, 1.5, .8, .28, .9), ('b', 'u', 'o', .16, .8, 1.25 + .3 * i, 0, .7)], r, (.12, 6)); put(y, slam(20 + i)[:N(.8)], 1.08, .8); return big((y, top))
def b_saved(i=0):
    """rescued: a rumbling giggle that climbs until it is a happy squeal"""
    r = rng('bsav', i); y, top = huge([('h', 'o', 'a', .13, 1.0 + .16 * k, .9 + .17 * k, .05, .7 + .03 * k) for k in range(8)] + [('w', 'i', 'i', .6, 2.4, 3.6, 0, 1)], r, (0, 5), 1., 1., 4600); return big((y, top))

# ---- places
def river():
    """a river of warm chocolate: slow folds, fat lazy bubbles, never splashy. 14 s"""
    n = N(14); r = rng('river'); o = np.zeros(n); q = 0.; o += cfilt(noise(n, r), cbp(90, 420, 1)) * clfo(n, (2, 3, 5, 7), r, .4, 1) * 1.1
    while q < 13.6: f = r.uniform(120, 330); m = N(.5); cadd(o, bloop(m, f, f * r.uniform(1.5, 2.2), .12, .07, .012) + .3 * bloop(m, f * 2, f * 3.4, .1, .04, .01), N(q), r.uniform(.3, 1)); q += r.uniform(.12, .55)
    for k in range(9): m = N(1.2); f = r.uniform(280, 420); cadd(o, wetband(m, r, f * (1 - .3 * T(m)), 140) * np.hanning(m) ** 1.4, int(r.uniform(0, n)), 1.5)
    return norm(cfilt(o, cbp(80, 1500, 1)), .8)
def fountain():
    """chocolate fountain: silky curtain, patter into the bowl, a glug from the pump on the beat. 8 bars"""
    n = 8 * BR; r = rng('fount'); o = cfilt(noise(n, r), cbp(320, 1300, 1)) * clfo(n, (3, 5, 11, 17), r, .7, 1) * .8 + cfilt(noise(n, r), cbp(140, 420, 1)) * .8
    for k in range(230): f = np.exp(r.uniform(np.log(330), np.log(1200))); m = N(.12); cadd(o, bloop(m, f, f * r.uniform(1.3, 1.8), .03, .016, .002), int(r.uniform(0, n)), r.uniform(.1, .6))
    for b in range(8): [cadd(o, bloop(N(.4), 110 + 25 * q, 230 + 30 * q, .12, .07, .01), on(b, q), .9 if q == 0 else .4) for q in (0, 1.5)]
    return norm(cfilt(o, cbp(100, 2200, 1)), .8)
def kingdom():
    """the kingdom at work far off, on the waltz: syrup pump, spoon on glass, popping sugar. 8 bars. Takes the factory's seat"""
    n = 8 * BR; r = rng('kingdom'); o = np.zeros((n, 2))
    for b in range(8):
        cadd(o, pan(bloop(N(.4), 130, 240, .12, .08, .01), -.5), on(b, 0), .7); [cadd(o, pan(clink(r, 79 + 4 * (q == 2), .5), .5), on(b, q, r, 6), .14) for q in (1, 2)]; [cadd(o, pan(bp(noise(N(.04), r), 700, 2200, 1) * env(N(.04), .001, .004), r.uniform(-.8, .8)), int(r.uniform(0, n)), .25) for _ in range(9)]
        if b % 4 == 2: cadd(o, pan(boing(220, 300, .4, .1, r), .6), on(b, 1.5), .2)
    t = np.arange(n) / n; o += st(sum(np.sin(2 * np.pi * round(f * n / SR) * t) * a for f, a in ((98, .03), (147, .03), (196, .015)))); return norm(cfilt(o * .5 + cconv(o, ROOM) * .7, cbp(90, 2100, 1)), .8)
def flood2():
    """the zone-blooms sound moved up a fourth into the waltz's key"""
    h = sfx.HZ; sfx.HZ = lambda m: h(np.asarray(m, float) + 5)
    try: return finish(lp(sfx.flood(), 5000), 1.2)
    finally: sfx.HZ = h
v, one = build.v, build.one; M = lambda k, c, q, t: (c, q, {k + '~': (t, one(LAYERS[k]))})
SHEETS = {
 'c_fx': (1, 64, {'pad_bounce': (-19, v(pad_bounce, 6)), 'target_hit': (-18.5, v(target_hit, 8)), 'ring': (-20, v(ring, 3)), 'boss_slam': (-15, v(slam, 4))}),
 'c_boss': (1, 56, {'b_wake': (-16, v(b_wake, 2)), 'b_slam': (-16, v(b_slam, 3)), 'b_volley': (-16, v(b_volley, 3)), 'b_hop': (-16, v(b_hop, 3)), 'b_hit': (-19, v(b_hit, 8)), 'b_phase': (-15, v(b_phase, 2)), 'b_saved': (-14, one(b_saved))}),
 'c_big': (2, 80, {'machine_on': (-17.5, v(machine_on, 3)), 'target_done': (-17.5, one(target_done)), 'gate_open': (-17, one(gate_open)), 'sweet': (-19, v(sweet, 10)), 'flood': (-14.5, one(flood2)), 'st_stage': (-19, one(stage)), 'st_wave': (-17, one(bosswave)), 'st_phase': (-18, v(phase, 2)), 'fill': (-19.5, v(fill, 3)), 'st_complete': (-12.5, one(complete))}),
 'beds': (2, 48, {'breeze~': (-36, one(breeze)), 'factory~': (-31, one(kingdom))}), 'c_wet': (1, 40, {'river~': (-28, one(river)), 'fountain~': (-28, one(fountain))}),
 'm_pad': M('m_pad', 2, 48, -31.5), 'm_box': M('m_box', 1, 40, -27), 'm_pluck': M('m_pluck', 2, 64, -26), 'm_bass': M('m_bass', 1, 32, -28.5), 'm_beat': M('m_beat', 1, 48, -26.5), 'm_bells': M('m_bells', 1, 40, -24), 'm_answer': M('m_answer', 1, 40, -25.5), 'm_whistle': M('m_whistle', 1, 40, -25), 'm_brass': M('m_brass', 1, 40, -28), 'm_sneak': M('m_sneak', 1, 40, -26),
 'm_boss0': M('m_boss0', 1, 48, -22), 'm_boss1': M('m_boss1', 1, 48, -23.5), 'm_boss2': M('m_boss2', 1, 48, -22.8)}
if __name__ == '__main__':
    build.SHEETS = SHEETS; build.BEAT = BT; build.RATE = ['-ar', '24000']; build.OUT += '/candy'; os.makedirs(build.OUT, exist_ok=True); build.build(sys.argv[1:] or list(SHEETS))
    p = build.OUT + '/manifest.json'; man = json.load(open(p)); man.update(meter=3, bars=NB, skip=['clunk']); json.dump(man, open(p, 'w'), separators=(',', ':'))
