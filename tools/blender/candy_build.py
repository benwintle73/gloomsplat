# Builds Candy Kingdom: node tools/dev/level/dump_candy.mjs /tmp/c.json && /opt/bl/v/bin/python tools/blender/candy_build.py /tmp/c.json [--fast = no light bake] [--lite = phone version]
# Same method as level_build.py: sweets stand on the collision boxes, soft sky light with colour bounce is baked into the vertex colours, all goes into one gzipped GLB.
import bpy, sys, os, json, struct, gzip, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from candy_world import *
from candy_ground import build_ground
import level_cull
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets'); FAST, LITE = '--fast' in sys.argv, '--lite' in sys.argv; DET[0] = .52 if LITE else 1.; t0 = time.time(); log = lambda *a: print(f'{time.time() - t0:5.1f}s', *a, flush=True)
L = json.load(open(sys.argv[1])); BX = L['boxes']; S = {}; DEG = 180 / PI
zone = lambda x, z: ('arenaW' if x < 0 else 'arenaE') if z < -21.4 else ('courtW' if x < 0 else 'courtE') if z < 4 else 'forestN' if z < 20.2 else 'forestS' if z < 36.7 else 'bank'
def put(o, x, y, z, yaw=0, zn=None): S.setdefault(zn or zone(x, z), B()).add(o, (x, y, z), (0, yaw, 0))
# ---- everything that has a collider
GUM = ['straw', 'yellow', 'grape', 'mint', 'orange', 'aqua']; MACS = [('mint', 'straw'), ('grape', 'butter'), ('yellow', 'rose'), ('aqua', 'straw'), ('rose', 'mint'), ('orange', 'grape')]; BARS = [(0, None), (1, 'grape'), (2, None), (0, 'aqua'), (1, None), (0, 'straw'), (3, None), (1, 'mint'), (0, None), (2, 'orange')]
CUPS = [('aqua', 'white', 'rose', 'cherry'), ('grape', 'butter', 'cream', 'star'), ('straw', 'white', 'mintc', 'heart'), ('mint', 'yellow', 'cream', 'cherry'), ('orange', 'white', 'lilac', 'candle')]; GL = ['straw', 'dark', 'mint', 'grape', 'yellow', 'aqua']; CR = ['rose', 'cream', 'mint', 'lilac', 'butter']; cnt = {}
for b in BX:
    k = b['kind']; n = cnt[k] = cnt.get(k, -1) + 1; x, z, yaw, h = b['x'], b['z'], b['yaw'] * DEG, 2 * b['hy']; y = b['y'] - b['hy']; tall = yaw + (90 if k == 'chocbar' and b['hx'] < b['hz'] else 0)
    f = dict(gumdrop=lambda: gumdrop(b['hx'], h, GUM[n % 6]), macaron=lambda: macaron(*MACS[n % 6], n, b['hx'], h), wafer=lambda: wafer(2 * b['hx'], h, 2 * b['hz'], CR[n % 5], n), donut=lambda: donut(2 * b['hx'], 2 * b['hz'], h, GL[n % 6], n), chocbar=lambda: chocbar(b['hx'], b['hz'], h, n, BARS[n % 10]), cupcake=lambda: cupcake(b['hx'], h, *CUPS[n % 5], n), machine=lambda: machine_base(['straw', 'aqua', 'grape'][n], ['yellow', 'straw', 'orange'][n]), cookiehut=cookiehut, fountain=fountain, deck=lambda: deck(b['hx'], b['hz'], h), deckRail=lambda: rail(2 * b['hz']), cane=lambda: candy(h - .9, .56, .56, 'straw', 'white', 1.1, r=.27)).get(k)
    if f: put(f(), x, y, z, tall)
    if k == 'cane': put(tube([(0, h - .95, 0), (0, h - .5, 0), (.25, h - .05, 0), (.75, h + .05, 0), (1.15, h - .3, 0), (1.2, h - .8, 0)], .27, 12, colf=lambda i: 'white' if i % 2 else 'straw'), x, 0, z, 180 if x > 0 else 0)
