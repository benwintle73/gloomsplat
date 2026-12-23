# Icing-topped floor of Candy Kingdom: every colour is cut into one flat mesh. The river is left open.
import bpy  # brings mathutils
from candy_kit import *
from level_ground import spline
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
HOLE = object()
def build_ground(LY):
    L = []; ccw = lambda o: o[::-1] if (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum() < 0 else o; add = lambda o, c: L.append((ccw(np.asarray(o, float)), c if c is HOLE else lin(c))); lo = DET[0] < .7; fewer = lambda n: max(8, n // 2) if lo else n; circ = lambda x, z, r, c, n=40: add(o_circ(fewer(n), r) + [x, z], c); rect = lambda x0, x1, z0, z1, c: add([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], c)
    def shape(o, x, z, s, c, a=0): r = math.radians(a); add((np.asarray(o) * [1, -1] * s) @ np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]) + [x, z], c)
    wob = lambda x, z, r, c, k=6, a=.07, n=60, p=0: add(np.stack([np.cos(t := np.arange(fewer(n)) * 2 * PI / fewer(n)) * (q := r * (1 + a * np.cos(k * t + p))) + x, np.sin(t) * q + z], 1), c)
    bank, forest, court, arena = '#ffdca6', '#a2e8c4', '#cdb7fb', '#a78bea'
    rect(-30, 30, 37, 54, bank); rect(-30, 30, 4, 37, forest); rect(-30, 30, -20.6, 4, court); rect(-30, 30, -50, -20.6, arena); r = rn(3)
    # cookie bank: a biscuit floor with chocolate chips and puddles of icing
    for x, z, q, c in ((-22, 50, 3.6, '#fff4dc'), (20, 44.5, 3.4, '#fff4dc'), (6, 52, 2.6, '#fff4dc'), (-14, 42.4, 2.3, '#fff4dc'), (27, 51, 2.2, '#ffc9dc'), (-28, 42.6, 2.0, '#ffc9dc')): wob(x, z, q, c, 5, .1, 60, x)
    P = []
    while len(P) < 46:
        p = np.array([r.uniform(-29, 29), r.uniform(42, 53.4)])
        if all(np.hypot(*(p - q)) > 1.7 for q in P) and abs(p[0] + 3) > 2.6: P.append(p); wob(*p, r.uniform(.2, .36), '#a5683c', 3, .12, 14, len(P))
    # forest: ribbons of lighter icing, clearings under the machines
    for k in range(9): x = np.linspace(-30, 30, 36 if lo else 71); z = 5.6 + k * 3.9; y = z + .8 * np.sin(x * .32 + k * 1.4) + .35 * np.sin(x * .8 + k); w = .55 + .3 * np.sin(x * .5 + k * 2); add(np.r_[np.c_[x, y - w], np.c_[x[::-1], (y + w)[::-1]]], '#c2f5dc' if k % 2 else '#93e0b8')
    # courtyard: marzipan squares
    for i in range(20):
        for j in range(8):
            if (i + j) % 2: rect(-30 + i * 3, -27 + i * 3, 4 - j * 3.075, 4 - (j + 1) * 3.075, '#f8f1ff')
    c = np.array([0, -7.5])
    for i in range(24): a = np.radians([i * 15, i * 15 + 7.5]); add([c, c + 9.4 * np.array([np.cos(a[0]), np.sin(a[0])]), c + 9.4 * np.array([np.cos(a[1]), np.sin(a[1])])], '#ffd98a')
    circ(*c, 6.4, 'cream', 64); circ(*c, 6.0, '#86dfbf', 64); circ(*c, 4.6, 'cream', 56); circ(*c, 4.3, '#ffc46b', 56); [shape(o_heart(), c[0] + math.cos(i * PI / 6) * 5.3, c[1] + math.sin(i * PI / 6) * 5.3, .42, 'cream', -i * 30 - 90) for i in range(12)]
    # arena: one giant lollipop swirl to fight on
    c = np.array(LY['boss']['p'])[[0, 2]]; circ(*c, 15.6, '#7d5fd8', 80); m, R = 14, 15.0; rr = np.linspace(.0, R, 13)
    for j in range(m): A = lambda e: (j + e) * 2 * PI / m + rr / R * 1.9; e = [np.stack([np.cos(A(q)) * rr, np.sin(A(q)) * rr], 1) + c for q in (0, 1)]; add(np.r_[e[0], e[1][:0:-1], ], ['#7ad3b4', '#fff6e6'][j % 2])
    circ(*c, 2.5, '#7d5fd8', 40); circ(*c, 2.1, '#ffd36a', 40); shape(o_star(rnd=2), *c, 1.35, 'cream')
    for x, z, o, s, col, a in ((-25, -25, o_heart(), 1.5, '#8f74e6', 0), (25, -45, o_star(rnd=2), 1.6, '#8f74e6', 10), (-24.6, -39, o_star(rnd=2), 1.5, '#8f74e6', -8), (24.8, -38.4, o_heart(), 1.5, '#8f74e6', 0)): shape(o, x, z, s * 1.15, '#d8caff', a); shape(o, x, z, s, col, a)
    # biscuit paths with iced edges
    A = [(-3, 51.5), (-3, 44), (-3, 36), (-4.4, 32), (-5.2, 27), (-6.4, 20), (-6.0, 13), (-5.6, 7), (-3.4, 3.4), (-2.6, -.6)]; W = [(-4.6, 30.8), (-9.5, 27.8), (-15.6, 27.6), (-21.6, 28.6)]; E_ = [(-4.4, 32.2), (.6, 30.6), (4.2, 27), (8.4, 21.8), (14.5, 19.4), (19.6, 18.6)]; S = [(20.5, 42), (20.5, 36), (22, 30.5), (24, 25.4), (22.6, 21)]; Mi = [(-6.0, 12.6), (-3.8, 11.6), (-1.6, 10.6)]; Q = [(0, -3.6), (0, -21)]; R_ = [(0, -11), (0, -24.5)]
    def ribbon(p, w, col):
        s = spline(p); s = np.r_[s[:-1:3], s[-1:]] if lo else s; t = np.gradient(s, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a, b = s + n * w, s - n * w; [add([a[i], a[i + 1], b[i + 1], b[i]], col) for i in range(len(s) - 1)]
    pth = ((Mi, 1.0), (W, 1.15), (E_, 1.15), (S, 1.15), (A, 1.5), (R_, 1.7))
    for p, w in pth: ribbon(p, w + .26, '#a4643f')
    for p, w in pth: ribbon(p, w, '#fff1d6')
    for p, w in pth:
        s = spline(p, .1); t = np.gradient(s, axis=0); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]
        for k, q in enumerate(np.arange(.8, l[-1] - .3, 1.15)):  # stepping sweets, every third one an arrow
            i = int(np.searchsorted(l, q)); a = math.degrees(math.atan2(-t[i][1], t[i][0])) - 90
            if k % 3 == 1: shape(chaikin(np.array([(0, 1.0), (-.7, .1), (-.7, -.55), (0, .3), (.7, -.55), (.7, .1)]), 1), *s[i], .62, '#ff7d9c', a)
            else: [circ(*(s[i] + np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))]) * d * w * .5), .2, ['#ffb65c', '#8fdcbf'][(k + (d > 0)) % 2], 12) for d in (-1, 1)]
    for n, mc in enumerate(LY['machines']):  # sunburst mats
        x, _, z = mc['p']; circ(x, z, 3.0, 'cream', 44); col = ['#ff6f91', '#ffd23c', '#8f6bf0'][n]; circ(x, z, 2.72, col, 44)
        for i in range(12): a = np.radians([i * 30, i * 30 + 15]); add([(x, z), (x + 2.72 * math.cos(a[0]), z + 2.72 * math.sin(a[0])), (x + 2.72 * math.cos(a[1]), z + 2.72 * math.sin(a[1]))], '#fff0c4')
    for p in LY['pads']: circ(p['x'], p['z'], p['r'] + .42, 'cream', 36); circ(p['x'], p['z'], p['r'] + .26, '#4a2f8f', 36)
    circ(-3, 51, 2.7, 'cream'); circ(-3, 51, 2.35, '#ff6f91'); circ(-3, 51, 1.65, 'cream'); circ(-3, 51, 1.25, '#8f6bf0'); shape(o_heart(), -3, 51, .75, 'cream')
    for i in range(12): rect(-3.6 + i * .6, -3 + i * .6, -20.6, -20, 'cream' if i % 2 else '#ff6f91'); rect(-3.6 + i * .6, -3 + i * .6, -21.2, -20.6, '#ff6f91' if i % 2 else 'cream')
    for x0, x1 in ((-30, -6), (0, 18.7), (22.3, 30)): rect(x0, x1, 37, 41, HOLE)
    rect(-6, 0, 36.75, 41.25, HOLE); rect(18.7, 22.3, 36.75, 41.25, HOLE)
    V, F, n = [], [], 0
    for o, _ in L: o = np.clip(o, [-30, -50], [30, 54]); V += [Vector(p) for p in np.round(o, 3)]; F.append(list(range(n, n + len(o)))); n += len(o)
    V, _, T, _, _, of = delaunay_2d_cdt(V, [], F, 0, 1e-4, True); P = np.array([(v[0], 0, v[1]) for v in V]); T = np.array(T); lay = np.array([max(k) if k else 0 for k in of]); b = B()
    for l in np.unique(lay):
        if L[l][1] is HOLE: continue
        f = T[lay == l]; u, i = np.unique(f, return_inverse=True); b.tri(P[u], np.tile([0, 1., 0], (len(u), 1)), i.reshape(-1, 3), L[l][1], 'ground', np.stack([P[u, 0] / 4, -P[u, 2] / 4], 1))
    return b
