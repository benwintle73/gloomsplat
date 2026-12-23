# Every layout kind of Candy Kingdom. Origin = centre of the collision box on the floor; sides stay inside the box (up to 5 cm of relief).
from candy_kit import *
HEART = chaikin(o_heart(24), 1)
def gumdrop(r, h, c):  # sugar-dusted, soft-square foot
    p = [(0, 0), (r * .97, 0), (r, .12), (r * .99, h * .36), (r * .97, h * .6), (r * .88, h * .8), (r * .6, h * .95), (r * .25, h), (0, h)]; return sqlathe(round_prof(p, .12, 1), 32, c, 'sugar', 4.5).shade(.8, 1.08, 0, h * .8)
def shell(r, h, c, up=1): b = sqlathe(np.array([(r * .97, 0), (r, .05), (r * .985, h * .5), (r * .9, h * .82), (r * .7, h * .97), (0, h)]), 24, c, 'biscuit', 4); return b if up > 0 else B().add(b, sc=(1, -1, 1))
def ruffle(r, h, c, seed):  # the lacy foot of a macaron
    s = 20 if lite() else 32; e, k, hh = sq(s, 4); j = 1 + .022 * rn(seed).uniform(-1, 1, (3, s)); return mesh(np.concatenate([np.stack([e[:, 0] * k * r * j[i] * q, np.full(s, y), e[:, 1] * k * r * j[i] * q], 1) for i, (q, y) in enumerate(((.95, 0), (1.0, h * .5), (.96, h)))]), grid(3, s, True), c, 'biscuit', out=(0, h / 2, 0))
def macaron(c1, c2, seed, r=.8, H=1.3):
    b = B(); h = H / 2
    for i, (c, f) in enumerate(((c1, 'cream'), (c2, 'straw' if c2 == 'ivory' else 'ivory'))):
        y = i * h; b.add(shell(r * .97, h * .3, mix(c, 'white', .04), -1), (0, y + h * .3 + .005, 0)); b.add(ruffle(r, h * .1, mix(c, 'white', .3), seed + i), (0, y + h * .29, 0)); b.add(sqlathe([(r * .9, 0), (r * .965, h * .07), (r * .965, h * .14), (r * .9, h * .2)], 24, f, 'gloss', 4, 80), (0, y + h * .39, 0)); b.add(ruffle(r, h * .1, mix(c, 'white', .3), seed + 5 + i), (0, y + h * .59, 0)); b.add(shell(r * .97, h * .31, c), (0, y + h * .69, 0))
    return b
def wafer(L, H, D, cr, seed):  # sandwich: crisp sheets along its length with cream between, one end dipped
    b = B(); n = 3; w = D * .22; g = (D - n * w) / (n - 1); dip = 'dark' if seed % 2 else 'straw'
    for i in range(n): b.add(wbox(L, H, w, .025, s=.8), (0, H / 2, -D / 2 + w / 2 + i * (w + g)))
    for i in range(n - 1): b.add(rbox(L - .06, H - .04, g + .02, .05, 1, cr, 'matte'), (0, H / 2, -D / 2 + w + g / 2 + i * (w + g)))
    e = .42 * L; x = L / 2 - e; b.add(rbox(e + .03, H + .03, D + .05, .09, 2, dip), (x + e / 2, H / 2 + .01, 0))
    for s in (1, -1):  # the wavy edge of the dip
        y = np.linspace(.02, H, 6 if lite() else 10); f = x - .1 - .1 * np.sin(y * 6.5 + seed + s); z = np.full(len(y), s * (D / 2 + .025)); b.add(mesh(np.concatenate([np.stack([np.full(len(y), x + .12), y, z], 1), np.stack([f + .05, y, z], 1), np.stack([f, y, z * 0 + s * D / 2], 1)]), grid(3, len(y)), dip, out=(x, H / 2, 0)))
    return sprinkles(b, B().add(rbox(e, .02, D - .1, .01, 1, dip), (x + e / 2, H + .03, 0)), 26, rn(seed), .07)
