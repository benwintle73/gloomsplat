# The toys: every layout kind as a glossy rounded toy. Origin = centre of the collision box on the floor, sizes stay inside the box (plus up to 5 cm of relief).
from level_kit import *
RAINBOW = ['coral', 'orange', 'yellow', 'mint', 'blue', 'violet', 'pink']
SIDE = {'+x': ((1, 0), 90), '-x': ((-1, 0), -90), '+z': ((0, 1), 0), '-z': ((0, -1), 180)}
def detail(k):  # builds that part with fewer (or more) sides
    def wrap(f):
        def g(*a, **q):
            old = DET[0]; DET[0] = old * k
            try: return f(*a, **q)
            finally: DET[0] = old
        return g
    return wrap
def on(b, child, side, d, along, y, **k):  # stick a +z facing piece on to a vertical side, d = distance of that side from the middle
    (sx, sz), yaw = SIDE[side]; r = {'+x': (0, -1), '-x': (0, 1), '+z': (1, 0), '-z': (-1, 0)}[side]
    return b.add(child, (sx * d + r[0] * along, y, sz * d + r[1] * along), (0, yaw, 0), **k)
def eyes(s, gap=.3, y=0, z=0, col='navy'):  # button eyes, small highlight
    b = B()
    for x in (-gap, gap): b.add(ball(s, 12, 6, col), (x, y, z), sc=(1, 1.25, .55)); b.add(ball(s * .32, 8, 4, 'white'), (x + s * .3, y + s * .5, z + s * .45))
    return b
def smile(w, r, col='navy', a=(205, 335), z=0, y=0): return tube(arc(w, *a, 7, (0, y, z)), r, 5, col)
def sym(n, s, c='yellow', c2='cream', d=.07):
    b = B(); t = d * .62; e = d - t
    if n == 'star': b.add(puff(o_star(), s, d, col=c)); b.add(puff(o_star(), s * .56, e, col=c2), (0, 0, t + .005))
    elif n == 'heart': b.add(puff(o_heart(), s, d, col=c)); b.add(puff(blob([(0, 0, .5)], n=14), s * .26, e, col=c2), (-s * .42, s * .42, t + .005), (0, 0, 35), sc=(1.4, .7, 1))
    elif n == 'moon': b.add(puff(o_moon(), s, d, col=c)); b.add(puff(o_star(), s * .3, d, col=c2), (s * .52, s * .1, 0))
    elif n == 'cloud': b.add(puff(o_cloud(), s, d, col=c)); [b.add(puff(o_circ(12), s * .13, e, col=c2), (x * s, -.05 * s, t + .005)) for x in (-.3, .05, .4)]
    elif n == 'flower': b.add(puff(o_flower(), s, d, col=c)); b.add(puff(o_circ(16), s * .36, e + .02, col=c2), (0, 0, t))
    elif n == 'sun': b.add(puff(o_gear(10), s, t, col=c)); b.add(puff(o_circ(20), s * .62, e + .02, col=c2), (0, 0, t))
    elif n == 'ball': b.add(puff(o_circ(24), s, t, col=c)); b.add(puff(o_circ(20), s * .74, e, col=c2), (0, 0, t)); b.add(puff(o_star(), s * .5, e, col=c), (0, 0, d - .005))
    elif n == 'duck':
        b.add(puff(blob([(-.1, -.3, .56), (-.62, -.1, .26), (.3, -.25, .5)], n=30), s, t, col=c)); b.add(puff(o_circ(18), s * .42, t + .01, col=c), (.3 * s, .42 * s, 0)); b.add(puff(o_rrect(.46, .22, .1), s, d, col='orange'), (.78 * s, .4 * s, 0)); b.add(puff(o_circ(12), s * .08, e, col='navy'), (.42 * s, .52 * s, t)); b.add(puff(blob([(0, 0, .3), (-.2, .05, .22)], n=18), s, e, col=c2), (-.12 * s, -.24 * s, t))
    elif n == 'rocket':
        o = np.array([(0, 1.1), (-.22, .8), (-.36, .35), (-.36, -.35), (-.26, -.62), (.26, -.62), (.36, -.35), (.36, .35), (.22, .8)]); fin = np.array([(0, 0), (.42, -.42), (.42, -.8), (0, -.55)])
        b.add(puff(chaikin(np.array([(-.17, -.5), (-.25, -.85), (0, -1.12), (.25, -.85), (.17, -.5)]), 2), s, t * .7, col='orange')); b.add(puff(chaikin(o, 1), s, d, col=c)); [b.add(puff(chaikin(fin * [k, 1] if k > 0 else (fin * [-1, 1])[::-1], 1), s, t, col=c2), (k * .26 * s, .12 * s, 0)) for k in (1, -1)]; b.add(puff(o_circ(16), s * .21, e + .015, col=c2), (0, .3 * s, t)); b.add(puff(o_circ(14), s * .13, e, col='sky'), (0, .3 * s, d))
    elif n == 'drop': b.add(puff(chaikin(np.array([(0, 1.15), (-.42, .3), (-.66, -.3), (-.42, -.82), (0, -.98), (.42, -.82), (.66, -.3), (.42, .3)]), 1), s, d, col=c)); b.add(puff(o_circ(12), s * .16, e, col=c2), (-.22 * s, -.4 * s, t + .005), sc=(.8, 1.4, 1))
    elif n == 'smile': b.add(puff(o_circ(26), s, d, col=c)); [b.add(puff(o_circ(12), s * .12, e, col='navy'), (x * s, .22 * s, t + .01), sc=(1, 1.35, 1)) for x in (-.33, .33)]; b.add(tube(arc(s * .5, 205, 335, 7, (0, .06 * s, d)), s * .06, 5, 'navy'))
    elif n == 'fish': b.add(puff(blob([(.15, 0, .55), (-.2, 0, .4), (.4, 0, .4)], n=26), s, d, col=c)); b.add(puff(o_heart(), s * .42, t, col=c2), (-.86 * s, 0, 0), (0, 0, 90)); b.add(puff(o_circ(10), s * .1, e, col='navy'), (.45 * s, .15 * s, t))
    return b
SYMS = ['star', 'duck', 'rocket', 'heart', 'moon', 'cloud', 'flower', 'sun', 'ball', 'drop', 'smile', 'fish']

