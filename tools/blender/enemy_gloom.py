# Builds the Glooms (assets/models/enemy_gloom.glb).  /opt/bl/v/bin/python tools/blender/enemy_gloom.py
# Each creature is one smooth solid: rounded shapes are blended as distance fields, turned into a mesh, thinned in Blender,
# then snapped back on to the exact surface, so arms, ears and tails flow out of the body with perfect normals.
# Everything here is in game axes: metres, +Y up, facing -Z, right = +X. Blender axes only at the very end.
import bpy, numpy as np, os, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = np.array
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/models/enemy_gloom.glb')
EYE_R, EYE = .138, A([.133, .775, -.185])          # right eye; left is mirrored
GOO_R = .11

# ---------------------------------------------------------------- skeleton (name, parent, head)
BONES = [('hips', None, (0, .24, 0)), ('belly', 'hips', (0, .42, 0)), ('head', 'belly', (0, .62, 0)),
  ('eyeL', 'head', (-EYE[0], EYE[1], EYE[2])), ('eyeR', 'head', tuple(EYE)),
  ('lidUL', 'head', (-EYE[0], EYE[1], EYE[2])), ('lidUR', 'head', tuple(EYE)), ('lidDL', 'head', (-EYE[0], EYE[1], EYE[2])), ('lidDR', 'head', tuple(EYE))]
ARM = [(.285, .50, .0), (.43, .475, 0), (.565, .45, 0)]
LEG = [(.14, .20, 0), (.15, .075, .01)]
for s, n in ((-1, 'L'), (1, 'R')):
    m = lambda p: (p[0] * s, p[1], p[2])
    BONES += [('uarm' + n, 'belly', m(ARM[0])), ('farm' + n, 'uarm' + n, m(ARM[1])), ('hand' + n, 'farm' + n, m(ARM[2]))]
    BONES += [('leg' + n, 'hips', m(LEG[0])), ('foot' + n, 'leg' + n, m(LEG[1]))]
# appendage joints differ per variant: they travel as extras next to the shared armature
VAR = {
  'lop': dict(ear=[(.15, .97, .02), (.265, 1.10, .03), (.40, 1.06, .03), (.485, .90, .02)], er=[.062, .060, .078, .094], top=[(0, 1.02, .0), (0, 1.09, .01), (0, 1.13, -.02), (0, 1.15, -.06)], tr=[.045, .035, .03, .026], tail=[(0, .30, .30), (0, .33, .37), (0, .36, .42), (0, .38, .46)], lr=[.06, .06, .06, .06]),
  'horn': dict(ear=[(.165, .95, .02), (.262, 1.05, .02), (.285, 1.17, .01), (.225, 1.265, -.01)], er=[.078, .066, .050, .030], top=[(0, 1.02, .05), (0, 1.07, .07), (0, 1.10, .09), (0, 1.12, .10)], tr=[.05, .045, .04, .035], tail=[(0, .27, .28), (0, .20, .45), (0, .25, .61), (0, .39, .69)], lr=[.115, .082, .056, .045]),
  'sprout': dict(ear=[(.27, .80, .03), (.38, .86, .04), (.49, .93, .05), (.58, 1.0, .06)], er=[.05, .05, .045, .03], top=[(0, 1.02, .0), (.0, 1.11, .045), (0, 1.205, .03), (0, 1.275, -.055)], tr=[.042, .028, .026, .026], tail=[(0, .30, .30), (0, .27, .40), (0, .36, .47), (0, .44, .41)], lr=[.055, .042, .036, .034]),
}
CH = [('earL', 'ear', -1, 'head'), ('earR', 'ear', 1, 'head'), ('top', 'top', 1, 'head'), ('tail', 'tail', 1, 'hips')]
for n, key, s, par in CH:
    P = VAR['lop'][key]
    for i in range(3): BONES.append((n + str(i), par if i == 0 else n + str(i - 1), (P[i][0] * s, P[i][1], P[i][2])))
BONES.append(('goo', None, (0, -.4, 0)))
NAMES = [b[0] for b in BONES]; IDX = {n: i for i, n in enumerate(NAMES)}

# ---------------------------------------------------------------- distance fields
def ell(p, c, r): q = p - A(c); r = A(r); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1) + 1e-9; return k0 * (k0 - 1) / k1
def cap(p, a, b, ra, rb):
    a, b = A(a, float), A(b, float); ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - h[:, None] * ab, axis=1) - (ra + (rb - ra) * h), h
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def curve(pts, rs, m=4):  # smooth curve through the joints
    q = A(pts, float); q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); o = []; rr = []
    for i in range(1, len(q) - 2):
        for j in range(m): t = j / m; o.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3)); rr.append(rs[i - 1] + (rs[i] - rs[i - 1]) * t)
    return o + [q[-2]], rr + [rs[-1]]
