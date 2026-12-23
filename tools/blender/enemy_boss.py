# Builds the giant Gloom of level 2 (assets/models/enemy_boss.glb).  /opt/bl/v/bin/python tools/blender/enemy_boss.py
# Same method, same skeleton and same helpers as the small ones (enemy_gloom.py), different body: one enormous pear with stubby
# legs, koala ears, bushy brows and a crown it took from the castle. Modelled 1.2 m tall, scaled up in the game.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'enemy_gloom.py')).read().split('bpy.ops.wm.read_factory_settings')[0])   # helpers only, nothing is built there
OUT = os.path.join(HERE, '../../assets/models/enemy_boss.glb')

EYE_R, EYE = .150, A([.158, .865, -.262]); GOO_R = .13
ARM = [(.455, .60, -.03), (.60, .54, -.04), (.745, .48, -.05)]; LEG = [(.235, .20, -.02), (.25, .085, -.04)]
EAR = [(.31, .98, .03), (.41, 1.06, .03), (.50, 1.085, .03), (.585, 1.06, .03)]
TOP = [(.0, 1.165, .0), (0, 1.21, 0), (0, 1.25, 0), (0, 1.29, 0)]                                    # the crown rides on top0
POS = {'hips': (0, .26, 0), 'belly': (0, .46, 0), 'head': (0, .70, 0), 'goo': (0, -.4, 0)}
for s, n in ((-1, 'L'), (1, 'R')):
    m = lambda p: (p[0] * s, p[1], p[2])
    for b in ('eye', 'lidU', 'lidD'): POS[b + n] = m(EYE)
    for b, p in zip(('uarm', 'farm', 'hand'), ARM): POS[b + n] = m(p)
    for b, p in zip(('leg', 'foot'), LEG): POS[b + n] = m(p)
    for i in range(3): POS['ear' + n + str(i)] = m(EAR[i])
for i in range(3): POS['top' + str(i)] = TOP[i]
BROW = A([.165, 1.035, -.335]); POS['tail0'] = (-BROW[0], BROW[1], BROW[2]); POS['tail1'] = tuple(BROW); POS['tail2'] = (0, .30, .5)   # this one's tail bones move its eyebrows
PAR = {'tail0': 'head', 'tail1': 'head', 'tail2': 'hips'}; BONES = [(n, PAR.get(n, p), POS[n]) for n, p, h in BONES]

def parts(p, name=None):
    mir = np.abs(p) * [1, 0, 0] + p * [0, 1, 1]; R = p[:, 0] >= 0; G = {}; U = {}
    b = smin(ell(p, (0, .445, .0), (.535, .385, .475)), ell(p, (0, .855, .0), (.415, .325, .365)), .34)
    b = smin(b, ell(p, (0, .40, -.17), (.41, .295, .37)), .16)                                   # the belly
    b = smin(b, ell(mir, (.235, .655, -.275), (.150, .115, .125)), .12)                           # jowly cheeks
    b = smin(b, ell(p, (0, .635, -.325), (.18, .080, .095)), .10)                                # muzzle
    b = smin(b, ell(p, (0, .30, .47), (.115, .115, .115)), .05)                                  # powder puff tail
    G['body'] = b
    d, u = chain(mir, ARM, [.098, .080, .078]); hx, hy, hz = ARM[2]; h = ell(mir, (hx + .055, hy, hz), (.112, .092, .108))
    for a in (-38, 2, 42): t = math.radians(a); h = smin(h, cap(mir, (hx + .09, hy, hz + .05 * math.sin(t)), (hx + .09 + .088 * math.cos(t), hy - .008, hz + .125 * math.sin(t)), .052, .053)[0], .018)
    h = smin(h, cap(mir, (hx + .02, hy + .02, hz - .07), (hx + .05, hy + .06, hz - .15), .046, .045)[0], .025)
    arm = smin(d, h, .04); U['arm'] = np.clip(np.where(h < d + .012, 1, u * .92), 0, 1); G['armR'] = np.where(R, arm, 9.); G['armL'] = np.where(R, 9., arm)
    d, u = chain(mir, LEG, [.150, .110]); f = ell(mir, (.268, .080, -.150), (.158, .094, .215))
    for tx, tz in ((-.092, -.30), (0, -.335), (.092, -.30)): f = smin(f, ell(mir, (.272 + tx, .066, tz), (.064, .062, .072)), .025)
    leg = np.maximum(smin(d, f, .06), .004 - p[:, 1]); U['leg'] = np.where(f < d + .01, 1, u * .85); G['legR'] = np.where(R, leg, 9.); G['legL'] = np.where(R, 9., leg)
    d, u = chain(mir, EAR, [.075, .072, .075, .07], .05); d = smin(d, ell(mir, (.535, 1.085, .03), (.128, .135, .070)), .05); d = -smin(-d, ell(mir, (.545, 1.085, -.075), (.085, .092, .062)), .03)   # round ears, dished in front
    G['earR'] = np.where(R, d, 9.); G['earL'] = np.where(R, 9., d); U['ear'] = u; return G, U
