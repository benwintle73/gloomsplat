"""Places. Loops are circular (FFT filters, wrapped grains), so no seam. The factory and the big music box run on the score's grid and stay in time with it."""
from music import *
def breeze():
    """soft air and leaves, 16 s"""
    n = N(16); r = rng('breeze'); o = np.zeros((n, 2)); g = clfo(n, (1, 2, 3, 5), r, .35, 1)
    for c in (0, 1): w = noise(n, r); o[:, c] = cfilt(w, cbp(140, 520, 1)) * g + cfilt(w, cbp(700, 1500, 1)) * clfo(n, (2, 3, 7, 9), r, .05, 1) ** 2 * .25
    return norm(cfilt(o, cbp(90, 2200, 2)), .7)
def factory():
    """the building at work far away: puff, tick, conveyor patter, a rubber stamp. 8 bars"""
    n = 8 * BAR; r = rng('factory'); o = np.zeros((n, 2))
    for b in range(8):
        for q in (0, 2): m = N(.5); cadd(o, pan(bp(noise(m, r), 180, 800, 1) * env(m, .05, .09), -.5), at(b, q), .8)                                      # steam-kettle puff
        for q in (1, 3): cadd(o, pan(block(r, 330), .5), at(b, q), .32)
        for k in range(8): cadd(o, pan(lp(block(r, 560 + 40 * (k % 3)), 1500), .1), at(b, k / 2) + r.integers(0, 300), .10)
        if b % 2: cadd(o, pan(bloop(N(.3), 150, 280, .08, .06, .006), -.2), at(b, 3.5), .5)
        if b % 4 == 2: cadd(o, pan(boing(190, 250, .4, .08, r), .6), at(b, 1.5), .2)
    t = np.arange(n) / n; o += st(sum(np.sin(2 * np.pi * round(f * n / SR) * t) * a for f, a in ((73.4, .03), (146.8, .03), (220, .015)))) * clfo(n, (2, 4, 6), r, .5, 1)[:, None]
    return norm(cfilt(o * .5 + cconv(o, ROOM) * .7, cbp(90, 1900, 1)), .8)
def canal():
    """ball-pit-blue canal: slow laps and round plips, 14 s"""
    n = N(14); r = rng('canal'); o = np.zeros(n); q = 0.
    while q < 13.5: m = N(1.3); cadd(o, bp(noise(m, r), 180, 900, 1) * np.hanning(m) ** 1.5 * .8 + droplets(m, 7, r, .3, 1.1, (330, 1100), (.012, .03), .3) * .5, N(q), r.uniform(.4, 1)); q += r.uniform(.5, 1.3)
    return norm(cfilt(o, cbp(150, 2200, 1)), .8)
def musicbox():
    """giant wind-up music box in the toy-box stacks: pentatonic, so it fits every chord. 4 bars"""
    n = 4 * BAR; r = rng('musicbox'); o = np.zeros(n)
    for b, ns in enumerate(((0, 4, 7, 9, 7, 4), (2, 4, 8, 7, 4, 2), (0, 4, 7, 10, 9, 7), (8, 7, 4, 7, 2, 4))):
        for k, i in enumerate(ns): f = float(HZ(scale(i) + 12)); cadd(o, modal(N(1.6), [f, f * 2, f * 3.02], [.4, .2, .08], [1, .2, .08], r, 0, .0018), at(b, (0, .5, 1, 2, 2.5, 3)[k]), .8)
        for k in range(16): cadd(o, bp(block(r, 1300), 600, 2400, 1), at(b, k / 4), .05 * (1.6 if k % 4 == 0 else 1))                                  # ratchet
    return norm(cfilt(o, cbp(250, 4800, 2)), .8)
def claw():
    """giant claw winding down: motor hum on D and A, ratchet, wobble. 4 bars"""
    n = 4 * BAR; r = rng('claw'); t = np.arange(n) / n; w = .19 * np.sin(2 * np.pi * 8 * t); o = sum(np.sin(2 * np.pi * round(f * n / SR) * t + w * k + k) * a for k, (f, a) in enumerate(((73.4, .5), (146.8, .5), (220, .35), (293.7, .3), (440, .12)), 1)) * (.75 + .25 * np.sin(2 * np.pi * 32 * t))
    for k in range(64): cadd(o, block(r, 420 if k % 4 else 560), k * BEAT // 4, .5 if k % 4 == 0 else .3)
    o += cfilt(noise(n, r), cbp(200, 900, 1)) * .35 * (.6 + .4 * np.sin(2 * np.pi * 64 * t)); return norm(cfilt(o, cbp(80, 2200, 1)), .8)
def ding():
    """claw-is-moving chime in place of an alarm: ding, dong, every two bars"""
    n = 2 * BAR; r = rng('ding'); o = np.zeros(n)
    for q, m, g in ((0, 81, .8), (1, 78, .8), (2, 74, .7)): cadd(o, glock(m, r, .5), at(0, q), g); cadd(o, marimba(m - 12, r, .25), at(0, q), g * .7)
    return norm(cfilt(o, cbp(250, 4200, 2)), .8)
