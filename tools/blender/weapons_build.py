# python weapons_build.py  -> assets/models/weapons_glb.bin (gzipped GLB, vertex colours, no textures). Then run weapons_grasp.py to fit the hands.
import sys, time, gzip, json, struct
from weapons_lib import *
import weapons_squeeze as SQ, weapons_bubble as BB, weapons_hands as H
t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); keep = []; total = 0
for mod, k in ((SQ, 'sq'), (BB, 'bb')):
    mod.build(); obs = {n: mesh(f'{k}_{n}', p) for n, p in parts.items()}; trees = {n: tree(o) for n, (o, c) in obs.items() if n not in mod.SOFT}
    for n, (o, c) in obs.items(): paint(o, c, [trees[n]] if n in ('can', 'cell', 'trigger') and n in trees else [] if n in mod.SOFT else list(trees.values())); keep.append(o); total += tris(o); print(f'{time.time() - t0:4.0f}s {o.name} {tris(o)}', flush=True)
P = H.build(); low, C = mesh('hand_mesh', [(v, f, c) for v, f, c, w in P]); W = np.concatenate([w for *_, w in P]); paint(low, C, [tree(low)], .75, .035); print('hand', tris(low), 'guns', total)
for i, b in enumerate(H.BONES):
    g = low.vertex_groups.new(name=b); w = np.round(W[:, i], 2)
    for x in np.unique(w):
        if x > .01: g.add(np.where(w == x)[0].tolist(), float(x), 'REPLACE')
ad = bpy.data.armatures.new('hand_rig'); ar = bpy.data.objects.new('hand_rig', ad); bpy.context.collection.objects.link(ar); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode='EDIT'); eb = {}
def bone(n, a, b, par=None): e = ad.edit_bones.new(n); e.head = Vector(a) * S; e.tail = Vector(b) * S; e.parent = eb.get(par); eb[n] = e
bone('hand', (0, 0, 0), (0, 60, 0)); bone('forearm', (0, 0, 0), (0, -200, 0), 'hand')
for n in ['thumb'] + H.FING:
    for i in range(3): bone(f'{n}{i + 1}', H.SK[n]['J'][i], H.SK[n]['J'][i + 1], 'hand' if i == 0 else f'{n}{i}')
bpy.ops.object.mode_set(mode='OBJECT'); low.parent = ar; low.modifiers.new('a', 'ARMATURE').object = ar; keep += [low, ar]; f = f'{OUT}/weapons.glb'
bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_yup=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_normals=True, export_tangents=False, export_texcoords=False, export_animations=False, export_skins=True)
# snap to fine steps so gzip bites
b = bytearray(open(f, 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + n]); base = 28 + n; seen = set(); step = dict(POSITION=2 ** -15, NORMAL=2 ** -8, COLOR_0=2 ** -9, WEIGHTS_0=2 ** -8)
print({k for m in J['meshes'] for p in m['primitives'] for k in p['attributes']})
for m in J['meshes']:
    for p in m['primitives']:
        for k, i in p['attributes'].items():
            a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]
            if k not in step or i in seen or a['componentType'] != 5126: continue
            seen.add(i); c = {'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']] * a['count']; o = base + v.get('byteOffset', 0) + a.get('byteOffset', 0); x = np.frombuffer(b, '<f4', c, o); b[o:o + c * 4] = (np.round(x / step[k]) * step[k] + 0.).astype('<f4').tobytes()
open(f'{OUT}/weapons_glb.bin', 'wb').write(gzip.compress(bytes(b), 9, mtime=0)); os.remove(f); print('%.2f MB' % (os.path.getsize(f'{OUT}/weapons_glb.bin') / 1e6), '%.0fs' % (time.time() - t0))
