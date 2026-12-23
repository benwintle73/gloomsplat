# The play-mat floor: every painted shape is cut into one flat mesh (no decals, no z-fighting, crisp at any distance).
from level_kit import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
def spline(p, step=.9):
    p = np.array(p, float); q = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; out = []
    for i in range(1, len(q) - 2):
        n = max(2, int(np.linalg.norm(q[i + 1] - q[i]) / step)); t = np.arange(n)[:, None] / n; a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.r_[np.concatenate(out), p[-1:]]
def build_ground():
    L = []; ccw = lambda o: o[::-1] if (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum() < 0 else o; add = lambda o, c: L.append((ccw(np.asarray(o, float)), lin(c))); circ = lambda x, z, r, c, n=40: add(o_circ(n, r) + [x, z], c)
    def shape(o, x, z, s, c, a=0): r = math.radians(a); add((np.asarray(o) * [1, -1] * s) @ np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]) + [x, z], c)  # +a turns counter-clockwise seen from above
    rect = lambda x0, x1, z0, z1, c: add([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], c); rr = lambda x, z, w, h, r, c, a=0: shape(o_rrect(w, h, r, 4), x, z, 1, c, a)
    base = dict(gate='#b2efd3', stacks='#c3dcfb', plaza='#ffdcb8', dock='#b0eaf2', hall='#dccbf8')
    rect(-30, 30, 37.5, 54, base['gate']); rect(-30, 30, 4, 37.5, base['stacks']); rect(-30, 30, -28, 4, base['plaza']); rect(-30, 30, -50, -28, base['dock']); rect(16, 30, -26, -2, base['hall'])
    def dashes(p, w, c):  # stitched edges
        s = spline(p, .1); t = np.gradient(s, axis=0); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]
        for q in np.arange(.5, l[-1], .8):
            i = int(np.searchsorted(l, q)); a = math.degrees(math.atan2(-t[min(i, len(t) - 1)][1], t[min(i, len(t) - 1)][0])) - 90; n = np.array([-t[i][1], t[i][0]]) / np.linalg.norm(t[i])
            for sg in (1, -1): x, z = s[i] + n * w * sg; shape(np.array([(-.05, -.2), (.05, -.2), (.05, .2), (-.05, .2)]), x, z, 1, c, a)
    lt = lambda k, t=.35: mix(base[k], 'white', t)
    for x in np.arange(-29, 30, 4): add([(x, 4), (min(x + 2, 30), 4), (min(x + 2, 30), 37.5), (x, 37.5)], lt('stacks', .28))
    for k, z in enumerate(np.arange(40, 54, 4)): [circ(x + (k % 2) * 3, z, 1.15, lt('gate', .4), 24) for x in np.arange(-27, 26, 6)]
    # plaza sunburst round the booth
    c = np.array([-2.7, -9.5])
    for i in range(20): a = np.radians([i * 18, i * 18 + 9]); add([c, c + 13.2 * np.array([math.cos(a[0]), math.sin(a[0])]), c + 13.2 * np.array([math.cos(a[1]), math.sin(a[1])])], '#ffdf8f')
    circ(*c, 9.6, '#ffb98a', 64); circ(*c, 8.9, '#ffe3ad', 64); circ(*c, 6.1, '#ff9f86', 56); circ(*c, 5.6, '#ffc9a6', 56)
    for i in range(12): a = math.radians(i * 30 + 15); shape(o_star(), c[0] + math.cos(a) * 7.5, c[1] + math.sin(a) * 7.5, .62, '#ff8d7a', i * 30)
    # dock waves
    for j, col in enumerate(['#8fd3ee', '#c3eef0', '#78c4ea', '#b4e6f0']):
        z0 = -39.0 - j * 2.6; x = np.linspace(-30, 30, 81); y = z0 + .55 * np.sin(x * .9 + j * 1.3); add(np.r_[np.c_[x, y], np.c_[x[::-1], y[::-1] - 1.25]], col)
    for i in range(7):
        for j in range(12):
            if (i + j) % 2: rect(16 + i * 2, 18 + i * 2, -26 + j * 2, -24 + j * 2, '#e9dcff')
    # side-alley pictures
    for x, z, o, s, col, a in ((-26.5, 27, o_heart(), 1.7, '#ff9fb8', 10), (-26, 15.5, o_flower(), 1.8, '#ffe07a', 0), (-27, 5.6, o_star(), 1.5, '#8fe3c4', 12), (25.5, 32, o_star(), 1.9, '#ffe07a', -10), (26, 22, o_moon(), 1.6, '#c7b0ff', 0), (24.5, 14.5, o_heart(), 1.6, '#ff9fb8', -8), (-24, -7.8, o_flower(), 1.9, '#ff9f86', 0), (-25, -22, o_star(), 2.0, '#ffe07a', 5), (12.8, -21, o_heart(), 1.5, '#ff8d9d', 0), (-24, 41.5, o_star(), 1.7, '#ffe07a', 0), (17, 42.5, o_flower(), 1.9, '#ff9fb8', 0), (26, 44.5, o_moon(), 1.8, '#8fbcff', 0), (22, -45, o_star(), 1.8, '#ffe07a', 8), (-17, -44.8, o_flower(), 1.7, '#ffb3cf', 0), (26, -32, o_heart(), 1.7, '#ff9fb8', 0)): o = o_star(rnd=2) if len(o) == 20 else o; shape(o, x, z, s * 1.16, 'cream', a); shape(o, x, z, s, col, a)
    # the road north
    A = [(-3, 51.5), (-2.7, 44), (-2.5, 37.4), (-4.6, 34), (-9.2, 30.5), (-9.8, 21), (-9.5, 10), (-7.6, 4.4), (-3.8, .4), (-2.7, -5.6)]; E_ = [(-2.5, 37.4), (.6, 34.4), (6.0, 31), (6.9, 21), (6.8, 10), (4.8, 4.6), (.4, 1), (-2.7, -4)]; D = [(-2.7, -4.2), (-6.2, -5.6), (-7.3, -10), (-6.8, -15.5), (-5.6, -23), (-4.2, -29.5), (-1.0, -35), (4.5, -40), (8.4, -44.4), (9, -49.9)]; H = [(-1, -3.6), (5, -4.6), (11.5, -8.6), (16, -9.5), (21.5, -11.6)]
    def ribbon(p, w, col):
        s = spline(p); t = np.gradient(s, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a, b = s + n * w, s - n * w
        for i in range(len(s) - 1): add([a[i], a[i + 1], b[i + 1], b[i]], col)
    for p, w in ((H, 1.15), (E_, 1.55), (A, 1.55), (D, 1.55)): ribbon(p, w + .28, 'cream')
    [ribbon(p, w, '#ff9838') for p, w in ((H, 1.15), (E_, 1.55), (A, 1.55), (D, 1.55))]
    for p, w in ((H, .95), (E_, 1.32), (A, 1.32), (D, 1.32)): dashes(p, w, '#fff3cf')
    for p, skip in ((A, (18.5, 27)), (E_, (12.2, 20.6)), (D, (99, 99)), (H, (99, 99))):  # chevrons point the way
        s = spline(p, .1); t = np.gradient(s, axis=0); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]
        for k, q in enumerate(np.arange(2.2, l[-1] - 1.2, 2.6)):
            i = int(np.searchsorted(l, q)); x, z = s[i]
            if skip[0] < z < skip[1]: continue
            a = math.degrees(math.atan2(-t[i][1], t[i][0])) - 90; shape(chaikin(np.array([(0, 1.0), (-.7, .1), (-.7, -.55), (0, .3), (.7, -.55), (.7, .1)]), 1), x, z, .85, '#ffe9b0', a)
    circ(-3, 51, 2.7, 'cream'); circ(-3, 51, 2.35, '#ff7d6e'); circ(-3, 51, 1.65, 'cream'); circ(-3, 51, 1.25, '#5aa5ff'); shape(o_star(), -3, 51, .8, 'cream')
    circ(9, -47.9, 1.95, 'cream'); circ(9, -47.9, 1.7, '#ff7d6e'); circ(9, -47.9, 1.2, 'cream'); shape(o_star(), 9, -47.9, .85, '#ffc22a')
    def hop(x, z, cols):  # hopscotch, runs north
        y = z
        for k, two in enumerate([0, 1, 0, 1, 0, 1, 0]):
            for q in ((-.56, .56) if two else (0,)): rr(x + q, y, 1.06, 1.06, .2, 'cream'); rr(x + q, y, .92, .92, .16, cols[(k + (q > 0)) % len(cols)]); shape([o_star(), o_heart(), o_circ(16), o_flower()][(k + (q > 0)) % 4], x + q, y, .27, 'cream')
            y -= 1.12
    hop(-9.75, 26.2, ['#ff7d6e', '#5aa5ff', '#4fd1a5', '#b48cff']); hop(6.85, 19.8, ['#b48cff', '#ff8fbe', '#5aa5ff', '#ff7d6e'])
    for i in range(20):  # chequered line through the gate
        for j in range(3): rect(-10 + i * .75, -10 + (i + 1) * .75, 36.4 + j * .75, 36.4 + (j + 1) * .75, 'cream' if (i + j) % 2 else '#7c6ff0')
    V, F, n = [], [], 0
    for o, _ in L: o = np.clip(o, [-30, -50], [30, 54]); V += [Vector(p) for p in np.round(o, 3)]; F.append(list(range(n, n + len(o)))); n += len(o)
    V, _, T, _, _, of = delaunay_2d_cdt(V, [], F, 0, 1e-4, True); P = np.array([(v[0], 0, v[1]) for v in V]); T = np.array(T); lay = np.array([max(k) if k else 0 for k in of]); b = B()
    for l in np.unique(lay): f = T[lay == l]; u, i = np.unique(f, return_inverse=True); b.tri(P[u], np.tile([0, 1., 0], (len(u), 1)), i.reshape(-1, 3), L[l][1], 'ground', np.stack([P[u, 0] / 4, -P[u, 2] / 4], 1))
    return b