def chain(p, pts, rs, k=.03):  # returns distance and 0..1 position along the chain
    if len(pts) == 4: pts, rs = curve(pts, rs)
    d = None; n = len(pts) - 1
    for i in range(n):
        di, h = cap(p, pts[i], pts[i + 1], rs[i], rs[i + 1]); u = (i + h) / n
        if d is None: d, best, bu = di, di.copy(), u
        else: d = smin(d, di, k); bu = np.where(di < best, u, bu); best = np.minimum(best, di)
    return d, bu
def rotell(p, c, r, ax):  # ellipsoid whose x axis points along ax, y stays as close to up as it can
    x = A(ax, float); x /= np.linalg.norm(x); z = np.cross(x, [0, 1, 0]); z /= np.linalg.norm(z); y = np.cross(z, x); return ell((p - A(c)) @ np.stack([x, y, z], 1), (0, 0, 0), r)

def parts(p, name):
    """distance per body group, plus u = position along the appendage it belongs to"""
    V = VAR[name]; mir = np.abs(p) * [1, 0, 0] + p * [0, 1, 1]; R = p[:, 0] >= 0; G = {}; U = {}
    b = smin(ell(p, (0, .40, .015), (.348, .292, .325)), ell(p, (0, .755, .0), (.322, .275, .285)), .22)
    b = smin(b, ell(mir, (.185, .575, -.165), (.115, .085, .10)), .10)                        # cheeks
    b = smin(b, ell(p, (0, .52, -.205), (.15, .065, .085)), .10)                               # muzzle
    if name == 'horn':
        for y, z, r in ((.93, .20, .060), (.76, .285, .070), (.58, .325, .066), (.42, .335, .054)): b = smin(b, ell(p, (0, y, z), (.030, r, r)), .035)   # soft back plates
    G['body'] = b
    d, u = chain(mir, ARM, [.062, .053, .050]); hx, hy, hz = ARM[2]
    h = ell(mir, (hx + .050, hy, hz), (.082, .062, .078))
    for a in (-34, 3, 40): t = math.radians(a); h = smin(h, cap(mir, (hx + .07, hy, hz + .04 * math.sin(t)), (hx + .07 + .074 * math.cos(t), hy - .008, hz + .100 * math.sin(t)), .035, .036)[0], .014)
    h = smin(h, cap(mir, (hx + .02, hy + .015, hz - .05), (hx + .045, hy + .045, hz - .118), .032, .031)[0], .02)
    arm = smin(d, h, .03); U['arm'] = np.clip(np.where(h < d + .012, 1, u * .92), 0, 1)
    G['armR'] = np.where(R, arm, 9.); G['armL'] = np.where(R, 9., arm)
    d, u = chain(mir, [LEG[0], LEG[1]], [.095, .072]); f = ell(mir, (.158, .062, -.045), (.108, .074, .150))
    for tx, tz in ((-.062, -.150), (0, -.172), (.062, -.150)): f = smin(f, ell(mir, (.160 + tx, .050, tz), (.045, .046, .052)), .02)
    leg = smin(d, f, .05); leg = np.maximum(leg, .004 - p[:, 1]); U['leg'] = np.where(f < d + .01, 1, u * .85)
    G['legR'] = np.where(R, leg, 9.); G['legL'] = np.where(R, 9., leg)
    if name == 'sprout':  # leaf shaped fins
        e = V['ear']; ax = A(e[3]) - A(e[0]); d = rotell(mir, A(e[0]) + ax * .56, (.205, .098, .036), ax); d = smin(d, chain(mir, e[:3], V['er'][:3])[0], .04); u = np.clip(((mir - A(e[0])) @ ax) / (ax @ ax), 0, 1)
    else:
        d, u = chain(mir, V['ear'], V['er'], .05)
        if name == 'lop': d = smin(d, ell(mir, A(V['ear'][3]) + [.008, -.03, 0], (.088, .105, .066)), .04)
    G['earR'] = np.where(R, d, 9.); G['earL'] = np.where(R, 9., d); U['ear'] = u
    d, u = chain(p, V['top'], V['tr'], .02)
    if name == 'sprout': b2 = ell(p, A(V['top'][3]) + [0, .0, -.015], (.074, .074, .074)); u = np.where(b2 < d + .004, 1, u * .85); d = smin(d, b2, .02)
    if name == 'lop':
        for s in (.075, -.075): d = smin(d, cap(p, (s * .5, 1.0, .0), (s, 1.075, -.03), .036, .026)[0], .015)
    if name == 'horn': d = smin(d, ell(p, (0, 1.045, .055), (.032, .065, .075)), .03)
    G['top'] = d; U['top'] = u
    d, u = chain(p, V['tail'], V['lr'], .05)
    if name == 'lop': d = smin(cap(p, (0, .30, .28), (0, .34, .38), .05, .05)[0], ell(p, (0, .345, .425), (.118, .118, .112)), .03); u = np.ones_like(u)
    if name == 'horn':
        t = A(V['tail'][3])
        for s in (-1, 1): d = smin(d, rotell(p, t + [s * .045, .045, .0], (.078, .055, .042), (s * .75, .8, 0)), .03)
        u = np.where((p[:, 1] > .385) & (p[:, 2] > .55), 1, u * .85)
    if name == 'sprout': b2 = ell(p, A(V['tail'][3]) + [0, .005, -.01], (.062, .062, .062)); u = np.where(b2 < d + .004, 1, u * .85); d = smin(d, b2, .02)
    G['tail'] = d; U['tail'] = u
    return G, U
