// What the player sees: volley, wave, dizzy, phase change, party.   node tools/shot.mjs tools/dev/enemies/boss_view.mjs --level 2 --w 800 --h 450 --q medium
export default async ({ ev, shot }) => {
  await ev(() => { const G = __G; G.test.start(3); G.player.god = true; window.at = (s, extra) => { for (let i = 0; i < 1500 && G.boss.state !== s; i++) { aim(); G.test.step(1 / 60); } for (let i = 0; i < extra * 60; i++) { aim(); G.test.step(1 / 60); } }; window.aim = () => { const B = G.boss.pos, P = G.player; G.test.pose(P.pos.x, 0, P.pos.z, Math.atan2(-(B.x - P.pos.x), -(B.z - P.pos.z)), .10); }; G.test.pose(0, 0, -25.5, 0, .1); });
  for (const [n, s, x] of [['volley', 'after', .45], ['wave', 'dizzy', .75]]) { await ev(([s, x]) => at(s, x), [s, x]); await shot('enemy_boss_v_' + n); }
  await ev(() => { const B = __G.boss; at('idle', .3); __G.input.keys.add('Mouse0'); at('volley', .8); __G.input.keys.clear(); }); await shot('enemy_boss_v_shot'); await ev(() => { __G.boss.damage(1e6, { point: __G.boss.pos.clone().setY(2) }); at('trip', .9); }); await shot('enemy_boss_v_trip');
};