def donut(L, D, H, glaze, seed, dough='#e9ac62'):  # half sunk on its edge, soft-square arch
    b = B(); hx = L / 2; ns, nt = (14, 9) if lite() else (22, 12); n = 2.9; K = lambda c, s, n: (abs(c) ** n + abs(s) ** n) ** (-1 / n)
    def surf(off, t0, t1, mt, wav=None):
        P = np.zeros((ns, nt, 3)); C = np.zeros((ns, nt, 3))
        for i, q in enumerate(np.linspace(0, PI, ns)):
            c, s = math.cos(q), math.sin(q); kk = K(c, s, n); ro = np.array([c * hx * kk, s * H * kk]); ri = np.array([c * hx * .16, s * H * .12]); m = (ro + ri) / 2; h = np.linalg.norm(ro - ri) / 2; u = (ro - ri) / (2 * h); w = wav(q) if wav else 0; t = np.linspace(t0 - w, t1 + w, nt); ct, st = np.cos(t), np.sin(t); g = K(ct, st, 2.6); P[i, :, :2] = m + u * ((h + off) * ct * g)[:, None]; P[i, :, 2] = (D / 2 + off) * st * g; C[i] = [*m, 0]
        o = mesh(P, grid(ns, nt), dough if mt == 'biscuit' else glaze, mt); return flipn(o) if (o.parts[0][1] * (o.parts[0][0] - C.reshape(-1, 3))).sum() < 0 else o
    b.add(surf(0, -PI, PI, 'biscuit')); g = surf(.03, -.55, 2.5, 'gloss', lambda q: .16 * math.sin(q * 9 + seed) + .08 * math.sin(q * 17)); return sprinkles(b.add(g), g, 64, rn(seed), .085, -.4)
def chocbar(hx, hz, H, seed, style):  # wall of chocolate squares, sometimes still half in its wrapper. Long axis x
    body = ['milk', 'dark', 'ivory', '#ffb0cc'][style[0]]; L = 2 * max(hx, hz); D = 2 * min(hx, hz); b = B().add(rbox(L - .06, H - .03, D - .1, .08, 1, mix(body, 'dark', .18)), (0, H / 2, 0)); nx = max(3, round(L / 1.12)); ny = 3; w = (L - .04) / nx; h = H / ny; wrap = style[1]; y0 = 1.32 if wrap else 0
    quad = lambda w, h: np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * [w / 2, h / 2]; tile = puff(quad(w - .05, h - .05) if lite() else o_rrect(w - .05, h - .05, .09, 1), 1, .075, .06, body); inner = puff(np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * [(w - .36) / 2, (h - .36) / 2], 1, .02, .018, mix(body, 'white', .1))
    for k in ('+z', '-z'):
        for i in range(nx):
            for j in range(ny):
                y = (j + .5) * h
                if y + h / 2 < y0 + .1: continue
                on(b, tile, k, D / 2 - .05, (i + .5) * w - L / 2 + .02, y)
                if not lite(): on(b, inner, k, D / 2 + .022, (i + .5) * w - L / 2 + .02, y)
    if wrap:
        b.add(rbox(L + .02, y0 - .1, D + .04, .1, 2, wrap), (0, (y0 - .1) / 2, 0)); m = max(1, round(L / 2.4)); st = puff(o_rrect(L - .3, .1, .04, 1), 1, .02, .01, 'cream')
        for s in (1, -1):  # torn silver foil edge
            x = np.linspace(-L / 2, L / 2, round(L * 6)); y = y0 + .02 + .11 * (np.arange(len(x)) % 2) + rn(seed + s).uniform(-.05, .05, len(x)); o = mesh(np.concatenate([np.stack([x, np.full(len(x), y0 - .26), np.full(len(x), s * (D / 2 - .02))], 1), np.stack([x, y, np.full(len(x), s * (D / 2 + .045))], 1)]), grid(2, len(x)), '#d3dcf2'); b.add(o if o.parts[0][1][:, 2].sum() * s > 0 else flipn(o))
        for k in ('+z', '-z'):
            on(b, st, k, D / 2 + .015, 0, .16); on(b, st, k, D / 2 + .015, 0, y0 - .3)
            for i in range(m): q = (seed + i) % 4; on(b, sym(['heart', 'star', 'flower', 'smile'][q], .36, 'yellow' if q == 3 else 'cream', wrap, .035), k, D / 2 + .015, (i + .5) * L / m - L / 2, .6)
    else:  # icing melting over the top
        c = ['cream', '#ffb0cc', 'straw', 'cream'][style[0]]; e = L / 2 - .04
        for s in (1, -1): b.add(drips([(-e * s, s * D / 2), (e * s, s * D / 2)], False, .16, .62, .05, .6, seed + 9 * (s < 0), c, inner=D * .55, th=.1), (0, H, 0)); b.add(rbox(.12, .3, D + .06, .05, 1, c), (s * (L / 2 - .02), H - .06, 0))
        sprinkles(b, B().add(rbox(L - .2, .02, D - .2, .01, 1), (0, H + .09, 0)), int(L * 6), rn(seed), .09, .9)
    return b