for p in L['pads']: put(pad_ring(p['r']), p['x'], 0, p['z'])
# ---- structures
S['bank'].add(river()); S['fenceW'], S['fenceE'] = B(), B()
S['fenceW'].add(fence(75.2, 1), (-30, 0, 54), (0, 90, 0)); S['fenceE'].add(fence(75.2, 2), (30, 0, -21.2), (0, -90, 0)); S['bank'].add(fence(60, 3), (30, 0, 54), (0, 180, 0))
CA = castle(); [S.setdefault('castle', B()).parts.append(p) for p in CA.parts]
RB = ['straw', 'orange', 'yellow', 'mint', 'aqua', 'grape', 'rose']
def beads(a, b_, sag, k0=0):  # strings of sweets across the lanes
    a, b_ = np.array(a, float), np.array(b_, float); n = max(6, round(math.dist(a, b_) / .85)); t = np.linspace(0, 1, 2 * n + 1); p = a + (b_ - a) * t[:, None]; p[:, 1] -= sag * 4 * t * (1 - t); b = B().add(tube(p, .025, 5, 'cream', 'matte')); yaw = math.degrees(math.atan2(-(b_ - a)[2], (b_ - a)[0]))
    for i in range(n): b.add(detail(.8)(bonbon)(.17, RB[(i + k0) % 7], 'white', 5) if i % 2 else solid(o_heart(), .24, .1, .04, RB[(i + k0) % 7]), p[2 * i + 1] - [0, .2, 0], (0, yaw, 0))
    return b
for a, b_, k in (((-29.7, 4.2, 47), (-14.5, 6.2, 51), 0), ((-7.5, 6.8, 27.4), (4.6, 6, 34.2), 2), ((-16.6, 6.4, 34), (-7.4, 6.9, 27.4), 4), ((5.4, 6.3, 21.8), (16.6, 6.8, 26.8), 1), ((-17.2, 5, 24), (-10.8, 6, 16.6), 3), ((13.4, 6.3, 7.4), (27.4, 5.5, 8.4), 5), ((-26.6, 6.3, 12.4), (-18.8, 6, 4.8), 0), ((12.6, 5.5, 34.4), (16.6, 6.8, 26.8), 6)): put(beads(a, b_, .7, k), 0, 0, 0, zn=zone((a[0] + b_[0]) / 2, (a[2] + b_[2]) / 2))
back = beyond(); log('static', {k: S[k].tris() for k in S}, 'beyond', {k: back[k].tris() for k in back})
# ---- moving parts, each in its own local space
M = dict(m_lolly0=lolly(0), m_lolly1=lolly(1), m_lolly2=lolly(2), m_lolly3=lolly(3), m_gum=detail(1.35 if LITE else 1)(ball)(.17, 9, 5, 'white'), m_jelly=jelly(), m_arrow=arrow(), m_sweet=bonbon(.3, '#ffcf2e', '#fff0a0', 7, 'gold'), m_target=target(), m_fill=puff(o_circ(36), .98, .03, .012, 'aqua', 'keep'), m_gate=gate(), m_dial=dial(), m_star=solid(o_star(), .55, .24, .045, 'yellow').add(cyl(.08, .5, .02, 8, 'yellow'), (0, -.8, 0)),
         m_bulb=ball(.085, 9, 6, 'white', 'glow'), m_blob=ball(.16, 9, 6, 'milk'), m_marsh=cyl(.24, .34, .08, 14, 'white', 'matte', bottom=True), m_cloud=B().add(fluff(3, 1, 'white', 'white')).add(fluff(2.2, 2, 'white', 'white', 14), (3.0, -.5, .3)).add(fluff(2.0, 3, 'white', 'white', 14), (-2.9, -.6, 0)).add(fluff(1.5, 4, 'white', 'white', 12), (1.2, 1.7, .2)),
         m_ship=B().add(bonbon(2.2, 'straw', 'white', 6)).add(rbox(2.2, .8, 1.1, .2, 2, 'milk'), (0, -3.2, 0)).add(ball(.35, 10, 6, 'mint'), (-.5, -2.6, 0)).add(ball(.35, 10, 6, 'yellow'), (.5, -2.6, 0)))