# ---------------------------------------------------------------- giant toy boxes. Local: x width 2.44, z length L, y 0..2.59
def toybox(L, style, sch, syms, vis, top=True):
    b = B(); W, H = 2.44, 2.56; hx, hz = W / 2, L / 2; body, frame, s1, s2 = sch; sides = [k for k in ('+x', '-x') if k in vis]; ends = [k for k in ('+z', '-z') if k in vis]; ny = max(1, round(L / 1.6)); sp = (1, 1, ny); ZX = lambda k: L if k in ('+x', '-x') else W
    if style == 'chest':  # chunky padded frame, one toy picture per bay
        b.add(rbox(W - .16, H - .1, L - .16, .12, 2, body, split=sp), (0, H / 2, 0)); f = .3; n = max(2, round(L / 3.05)); step = (L - f) / n
        for x in (-1, 1):
            for y in (f / 2, H - f / 2):
                if ('+x' if x > 0 else '-x') in vis or (top and y > 1): b.add(rbox(f, f, L, .11, 2, frame, split=(0, 0, ny)), (x * (hx - f / 2), y, 0))
            if ('+x' if x > 0 else '-x') in vis:
                for k in range(n + 1): b.add(rbox(f, H - .1, f, .11, 2, frame), (x * (hx - f / 2), H / 2, -hz + f / 2 + k * step))
        for z in (-1, 1):
            if ('+z' if z > 0 else '-z') in vis:
                for y in (f / 2, H - f / 2): b.add(rbox(W, f, f, .11, 2, frame), (0, y, z * (hz - f / 2)))
                for x in (-1, 1): b.add(rbox(f, H - .1, f, .11, 2, frame), (x * (hx - f / 2), H / 2, z * (hz - f / 2)))
        for k in sides:
            for i in range(n): on(b, sym(syms[i % len(syms)], .74, s1 if i % 2 else s2, frame), k, hx - .08, -hz + f / 2 + (i + .5) * step, H / 2)
        for k in ends: on(b, sym(syms[-1], .74, s1, frame), k, hz - .08, 0, H / 2)
    elif style == 'blocks':  # a row of building blocks, each its own colour, with a raised round badge
        n = max(2, round(L / 2.44)); w = L / n; cs = [body, s1, frame, s2]
        for i in range(n):
            c = cs[i % len(cs)]; z = -hz + (i + .5) * w; cc = cs[(i + 2) % len(cs)]; b.add(rbox(W - .06, H, w - .02, .24, 2, c, split=(1, 1, 1)), (0, H / 2, z))
            for k in sides: on(b, puff(o_rrect(1.72, 1.8, .4), 1, .035, col=mix(c, 'white', .28)), k, hx - .035, z if k == '-x' else -z, H / 2); on(b, sym(syms[i % len(syms)], .62, cc, 'cream' if cc != 'cream' else body), k, hx - .01, z if k == '-x' else -z, H / 2, sc=(1, 1, .75))
        for k in ends: c = cs[0 if k == '-z' else (n - 1) % len(cs)]; on(b, puff(o_rrect(1.72, 1.8, .4), 1, .035, col=mix(c, 'white', .28)), k, hz - .015, 0, H / 2); on(b, sym(syms[-1], .62, s2 if c != s2 else body), k, hz + .0, 0, H / 2, sc=(1, 1, .7))
    elif style == 'stripe':  # inflated candy ribs with a big badge
        n = max(6, round(L / .68)); w = L / n
        for i in range(n): b.add(rbox(W - .04, H, w + .03, .17, 1, body if i % 2 else frame, split=(0, 1, 0)), (0, H / 2, -hz + (i + .5) * w))
        for k in sides:
            for a in ([-L * .27, L * .27] if L > 9 else [0]): on(b, puff(o_circ(24), 1.0, .05, col=s2), k, hx - .05, a, H / 2); on(b, sym(syms[0], .72, s1, 'cream', .05), k, hx - .005, a, H / 2)
        for k in ends: on(b, puff(o_circ(24), .98, .05, col=s2), k, hz - .03, 0, H / 2); on(b, sym(syms[-1], .72, s1, 'cream', .05), k, hz + .0, 0, H / 2)
    elif style == 'gift':  # wrapped present: ribbon, polka dots, bow
        b.add(rbox(W - .08, H, L - .08, .2, 3, body, split=sp), (0, H / 2, 0)); rw = .5; rib = [0] if L < 9 else [-L / 3.2, 0, L / 3.2]
        for z in rib: b.add(rbox(W, H + .03, rw, .07, 2, frame, split=(0, 1, 0)), (0, H / 2, z))
        b.add(rbox(rw, H + .03, L, .07, 2, frame, split=(0, 1, ny)), (0, H / 2, 0))
        for k in sides:
            sg = 1 if k == '-x' else -1
            for i in range(round(L / .82)):
                for j in range(3):
                    z = -hz + .55 + i * .82 + (j % 2) * .41
                    if z < hz - .3 and min(abs(z - q) for q in rib) > .46: on(b, puff(o_circ(14), .16 if (i + j) % 3 else .22, .035, col=s1 if (i + j) % 2 else s2), k, hx - .045, z * sg, .5 + j * .78)
        for k in ends:
            for x in (-.72, .72):
                for j in range(3): on(b, puff(o_circ(14), .18, .035, col=s1 if j % 2 else s2), k, hz - .045, x, .5 + j * .78)
        if top:
            for z in rib[:: 2 if len(rib) > 1 else 1]: b.add(bow(.95, frame), (0, H, z))
    elif style == 'crayon':  # open carton with a row of fat crayons
        b.add(rbox(W - .04, H * .56, L - .02, .13, 2, body, split=sp), (0, H * .28, 0)); b.add(rbox(W - .7, H * .8, L - .7, .1, 1, mix(body, 'navy', .25)), (0, H * .42, 0)); n = round(L / .62); w = (L - .1) / n; cs = [s1, s2, 'coral', 'mint', 'yellow', 'blue', 'pink', 'orange', 'violet']
        def cray(c): return B().add(lathe([(.29, .4), (.29, 1.19), (.24, 1.22), (.1, 1.6), (0, 1.66)], 9, c, crease=45)).add(lathe([(.297, .84), (.297, 1.0)], 9, 'cream'))
        rows = [(-hx + .33, '-x'), (hx - .33, '+x')]
        for x, k in rows:
            if k in vis or top: [b.add(cray(cs[(i * 4 + (x > 0)) % len(cs)]), (x, .92 - (i * 7 % 3) * .06, -hz + .05 + (i + .5) * w)) for i in range(n)]
        for z, k in ((-hz + .34, '-z'), (hz - .34, '+z')):
            if k in vis: [b.add(cray(cs[(i * 5 + 2) % len(cs)]), (x, .9, z)) for i, x in enumerate((-.3, .3))]
        for k in sides: on(b, puff(o_rrect(L - .7, .84, .36), 1, .03, col=frame), k, hx - .03, 0, .72); [on(b, sym(syms[i % len(syms)], .33, s1 if i % 2 else s2, body, .05), k, hx - .005, (i - (m - 1) / 2) * 1.7, .72) for m in [round(L / 1.9)] for i in range(m)]
        for k in ends: on(b, puff(o_rrect(1.7, .84, .36), 1, .03, col=frame), k, hz - .02, 0, .72); on(b, sym(syms[-1], .34, s1, body, .05), k, hz + .005, 0, .72)
    elif style == 'coach':  # little railway coach: two-tone, round windows, roof lip
        b.add(rbox(W - .06, H * .6, L - .06, .2, 3, body, split=sp), (0, H * .3 + .02, 0)); b.add(rbox(W - .1, H * .62, L - .1, .26, 3, frame, split=sp), (0, H * .69, 0)); b.add(rbox(W, .2, L, .1, 2, s1, split=(0, 0, ny)), (0, H * .46, 0)); b.add(rbox(W, .24, L, .12, 2, s2, split=(0, 0, ny)), (0, H - .12, 0)); n = max(2, round(L / 2.05)); st = L / n
        win = B().add(torus(.44, .085, 16, 5, s1, a0=0), rot=(90, 0, 0)).add(ball(.43, 14, 6, 'sky', y0=0), rot=(90, 0, 0), sc=(1, .16, 1)).add(puff(o_rrect(.16, .4, .07), 1, .02, col='white'), (-.14, .06, .055), (0, 0, -28))
        for k in sides:
            for i in range(n): on(b, win, k, hx - .05, -hz + (i + .5) * st, H * .73, sc=(1, 1, .8)); i % 2 == 0 and on(b, sym(syms[i % len(syms)], .36, s2, 'cream', .055), k, hx - .035, -hz + (i + .5) * st, .56)
        for k in ends: on(b, win, k, hz - .05, 0, H * .73, sc=(1, 1, .8)); on(b, sym(syms[-1], .38, s2, 'cream', .055), k, hz - .035, 0, .56)
    elif style == 'quilt':  # soft padded cushions stitched in a check
        nz, ny_ = round(L / 1.28), 2; w, h = L / nz, H / ny_
        b.add(rbox(W - .3, H - .2, L - .3, .1, 1, frame), (0, H / 2, 0))
        for i in range(nz):
            for j in range(ny_):
                c = [body, s1, frame, s2][(i + 2 * j + (i // 2) * j) % 4]; b.add(rbox(W - .02, h - .02, w - .02, .2, 2, c, 'matte'), (0, (j + .5) * h, -hz + (i + .5) * w))
                for k in sides: on(b, puff(o_circ(8), .1, .05, .04, 'cream'), k, hx - .02, (-hz + (i + .5) * w) * (1 if k == '-x' else -1), (j + .5) * h, sc=(1, 1, .5)) if (i + 2 * j) % 4 else on(b, sym(syms[(i + j) % len(syms)], .36, 'cream' if c != 'cream' else s1, c, .05), k, hx - .035, (-hz + (i + .5) * w) * (1 if k == '-x' else -1), (j + .5) * h)
        for k in ends:
            for x in (-.62, .62):
                for j in range(2): on(b, sym(syms[(j + (x > 0)) % len(syms)], .4, 'cream' if (j + (x > 0)) % 2 else s2, body, .05), k, hz - .035, x, (j + .5) * h)
    return b
STYLES = ['chest', 'blocks', 'stripe', 'gift', 'crayon', 'coach', 'quilt']
def bow(s, c):
    b = B(); loop = lambda k: solid(chaikin(np.array([(0, .06), (.2, .3), (.62, .5), (.95, .3), (.95, -.02), (.6, -.1), (.2, -.06), (0, -.06)]) * [k, 1] if k > 0 else np.array([(0, .06), (.2, .3), (.62, .5), (.95, .3), (.95, -.02), (.6, -.1), (.2, -.06), (0, -.06)])[::-1] * [-1, 1], 2), s, .5 * s, .16 * s, c)
    for k in (1, -1): b.add(loop(k), (0, .1 * s, 0), (0, 25 * k, 8 * k))
    return b.add(ball(.22 * s, 14, 8, c), (0, .16 * s, 0), sc=(1, .9, 1.3))

# ---------------------------------------------------------------- street furniture
def bumper(v):  # 3.0 x .6 x 1.05
    b = B(); cs = [('coral', 'cream'), ('blue', 'yellow'), ('mint', 'cream'), ('pink', 'violet'), ('orange', 'sky')][v % 5]
    if v % 3 == 0:  # fat foam bar in candy bands on two feet
        n = 7; [b.add(rbox(3.0 / n + .02, .8, .58, .16, 3, cs[i % 2], 'matte'), (-1.5 + (i + .5) * 3 / n, .63, 0)) for i in range(n)]; [b.add(rbox(.5, .3, .6, .12, 2, 'navy', 'matte'), (x, .15, 0)) for x in (-1.0, 1.0)]
        for s in ('+z', '-z'): on(b, sym('star', .3, cs[1], cs[0], .04), s, .285, 0, .63)
    elif v % 3 == 1:  # three stacked pool noodles held by straps
        for i, (y, z) in enumerate([(.2, 0), (.53, 0), (.85, 0)]): b.add(tube([(-1.3, y, z), (-.5, y, z), (.5, y, z), (1.3, y, z)], .2, 14, [cs[0], cs[1], 'cream'][i], 'matte'), sc=(1, 1, 1.4))
        for x in (-.95, .95): b.add(rbox(.24, 1.04, .6, .1, 2, 'navy' if v % 2 else cs[0]), (x, .52, 0)); [b.add(ball(.07, 10, 4, 'yellow'), (x, y, z * .3), sc=(1, 1, .4)) for y in (.3, .75) for z in (-1, 1)]
    else:  # caterpillar cushions
        n = 6; [b.add(ball(.36, 18, 10, [cs[0], cs[1]][i % 2], 'matte'), (-1.13 + i * .452, .5 + .02 * (i % 2), 0), sc=(1, 1.45, .84)) for i in range(n)]; [b.add(rbox(.3, .2, .6, .1, 2, 'navy', 'matte'), (-1.1 + i * 1.1, .1, 0)) for i in range(3)]
        for q in (-.12, .12): b.add(tube([(-1.2, .9, q), (-1.24, 1.12, q * 1.5)], .025, 6, 'navy')); b.add(ball(.06, 8, 5, 'yellow'), (-1.24, 1.15, q * 1.5))
        for s in ('+z', '-z'): on(b, eyes(.06, .12), s, .29, 1.18 if s == '-z' else -1.18, .66); on(b, smile(.13, .02), s, .29, 1.18 if s == '-z' else -1.18, .58)
    return b
def block(v, h=1.3):  # 1.6 cube-ish toy block
    b = B(); c = ['coral', 'blue', 'yellow', 'mint', 'violet', 'pink', 'orange'][v % 7]; f = ['cream', 'yellow', 'cream', 'cream', 'lemon', 'cream', 'blue'][v % 7]; b.add(rbox(1.5, h - .08, 1.5, .1, 2, c, split=(1, 1, 1)), (0, h / 2, 0)); w = .24
    for x in (-1, 1):
        for z in (-1, 1): b.add(rbox(w, h, w, .1, 3, f), (x * (.8 - w / 2), h / 2, z * (.8 - w / 2)))
    for y in (w / 2, h - w / 2):
        for x in (-1, 1): b.add(rbox(w, w, 1.58, .1, 2, f), (x * (.8 - w / 2), y, 0)); b.add(rbox(1.58, w, w, .1, 2, f), (0, y, x * (.8 - w / 2)))
    for i, s in enumerate(SIDE): on(b, sym(SYMS[(v * 5 + i * 2) % 12], .4, ['yellow', 'cream', 'coral', 'pink', 'mint', 'blue', 'yellow'][(v + i % 2) % 7] if True else 0, 'cream', .07), s, .75, 0, h / 2)
    return b.add(sym(SYMS[(v * 3 + 1) % 12], .42, 'cream', c, .06), (0, h - .045, 0), (-90, 0, 0))
def books(h, v):  # 1.3 square stack of picture books / puzzle pieces
    b = B(); y = 0; i = 0; cs = ['blue', 'coral', 'mint', 'yellow', 'violet', 'orange', 'pink']; rng = np.random.default_rng(v)
    if v % 2:
        n = 5; t = h / n; o = jig()
        for i in range(n): b.add(puff(o, .6, t - .01, .05, cs[(i * 3 + v) % 7]), (0, y, 0), (-90, 90 * i + rng.uniform(-6, 6), 0)); y += t
        return b
    while y < h - .05:
        t = min([.2, .26, .17, .3][(i + v) % 4], h - y); t = h - y if h - y - t < .12 else t; w, d = (1.24, 1.04) if i % 2 else (1.12, 1.24); a = rng.uniform(-7, 7) if i else 0; c = cs[(i * 2 + v) % 7]; k = B().add(rbox(w, .045, d, .02, 1, c), (0, .023, 0)).add(rbox(w, .045, d, .02, 1, c), (0, t - .023, 0)).add(rbox(.1, t, d, .045, 2, c), (-w / 2 + .05, t / 2, 0)).add(rbox(w - .1, t - .07, d - .08, .02, 1, 'cream', 'matte'), (0, t / 2, 0))
        for q in (-.3, .3): k.add(rbox(.02, t * .92, .07, .009, 1, 'yellow'), (-w / 2, t / 2, q * d))
        if y + t >= h - .06: k.add(B().add(quad(w * .84, d * .84, 'book' + str(v // 2 % 3))), (.03, t + .003, 0), (-90, 90, 0) if 0 else (-90, 0, 0))
        b.add(k, (0, y, 0), (0, a, 0)); y += t; i += 1
    return b
def jig():  # puzzle piece outline
    p = []; 
    for q in range(4):
        a = q * PI / 2; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); s = 1 if q % 2 else -1; e = [(1, -.92), (1, -.3)] + [(1 + s * (.13 + .2 * math.sin(t)), -.24 * math.cos(t)) for t in np.linspace(.0, PI, 7)] + [(1, .3), (1, .92)]; e = [(x - .17, y * .83) for x, y in e]; p += [R @ np.array(k) for k in e]
    return np.array(p)
def pot(r, h, c, full=True):  # paint pot with drips and a wire handle
    b = B().add(cyl(r, h, .035, 20, 'cream')).add(lathe([(r + .012, h * .16), (r + .012, h * .74)], 20, c)); b.add(torus(r - .01, .035, 20, 6, 'cream'), (0, h - .02, 0)); b.add(lathe([(r - .045, h + .012), (0, h + .03)], 18, c))
    for a, l in ((20, .3), (75, .16), (120, .4), (200, .22), (255, .36), (310, .18)): x, z = math.cos(math.radians(a)), math.sin(math.radians(a)); b.add(tube([(x * (r - .05), h + .01, z * (r - .05)), (x * (r + .015), h, z * (r + .015)), (x * (r + .025), h - l * .5 * h, z * (r + .025)), (x * (r + .025), h - l * h, z * (r + .025))], [.045, .05, .04, .052], 8, c))
    return b
@detail(.85)
def pots(v):  # 1.5 x 1.2 x 1.0
    c = [('coral', 'blue', 'yellow'), ('mint', 'pink', 'orange'), ('violet', 'yellow', 'coral')][v % 3]; return B().add(pot(.37, .98, c[0]), (-.36, 0, -.2), (0, 40, 0)).add(pot(.35, .8, c[1]), (.38, 0, -.22), (0, 170, 0)).add(pot(.27, .56, c[2]), (.04, 0, .31), (0, 90, 0)).add(tube([(-.5, .06, .36), (-.42, .3, .3), (-.3, .8, .12)], [.05, .05, .035], 8, 'wood', 'matte'))
def key(s, c='yellow'):  # wind-up key, shaft along +z from the origin
    b = B().add(cyl(.09 * s, .5 * s, .02, 12, c, bottom=True), rot=(90, 0, 0)); o = chaikin(np.array([(0, .16), (.3, .38), (.72, .42), (.98, .16), (.98, -.16), (.72, -.42), (.3, -.38), (0, -.16)]), 1)
    for k in (0, 180): b.add(torus(.3 * s, .1 * s, 18, 8, c), (.36 * s * (1 if k else -1), 0, .6 * s), (90, 0, 0), sc=(1.15, 1, 1))
    return b.add(ball(.15 * s, 12, 6, c), (0, 0, .6 * s))
@detail(.85)
def digger():  # 1.5 x 3.0 x 2.1, front +z. The key is a separate moving part
    b = B()
    for x in (-1, 1):
        b.add(solid(o_rrect(2.1, .72, .34, 5), 1, .4, .1, 'navy', 'matte'), (x * .54, .37, -.25), (0, 90, 0)); [b.add(cyl(.2, .06, .03, 14, 'mint'), (x * .72, .37, z), (0, 0, -90 * x)) for z in (-.85, -.25, .35)]
    b.add(rbox(1.16, .62, 1.75, .2, 3, 'yellow'), (0, .98, -.35)); b.add(rbox(1.0, .2, 1.9, .08, 2, 'orange'), (0, .7, -.25)); b.add(rbox(1.02, .16, 1.1, .08, 2, 'coral'), (0, 2.02, -.45))
    for x in (-.42, .42):
        for z in (-.88, 0): b.add(tube([(x, 1.2, z), (x, 2.0, z)], .055, 8, 'cream'))
    b.add(rbox(.6, .5, .5, .14, 2, 'coral', 'matte'), (0, 1.42, -.6)); b.add(tube([(0, 1.1, .25), (0, 1.75, .55), (0, 1.55, 1.0), (0, .72, 1.1)], [.14, .13, .12, .1], 10, 'orange')); b.add(ball(.17, 12, 8, 'cream'), (0, 1.73, .62))
    sc_ = B().add(lathe(round_prof([(.12, -.55), (.42, -.55), (.42, .55), (.12, .55)], .05), 14, 'coral', a0=-20, a1=170), rot=(0, 0, 90)); b.add(sc_, (0, .5, 1.02), (0, 0, 0)); [b.add(cone(.07, .2, .03, 8, 'cream'), (x, .32, 1.38), (60, 0, 0)) for x in (-.4, -.13, .13, .4)]
    b.add(eyes(.09, .28), (0, 1.12, .52)); b.add(smile(.2, .028), (0, 1.05, .53)); return b
def musicbox():  # 2.0 x 3.6 x 1.7, spinner on top is separate
    b = B().add(rbox(1.96, 1.05, 3.56, .16, 3, 'violet', split=(1, 1, 2)), (0, .62, 0)); b.add(rbox(2.0, .2, 3.6, .09, 2, 'yellow'), (0, .12, 0)); b.add(rbox(2.0, .18, 3.6, .09, 2, 'cream'), (0, 1.13, 0)); b.add(cyl(.86, .14, .06, 28, 'pink'), (0, 1.2, 0)); b.add(torus(.86, .06, 28, 8, 'yellow'), (0, 1.24, 0))
    for s in ('+x', '-x'):
        for i, n in enumerate(['moon', 'star', 'moon']): on(b, sym(n, .34 if i != 1 else .42, 'yellow' if i != 1 else 'pink', 'cream', .06), s, .97, (i - 1) * 1.08, .62)
        [on(b, ball(.05, 8, 4, 'cream'), s, .98, (i - 5) * .33, .28) for i in range(11)]
    on(b, sym('heart', .38, 'coral', 'cream', .06), '+z', 1.77, 0, .62); return b
def dancer():  # turns on the music box: a star on a spring with two bobbles
    b = B().add(cyl(.5, .1, .04, 24, 'cream')); h = np.linspace(0, 6 * PI, 50); b.add(tube(np.stack([np.cos(h) * .09, .1 + h / (6 * PI) * .3, np.sin(h) * .09], 1), .02, 5, 'yellow')); s = solid(o_star(), .34, .2, .09, 'yellow'); b.add(s, (0, .4 + .3, 0)); 
    for z in (1, -1): b.add(eyes(.04, .1), (0, .73, z * .1), (0, 0 if z > 0 else 180, 0)); b.add(smile(.09, .013), (0, .71, z * .1), (0, 0 if z > 0 else 180, 0))
    for x in (-1, 1): b.add(ball(.1, 12, 6, 'coral' if x > 0 else 'mint'), (x * .4, .2, 0))
    return b
def reel(v):  # 1.9 x 1.2 x 1.5, axis along z: cotton reel resting in a cradle
    c = ['coral', 'mint'][v % 2]; b = B()
    p = [(.2, -.6), (.74, -.6), (.74, -.42), (.5, -.36)]; b.add(lathe(round_prof([(0, -.58), (.72, -.58), (.72, -.38), (.46, -.36), (.46, .36), (.72, .38), (.72, .58), (0, .58)], [0, .08, .08, .02, .02, .08, .08, 0]), 26, 'wood', 'matte'), (0, .75, 0), (90, 0, 0))
    y = np.linspace(-.34, .34, 40); b.add(lathe(np.stack([.6 + .025 * np.abs(np.sin(np.linspace(0, 9 * PI, 40))), y], 1), 24, c, 'matte'), (0, .75, 0), (90, 0, 0)); [b.add(puff(o_circ(18), .3, .03, col='cream'), (0, .75, z * .575), (0, 0 if z > 0 else 180, 0)) for z in (1, -1)]; [b.add(sym('star', .22, c, 'cream', .04), (0, .75, z * .6), (0, 0 if z > 0 else 180, 0)) for z in (1, -1)]
    for x in (-1, 1): b.add(rbox(.34, .34, 1.16, .12, 2, 'yellow'), (x * .76, .17, 0))
    return b
def peg(v):  # .7 square, .75 high
    c = RAINBOW[(v * 3) % 7]; return B().add(lathe(round_prof([(0, 0), (.34, 0), (.34, .1), (.2, .2), (.13, .42), (.24, .46), (.12, .5), (0, .5)], [0, .05, .05, .06, .06, .03, .03, 0], 3), 20, c)).add(ball(.2, 18, 10, c), (0, .56, 0))
def jackbox():  # 2.2 x 1.6 x 1.3; spring head separate
    b = B(); h = 1.18; b.add(rbox(2.1, h, 1.5, .1, 2, 'coral', split=(1, 1, 1)), (0, h / 2 + .02, 0))
    for y in (.12, h - .06): b.add(rbox(2.2, .22, 1.6, .1, 2, 'yellow'), (0, y, 0))
    for x in (-1, 1): [b.add(rbox(.22, h, .22, .1, 2, 'yellow'), (x * .99, h / 2, z * .69)) for z in (-1, 1)]
    for s, d in (('+z', .75), ('-z', .75)): on(b, sym('sun', .4, 'yellow', 'cream', .05), s, d, 0, .6); [on(b, puff(o_circ(12), .13, .04, col='mint' if i % 2 else 'sky'), s, d, x, y) for i, (x, y) in enumerate([(-.68, .85), (.68, .85), (-.68, .36), (.68, .36)])]
    for s in ('+x', '-x'): on(b, sym('star', .36, 'blue', 'cream', .05), s, 1.05, 0, .6)
    b.add(rbox(2.1, .1, 1.5, .045, 2, 'blue'), (0, 1.86, -.76), (-86, 0, 0)) ; return b
def jackhead():  # origin at the box lid: spring and a jolly star-hatted sun
    b = B(); h = np.linspace(0, 10 * PI, 90); b.add(tube(np.stack([np.cos(h) * .3, h / (10 * PI) * .9, np.sin(h) * .3], 1), .045, 6, 'violet')); b.add(ball(.5, 24, 14, 'yellow'), (0, 1.35, 0))
    for k in range(9): a = k * 40; b.add(cone(.13, .26, .06, 10, 'orange'), (math.cos(math.radians(a)) * .46, 1.35 + math.sin(math.radians(a)) * .46, 0), (0, 0, a - 90))
    for z in (1, -1): r = (0, 0 if z > 0 else 180, 0); b.add(eyes(.075, .17), (0, 1.43, z * .46), r); b.add(smile(.2, .028), (0, 1.4, z * .47), r); [b.add(ball(.075, 10, 5, 'pink'), (x * .3, 1.27, z * .38), sc=(1, .7, .5)) for x in (-1, 1)]
    return b.add(cone(.24, .5, .05, 16, 'blue'), (0, 1.78, 0)).add(ball(.1, 10, 6, 'cream'), (0, 2.3, 0))
def little(n):  # small shelf toys, about .5 m, origin on the floor
    b = B(); c = RAINBOW[n % 7]; c2 = RAINBOW[(n + 3) % 7]; k = n % 8
    if k == 0: [b.add(torus(.24 - i * .035, .062, 18, 8, RAINBOW[(i + n) % 7]), (0, .06 + i * .11, 0)) for i in range(4)]; b.add(ball(.09, 12, 6, 'coral'), (0, .5, 0)); b.add(cyl(.26, .03, .01, 18, 'wood', 'matte'))
    elif k == 1: b.add(ball(.26, 18, 9, colf=lambda i: [c, 'cream', c2][i // 3 % 3]), (0, .26, 0), (0, 0, 20)); b.add(cyl(.06, .02, .01, 10, 'cream'), (-.09, .505, 0), (0, 0, 20))
    elif k == 2:  # duck
        b.add(ball(.24, 18, 10, 'yellow'), (0, .2, -.02), sc=(.85, .8, 1.15)); b.add(ball(.16, 16, 8, 'yellow'), (0, .44, .12)); b.add(ball(.07, 10, 6, 'orange'), (0, .42, .28), sc=(1.2, .5, 1)); b.add(eyes(.026, .075), (0, .49, .24)); b.add(cone(.08, .16, .04, 8, 'yellow'), (0, .26, -.26), (-50, 0, 0))
    elif k == 3:  # car
        b.add(rbox(.34, .16, .56, .07, 3, c), (0, .17, 0)); b.add(rbox(.28, .16, .28, .07, 3, 'cream'), (0, .29, -.03)); [b.add(cyl(.09, .07, .02, 12, 'navy', 'matte', bottom=True), (x * .14, .09, z), (0, 0, -90 * x)) for x in (-1, 1) for z in (-.17, .17)]; b.add(eyes(.035, .1, col='white'), (0, .19, .28))
    elif k == 4:  # rocket
        b.add(lathe(round_prof([(0, .08), (.12, .08), (.17, .25), (.1, .5), (0, .62)], [0, .03, .1, .1, 0], 4), 16, 'cream')); b.add(cone(.105, .17, .03, 14, c), (0, .47, 0)); [b.add(solid(chaikin(np.array([(0, 0), (.16, -.12), (.16, -.24), (0, -.14)]), 1), 1, .04, .015, c), (0, .28, 0), (0, a, 0)) for a in (0, 120, 240)] ; b.add(torus(.055, .015, 12, 6, c2), (0, .34, .14), (80, 0, 0))
    elif k == 5: [b.add(rbox(.22, .22, .22, .04, 2, RAINBOW[(n + i) % 7]), (x, y, 0), (0, r, 0)) for i, (x, y, r) in enumerate([(-.13, .11, 5), (.13, .11, -8), (0, .33, 20)])]
    elif k == 6:  # robot
        b.add(rbox(.3, .28, .22, .06, 2, c), (0, .26, 0)); b.add(rbox(.24, .18, .2, .06, 2, 'cream'), (0, .5, 0)); b.add(eyes(.03, .06), (0, .51, .1)); [b.add(tube([(x * .16, .34, 0), (x * .24, .26, .03), (x * .24, .16, .06)], .035, 8, c2)) for x in (-1, 1)]; [b.add(rbox(.1, .14, .16, .04, 2, 'navy'), (x * .08, .07, .02)) for x in (-1, 1)]; b.add(ball(.035, 8, 5, 'coral'), (0, .64, 0)); b.add(puff(o_heart(), .06, .02, col='yellow'), (0, .28, .11))
    else: b.add(solid(o_star(), .28, .16, .07, c), (0, .28, 0)); b.add(eyes(.032, .08), (0, .3, .08)); b.add(smile(.07, .011), (0, .29, .082))
    return b
@detail(.72)
def shelves():  # rack 1.2 x 7.2 x 4.4, open side -x. The belt at 2.62 is a moving part
    b = B(); n = 3; w = 7.2
    for i in range(n + 1): b.add(rbox(1.2, 4.4, .22, .08, 2, ['violet', 'mint'][i % 2], split=(0, 2, 0)), (0, 2.2, -3.5 + i * 7 / 3))
    for y, c in ((.12, 'yellow'), (1.3, 'yellow'), (2.42, 'navy'), (3.55, 'yellow'), (4.32, 'coral')): b.add(rbox(1.12, .18, 7.12, .07, 2, c, split=(0, 0, 4)), (0, y, 0))
    b.add(rbox(.1, 4.2, 7.0, .04, 1, 'lilac', split=(0, 3, 5)), (.5, 2.2, 0)); k = 0
    for y in (.21, 1.39, 3.64):
        for z in range(9):
            if (z * 7 + int(y * 10)) % 9 > 7: continue
            b.add(little(k * 3 + int(y * 7)), (-.1, y, -3.1 + z * .775), (0, -90 + (k * 37) % 50 - 25, 0), sc=1.35); k += 1
    return b
# ---------------------------------------------------------------- bigger one-offs
@detail(.85)
def booth():  # 3.2 x 4.0 x 3.0 ticket booth
    b = B().add(rbox(3.16, 1.2, 3.96, .14, 2, 'coral', split=(2, 1, 2)), (0, .6, 0)); b.add(rbox(3.0, 1.9, 3.8, .14, 2, 'cream', split=(2, 1, 2)), (0, 2.0, 0)); b.add(rbox(3.24, .16, 4.04, .08, 2, 'yellow'), (0, 1.22, 0))
    for s, d, w in (('+z', 1.9, 2.0), ('-z', 1.9, 2.0), ('+x', 1.5, 2.7), ('-x', 1.5, 2.7)):
        on(b, puff(o_rrect(w + .3, 1.08, .3), 1, .07, col='blue'), s, d - .02, 0, 1.86); on(b, puff(o_rrect(w, .8, .2), 1, .03, .03, col='sky'), s, d + .045, 0, 1.86); [on(b, puff(o_rrect(.12, .7, .06), 1, .012, col='white'), s, d + .07, w * k, 1.86, ) for k in (-.3, -.22)]
        for k in range(5 if w < 2.5 else 7): m = (5 if w < 2.5 else 7); on(b, sym('star' if k % 2 else 'heart', .2, 'yellow' if k % 2 else 'cream', 'coral', .05), s, d + .06, (k - (m - 1) / 2) * .52, .64)
        L = w + 1.5; n = round(L / .45); st = L / n  # striped scalloped awning
        for k in range(n):
            c = 'coral' if k % 2 else 'cream'; x = (k + .5) * st - L / 2; aw = B().add(tube([(0, .62, -.1), (0, .5, .34), (0, .24, .66), (0, .02, .74)], st * .5, 8, c, 'matte', caps=False), sc=(1, 1, 1)); on(b, aw, s, d - .08, x, 2.42); on(b, ball(st * .5, 12, 5, c, 'matte'), s, d + .66, x, 2.44)
    b.add(rbox(3.7, .22, 4.5, .1, 2, 'yellow'), (0, 3.08, 0)); b.add(rbox(1.6, .5, 2.2, .2, 3, 'coral'), (0, 3.4, 0)); [b.add(sym('star', .95, 'yellow', 'cream', .2), (0, 4.4, z * .02), (0, 0 if z > 0 else 180, 0)) for z in (1, -1)]; return b
def wheel(r, w, c='coral'): return B().add(lathe(round_prof([(0, 0), (r, 0), (r, w), (0, w)], w * .3, 4), 24, 'navy', 'matte')).add(cyl(r * .56, w + .03, .03, 18, 'cream')).add(ball(r * .26, 14, 5, c, y0=0), (0, w + .02, 0), sc=(1, .7, 1))
@detail(.85)
def truck():  # 2.6 x 11.2 x 3.6, cab toward +z
    b = B(); H = 3.52
    b.add(rbox(2.52, 2.78, 7.5, .3, 3, 'cream', split=(1, 2, 4)), (0, H - 1.39, -1.8)); b.add(rbox(2.3, .34, 10.9, .12, 2, 'navy'), (0, .66, -.05))
    for s in ('+x', '-x'):
        sg = -1 if s == '+x' else 1
        for i, c in enumerate(RAINBOW[:5]): on(b, tube(np.r_[arc(.75 + i * .2, 180, 0, 14, (0, 0, 0))], .1, 8, c), s, 1.25, sg * -1.8 + 0, 1.35, sc=(1, 1, .5))
        [on(b, sym('cloud', .55, 'white', 'sky', .07), s, 1.24, sg * -1.8 + x, 1.3) for x in (-1.2, 1.2)]; [on(b, sym('star', .3, 'yellow', 'cream', .06), s, 1.25, sg * -1.8 + x, y) for x, y in ((-2.7, 2.7), (2.7, 2.8), (-3.0, 1.7), (3.1, 1.5))]
        for z in (-4.4, -3.1, 3.55): b.add(wheel(.56, .36, 'coral'), (sg * (-.96 if z > 0 else -.84), .57, z), (0, 0, -90 * -sg))
        on(b, puff(o_rrect(1.15, .95, .28), 1, .05, col='sky'), s, 1.24, sg * 3.75, 2.05); on(b, sym('flower', .32, 'yellow', 'coral', .05), s, 1.27, sg * 3.6, 1.25)
    b.add(rbox(2.56, 1.3, 3.1, .3, 3, 'blue', split=(1, 1, 1)), (0, 1.32, 3.95)); b.add(rbox(2.5, 1.6, 2.4, .42, 4, 'blue', split=(1, 1, 1)), (0, 2.15, 3.35)); b.add(rbox(2.3, .3, 2.0, .14, 2, 'yellow'), (0, 3.0, 3.3))
    b.add(puff(o_rrect(2.0, .98, .3), 1, .06, col='sky'), (0, 2.22, 4.5), (-3, 0, 0)); [b.add(puff(o_rrect(.16, .8, .07), 1, .02, col='white'), (x, 2.24, 4.56), (-3, 0, -18)) for x in (-.62, -.36)]
    b.add(rbox(2.6, .36, .34, .16, 3, 'yellow'), (0, .72, 5.42)); [b.add(ball(.24, 16, 8, 'lemon'), (x, 1.42, 5.42), sc=(1, 1, .6)) for x in (-.82, .82)]; [b.add(torus(.24, .05, 18, 6, 'cream'), (x, 1.42, 5.46), (90, 0, 0)) for x in (-.82, .82)]; b.add(smile(.42, .055, 'cream'), (0, 1.5, 5.49))
    [b.add(rbox(1.15, 2.2, .1, .05, 2, c), (x, 2.05, -5.56)) for x, c in ((-.6, 'coral'), (.6, 'coral'))]; [b.add(ball(.1, 10, 5, 'yellow'), (x, 2.0, -5.6)) for x in (-.14, .14)]; return b
def cradle():  # 2.6 x 8.4 x 1.25: cushioned nest for the Rainbow Engine
    b = B().add(rbox(2.5, .6, 7.4, .2, 3, 'violet', split=(1, 0, 4)), (0, .5, 0)); [b.add(wheel(.3, .2, 'yellow'), (x * 1.08, .3, z), (0, 0, -90 * x)) for x in (-1, 1) for z in (-3.3, -1.1, 1.1, 3.3)]
    for z in range(6): b.add(rbox(2.5, .5, 1.04, .2, 3, 'pink' if z % 2 else 'cream', 'matte'), (0, 1.0, -2.65 + z * 1.06))
    for z in (-1, 1): b.add(rbox(2.6, 1.25, .62, .24, 3, 'yellow'), (0, .625, z * 3.86)); b.add(sym('star', .42, 'coral', 'cream', .06), (0, .66, z * 4.13), (0, 0 if z > 0 else 180, 0))
    return b
def engine():  # the Rainbow Engine, 2.4 x 2.6 x 6.0. Origin at the bottom. Fan, gear and rings can spin: see engine_fan
    b = B().add(rbox(2.3, .5, 5.8, .2, 3, 'cream'), (0, .27, 0)); b.add(rbox(2.4, .16, 5.96, .08, 2, 'coral'), (0, .42, 0))
    for i, c in enumerate(RAINBOW): b.add(lathe(round_prof([(.3, 0), (.84, 0), (.84, .5), (.3, .5)], .16, 4), 28, c), (0, 1.38, -1.75 + i * .5), (90, 0, 0))
    for z in (-1.95, 1.95): b.add(lathe(round_prof([(0, -.16), (.98, -.16), (.98, .16), (0, .16)], .13, 4), 30, 'yellow'), (0, 1.38, z), (90, 0, 0)); 
    for z in (-1.95, 1.95): b.add(rbox(1.7, .9, .34, .14, 2, 'violet'), (0, .85, z))
    b.add(ball(.8, 26, 12, 'sky', y0=0), (0, 1.38, 2.08), (90, 0, 0), sc=(1, .75, 1)); b.add(eyes(.12, .26), (0, 1.5, 2.6)); b.add(smile(.3, .04), (0, 1.42, 2.62))
    b.add(tube(np.array([(0, 1.4, -2.1), (0, 1.5, -2.5), (0, 2.0, -2.6), (0, 2.3, -2.6)]), [.2, .2, .2, .22], 14, 'cream')); b.add(lathe(round_prof([(.2, 0), (.26, .12), (.52, .3), (.5, .34), (.2, .14)], .04), 20, 'yellow'), (0, 2.22, -2.6)); b.add(torus(.98, .1, 26, 8, 'violet'), (0, 1.38, 0), (90, 0, 0)) if 0 else None
    b.add(tube([(0, 2.2, -.9), (0, 2.52, -.7), (0, 2.52, .7), (0, 2.2, .9)], .11, 12, 'navy'))
    for s in ('+x', '-x'):
        for k in range(3): on(b, B().add(torus(.15, .04, 16, 6, 'yellow'), rot=(90, 0, 0)).add(puff(o_circ(16), .14, .03, col='cream')).add(puff(o_rrect(.03, .12, .012), 1, .02, col='coral'), (.02, .03, .02), (0, 0, 40 * k - 40)), s, 1.17, -1.5 + k * 1.5, .28)
    return b
def engine_glow(): return B().add(torus(1.0, .06, 28, 8, 'lemon', 'glow'), (0, 1.38, -1.95), (90, 0, 0)).add(torus(1.0, .06, 28, 8, 'lemon', 'glow'), (0, 1.38, 1.95), (90, 0, 0))
def fan(): b = B(); [b.add(solid(chaikin(np.array([(0, .05), (.35, .3), (.8, .22), (.8, -.05), (.35, -.12), (0, -.05)]), 1), .62, .07, .03, RAINBOW[i]), (0, 0, 0), (14, 0, i * 72)) for i in range(5)]; return b.add(ball(.13, 12, 8, 'yellow'))
def pinwheel(R=1.9, cs=('coral', 'yellow', 'mint', 'blue', 'pink', 'violet')):  # spins about z
    b = B(); n = len(cs)
    for i in range(n): p = chaikin(np.array([(0, 0), (.08, .5), (.42, .98), (.62, .72), (.5, .3), (.2, .02)]), 2); b.add(solid(p, R, .16 * R * .5, .05 * R, cs[i]), rot=(0, 16, i * 360 / n))
    return b.add(ball(.16 * R, 16, 10, 'cream'), (0, 0, .05)).add(sym('star', .1 * R, 'coral', 'cream', .05), (0, 0, .15 * R))
def candy(h, w, d, c1, c2, pitch=1.7, n=12, r=.22):  # candy-striped post: rounded rectangle section with slanted bands
    o = o_rrect(w, d, r, 4); m = len(o); per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(o, -1, 0) - o, axis=1))]; T = per[-1]; b = B(); e = np.roll(o, -1, 0) - np.roll(o, 1, 0); nn = np.stack([e[:, 1], -e[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; k = max(1, round(T / pitch)); pitch = T / k; bands = int(np.ceil((h + T) / (pitch / 2))) + 1
    oo = np.r_[o, o[:1]]; no = np.r_[nn, nn[:1]]
    for j in range(-1, bands):
        y0 = j * pitch / 2 - T + per; ys = [np.clip(y0 + pitch / 2 * t, 0, h) for t in (0, 1)]
        if np.all(ys[1] - ys[0] < 1e-5): continue
        P = np.concatenate([np.c_[oo[:, 0], y, oo[:, 1]] for y in ys]); N = np.concatenate([np.c_[no[:, 0], np.zeros(m + 1), no[:, 1]]] * 2); b.tri(P, N, grid(2, m + 1), c1 if j % 2 else c2)
    return b
def claw_finger():  # hinge at the origin, hangs down and curls inward (-x is inward)
    return B().add(ball(.2, 14, 8, 'yellow')).add(tube([(0, 0, 0), (.5, -.25, 0), (.72, -.9, 0), (.62, -1.6, 0), (.3, -2.0, 0)], [.13, .16, .16, .15, .1], 12, 'cream')).add(ball(.2, 14, 8, 'coral'), (.24, -2.04, 0)).add(ball(.2, 12, 8, 'yellow'), (.74, -.9, 0))
def hub(): return B().add(lathe(round_prof([(0, -.3), (.6, -.3), (.95, 0), (.95, .3), (.4, .75), (.25, 1.0), (0, 1.0)], [0, .1, .12, .12, .2, .06, 0], 4), 28, 'coral')).add(torus(.96, .09, 28, 8, 'yellow'), (0, .15, 0)).add(torus(.3, .08, 18, 8, 'yellow'), (0, 1.0, 0)).add(cyl(.5, .3, .05, 18, 'navy', bottom=True), (0, -.55, 0))
def duck_big(): # 1 unit = about 1 m tall
    return B().add(ball(.46, 28, 16, 'yellow'), (0, .36, -.04), sc=(.88, .78, 1.15)).add(ball(.3, 24, 14, 'yellow'), (0, .84, .2)).add(ball(.14, 14, 8, 'orange'), (0, .8, .5), sc=(1.2, .45, 1)).add(eyes(.05, .14), (0, .92, .44)).add(cone(.16, .3, .06, 12, 'yellow'), (0, .48, -.5), (-50, 0, 0)).add(ball(.24, 16, 8, 'lemon'), (.36, .4, -.08), sc=(.4, .7, 1.1)).add(ball(.24, 16, 8, 'lemon'), (-.36, .4, -.08), sc=(.4, .7, 1.1))
def rocket_big(c='coral', c2='blue'):  # about 1 unit tall
    b = B().add(lathe(round_prof([(0, .14), (.17, .14), (.25, .4), (.16, .78), (0, .84)], [0, .04, .2, .1, 0], 6), 22, 'cream')).add(lathe(round_prof([(.172, .7), (.13, .86), (0, 1.02)], [0, .08, 0], 5), 22, c)).add(torus(.19, .025, 22, 6, 'yellow'), (0, .2, 0)); [b.add(solid(chaikin(np.array([(0, .16), (.24, -.02), (.28, -.26), (.2, -.28), (0, -.12)]), 2), 1, .07, .03, c), (.17 * math.cos(math.radians(a)), .28, -.17 * math.sin(math.radians(a))), (0, a, 0)) for a in (0, 120, 240)]
    [b.add(B().add(torus(.075, .022, 18, 8, c2), rot=(90, 0, 0)).add(ball(.07, 14, 5, 'sky', y0=0), rot=(90, 0, 0), sc=(1, .4, 1)), (math.sin(a) * .225, .54, math.cos(a) * .225), (-10, math.degrees(a), 0)) for a in (0, 2.1, 4.2)]; return b
def balloon(c='coral', s2='cream', R=2.3, n=16):  # hot-air balloon, basket at the origin
    pr = round_prof([(0, 2.2), (.55, 2.2), (1.5, 3.8), (R, 5.6), (R, 6.6), (1.5, 8.1), (0, 8.5)], [0, .1, .8, .9, .9, 1, 0], 4); b = B().add(lathe(pr, n, colf=lambda i: c if i % 2 else s2)); b.add(torus(1.86, .09, 24, 6, 'yellow'), (0, 4.6, 0)); b.add(cyl(.55, .8, .12, 14, 'wood', 'matte', bottom=True)); b.add(torus(.55, .08, 16, 6, 'coral'), (0, .8, 0)); [b.add(tube([(x * .4, .8, z * .4), (x * .42, 2.25, z * .42)], .03, 5, 'cream')) for x in (-1, 1) for z in (-1, 1)]; return b
def tree(v):  # lollipop trees
    c = ['leaf', 'mint', 'green', 'pink', 'lemon'][v % 5]; b = B().add(cyl(.16, 1.5, .04, 10, 'wood', 'matte', r2=.12)); 
    if v % 3 == 0: b.add(ball(.85, 18, 10, c, 'matte'), (0, 2.0, 0)); b.add(ball(.5, 12, 7, mix(c, 'white', .2), 'matte'), (.45, 2.5, .2))
    elif v % 3 == 1: [b.add(cone(.95 - i * .22, .95, .12, 16, mix(c, 'white', i * .12), 'matte'), (0, .9 + i * .62, 0)) for i in range(3)]
    else: [b.add(ball(r, 14, 8, mix(c, 'white', k), 'matte'), p) for p, r, k in (((-.4, 1.8, 0), .6, 0), ((.42, 1.95, .1), .58, .1), ((0, 2.5, 0), .62, .22), ((.05, 1.9, .4), .5, .05))]
    return b
