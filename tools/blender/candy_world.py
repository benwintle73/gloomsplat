# One-off structures of Candy Kingdom in world coordinates: biscuit fence, river, gingerbread castle, and everything beyond the walls.
from candy_toys import *
def fence(L, seed, h=4.0, step=1.32):  # along +x from 0, front at z = 0 facing +z
    b = B(); r = rn(seed); n = round(L / step); st = L / n; ic = ['cream', 'rose', 'mintc', 'lemon', 'lilac']
    for i in range(n):
        H = h + r.uniform(-.05, .5); w = st / 2 - .015; x = (i + .5) * st; o = chaikin(np.array([(-w, 0), (w, 0), (w, H - .35), (w * .55, H), (-w * .55, H), (-w, H - .35)]), 0); o = np.concatenate([o[:2], chaikin(o, 1)[3:-1]]) if not lite() else o; b.add(puff(o, 1, .26, .07, mix('biscuit', 'ginger', r.uniform(0, .5)), 'biscuit'), (x, 0, -.26)); c = ic[(i * 2 + seed) % 5]; k = 7 if lite() else 13; t = np.linspace(w - .05, -w + .05, k); y0 = H * r.uniform(.62, .74); q = np.linspace(0, 1, k); wav = y0 - .2 * abs(np.sin(q * PI * (2 + i % 2))) ** .7 * (1 + .5 * np.sin(q * 5 + i)); top = np.array([(-w * .52, H - .05), (w * .52, H - .05), (w - .05, H - .38)]); b.add(puff(np.concatenate([[(-w + .05, H - .38)], top, np.c_[t, wav]]), 1, .05, .045, c), (x, 0, -.01))
        if i % 3 == seed % 3: b.add(sym(['heart', 'star', 'flower', 'drop'][(i // 3 + seed) % 4], .3, ['straw', 'yellow', 'grape', 'aqua'][(i // 3) % 4], 'cream', .05), (x, 1.55, -.01))
    return b
def river():
    b = B(); x = np.linspace(-96, 96, 33); P = np.array([(a, -.55, z) for z in (36.7, 39, 41.3) for a in x]); b.tri(P, np.tile([0, 1., 0], (len(P), 1)), grid(3, 33), 'white', 'flow', np.stack([P[:, 2] * .25, -P[:, 0] * .25], 1)); cut = [(-30.4, -6), (0, 18.7), (22.3, 30.4)]
    for z, s in ((41, -1), (37, 1)):
        for j, (y0, y1, c) in enumerate(((-.3, 0, 'ginger'), (-.42, -.3, 'cream'), (-.9, -.42, 'milk'))): b.add(B().tri([(-31, y0, z), (31, y0, z), (31, y1, z), (-31, y1, z)], [[0, 0, s]] * 4, [[0, 1, 2], [0, 2, 3]], c, 'biscuit'))
        for i, (a, e) in enumerate(cut): b.add(drips([(a, z), (e, z)] if s > 0 else [(e, z), (a, z)], False, .06, .42, .07, .95, 40 + i + (s > 0) * 7, 'cream' if s > 0 else 'rose', inner=.34, th=.03))
    for x0, x1, n in ((-6, 0, 7), (18.7, 22.3, 7)):  # wafer planks on two chocolate beams
        w = 4.5 / n; [b.add(wbox(x1 - x0, .16, w - .05, .03, mix('wafer', 'caramel', .45 * (i % 2)), .6), ((x0 + x1) / 2, -.08, 36.75 + (i + .5) * w)) for i in range(n)]; [b.add(rbox(.3, .3, 4.3, .08, 1, 'milk'), (q, -.3, 39)) for q in (x0 + .4, x1 - .4)]
        for q in (x0 + .15, x1 - .15): b.add(rail(4.6), (q, 0, 39))
    return b
def window(w, h, c, bars=True):  # boiled-sweet window with an icing frame, +z
    o = np.concatenate([[(-w / 2, 0), (w / 2, 0)], arc(w / 2, 0, 180, 9, (0, h - w / 2, 0))[:, :2]]); f = o * [1 + .3 / w, 1] + [0, 0]; f[:, 1] = f[:, 1] * (1 + .26 / h) - .13; b = B().add(puff(f, 1, .05, .03, 'cream')).add(puff(o, 1, .02, .015, c, 'glow'), (0, 0, .045))
    if bars: b.add(rbox(.07, h - .06, .05, .02, 1, 'cream'), (0, h / 2, .06)).add(rbox(w - .04, .07, .05, .02, 1, 'cream'), (0, h * .45, .06))
    return b
JW = ['straw', 'yellow', 'aqua', 'mint', 'grape', 'orange']
def ginger_wall(L, H, D, seed, front=True, back=True, hole=None, base='#d2813f', lane=None, win=3.6):
    """Along x, centred. hole = (y0) hangs in the air from y0 (gate lintel). lane = (x0, x1, y0, y1) kept clear on the front for the sliding targets."""
    b = B(); y0 = hole or 0; h = H - y0; ns = max(1, round(L / 3)); b.add(rbox(L, h, D, .08, 1, base, 'biscuit', split=(ns, 2, 0)), (0, y0 + h / 2, 0)); n = max(1, round(L / win)); st = L / n
    if not hole: b.add(rbox(L - .02, .5, D + .07, .07, 1, 'milk', split=(ns, 0, 0)), (0, .25, 0))
    for s, on_ in ((1, front), (-1, back)):
        if not on_: continue
        R = (0, 0 if s > 0 else 180, 0); z = s * (D / 2 - .01)
        if not hole:
            for i in range(n):
                x = -L / 2 + (i + .5) * st; clear = lane and s > 0 and lane[0] - .6 < x < lane[1] + .6
                if clear: b.add(sym(['heart', 'star', 'flower'][i % 3], .5, 'cream', JW[(i + seed) % 6], .05), (x, 1.6, z), R)
                elif i % 2: b.add(sym(['heart', 'star'][(i // 2) % 2], .62, JW[(i + seed) % 6], 'cream', .05), (x, H * (.5 if H < 6 else .62), z), R); [b.add(ball(.13, 7, 3, 'cream', y0=0), (x + math.cos(a) * 1.0, H * (.5 if H < 6 else .62) + math.sin(a) * 1.0, z), (90 * s, 0, 0)) for a in np.arange(12)[::2 if DET[0] < .5 else 1] * PI / 6]
                else: b.add(window(1.25, 2.1 if H < 6 else 2.6, JW[(i // 2 + seed) % 6]), (x, H * .32 if H < 6 else 3.1, z), R)
            for x in np.arange(-L / 2 + .3, L / 2 - .2, 1.8 if DET[0] < .5 else .9): b.add(ball(.1, 6, 3, 'cream', y0=0), (x, .56, z), (90 * s, 0, 0))
        if not hole and H > 4.5:
            g = L / max(2, round(L / 2.4)); y_ = 2.62
            for i in range(round(L / g)):
                x = -L / 2 + (i + .5) * g; t = np.linspace(-1, 1, 5 if lite() else 9); b.add(tube(np.stack([x + t * g / 2, y_ + (t * t - 1) * .34, np.full(len(t), z + .01 * s)], 1), .055, 5, 'cream', caps=False)); b.add(ball(.15, 9, 4, JW[(i + seed) % 6], 'sugar', y0=0), (x - g / 2 + .001 + (.2 if i == 0 else 0), y_ + .02, z), (90 * s, 0, 0))
        b.add(drips([(-s * L / 2, s * D / 2), (s * L / 2, s * D / 2)], False, .18, .85 if not (lane and s > 0) else .5, .07, .74, seed + (s < 0), 'cream', inner=D * .55, th=.16), (0, H, 0))
        if lane and s > 0: x0, x1, a, e = lane; m = (x0 + x1) / 2; b.add(puff(o_rrect(x1 - x0, e - a, .3), 1, .03, .02, 'dark'), (m, (a + e) / 2, z), R); [b.add(puff(o_rrect(x1 - x0 + .1, .12, .05), 1, .05, .03, 'yellow'), (m, y, z), R) for y in (a, e)]; [b.add(puff(o_rrect(x1 - x0 - .6, .1, .045), 1, .05, .02, 'caramel'), (m, y, z), R) for y in ((a + e) / 2 - .3, (a + e) / 2 + .3)]
    m = max(2, round(L / (2.2 if DET[0] < .5 else 1.5)))
    for i in range(m): x = -L / 2 + (i + .5) * L / m; b.add(B().add(ball(.52, 16, 8, JW[(i // 2 + seed) % 6], 'sugar', y0=0), sc=(1, 1.25, 1)) if i % 2 else rbox(.86, .8, min(D, .9), .2, 2, ['rose', 'mintc', 'butter'][(i // 2) % 3], 'matte'), (x, H + (.12 if i % 2 else .5), 0))
    return b
def turret(r, h, c, c2, seed, wins=True, body='ginger', sq_=True):  # gingerbread tower with a scoop of ice cream wearing its cone
    b = B(); f = sqlathe if sq_ else lathe; b.add(f(round_prof([(0, 0), (r * 1.02, 0), (r * 1.02, .5), (r * .985, .6), (r * .985, h), (0, h)], .06, 1), 32, body, 'biscuit')); path = (lambda q: sqpath(q, 40)) if sq_ else (lambda q: (o_circ(40) * q)[::-1])
    b.add(f(round_prof([(r * .9, 0), (r * 1.1, .04), (r * 1.18, .3), (r * 1.18, .62), (r * .6, .7)], .1, 2), 32, 'cream'), (0, h - .1, 0)); b.add(drips(path(r * 1.17), True, .15, .8, .06, .7, seed, 'cream', inner=.3, th=.1), (0, h + .3, 0)); R = r * 1.22; b.add(ball(R, 28, 12, c, 'matte'), (0, h + .5 + R * .5, 0), sc=(1, .95, 1)); n = 11
    for i in range(n): a = i * 2 * PI / n; b.add(ball(R * .33, 10, 6, c, 'matte'), (math.cos(a) * R * .88, h + .62 + R * .02 * (i % 3), math.sin(a) * R * .88))
    y = h + .5 + R * .95; H = r * 2.3; b.add(torus(r * .9, .16, 28, 7, c2), (0, y, 0)); b.add(wcone(r * .92, H, .1, 24, 5, 'caramel', 14), (0, y, 0)); b.add(ball(.32, 14, 8, 'red'), (0, y + H + .22, 0))
    if wins:
        for k in SIDE: on(b, window(min(1.1, r * .62), min(1.9, h * .2), JW[(seed + 1) % 6]), k, r * .975, 0, h * .66); on(b, sym('heart', min(.5, r * .3), 'straw' if c != 'straw' else 'yellow', 'cream', .05), k, r * .975, 0, h * .5); [b.add(f([(r * .97, 0), (r * 1.015, .03), (r * 1.015, .13), (r * .97, .16)], 32, 'cream', crease=80), (0, y_, 0)) for y_ in (h * .42, h * .93)] if k == '+x' else None
    return b
@detail(.75)
def castle():
    b = B(); 
    for s in (-1, 1): b.add(ginger_wall(26.6, 7, 1.4, 3 + s, lane=(9.1 - 17, 20.9 - 17, 3.1, 5.7) if s > 0 else (17 - 20.9, 17 - 9.1, 3.1, 5.7)), (s * 17, 0, -20.6)); b.add(turret(1.8, 10, 'mint' if s < 0 else 'grape', 'straw', 6 + s), (s * 5.6, 0, -20.6))
    b.add(ginger_wall(7.4, 7, 1.4, 5, hole=4.4, lane=(-3.45, 3.45, 4.62, 6.78)), (0, 0, -20.6)); 
    for s in (1, -1): b.add(puff(HEART, 1.75, .3, .11, 'cream'), (0, 9.3, -20.6 - s * .0), (0, 0 if s > 0 else 180, 0)).add(puff(HEART, 1.42, .3, .1, 'straw'), (0, 9.34, -20.6 + s * .14), (0, 0 if s > 0 else 180, 0)).add(puff(o_star(), .62, .1, .05, 'yellow'), (0, 9.4, -20.6 + s * .42), (0, 0 if s > 0 else 180, 0))
    for s in (-1, 1):
        b.add(detail(.8)(ginger_wall)(28.6, 4, .6, 11 + s, back=False, base='#c9753a'), (s * 30.3, 0, -35.5), (0, -90 * s, 0)); b.add(detail(.8)(turret)(1.5, 7.5, 'rose', 'yellow', 8, True, 'ginger', False), (s * 31.4, 0, -51.2)); b.add(detail(.8)(turret)(1.3, 8.2, 'yellow', 'grape', 9, True, 'ginger', False), (s * 31.6, 0, -20.6))
    return b.add(detail(.8)(ginger_wall)(60, 5, .6, 21, back=False, base='#c9753a', win=4), (0, 0, -50))
# ---------------------------------------------------------------- beyond the walls
def peak(r, h, c, cap_, seed, n=26):  # soft mountain with melting ice cream on top
    g = rn(seed); s = max(12, round(n * DET[0] * 1.4)); a = np.arange(s) * 2 * PI / s; lob = 1 + .1 * np.cos(a * 3 + seed) + .06 * np.cos(a * 5 + seed * 2); pr = [(1, 0), (.8, .2), (.56, .48), (.36, .72), (.2, .9), (.08, .98)]; b = B(); q = np.arange(s)
    def lay(k0, k1, off, c, wav):
        P = []
        for i in range(k0, k1): R, y = pr[i]; w = (wav * np.cos(a * 7 + seed) + wav * .7 * np.cos(a * 4 + 2 * seed)) if i == k0 else 0; P.append(np.stack([np.cos(a) * lob * (R * r + off - w * r * .5), y * h + off * .5 + w * h, np.sin(a) * lob * (R * r + off - w * r * .5)], 1) if not np.isscalar(w) else np.stack([np.cos(a) * lob * (R * r + off), np.full(s, y * h + off * .5), np.sin(a) * lob * (R * r + off)], 1))
        P = np.concatenate(P + [[[0, h + off, 0]]]); m = k1 - k0; return mesh(P, np.concatenate([grid(m, s, True), np.stack([np.full(s, m * s), (m - 1) * s + q, (m - 1) * s + (q + 1) % s], 1)]), c, 'matte', out=(0, h * .2, 0))
    return b.add(lay(0, 6, 0, c, 0)).add(lay(2, 6, r * .035, cap_, .07))
def flosstree(v, s=1.):
    c = [('rose', '#ffd0e4'), ('lilac', '#efe4ff'), ('aqua', '#d6f7ff'), ('butter', '#fff4cc')][v % 4]; return B().add(cyl(.17, 2.2, .04, 9, 'cream', r2=.13)).add(fluff(1.0, v, *c, seg=15), (0, 2.7, 0), sc=(1.05, 1, 1.05)).add(fluff(.68, v + 7, *c, seg=12), (.25, 3.75, .1)).add(fluff(.6, v + 9, *c, seg=12), (-.75, 2.5, .2))
def cake(rs, hs, cs, seed):  # tiered cake tower with candles
    b = B(); y = 0
    for i, (r, h) in enumerate(zip(rs, hs)): b.add(lathe(round_prof([(0, 0), (r, 0), (r, h), (0, h)], .25, 2), 32, cs[i % len(cs)], 'matte'), (0, y, 0)); b.add(torus(r, .28, 32, 6, 'white' if i % 2 else 'straw'), (0, y + .25, 0)); y += h; b.add(drips((o_circ(48) * r)[::-1], True, .4, 1.8, .2, 1.7, seed + i, ['straw', 'dark', 'grape'][i % 3], inner=r * .9, th=.25), (0, y, 0)); [b.add(ball(.5, 10, 6, SWEET[(k + i) % 6]), (math.cos(k * PI / 5) * (r - .8), y + .5, math.sin(k * PI / 5) * (r - .8))) for k in range(10)]
    for k in range(3): a = k * 2.1; b.add(cyl(.22, 2.6, .05, 10, ['aqua', 'yellow', 'mint'][k]), (math.cos(a) * 1.1, y, math.sin(a) * 1.1)).add(ball(.32, 8, 6, 'orange'), (math.cos(a) * 1.1, y + 3.0, math.sin(a) * 1.1), sc=(1, 1.6, 1))
    return b
@detail(.4)
def beyond():
    rng = rn(7); Z = {}; put = lambda z, o, at, yaw=0, sc=1: Z.setdefault(z, B()).add(o, at, (0, yaw, 0), sc); G = '#8fe3bd'
    slab = lambda x0, x1, z0, z1, c=G, y=-.12: B().add(rbox(x1 - x0, .9, z1 - z0, .2, 1, c, split=(3, 0, 3)), ((x0 + x1) / 2, y - .45, (z0 + z1) / 2))
    for z, s in (('W', -1), ('E', 1)): put(z, slab(*sorted((s * 30.6, s * 240)), 41.2, 240), (0, 0, 0)); put(z, slab(*sorted((s * 30.6, s * 240)), -260, 36.8), (0, 0, 0))
    put('S', slab(-30.6, 30.6, 54.6, 240), (0, 0, 0)); put('N', slab(-30.6, 30.6, -260, -50.3), (0, 0, 0))
    hill = lambda c: B().add(ball(1, 30, 11, c, 'sugar' if 0 else 'matte', y0=0))
    for z, x, y, sx, sy, sz, c in (('N', -70, -130, 40, 17, 28, '#7fdcb2'), ('N', 74, -128, 44, 20, 30, '#ffb3d1'), ('N', 0, -150, 60, 14, 26, '#c3aaff'), ('W', -98, -20, 34, 17, 40, '#ffb3d1'), ('W', -105, 88, 40, 20, 36, '#7fdcb2'), ('E', 98, 0, 34, 19, 40, '#c3aaff'), ('E', 104, 84, 36, 16, 36, '#ffb3d1'), ('S', -50, 130, 50, 20, 30, '#7fdcb2'), ('S', 50, 138, 56, 24, 34, '#c3aaff')): put(z, hill(c), (x, -1.5, y), 0, (sx, sy, sz))
    for i, (z, x, y, r, h, c, k) in enumerate((('N', -34, -190, 48, 70, '#e0437f', 'white'), ('N', 38, -196, 54, 84, '#7440dd', 'butter'), ('N', -104, -170, 46, 58, '#1fae85', 'white'), ('N', 112, -168, 48, 62, '#ff6d2a', 'white'), ('W', -160, -60, 48, 64, '#7440dd', 'white'), ('W', -170, 60, 50, 56, '#e0437f', 'butter'), ('E', 164, -40, 50, 66, '#1fae85', 'white'), ('E', 170, 70, 52, 58, '#e0437f', 'white'), ('S', -90, 190, 54, 60, '#ff6d2a', 'white'), ('S', 80, 200, 60, 66, '#1fae85', 'white'))): put(z, detail(1.5)(peak)(r, h, c, k, i + 1), (x, -2, y))
    # chocolate mountain with the waterfall that feeds the river
    put('W', detail(1.5)(peak)(24, 34, 'milk', 'ivory', 12), (-98, -1, 39)); w = np.linspace(-1, 1, 7); pf = [(-88, 22, 1.2), (-83.5, 21, 1.4), (-81.6, 17, 1.7), (-80.6, 9, 2.1), (-79.5, .6, 2.6), (-77, -.5, 2.6)]; l = 0; P, U = [], []
    for i, (x, y, k) in enumerate(pf): l += 0 if i == 0 else math.hypot(x - pf[i - 1][0], y - pf[i - 1][1]); P += [(x + .5 * math.cos(q * 5) * (0 < i < 4), y, 39 + q * k * 1.6) for q in w]; U += [(q * .8, -l * .16) for q in w]
    put('W', mesh(P, grid(6, 7), 'white', 'flow', U, out=(-95, 5, 39)), (0, 0, 0)); [put('W', fluff(1.2 + .5 * (i % 2), i, 'ivory', 'white', 10), (-77.5 + (i % 3), -.3, 34.8 + i * 1.7)) for i in range(6)]
    # the royal bakery behind the arena
    for x, y, r, h, c, c2, sd in ((0, -78, 5, 20, 'straw', 'yellow', 1), (-11, -74, 3.4, 13, 'mint', 'grape', 2), (11, -74, 3.4, 13, 'grape', 'mint', 3), (-20, -70, 2.6, 9, 'yellow', 'straw', 4), (20, -70, 2.6, 9, 'aqua', 'straw', 5)): put('N', detail(1.2)(turret)(r, h, c, c2, sd, True, '#c26f35', False), (x, -.3, y))
    for x in (-15.5, 15.5, -5.5, 5.5): put('N', ginger_wall(8, 7, 2, int(abs(x)), back=False, base='#c26f35', win=4), (x, -.3, -72))
    put('N', cake((9, 6.4, 4), (6, 5, 4.4), ('rose', 'mintc', 'butter'), 1), (-46, -.5, -84)); put('N', cake((8, 5.4, 3.2), (7, 6, 5), ('aqua', 'butter', 'rose'), 5), (47, -.5, -86)); put('E', cake((7, 5, 3.2), (6, 5, 4), ('lilac', 'rose', 'mintc'), 9), (58, -.3, 24)); put('W', cake((7, 5, 3), (5, 5, 4), ('butter', 'rose', 'aqua'), 13), (-58, -.3, 8))
    for i, (z, x, y, s) in enumerate((('W', -42, -34, 2.4), ('W', -43, 24, 2.2), ('W', -40, 50, 1.9), ('E', 42, -30, 2.3), ('E', 41, 46, 2.1), ('E', 43, 4, 2.6), ('S', -18, 66, 2.2), ('S', 16, 67, 2.5), ('N', -33, -66, 2.1), ('N', 33, -66, 2.1))): put(z, cupcake(1.9, 3.4, SWEET[i % 5], 'white', ['rose', 'butter', 'mintc', 'lilac'][i % 4], ['cherry', 'star', 'heart'][i % 3], i), (x, -.2, y), 30 * i, s)
    for i in range(8 if DET[0] < .3 else 20):
        z = 'WESN'[i % 4]; x, y = dict(W=(-rng.uniform(37, 66), rng.uniform(-60, 60)), E=(rng.uniform(37, 66), rng.uniform(-60, 60)), S=(rng.uniform(-34, 34), rng.uniform(62, 84)), N=(rng.uniform(-60, 60), -rng.uniform(58, 66)))[z]
        if 32 < y < 46: y += 16
        put(z, lolly(i % 4), (x, -.3, y), rng.uniform(-30, 30) + (90 if z in 'WE' else 0), rng.uniform(1.3, 2.3))
    for i in range(24 if DET[0] < .3 else 48):
        z = 'WESN'[i % 4]; x, y = dict(W=(-rng.uniform(33.5, 52), rng.uniform(-50, 58)), E=(rng.uniform(33.5, 52), rng.uniform(-50, 58)), S=(rng.uniform(-34, 34), rng.uniform(58, 74)), N=(rng.uniform(-60, 60), -rng.uniform(55, 70)))[z]
        if 34.5 < y < 43.5: y += 11
        put(z, flosstree(i // 4 + i), (x, -.2, y), rng.uniform(0, 360), rng.uniform(1.2, 2.3)) if i % 3 else put(z, gumdrop(1.4, 2.2, SWEET[i % 6]), (x, -.2, y), rng.uniform(0, 90), rng.uniform(.8, 1.7))
    return Z