for sx in (-1, 1): M['m_ship'].add(tube([(sx * .9, -3.0, 0), (sx * 1.1, -1.7, 0)], .05, 5, 'cream'))
G = build_ground(L); log('ground', G.tris(), 'moving', {k: M[k].tris() for k in M})
# ---- hidden faces out, then the light bake
bags = [('s', k, S[k], np.zeros(3)) for k in S if S[k].parts] + [('b', k, back[k], np.zeros(3)) for k in back] + [('g', 'ground', G, np.zeros(3))]
for i, k in enumerate(M): bags.append(('m', k, M[k], np.array([(i % 8) * 60 - 200, 300 + (i // 8) * 60, 0.])))
Ps, Ns, Cs, Fs, refs, o = [], [], [], [], [], 0
for kind, name, bag, off in bags:
    for p in bag.parts: Ps.append(p[0] + off); Ns.append(p[1]); Cs.append(p[2]); Fs.append(p[4] + o); refs.append((p, o, len(p[0]))); o += len(p[0])
P, N, C, F = (np.concatenate(a) for a in (Ps, Ns, Cs, Fs)); log('verts', len(P), 'tris', len(F))
base_eyes = level_cull.eyes; level_cull.eyes = lambda ly: np.concatenate([base_eyes(ly)[:-3]] + [[(p['x'] + a, h, p['z'] + c) for a in (-3, 0, 3) for c in (-3, 0, 3) for h in (3.4, 5.0)] for p in L['pads']] + [[(b['x'] + a, 4.3, b['z'] + c) for a in (-2.6, 0, 2.6) for c in (-3.8, 0, 3.8)] for b in BX if b['kind'] == 'deck'])
st = np.concatenate([np.full(sum(len(p[4]) for p in bag.parts), kind != 'm') for kind, name, bag, off in bags]); keep = np.ones(len(F), bool); keep[st] = level_cull.seen(P, F[st], L); F = F[keep]; log('seen', len(F)); o = 0
for r in refs: k = len(r[0][4]); r[0][4] = r[0][4][keep[o:o + k]]; o += k
def bake():
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('w'); q = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1).astype('f4')  # to Blender's Z up
    me.vertices.add(len(P)); me.vertices.foreach_set('co', q(P).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.ravel().astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype='i4') * 3); me.update(calc_edges=True)
    me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[C * .85, np.ones(len(C))].astype('f4').ravel()); me.color_attributes.active_color = me.color_attributes.new('bake', 'FLOAT_COLOR', 'POINT'); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices(q(N).tolist())
    ob = bpy.data.objects.new('w', me); sc = bpy.context.scene; sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'col'; d = nt.nodes.new('ShaderNodeBsdfDiffuse'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(at.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], ou.inputs[0]); me.materials.append(m)
    sc.world = w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = 36; cy.max_bounces = cy.diffuse_bounces = 2; cy.use_denoising = cy.use_adaptive_sampling = False; cy.seed = 3
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); irr = np.empty(len(P) * 4, 'f4'); me.color_attributes['bake'].data.foreach_get('color', irr); irr = irr.reshape(-1, 4)[:, :3].astype(float); log('baked', irr.mean(0))
    # floor light map from the same scene
    from scipy.ndimage import gaussian_filter; from PIL import Image
    g = bpy.data.meshes.new('g'); g.from_pydata([(-30, 50, .004), (30, 50, .004), (30, -54, .004), (-30, -54, .004)], [], [(0, 3, 2, 1)]); uv = g.uv_layers.new(name='u')
    for i, c in enumerate([(0, 1), (0, 0), (1, 0), (1, 1)]): uv.data[i].uv = c
    go = bpy.data.objects.new('g', g); sc.collection.objects.link(go); IW, IH = 512, 896; im = bpy.data.images.new('ao', IW, IH, float_buffer=True); gm = bpy.data.materials.new('gm'); gm.use_nodes = True; x = gm.node_tree.nodes.new('ShaderNodeTexImage'); x.image = im; gm.node_tree.nodes.active = x; g.materials.append(gm)
    ob.select_set(False); go.select_set(True); bpy.context.view_layer.objects.active = go; cy.samples = 48; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='IMAGE_TEXTURES', margin=0); a = np.empty(IW * IH * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(IH, IW, 4)[::-1, :, :3]
    a = np.clip(np.stack([gaussian_filter(a[..., k], .8) for k in range(3)], -1), 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); im = Image.fromarray((a * 255).astype('u1')); im.save(os.path.join(OUT, 'textures/candy_floor_light.webp'), quality=90, method=6); im.resize((256, 448)).save(os.path.join(OUT, 'mobile/textures/candy_floor_light.webp'), quality=88); log('floor light', a.mean())
    # vertices buried in a neighbour bake black: take the light of the vertices around them, and a neutral value when the whole piece is buried
    bad = irr.max(1) < .09; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]])
    for _ in range(5): g = ~bad[E[:, 1]]; w = np.bincount(E[g, 0], minlength=len(P)); nw = np.stack([np.bincount(E[g, 0], irr[E[g, 1], k], len(P)) for k in range(3)], 1); fix = bad & (w > 0); irr[fix] = nw[fix] / w[fix][:, None]; bad &= ~fix
    irr[bad] = .6; return np.clip(irr / ((1 + N[:, 1]) / 2 + (1 - N[:, 1]) / 2 * .6)[:, None], 0, 1.06) * .62 + .38