def cupcake(r, h, wr, wr2, cr, top, seed):
    n = 24 if lite() else 40; y1 = h * .5; e, k, hh = sq(n * 2, 5); j = np.where(np.arange(n * 2) % 2 == 0, 1.0, .965); b = B(); ys = ((0, .97), (.05, .975), (y1 * .5, .985), (y1, 1.0))[::3 if lite() else 1]
    for i in range(n): q = [2 * i, 2 * i + 1, (2 * i + 2) % (2 * n)]; V = np.concatenate([np.stack([e[q, 0] * k[q] * r * f * j[q], np.full(3, y), e[q, 1] * k[q] * r * f * j[q]], 1) for y, f in ys]); N = np.tile(np.stack([hh[q, 0], np.full(3, -.05), hh[q, 1]], 1), (len(ys), 1)); b.tri(V, N, grid(len(ys), 3), wr if (i // 2) % 2 else wr2, 'matte')  # pleated paper case
    b.add(sqlathe([(r * .9, 0), (r * 1.0, .03), (r * 1.01, .1), (r * .97, .16), (r * .7, .2)], 32, 'biscuit', 'biscuit', 5, 80), (0, y1 - .06, 0)); t = np.array([(.86, 0), (1.0, .1), (1.02, .2), (.93, .34), (.80, .4), (.84, .5), (.8, .6), (.68, .7), (.53, .74), (.56, .83), (.5, .93), (.34, 1.04), (.16, 1.16), (.03, 1.24)]); fr = B().add(piped(t * [r * .98, (h - y1) * .82], 9, .05, 1.6, 6, cr, 'matte', 1), (0, y1 + .08, 0)); b.add(fr); sprinkles(b, fr, 90, rn(seed), .1, .15); Y = h + .12
    if top == 'cherry': b.add(ball(.36, 18, 10, 'red'), (0, Y + .12, 0)).add(tube([(0, Y + .42, 0), (.05, Y + .7, 0), (.2, Y + .95, .05)], .035, 6, 'leaf'))
    elif top == 'star': b.add(solid(o_star(), .5, .2, .045, 'yellow'), (0, Y + .4, 0))
    elif top == 'heart': b.add(solid(o_heart(), .46, .2, .08, 'straw'), (0, Y + .35, 0))
    else: b.add(cyl(.09, .9, .02, 10, 'aqua'), (0, Y - .1, 0)).add(ball(.13, 10, 8, 'lemon', 'glow'), (0, Y + .95, 0), sc=(1, 1.6, 1))
    return b
LOL = [(('straw', 'white'), 6, 'aqua', 'rose'), (('mint', 'yellow'), 6, 'straw', 'mintc'), (('grape', 'rose'), 6, 'orange', 'lilac'), (('orange', 'yellow', 'straw', 'aqua'), 3, 'grape', 'butter')]
def lolly(v, h=7.):  # origin on the floor, built 7 m tall, scaled by the game
    cols, n, bw, st = LOL[v]; R = 1.72; b = B().add(cyl(.3, h - R, .06, 14, st)); a = np.linspace(0, 2 * PI * 1.4, 14 if lite() else 20); hd = (0, h - R, 0)
    for q in ((0,) if lite() else (0, PI)): b.add(tube(np.stack([np.cos(a + q) * .285, np.linspace(.1, h - 2 * R + .3, len(a)), np.sin(a + q) * .285], 1), .045, 5, cols[0], caps=False))
    b.add(swirl(R, .4, cols, n, 3.4 if v == 3 else 2.6, 9, 1), hd).add(torus(R - .02, .13, 32, 6, cols[0]), hd, (90, 0, 0))
    for s in (1, -1): b.add(detail(.75)(bow)(.85, bw), (0, h - 2 * R - .12, .34 * s))
    return b
def machine_base(c, c2):  # 2.2 x 2.2 x 4.2 gumball machine, front +z
    b = B().add(sqlathe(round_prof([(0, 0), (1.12, 0), (1.12, .3), (1.02, .42), (.98, 1.3), (1.08, 1.5), (1.08, 1.72), (.8, 1.84), (0, 1.84)], .08, 2), 36, c)); t = sqlathe([(1.0, 0), (1.11, .02), (1.12, .09), (1.0, .11)], 36, 'yellow', 'gloss', 5, 80); b.add(t, (0, .32, 0)).add(t, (0, 1.55, 0))
    for k in SIDE:
        on(b, puff(o_circ(26), .36, .06, .03, 'cream'), k, 1.0, 0, 1.0)
        if k == '+z': on(b, puff(o_rrect(.62, .36, .1), 1, .05, .02, 'navy'), k, 1.02, 0, .58)
        else: on(b, puff(o_star(), .2, .05, .02, c2), k, 1.05, 0, 1.0); on(b, sym('heart', .2, 'cream', c2, .04), k, 1.0, 0, .58)
    b.add(rbox(.8, .1, .3, .05, 2, 'yellow'), (0, .42, 1.0)).add(torus(.82, .1, 32, 8, 'yellow'), (0, 1.88, 0)); return b.add(lathe(round_prof([(.6, -.2), (.86, -.08), (.8, .1), (.44, .3), (.26, .5), (0, .5)], .08, 2), 28, c), (0, 3.92, 0)).add(torus(.8, .07, 30, 6, 'yellow'), (0, 3.84, 0))
def dial(): return B().add(puff(o_circ(24), .24, .06, .03, 'yellow')).add(rbox(.4, .11, .1, .04, 2, 'coral'), (0, 0, .09)).add(ball(.07, 10, 5, 'white'), (.16, 0, .15))
@detail(.75)
def rail(L):  # chocolate posts with a marshmallow rope
    b = B(); n = 6; m = 9 if lite() else 13
    for i in range(n): z = -L / 2 + .16 + i * (L - .32) / (n - 1); b.add(rbox(.27, .86, .27, .07, 2, 'milk'), (0, .43, z)).add(ball(.17, 14, 7, ['straw', 'yellow', 'mint', 'grape'][i % 4], 'sugar'), (0, .9, z), sc=(1, .8, 1))
    for y in (.38, .7): [b.add(ball(.115, 8, 4, 'white' if i % 2 else 'rose', 'matte'), (0, y, -L / 2 + .2 + (i + .5) * (L - .4) / m), sc=(1, 1, (L - .4) / m / .2)) for i in range(m)]
    return b
@detail(.8)
def fountain():  # soft-square pool, then three round bowls under curtains of chocolate
    b = B(); r = 2.5; b.add(sqlathe(round_prof([(r * .9, 0), (r, 0), (r, .55), (r + .03, .7), (r + .03, .92), (r - .1, 1.02), (r - .42, 1.0), (r - .5, .7)], .07, 2), 44, 'rose', 'gloss', 6))
    for k in SIDE: [on(b, sym('heart' if i % 2 else 'star', .22, 'cream', 'yellow' if i % 2 else 'straw', .04), k, r - .012, (i - 2) * .86, .34) for i in range(5)]
    b.add(drips(sqpath(r + .02, 56, 6), True, .08, .3, .03, .5, 3, 'cream', inner=.42, th=.05), (0, 1.0, 0)); e, kk, h = sq(40, 6); q = np.r_[[[0, 0]], e * kk[:, None] * (r - .44) * .5, e * kk[:, None] * (r - .44)]; i = np.arange(40); F = np.concatenate([np.stack([np.zeros(40, int), 1 + i, 1 + (i + 1) % 40], 1), grid(2, 40, True) + 1]); b.tri(np.c_[q[:, 0], np.full(len(q), .82), q[:, 1]], np.tile([0, 1., 0], (len(q), 1)), F, 'white', 'flow', q * .4)
    b.add(lathe(round_prof([(.62, .5), (.5, 1.2), (.34, 1.9), (.3, 4.6), (0, 4.6)], .2, 2), 22, 'cream'))
    for y, R, c, y2 in ((2.0, 1.75, 'mint', .84), (3.25, 1.2, 'yellow', 2.14), (4.3, .72, 'straw', 3.38)):
        b.add(lathe(round_prof([(.3, -.34), (R * .6, -.24), (R, .02), (R + .04, .12), (R - .06, .15), (R * .7, .06), (0, .06)], .06, 2), 34, c), (0, y, 0)); b.add(lathe([(R * .98, .16), (R * .5, .17), (0, .2)], 30, 'white', 'flow'), (0, y, 0)); s = 20 if lite() else 36; a = np.arange(s + 1) * 2 * PI / s; rows = [(R * .9, .17), (R + .05, .2), (R + .14, .08), (R + .18, -.25)] + [(R + .18 + .1 * t, -.25 + (y2 - y + .25) * t) for t in (.5, 1)]; m = round(4 + R * 3.2)
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(rows), axis=0), axis=1))]; e = np.array([-1, -.7, 0, .7, 1]) if not lite() else np.array([-1, 0, 1])
        for k in range(m):  # separate rounded streams, so the coloured bowls show between them
            hw = .30 * (1 + .25 * math.sin(k * 2.7 + y)); A = (k + e * hw) * 2 * PI / m; bul = (1 - e ** 2) * .1; Q = np.concatenate([np.stack([np.cos(A) * (p[0] + bul * (i > 1)), y + p[1] + bul * .3 * (i < 2) - .02 * (i < 2), np.sin(A) * (p[0] + bul * (i > 1))], 1) for i, p in enumerate(rows)]); b.add(mesh(Q, grid(len(rows), len(e)), 'white', 'flow', np.stack([np.tile(e * .13 + k * .37, len(rows)), np.repeat(-l * .45, len(e))], 1), out=(0, y - .5, 0)))
    return b.add(piped([(.3, 0), (.36, .1), (.3, .28), (.2, .42), (.05, .6)], 6, .06, 1, 4, 'milk', 'gloss'), (0, 4.55, 0))