BLEND = {'armL': .055, 'armR': .055, 'legL': .07, 'legR': .07, 'earL': .055, 'earR': .055, 'top': .045, 'tail': .06}
def field(p, name):
    G, _ = parts(p, name); d = G['body']
    for k, s in BLEND.items(): d = smin(d, G[k], s)
    return d
def grad(p, name, e=1.5e-3):
    g = np.stack([field(p + np.eye(3)[i] * e, name) - field(p - np.eye(3)[i] * e, name) for i in range(3)], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12)
def snap(p, name, n=4):
    for _ in range(n): p = p - grad(p, name) * np.clip(field(p, name), -.02, .02)[:, None]
    return p

def surface_nets(name, h=.0135):
    lo, hi = A([-.80, -.03, -.36]), A([.80, 1.42, .86]); n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    F = np.concatenate([field(c, name) for c in np.array_split(g, 24)]).reshape(n); s = F < 0
    acc = np.zeros(tuple(n - 1) + (3,)); cnt = np.zeros(tuple(n - 1)); cor = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    sl = lambda c: tuple(slice(c[i], n[i] - 1 + c[i]) for i in range(3))
    for a in cor:
        for i in range(3):
            if a[i]: continue
            b = list(a); b[i] = 1; fa, fb = F[sl(a)], F[sl(b)]; x = (fa < 0) != (fb < 0); t = np.where(x, fa / np.where(x, fa - fb, 1), 0)
            v = np.stack([np.full_like(t, a[q]) for q in range(3)], -1); v[..., i] = t; acc += v * x[..., None]; cnt += x
    m = cnt > 0; vid = -np.ones(tuple(n - 1), int); vid[m] = np.arange(m.sum()); ijk = np.argwhere(m); P = lo + h * (ijk + acc[m] / cnt[m][:, None]); quads = []
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3; e = np.eye(3, dtype=int); a = s[tuple(slice(0, n[q] - 1) if q == i else slice(1, n[q] - 1) for q in range(3))]; b = s[tuple(slice(1, n[q]) if q == i else slice(1, n[q] - 1) for q in range(3))]
        for flip, w in ((False, a & ~b), (True, ~a & b)):
            c = np.argwhere(w); c[:, j] += 1; c[:, k] += 1; q = np.stack([vid[tuple((c - o).T)] for o in (e[j] + e[k], e[k], 0 * e[j], e[j])], 1); quads.append(q[:, ::-1] if flip else q)
    return P, np.concatenate(quads)

def thin(P, F, tris):  # Blender collapse decimation
    me = bpy.data.meshes.new('t'); me.from_pydata(P.tolist(), [], F.tolist()); ob = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = tris / (len(F) * 2); m.use_collapse_triangulate = True
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = A([list(q.co) for q in e.vertices]); f = A([list(q.vertices) for q in e.polygons]); bpy.data.objects.remove(ob); return v, f
def outward(P, N, F): k = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); w = (k * N[F].sum(1)).sum(1) < 0; F = F.copy(); F[w] = F[w][:, ::-1]; return F