ao = np.ones((len(P), 3)) if FAST else bake()
# ---- GLB
buf = bytearray(); views, acc, ms, nodes, mats, tot = [], [], [], [], [], {}
def push(a, ct, ty, target, norm=False, mm=False, stride=None):
    while len(buf) % 4: buf.append(0)
    v = dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target); d = dict(bufferView=len(views), componentType=ct, count=len(a), type=ty)
    if stride: v['byteStride'] = stride
    if norm: d['normalized'] = True
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    views.append(v); buf.extend(a.tobytes()); acc.append(d); return len(acc) - 1
it = iter(refs)
for kind, name, bag, off in bags:
    by = {}
    for p in bag.parts:
        _, o, n = next(it); mt = p[5]; c = p[2] if mt in ('glow', 'ground', 'keep', 'jelly', 'gold', 'flow') else np.clip(p[2] * ao[o:o + n] ** 1.1, 0, 1); by.setdefault('backdrop' if kind == 'b' and mt not in ('flow', 'wafer') else mt, []).append((p[0], p[1], c, p[3], p[4]))
    for mt, ps in by.items():
        k = 0; A = [[], [], [], [], []]
        for p in ps:
            for i in range(4): A[i].append(p[i])
            A[4].append(p[4] + k); k += len(p[0])
        uv = mt in ('ground', 'flow', 'wafer'); P_, N_, C_, U_, F_ = map(np.concatenate, A)
        if not len(F_): continue
        pq = 128. if mt == 'backdrop' else 1024. if kind == 'm' or mt == 'flow' else 512.; nq = 32. if mt == 'backdrop' else 64. if LITE else 128.; rec = np.concatenate([np.round(P_ * pq), np.round(N_ * nq), np.round(np.sqrt(np.clip(C_, 0, 1)) * 255), np.round(U_ * 2048 * uv)], 1).astype('i4')[F_.ravel()]; _, ix, inv = np.unique(rec, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); od = np.argsort(ix); rk = np.empty_like(od); rk[od] = np.arange(len(od)); rec = rec[ix[od]]; I = rk[inv].reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
        nn = np.zeros((len(rec), 4), '<i2'); nn[:, :3] = np.clip(rec[:, 3:6] * 32767 / nq, -32767, 32767); cc = np.full((len(rec), 4), 65535, '<u2'); cc[:, :3] = np.round((rec[:, 6:9] / 255.) ** 2 * 65535); I = I.astype('<u4' if len(rec) > 65535 else '<u2')
        at = dict(POSITION=push((rec[:, :3] / pq).astype('<f4'), 5126, 'VEC3', 34962, mm=True), NORMAL=push(nn, 5122, 'VEC3', 34962, True, stride=8), COLOR_0=push(cc, 5123, 'VEC4', 34962, True))
        if uv: at['TEXCOORD_0'] = push((rec[:, 9:11] / 2048).astype('<f4'), 5126, 'VEC2', 34962)
        if mt not in mats: mats.append(mt)
        key_ = f'{name}|{mt}'; ms.append(dict(name=key_, primitives=[dict(attributes=at, indices=push(I.ravel(), 5125 if I.itemsize == 4 else 5123, 'SCALAR', 34963), material=mats.index(mt))])); nodes.append(dict(name=key_, mesh=len(ms) - 1)); tot[key_] = len(I)
while len(buf) % 4: buf.append(0)
j = json.dumps(dict(asset=dict(version='2.0', generator='candy_build'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=ms, materials=[dict(name='candy_' + m) for m in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]), separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
raw = struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf; fn = os.path.join(OUT, f"models/candy{'_lite' * LITE}.glb.bin")
with open(fn, 'wb') as f: f.write(gzip.compress(raw, 9, mtime=0))
log(tot); log('total', sum(tot.values()), 'tris', len(raw) / 1e6, 'MB raw', os.path.getsize(fn) / 1e6, 'MB')