def deck(hx, hz, H):  # wafer cake you can stand on
    b = B(); L, D = 2 * hx, 2 * hz; b.add(rbox(L - .12, H - .1, D - .12, .06, 1, 'cream', 'matte'), (0, H / 2 - .04, 0)); n = 3; t = .52; p = (H - t) / (n - 1)
    for i in range(n): b.add(wbox(L, t, D, .05, s=.62), (0, t / 2 + i * p, 0))
    for i in range(n - 1): b.add(rbox(L - .02, p - t + .06, D - .02, .12, 2, ['rose', 'mintc'][i], 'matte', split=(2, 0, 2)), (0, t + i * p + (p - t) / 2, 0))
    for i, e in enumerate(([(-hx, hz), (hx, hz)], [(hx, -hz), (-hx, -hz)], [(-hx, -hz), (-hx, hz)], [(hx, hz), (hx, -hz)])): b.add(drips(e, False, .15, .8, .045, .66, 20 + i, 'dark', inner=.16, th=.012), (0, H - .001, 0))
    return b
@detail(.65)
def cookiehut():  # kiosk 3.6 x 3.2 x 3
    b = B(); W, D, H = 3.6, 3.2, 2.72; b.add(rbox(W - .06, H, D - .06, .12, 2, 'ginger', 'biscuit', split=(1, 1, 1)), (0, H / 2, 0)).add(rbox(W, .26, D, .1, 2, 'milk'), (0, .13, 0))
    for x in (-1, 1):
        for z in (-1, 1): b.add(candy(H, .34, .34, 'straw', 'white', .6, r=.14), (x * (W / 2 - .15), 0, z * (D / 2 - .15)))
    for k, w in (('+z', W), ('-z', W), ('+x', D), ('-x', D)):
        d = (D if k[1] == 'z' else W) / 2 - .03; n = 7; on(b, puff(o_rrect(w * .62 + .2, 1.1, .22), 1, .05, .03, 'cream'), k, d, 0, 1.68); on(b, puff(o_rrect(w * .62, .92, .18), 1, .03, .02, 'aqua', 'glow'), k, d + .035, 0, 1.68); [on(b, puff(o_rrect(.09 + .07 * (q > 0), .62, .04, 1), 1, .012, .006, 'white'), k, d + .06, q * .16 - w * .17, 1.74) for q in (-1, 1)]; on(b, sym('smile', .3, 'yellow', 'navy', .05), k, d + .055, w * .1, 1.66)
        [on(b, sym('heart' if i % 2 else 'star', .22, 'cream', 'straw' if i % 2 else 'yellow', .05), k, d + .01, (i - 1) * w * .27, .68) for i in range(3)]
        for i in range(n): c = 'straw' if i % 2 else 'white'; on(b, B().add(rbox(w * 1.02 / n, .09, .95, .04, 1, c, 'matte'), rot=(24, 0, 0)).add(cyl(w * .51 / n, .09, .03, 10, c, 'matte', bottom=True), (0, -.22, .42), (24, 0, 0)), k, d + .36, (i - 3) * w / n, 2.5)
        if k[1] == 'z': [on(b, B().add(lathe(round_prof([(0, 0), (.17, 0), (.17, .34), (.1, .4), (0, .4)], .05, 2), 14, c)).add(ball(.12, 10, 5, 'yellow'), (0, .42, 0)), k, d, x, 1.24) for x, c in ((-.8, 'aqua'), (-.36, 'rose'), (.42, 'mint'), (.84, 'grape'))]
    ck = B().add(lathe(round_prof([(0, 0), (2.3, 0), (2.42, .18), (2.25, .42), (0, .55)], .16, 3), 40, 'biscuit', 'biscuit')); r = rn(5)
    for a, l, q in zip(r.uniform(0, 7, 20), np.sqrt(r.uniform(.02, .85, 20)) * 2.1, r.uniform(.16, .27, 20)): ck.add(ball(q, 10, 5, 'dark', y0=0), (math.cos(a) * l, .5 - l * .04, math.sin(a) * l), sc=(1, .7, 1))
    return b.add(ck, (0, 2.78, 0), (7, 0, 0)).add(ck, (.25, 3.32, -.1), (-6, 40, 5), (.72, .9, .72)).add(solid(o_heart(), .55, .22, .08, 'straw'), (.2, 4.25, 0))
