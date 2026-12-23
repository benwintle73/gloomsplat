// node tools/shot.mjs tools/dev/render/budget.mjs   draws and triangles per pass at each stage, late shader compiles, heaviest meshes
import { P1, P2 } from './tour.mjs';
export default async ({ ev }) => console.log(await ev(([P1, P2]) => {
  const G = __G, P = G.layout.id === 2 ? P2 : P1, T = G.test, R = G.renderer, out = [], n0 = R.info.programs.length, orig = R.render.bind(R); let log = []; R.render = (s, c) => { const t = R.info.render.triangles, d = R.info.render.calls; orig(s, c); if (R.info.render.triangles - t > 20) log.push(`${s === G.viewScene ? 'kit' : s.overrideMaterial ? 'shadow' : 'world'} ${R.info.render.calls - d}d ${Math.round((R.info.render.triangles - t) / 1000)}k`); };
  for (const k in P) { const [st, x, z, y, p] = P[k]; T.start(st); G.player.god = true; T.step(.4); T.pose(x, 0, z, y, p); G.input.keys.add('Mouse0'); T.step(.15); G.input.keys.delete('Mouse0'); log = []; T.render(1); out.push(k.padEnd(7) + log.join(' | ') + ' = ' + G.lighting.stats()); }
  for (const q of ['low', 'medium', 'ultra', 'high']) { G.lighting.setQuality(q); T.render(1); } G.colour.flood(Object.keys(G.colour.zones)[2], { x: 0, z: -10 }); T.step(.3); G.lighting.flash({ pos: [0, 1, 0], color: '#ff77b7', intensity: 5, dur: .1 }); T.render(2); R.render = orig;
  const m = []; G.scene.traverse(o => { if (o.isMesh) m.push([o.name || o.type, Math.round((o.geometry.index || o.geometry.attributes.position).count / 3 * (o.isInstancedMesh ? o.count : 1))]); }); m.sort((a, b) => b[1] - a[1]); const own = R.info.programs.length;
  return [...out, 'heaviest ' + m.slice(0, 14).map(a => a.join(':')).join(' '), `programs after warm-up ${n0}, now ${own}`, 'gl error ' + R.getContext().getError(), JSON.stringify(G.lighting.warm)].join('\n');
}, [P1, P2]));