# ---------------------------------------------------------------- weights
def seg_w(u, n):  # blend across a chain of n bones, u 0..1
    W = np.zeros((len(u), n)); f = np.clip(np.clip(u, 0, 1) * n - .5, 0, n - 1); i = np.floor(f).astype(int); t = f - i; t = t * t * (3 - 2 * t); r = np.arange(len(u)); W[r, i] += 1 - t; W[r, np.minimum(i + 1, n - 1)] += t; return W
def weights(P, name):
    G, U = parts(P, name); keys = list(G); D = np.stack([G[k] for k in keys], 1); s = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, 1) / .020); s /= s.sum(1, keepdims=True); W = np.zeros((len(P), len(NAMES))); S = {k: s[:, i] for i, k in enumerate(keys)}
    y = P[:, 1]; ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); a = ss((y - .26) / .22); b = ss((y - .46) / .22)
    W[:, IDX['hips']] += S['body'] * (1 - a); W[:, IDX['belly']] += S['body'] * a * (1 - b); W[:, IDX['head']] += S['body'] * a * b; ew = seg_w(U['ear'], 3)
    for n in 'LR':
        u = np.clip((np.abs(P[:, 0]) - ARM[0][0]) / (ARM[2][0] - ARM[0][0]), 0, 1.3); up = ss((u - .5) / .62 + .5); ha = np.clip((u - .97) / .16 + .5, 0, 1)
        for k, w in (('uarm', 1 - up), ('farm', up * (1 - ha)), ('hand', up * ha)): W[:, IDX[k + n]] += S['arm' + n] * w
        f = np.maximum(np.clip((.125 - y) / .06, 0, 1), np.clip((-.06 - P[:, 2]) / .05, 0, 1)); W[:, IDX['leg' + n]] += S['leg' + n] * (1 - f); W[:, IDX['foot' + n]] += S['leg' + n] * f
        for i in range(3): W[:, IDX['ear' + n + str(i)]] += S['ear' + n] * ew[:, i]
    for k in ('top', 'tail'):
        w = seg_w(U[k], 3)
        for i in range(3): W[:, IDX[k + str(i)]] += S[k] * w[:, i]
    o = np.argsort(-W, 1)[:, :4]; Q = np.zeros_like(W); r = np.arange(len(P))[:, None]; Q[r, o] = W[r, o]; Q[Q < .01] = 0; Q /= Q.sum(1, keepdims=True)
    near = D.min(1); eu = np.zeros(len(P)); lu = np.zeros(len(P))   # colour masks: along ears, horns, tail, top / along limbs
    for k in ('earL', 'earR', 'top', 'tail'): eu = np.where(G[k] <= near + .004, np.maximum(U[k[:3] if k[0] == 'e' else k], .02), eu)
    for k in ('armL', 'armR', 'legL', 'legR'): lu = np.where(G[k] <= near + .004, np.maximum(U[k[:3]], .02), lu)
    return Q, eu, lu

def ambient(P, N, Pm, Fm, rays=48, far=.5):  # short range occlusion against the full body
    t = BVHTree.FromPolygons([Vector(v) for v in Pm], [tuple(f) for f in Fm]); rng = np.random.default_rng(3); d = rng.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.zeros(len(P))
    for i in range(len(P)):
        q = d + N[i] * 1.02; q /= np.linalg.norm(q, axis=1, keepdims=True); s = Vector(P[i] + N[i] * .006); c = 0
        for r in q:
            h = t.ray_cast(s, Vector(r), far)[3]
            if h is not None: c += 1 - h / far
        o[i] = 1 - c / rays
    return o

# ---------------------------------------------------------------- eyes, lids, goo ball
def sph(c, r, pole, front, th1, nu, nv, az=math.pi, rim=0.):
    """part of a sphere around `pole`: th1 = opening angle, az = half width of the azimuth range around `front`, rim = rolled edge thickness"""
    pole = A(pole, float); front = A(front, float); side = np.cross(pole, front); full = az >= math.pi; cols = nu if full else nu + 1; V = []; N = []; F = []
    prof = [(r * math.sin(t), r * math.cos(t), math.sin(t), math.cos(t)) for t in (th1 * j / nv for j in range(nv + 1))]
    if rim:
        R0, y0 = r * math.sin(th1), r * math.cos(th1)
        for a in (50, 100, 150): t = math.radians(a); prof.append((R0 - rim * .55 * (1 - math.cos(t)), y0 - rim * .5 * math.sin(t), math.cos(t), -math.sin(t)))
    for R_, y, nr, ny in prof:
        for i in range(cols): a = -az + 2 * az * i / nu; dr = front * math.cos(a) + side * math.sin(a); V.append(A(c) + dr * R_ + pole * y); N.append(dr * nr + pole * ny)
    for j in range(len(prof) - 1):
        for i in range(nu): i2 = (i + 1) % cols; a, b, e, f = j * cols + i, j * cols + i2, (j + 1) * cols + i2, (j + 1) * cols + i; F.append((a, f, e)); F += [(a, e, b)] if j else []
    V, N, F = A(V), A(N), A(F); k = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = F[np.linalg.norm(k, axis=1) > 1e-9]; return V, N, outward(V, N, F)
