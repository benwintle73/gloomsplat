// In-game look check: node tools/shot.mjs tools/dev/weapons/look.mjs [--w --h --q]   (TOUCH=1 for the phone layout). Shots are written as shots/w_*.png
const T = process.env.TAG || '';
export default async ({ ev, shot }) => {
  await ev(() => { const G = __G; G.test.start(); G.player.god = true; G.test.step(1); }); await shot('w_idle' + T);
  await ev(() => { __G.input.down('Mouse0'); __G.test.step(.5); }); await shot('w_fire' + T);
  await ev(() => { const G = __G; for (let i = 0; i < 9; i++) { G.weapons.slots[0].mag = 30; G.player.yaw -= .055; G.player.pitch = -.06 + .05 * (i % 3); G.test.step(.3); } __G.input.up('Mouse0'); G.test.step(1.2); }); await shot('w_wall' + T);
  await ev(() => { __G.input.down('Mouse2'); __G.test.step(.6); }); await shot('w_ads' + T);
  await ev(() => { const G = __G; __G.input.up('Mouse2'); G.colour?.fill?.('gate'); G.test.step(2.5); const F = G.player.forward, p = G.player.pos; G.player.god = false; G.player.damage(20, p.clone().add(F.clone().multiplyScalar(3))); G.events.emit('enemy:death', { enemy: { aimY: .5 }, pos: p.clone().addScaledVector(F, 4.5).setY(p.y) }); G.test.step(.16); }); await shot('w_rescue' + T);
  await ev(() => { const G = __G; __G.input.down('Digit2'); G.test.step(.05); __G.input.up('Digit2'); G.test.step(1.2); __G.input.down('Mouse0'); G.test.step(.05); __G.input.up('Mouse0'); G.test.step(.18); }); await shot('w_bubble' + T);
  console.log(JSON.stringify(await ev(() => { const r = __G.renderer?.info?.render; return { calls: r?.calls, tris: r?.triangles }; })));
  await ev(() => { const G = __G; G.input.down('Digit1'); G.test.step(.05); G.input.up('Digit1'); G.test.step(1.2); G.weapons.slots[0].mag = 9; G.input.down('KeyR'); G.test.step(.05); G.input.up('KeyR'); G.test.step(.95); }); await shot('w_shake' + T);
};