BLEND = {'armL': .08, 'armR': .08, 'legL': .10, 'legR': .10, 'earL': .055, 'earR': .055}

# the crown: a fat golden band with five points, a sweet on each
CROWN_Y, CR = 1.175, .150
def crown(p):
    q = p - [0, CROWN_Y, 0]; r = np.hypot(q[:, 0], q[:, 2]); d = None; w = lambda y0, R, a: np.hypot(r - R, q[:, 1] - y0) - a
    band = np.maximum(np.abs(r - CR - q[:, 1] * .10) - .016, np.abs(q[:, 1] - .035) - .040) - .008; d = smin(band, smin(w(.0, CR, .021), w(.072, CR + .006, .014), .01), .012)
    for i in range(5):
        a = 2 * math.pi * i / 5 - math.pi / 2; c, s = math.cos(a), math.sin(a); d = smin(d, cap(q, (c * CR, .065, s * CR), (c * (CR + .022), .148, s * (CR + .022)), .040, .013)[0], .02)
    return d, q
def sweets(q): return np.min([np.linalg.norm(q - A([math.cos(a) * (CR + .024), .168, math.sin(a) * (CR + .024)]), axis=1) - .031 for a in (2 * math.pi * i / 5 - math.pi / 2 for i in range(5))] + [np.linalg.norm((q - A([math.cos(a) * (CR + .026), .036, math.sin(a) * (CR + .026)])) * [1, 1, 1], axis=1) - .024 for a in (2 * math.pi * (i + .5) / 5 - math.pi / 2 for i in range(5))], axis=0)
def brow(p): # two bushy caterpillars
    m = np.abs(p) * [1, 0, 0] + p * [0, 1, 1]; c = BROW; d = None
    for t in np.linspace(-1, 1, 7): k = ell(m, c + [t * .118, .020 * (1 - t * t) + .006 * math.sin(t * 9), .030 * t * t], (.040, .040 - .010 * abs(t), .036)); d = k if d is None else smin(d, k, .018)
    return d
skinf = field
def field(p, name):
    if name == 'crown': d, q = crown(p); return np.minimum(d, sweets(q))
    if name == 'brow': return brow(p)
    return skinf(p, name)
BOX = {'boss': ((-1.02, -.03, -.66), (1.02, 1.28, .66), .0155), 'crown': ((-.24, 1.12, -.24), (.24, 1.40, .24), .0068), 'brow': ((-.34, .95, -.44), (.34, 1.12, -.24), .0085)}
src = open(os.path.join(HERE, 'enemy_gloom.py')).read(); fn = 'def surface_nets' + src.split('def surface_nets')[1].split('\ndef thin')[0]      # same mesher, other box
exec(fn.replace('lo, hi = A([-.80, -.03, -.36]), A([.80, 1.42, .86])', 'lo, hi, h = A(BOX[name][0]), A(BOX[name][1]), BOX[name][2]'))

def weights(P):
    G, U = parts(P); keys = list(G); D = np.stack([G[k] for k in keys], 1); s = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, 1) / .030); s /= s.sum(1, keepdims=True); W = np.zeros((len(P), len(NAMES))); S = {k: s[:, i] for i, k in enumerate(keys)}
    y = P[:, 1]; ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); a = ss((y - .22) / .30); b = ss((y - .50) / .26); W[:, IDX['hips']] += S['body'] * (1 - a); W[:, IDX['belly']] += S['body'] * a * (1 - b); W[:, IDX['head']] += S['body'] * a * b; ew = seg_w(U['ear'], 3)
    for n in 'LR':
        u = np.clip((np.abs(P[:, 0]) - ARM[0][0]) / (ARM[2][0] - ARM[0][0]), 0, 1.3); up = ss((u - .5) / .62 + .5); ha = np.clip((u - .97) / .16 + .5, 0, 1)
        for k, w in (('uarm', 1 - up), ('farm', up * (1 - ha)), ('hand', up * ha)): W[:, IDX[k + n]] += S['arm' + n] * w
        f = np.maximum(np.clip((.155 - y) / .07, 0, 1), np.clip((-.17 - P[:, 2]) / .06, 0, 1)); W[:, IDX['leg' + n]] += S['leg' + n] * (1 - f); W[:, IDX['foot' + n]] += S['leg' + n] * f
        for i in range(3): W[:, IDX['ear' + n + str(i)]] += S['ear' + n] * ew[:, i]
    o = np.argsort(-W, 1)[:, :4]; Q = np.zeros_like(W); r = np.arange(len(P))[:, None]; Q[r, o] = W[r, o]; Q[Q < .01] = 0; Q /= Q.sum(1, keepdims=True); near = D.min(1); eu = np.zeros(len(P)); lu = np.zeros(len(P))
    for k in ('earL', 'earR'): eu = np.where(G[k] <= near + .004, np.maximum(U['ear'], .02), eu)
    for k in ('armL', 'armR', 'legL', 'legR'): lu = np.where(G[k] <= near + .004, np.maximum(U[k[:3]], .02), lu)
    return Q, eu, lu