def pad_ring(r):  # plate and cream ring under a jelly trampoline
    b = B().add(lathe(round_prof([(r - .28, 0), (r + .02, 0), (r + .04, .06), (r - .05, .12), (r - .22, .1)], .03, 2), 36, 'white', 'jelly')); n = 14
    for i in range(n): a = i * 2 * PI / n; b.add(ball(.085, 10, 6, 'yellow' if i % 2 else 'white', 'jelly', y0=0), (math.cos(a) * (r - .1), .09, math.sin(a) * (r - .1)))
    return b
def jelly(r=.92, h=.55):  # wobbly fluted jelly, origin on the floor
    n = 12; s = n * (3 if lite() else 4); a = np.arange(s) * 2 * PI / s; pr = [(1, 0), (1.0, .12), (.96, .5), (.88, .8), (.74, .96), (.5, 1.0), (.2, .97)]; w = .05 * np.cos(a * n); m = len(pr); q = np.arange(s); return fade(mesh(np.concatenate([np.stack([np.cos(a) * r * (q_ + w * (q_ > .6)), np.full(s, y * h), np.sin(a) * r * (q_ + w * (q_ > .6))], 1) for q_, y in pr] + [[[0, h * .96, 0]]]), np.concatenate([grid(m, s, True), np.stack([np.full(s, m * s), (m - 1) * s + q, (m - 1) * s + (q + 1) % s], 1)]), 'orange', 'jelly', out=(0, h * .3, 0)), '#ff5a12', '#ffb32e', 0, h)
