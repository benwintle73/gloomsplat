# Extra shapes for Candy Kingdom on top of level_kit: soft-square lathes, piped cream, icing drips, sprinkles, swirls, fluff.
from level_toys import *
PAL.update(milk='#96532f', dark='#5b2f20', ivory='#fff0cf', caramel='#e59f45', biscuit='#efbd7a', ginger='#cf8748', wafer='#f6c981', rose='#ff8fbd', mintc='#a9f0d2', grape='#9a6bf5', lime='#a6e34f', straw='#ff5d86', butter='#ffe08a', aqua='#6fdcf2')
SWEET = ['straw', 'yellow', 'mint', 'grape', 'orange', 'aqua', 'white', 'rose']
rn = np.random.default_rng
lite = lambda: DET[0] < .7
def mesh(P, F, col='cream', mat='gloss', uv=None, out=None):  # smooth normals from the faces. out = a point inside, to fix the facing
    P = np.asarray(P, float).reshape(-1, 3); F = np.asarray(F, int).reshape(-1, 3); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.stack([np.bincount(F.ravel(), np.repeat(g[:, k], 3), len(P)) for k in range(3)], 1)
    if out is not None and (N * (P - np.asarray(out))).sum() < 0: N = -N
    return B().tri(P, N, F, col, mat, uv)
def flipn(b): return B().tri(b.parts[0][0], -b.parts[0][1], b.parts[0][4], b.parts[0][2], b.parts[0][5])
def fade(b, c0, c1, y0, y1): return b.tint(lambda P, N, C: lin(c0) + (lin(c1) - lin(c0)) * np.clip((P[:, 1:2] - y0) / (y1 - y0), 0, 1))
def sq(seg, n=5):  # soft square: directions, radius factor, outward normals
    a = np.arange(seg) * 2 * PI / seg + PI / seg; c, s = np.cos(a), np.sin(a); k = (abs(c) ** n + abs(s) ** n) ** (-1 / n); h = np.stack([np.sign(c) * abs(c * k) ** (n - 1), np.sign(s) * abs(s * k) ** (n - 1)], 1); h /= np.linalg.norm(h, axis=1)[:, None]; return np.stack([c, s], 1), k, h