def face(lod):
    q = [(40, 17), (20, 8)][lod]; l = [(30, 9), (14, 4)][lod]; g = [(26, 16), (12, 8)][lod]; O = []; w = math.radians(118)
    for s, n, idv in ((-1, 'L', .2), (1, 'R', .4)):
        c = EYE * [s, 1, 1]; O.append(('eye' + n, idv) + sph(c, EYE_R, (0, 0, -1), (0, 1, 0), math.radians(112), *q))
        O.append(('lidU' + n, .6) + sph(c, EYE_R * 1.075, (0, 1, 0), (0, 0, -1), math.radians(88), *l, az=w, rim=.017)); O.append(('lidD' + n, .6) + sph(c, EYE_R * 1.065, (0, -1, 0), (0, 0, -1), math.radians(88), *l, az=w, rim=.017))
    O.append(('goo', .8) + sph((0, -.4, 0), GOO_R, (0, 1, 0), (0, 0, -1), math.pi, *g)); return O

bpy.ops.wm.read_factory_settings(use_empty=True); MAT = bpy.data.materials.new('boss'); ad = bpy.data.armatures.new('rig'); arm = bpy.data.objects.new('rig', ad); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, p, h in BONES: b = ad.edit_bones.new(n); q = Vector(to_bl(A([h], float))[0]); b.head = q; b.tail = q + Vector((0, 0, .05)); b.parent = ad.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT'); hi = {n: surface_nets(n) for n in BOX}; full = None
for lod, tris in ((0, dict(boss=11000, crown=3200, brow=1300)), (1, dict(boss=3600, crown=900, brow=360))):
    Vs, Ns, Fs, Ws, Cs, o = [], [], [], [], [], 0
    def add(V, N, F, w, c): global o; Vs.append(V); Ns.append(N); Fs.append(F + o); Ws.append(w); Cs.append(c); o += len(V)
    P, F = thin(*hi['boss'], tris['boss']); P = snap(P, 'boss'); N = grad(P, 'boss'); F = outward(P, N, F); full = full or (P, F); W, eu, lu = weights(P); add(P, N, F, W, np.stack([ambient(P, N, *full), eu, lu, np.zeros(len(P))], 1))
    P, F = thin(*hi['crown'], tris['crown']); P = snap(P, 'crown'); N = grad(P, 'crown', 6e-4); F = outward(P, N, F); w = np.zeros((len(P), len(NAMES))); w[:, IDX['top0']] = 1; d, q = crown(P); sw = sweets(q) < d; a = np.arctan2(q[:, 2], q[:, 0]) / (2 * math.pi) + .25; add(P, N, F, w, np.stack([ambient(P, N, P, F), sw * 1., np.round((a % 1) * 10) % 10 / 10, np.ones(len(P))], 1))
    P, F = thin(*hi['brow'], tris['brow']); P = snap(P, 'brow'); N = grad(P, 'brow'); F = outward(P, N, F); w = np.zeros((len(P), len(NAMES))); w[P[:, 0] < 0, IDX['tail0']] = 1; w[P[:, 0] >= 0, IDX['tail1']] = 1; c = np.ones((len(P), 4)); c[:, 1:3] = 0; c[:, 3] = .7; add(P, N, F, w, c)
    for b, idv, V, N, F in face(lod): w = np.zeros((len(V), len(NAMES))); w[:, IDX[b]] = 1; c = np.ones((len(V), 4)); c[:, 1:3] = 0; c[:, 3] = idv; add(V, N, F, w, c)
    F = np.concatenate(Fs); mesh_obj(f'boss_{lod}', np.concatenate(Vs), np.concatenate(Ns), F, np.concatenate(Ws), np.concatenate(Cs), arm); print('boss', lod, len(F), 'tris', o, 'verts')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_skins=True, export_animations=False, export_extras=True, export_vertex_color='ACTIVE', export_texcoords=False)
print('saved', os.path.getsize(OUT) // 1024, 'kB')
