// node tools/dev/render/bench.mjs tools/dev/render/front.mjs   the colour front in four steps, then a small splat close up
export default async ({ ev, shot }) => {
  await ev(() => { const T = __G.test; T.start(1); T.step(.1); __G.player.god = true; __G.colour.reset(); T.pose(-9.4, 0, 33, .05, -.18); __G.weapons.update(0); __G.colour.flood('stacks', { x: -9, z: 31 }); });
  for (let i = 0; i < 4; i++) { await ev(() => { for (let k = 0; k < 7; k++) { __G.colour.update(1 / 30); __G.lighting.sun.colour(1 / 30); } }); await shot('r_front' + i); }
  await ev(() => { __G.colour.reset(); __G.lighting.sun.colour(.1); __G.test.pose(-9.4, 0, 33, 1.2, -.1); __G.weapons.update(0); __G.colour.bloom(-11, 32, 2.5, 9); for (let k = 0; k < 9; k++) { __G.colour.update(1 / 30); __G.lighting.sun.colour(1 / 30); } }); await shot('r_splat0'); await ev(() => { for (let k = 0; k < 90; k++) __G.lighting.sun.colour(1 / 30); }); await shot('r_splat1');
};