def arrow(): return B().add(solid(chaikin(np.array([(0, .42), (-.44, .0), (-.44, -.26), (0, .14), (.44, -.26), (.44, .0)]), 1), 1, .14, .05, 'white', 'jelly'))
def target(r=1.05):  # bullseye facing +z, hinge (origin) at its bottom edge
    b = B(); b.add(lathe(round_prof([(0, -.1), (r, -.1), (r, .08), (r * .93, .1), (0, .1)], .04, 2), 40, 'straw', 'keep'), (0, r, 0), (90, 0, 0))
    for q, k, z in ((.86, 'white', .1), (.64, 'straw', .125), (.42, 'white', .15), (.24, 'yellow', .175)): b.add(puff(o_circ(40), r * q, .03, .015, k, 'keep'), (0, r, z))
    for i in range(16): a = i * PI / 8; b.add(ball(.07, 8, 5, 'yellow', 'keep', y0=0), (math.cos(a) * r * .93, r + math.sin(a) * r * .93, .1), (90, 0, 0))
    return b.add(puff(o_star(), r * .2, .05, .02, 'orange', 'keep'), (0, r, .2))
def gate():  # 7.3 x 4.4 chocolate door that rises into the lintel. Origin on the floor, middle
    b = B(); W, H = 7.3, 4.38; nx, ny = 6, 4; w, h = (W - .5) / nx, (H - .5) / ny; b.add(rbox(W, H, .5, .1, 2, 'dark'), (0, H / 2, 0)); key_ = np.concatenate([arc(.2, -50, 230, 14)[:, :2] + [0, .12], [[-.09, -.38], [.09, -.38]]])
    for s in (1, -1):
        R = (0, 0 if s > 0 else 180, 0)
        for i in range(nx):
            for j in range(ny): p = (((i + .5) * w - (W - .5) / 2) * s, .25 + (j + .5) * h); b.add(puff(o_rrect(w - .08, h - .08, .12, 2), 1, .12, .09, 'milk'), (*p, s * .22), R).add(puff(o_rrect(w - .5, h - .5, .1, 2), 1, .03, .02, mix('milk', 'caramel', .3)), (*p, s * .335), R)
        for x in (-1, 1): b.add(candy(H, .3, .3, 'straw', 'white', .7, r=.13), (x * (W / 2 - .17), 0, s * .24))
        b.add(puff(HEART, 1.12, .2, .08, 'cream'), (0, 2.25, s * .32), R).add(puff(HEART, .92, .2, .08, 'straw'), (0, 2.27, s * .44), R).add(puff(key_, 1, .04, .015, 'dark'), (0, 2.3, s * .63), R)
    return b