def sqlathe(prof, seg=28, col='cream', mat='gloss', n=5, crease=50):
    """lathe() with a soft-square footprint: r of the profile is the half width of the square."""
    pr = np.asarray(prof, float); seg = max(12, round(seg * min(1, DET[0]) / 4) * 4); pr = pr[np.r_[True, np.linalg.norm(np.diff(pr, axis=0), axis=1) > 1e-6]]; d = np.diff(pr, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([d[:, 1], -d[:, 0]], 1); R, NN = [], []
    for k in range(len(pr)):
        A, C = m[max(k - 1, 0)], m[min(k, len(m) - 1)]
        if A @ C > math.cos(math.radians(crease)): v = A + C; R.append(pr[k]); NN.append(v / np.linalg.norm(v))
        else: R += [pr[k]] * 2; NN += [A, C]
    R, NN = np.array(R), np.array(NN); e, kk, h = sq(seg, n); w = (h * e).sum(1); P = np.stack([R[:, :1] * e[:, 0] * kk, np.repeat(R[:, 1:], seg, 1), R[:, :1] * e[:, 1] * kk], -1); N = np.stack([NN[:, :1] * h[:, 0], NN[:, 1:] * kk * w, NN[:, :1] * h[:, 1]], -1)
    return B().tri(P.reshape(-1, 3), N.reshape(-1, 3), grid(len(R), seg, True), col, mat)
def piped(prof, lobes=7, amp=.1, twist=1.0, seg=5, col='cream', mat='matte', square=0):
    """Piped cream: an (r, y) profile whose lobes twist as they rise. square = soft-square foot."""
    pr = np.asarray(prof, float); s = lobes * (3 if lite() else seg); a = np.arange(s) * 2 * PI / s; y0, y1 = pr[0, 1], pr[-1, 1]; P = []; k = (abs(np.cos(a)) ** 5 + abs(np.sin(a)) ** 5) ** (-.2)
    for r, y in pr: t = (y - y0) / (y1 - y0 + 1e-9); q = 1 + (k - 1) * max(0, 1 - t * 3) * square; rr = r * q * (1 - 2 * amp + 2 * amp * abs(np.cos((a - twist * t * 4 * PI / lobes) * lobes / 2)) ** .7); P.append(np.stack([np.cos(a) * rr, np.full(s, y), np.sin(a) * rr], 1))
    P = np.concatenate(P + [[[0, y1 + .3 * pr[-1, 0], 0]]]); m = len(pr); q = np.arange(s); F = np.concatenate([grid(m, s, True), np.stack([np.full(s, m * s), (m - 1) * s + q, (m - 1) * s + (q + 1) % s], 1)]); return mesh(P, F, col, mat, out=(0, (y0 + y1) / 2, 0))
def drips(path, closed=False, lo=.12, hi=.6, d=.05, gap=.62, seed=0, col='cream', mat='gloss', inner=.3, th=.12, flip=False):
    """Icing along the top edge of a wall. path = (x, z) points of the edge (y = 0), icing hangs d proud of the outside: left of travel seen from above with z down."""
    r = rn(seed); p = np.asarray(path, float); p = np.r_[p, p[:1]] if closed else p; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; T = l[-1]; n = max(2, round(T / (gap * (1.3 if DET[0] < .55 else 1)))); g = T / n
    u = np.array([0, .2, .27, .5, .73, .8, 1.]) if lite() else np.array([0, .17, .21, .3, .5, .7, .79, .83, 1.]); s, y = [], []
    for i in range(n):
        L = r.uniform(lo, hi)
        for v in u[:-1]: q = abs(v - .5) * 2; s.append((i + v) * g); y.append(-lo * .55 - L * (max(0, 1 - (q / .66) ** 2.4) ** .5 if q < .66 else 0) + .05 * lo * (q > .9))
    s.append(T); y.append(y[0]); s, y = np.array(s), np.array(y); X = np.stack([np.interp(s, l, p[:, i]) for i in (0, 1)], 1); mid = (l[1:] + l[:-1]) / 2; t = np.stack([np.interp(s, mid, np.diff(p[:, i]) / np.diff(l), period=T if closed else None) for i in (0, 1)], 1); t /= np.linalg.norm(t, axis=1)[:, None]; o = np.stack([-t[:, 1], t[:, 0]], 1) * (-1 if flip else 1); rows = []
    for a, f in ((th, -inner), (th * .9, 0), (0, d)): rows.append(np.stack([X[:, 0] + o[:, 0] * f, np.full(len(s), a), X[:, 1] + o[:, 1] * f], 1))
    for a, f in ((.8, d), (1, 0)): rows.append(np.stack([X[:, 0] + o[:, 0] * f, y * a, X[:, 1] + o[:, 1] * f], 1))
    b = mesh(np.concatenate(rows), grid(len(rows), len(s)), col, mat); N = b.parts[0][1]; w = np.concatenate([o] * len(rows)); k = slice(2 * len(s), 4 * len(s)); return flipn(b) if (N[k, 0] * w[k, 0] + N[k, 2] * w[k, 1]).sum() < 0 else b
def sqpath(r, seg=40, n=5): seg = max(16, round(seg * min(1, DET[0]))); e, k, h = sq(seg, n); return (e * k[:, None] * r)[::-1]
ROD = np.array([[0, 1, 2], [0, 2, 3], [1, 4, 5], [1, 5, 2], [2, 5, 6], [2, 6, 3], [7, 5, 4], [7, 6, 5]])
def sprinkles(b, src, count, rng, s=.09, up=.25, cols=SWEET, f=None):
    """Scatter little sugar rods over the up-facing part of bag src."""
    count = int(count * (.35 if lite() else 1)); A = np.concatenate([p[0][p[4]] for p in src.parts]); N = np.concatenate([p[1][p[4]].mean(1) for p in src.parts]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; w = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) * (N[:, 1] > up); w = w * f(A.mean(1), N) if f else w
    if w.sum() <= 0: return b
    for i in rng.choice(len(A), count, p=w / w.sum()):
        q = rng.random(2); q = 1 - q if q.sum() > 1 else q; p = A[i, 0] + (A[i, 1] - A[i, 0]) * q[0] + (A[i, 2] - A[i, 0]) * q[1]; n = N[i]; t = np.cross(n, rng.normal(size=3)); t /= np.linalg.norm(t); v = np.cross(n, t); r = s * .3
        P = [p - t * s] + [p + t * s * g + v * r * a + n * r * h for g in (-.7, .7) for a, h in ((-1, 0), (0, 1.1), (1, 0))] + [p + t * s]; M = [-t + n * .5] + [v * a + n * h + t * g * .2 for g in (-1, 1) for a, h in ((-1, .3), (0, 1), (1, .3))] + [t + n * .5]; b.tri(P, M, ROD, cols[int(rng.integers(len(cols)))])
    return b
def swirl(R, d, cols, n=6, twist=2.4, rings=5, seg=2, mat='gloss'):  # two-sided lollipop disc in the xy plane
    b = B(); m = n * len(cols); rings, seg = (3, 1) if lite() else (rings, seg); rr = np.sin(np.linspace(0, PI / 2, rings + 1)); rr[0] = .03; z = d * np.sqrt(np.clip(1 - rr ** 2.6, 0, 1)); sl = np.clip(rr ** 3, 0, 1)[:, None]
    for side in (1, -1):
        for j in range(m): A = ((j + np.arange(seg + 1) / seg) * 2 * PI / m)[None] + twist * rr[:, None]; P = np.stack([np.cos(A) * rr[:, None] * R, np.sin(A) * rr[:, None] * R, np.repeat(z[:, None], seg + 1, 1) * side], -1); N = np.stack([np.cos(A) * sl, np.sin(A) * sl, np.full(A.shape, side) * (1 - sl * .92)], -1); b.tri(P.reshape(-1, 3), N.reshape(-1, 3), grid(rings + 1, seg + 1), cols[j % len(cols)], mat)
    return b
def fluff(r, seed, col, col2=None, seg=18, amp=.16):  # candyfloss: a ball grown into soft lumps
    s = max(9, round(seg * min(1.2, DET[0]))); m = s // 2 + 1; la = np.linspace(-PI / 2, PI / 2, m); lo = np.arange(s) * 2 * PI / s; D = np.stack([np.cos(la)[:, None] * np.cos(lo), np.repeat(np.sin(la)[:, None], s, 1), np.cos(la)[:, None] * np.sin(lo)], -1).reshape(-1, 3); q = rn(seed).normal(size=(9, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; h = np.max(np.clip((D @ q.T - .55) / .45, 0, 1) ** .7, axis=1); b = mesh(D * r * (1 - amp + 2 * amp * h)[:, None], grid(m, s, True), col, 'matte', out=(0, 0, 0)); return fade(b, col, col2, -r, r) if col2 else b
def planar(b, s=1.):  # flat faces get their own metric UVs (waffle texture), rounded edges stay plain
    out = B()
    for P, N, C, U, F, m in b.parts:
        g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-12; a3 = np.repeat(np.argmax(abs(g), 1), 3); f3 = np.repeat(abs(g).max(1) > .995, 3); Q = P[F].reshape(-1, 3); V = np.zeros((len(Q), 2))
        for k, (i, j) in enumerate(((2, 1), (0, 2), (0, 1))): w = f3 & (a3 == k); V[w] = Q[w][:, [i, j]] * s
        out.tri(Q, N[F].reshape(-1, 3), np.arange(len(Q)).reshape(-1, 3), C[F].reshape(-1, 3), m, V)
    return out
def wbox(sx, sy, sz, r=.04, col='wafer', s=1.): return planar(rbox(sx, sy, sz, r, 1, col, 'wafer'), s)
def wcone(r, h, tip=.06, seg=20, rows=4, col='wafer', cells=12):  # waffle cone, point up
    seg = max(8, round(seg * min(1, DET[0]))); a = np.linspace(0, 2 * PI, seg + 1); t = np.linspace(0, 1, rows + 1); R = r + (tip - r) * t; P = np.stack([np.cos(a) * R[:, None], np.repeat((t * h)[:, None], seg + 1, 1), np.sin(a) * R[:, None]], -1).reshape(-1, 3); N = np.stack([np.tile(np.cos(a), (rows + 1, 1)), np.full((rows + 1, seg + 1), (r - tip) / h), np.tile(np.sin(a), (rows + 1, 1))], -1).reshape(-1, 3); k = cells * .3; u = np.tile(a / (2 * PI) * k, (rows + 1, 1)); v = np.repeat((t * h / (2 * PI * r) * k)[:, None], seg + 1, 1) * 1.4; b = B().tri(P, N, grid(rows + 1, seg + 1), col, 'wafer', np.stack([(u + v).ravel(), (v - u).ravel()], 1)); return b.add(ball(tip * 1.1, 10, 5, col, 'matte'), (0, h, 0))
def bow(s, c): return B().add(ball(s * .3, 12, 6, c)).add(ball(s * .5, 14, 7, c), (-s * .62, .06 * s, 0), (0, 0, -18), (1, .72, .5)).add(ball(s * .5, 14, 7, c), (s * .62, .06 * s, 0), (0, 0, 18), (1, .72, .5))
def bonbon(r, c, c2, n=8, mat='gloss'):  # wrapped sweet, long axis x
    k = 1 if lite() else 2; b = B().add(ball(r, k * n, 8, colf=lambda i: c if i // k % 2 else c2, mat=mat), rot=(0, 0, 90), sc=(1, 1.15, 1)); m = n * 2; a = np.arange(m) * 2 * PI / m; w = 1 + .16 * np.cos(a * n); q = np.arange(m); F = np.concatenate([grid(3, m, True), np.stack([np.full(m, 3 * m), 2 * m + q, 2 * m + (q + 1) % m], 1)])
    for s in (-1, 1): P = np.concatenate([np.stack([np.full(m, s * x), np.cos(a) * f * v, np.sin(a) * f * v], 1) for x, f, v in ((r * 1.05, r * .3, 1), (r * 1.2, r * .22, 1), (r * 1.75, r * .78, w))] + [[[s * r * 1.45, 0, 0]]]); b.add(mesh(P, F, c2, mat, out=(s * r * 1.5, 0, 0)))
    return b
