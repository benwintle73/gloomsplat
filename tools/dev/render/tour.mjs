// node tools/shot.mjs tools/dev/render/tour.mjs   env: ONLY=gate,plaza  MASK=0|part|1  PRE=r_
export const P = { front: [1, -9.4, 32, .1, -.35], gate: [0, -3, 50, 0, .02], sky: [0, -3, 50, 0, .45], back: [0, -3, 40, 2.6, .3], stacks: [1, -9.4, 33, .05, .02], tunnel: [1, 6.6, 20.2, 1.57, 0], plaza: [2, -9.5, 4, -.25, .06], booth: [3, -2.7, -8, 0, -.1], hall: [3, 19.5, -4.5, -.35, 0], dock: [4, -3, -27, .1, .03], boat: [4, 6, -44, -.3, .12] };
const FRONT = { front: [-9.4, 24], gate: [-3, 44], sky: [-3, 40], back: [0, 50], stacks: [-9, 26], tunnel: [0, 20], plaza: [-6, -4], booth: [-2.7, -10], hall: [22, -12], dock: [-4, -36], boat: [8, -50] };
export default async ({ ev, shot }) => {
  const pre = process.env.PRE || 'r_';
  for (const k of (process.env.ONLY || Object.keys(P).join()).split(',')) for (const mk of (process.env.MASK || '0,part,1').split(',')) {
    const [st, x, z, yaw, pitch] = P[k]; await ev(([st, x, z, yaw, pitch, mk, f]) => { const G = __G, T = G.test, C = G.colour; T.start(st); T.step(.1); G.player.god = true; C.reset(); if (mk === '1') for (const n of ['gate', 'stacks', 'plaza', 'dock']) C.fill(n); C.update(0); if (mk === '1') C.shown = 1; T.render(1); if (mk === 'part') { C.bloom(f[0], f[1], 40, 11); for (let i = 0; i < 24; i++) { C.update(1 / 30); G.lighting.sun.colour(1 / 30); } C.shown = .35; } T.pose(x, 0, z, yaw, pitch); G.weapons.update(0); }, [st, x, z, yaw, pitch, mk, FRONT[k]]); await shot(pre + k + '_' + mk);
  }
  console.log(await ev(() => __G.lighting.stats() + ' ' + JSON.stringify(__G.lighting.warm)));
};