def face_parts(lod):
    q = [(26, 11), (14, 6)][lod]; l = [(18, 6), (10, 3)][lod]; g = [(14, 9), (8, 5)][lod]; O = []; w = math.radians(118)
    for s, n, idv in ((-1, 'L', .2), (1, 'R', .4)):
        c = EYE * [s, 1, 1]; O.append(('eye' + n, idv) + sph(c, EYE_R, (0, 0, -1), (0, 1, 0), math.radians(112), *q))
        O.append(('lidU' + n, .6) + sph(c, EYE_R * 1.075, (0, 1, 0), (0, 0, -1), math.radians(88), *l, az=w, rim=.016)); O.append(('lidD' + n, .6) + sph(c, EYE_R * 1.065, (0, -1, 0), (0, 0, -1), math.radians(88), *l, az=w, rim=.016))
    O.append(('goo', .8) + sph((0, -.4, 0), GOO_R, (0, 1, 0), (0, 0, -1), math.pi, *g)); return O

# ---------------------------------------------------------------- Blender objects + export
def to_bl(P): return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
def mesh_obj(name, P, N, F, W, col, arm):
    me = bpy.data.meshes.new(name); me.from_pydata(to_bl(P).tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(to_bl(N).tolist())
    c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', col.astype(np.float32).ravel()); me.color_attributes.active_color = c; me.materials.append(MAT); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    for i, n in enumerate(NAMES):
        g = ob.vertex_groups.new(name=n)
        for k in np.nonzero(W[:, i] > 0)[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
    ob.parent = arm; m = ob.modifiers.new('a', 'ARMATURE'); m.object = arm
bpy.ops.wm.read_factory_settings(use_empty=True); MAT = bpy.data.materials.new('gloom')
ad = bpy.data.armatures.new('rig'); arm = bpy.data.objects.new('rig', ad); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, p, h in BONES: b = ad.edit_bones.new(n); q = Vector(to_bl(A([h], float))[0]); b.head = q; b.tail = q + Vector((0, 0, .05)); b.parent = ad.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT')
for v in VAR: arm['joints_' + v] = [float(x) for n, key, s, par in CH for i in range(4) for x in (VAR[v][key][i][0] * s, *VAR[v][key][i][1:])]   # 4 chains x 4 joints
for lod, tris in ((0, 6400), (1, 1500)):
    for v in VAR:
        if lod == 0: VAR[v]['hi'] = surface_nets(v)
        P, F = thin(*VAR[v]['hi'], tris); P = snap(P, v); N = grad(P, v); F = outward(P, N, F)
        if lod == 0: VAR[v]['ao'] = (P, F)
        W, eu, lu = weights(P, v); ao = ambient(P, N, *VAR[v]['ao']); mesh_obj(f'{v}_{lod}', P, N, F, W, np.stack([ao, eu, lu, np.zeros(len(P))], 1), arm); print(v, lod, len(P), 'verts', len(F), 'tris', 'top', P[:, 1].max().round(3))
    Vs, Ns, Fs, Ws, Cs, o = [], [], [], [], [], 0
    for b, idv, V, N, F in face_parts(lod): w = np.zeros((len(V), len(NAMES))); w[:, IDX[b]] = 1; c = np.ones((len(V), 4)); c[:, 1:3] = 0; c[:, 3] = idv; Vs.append(V); Ns.append(N); Fs.append(F + o); Ws.append(w); Cs.append(c); o += len(V)
    F = np.concatenate(Fs); mesh_obj(f'face_{lod}', np.concatenate(Vs), np.concatenate(Ns), F, np.concatenate(Ws), np.concatenate(Cs), arm); print('face', lod, len(F), 'tris')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_skins=True, export_animations=False, export_extras=True, export_vertex_color='ACTIVE', export_texcoords=False)
print('saved', os.path.getsize(OUT) // 1024, 'kB')
