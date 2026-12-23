import * as THREE from 'three';
import { Events } from './events.js'; import { Physics } from './physics.js'; import { Input } from './input.js'; import { Player } from './player.js'; import { Combat } from './combat.js'; import { Mission } from './mission.js'; import { CandyMission } from './mission2.js'; import { Hud } from './hud.js'; import { Touch, isTouch } from './touch.js'; import { Pad } from './gamepad.js'; import { Assist } from './assist.js'; import { Colour } from './colour.js'; import { layout as factory } from '../level/layout.js'; import { layout as candy } from '../level/candy/layout.js';
import { createBoss } from '../enemies/boss.js'; import { createLighting } from '../render/lighting.js'; import { createWeapons } from '../weapons/weapons.js'; import { createEnemies } from '../enemies/enemies.js'; import { createAudio } from '../audio/audio.js';
const Q = new URLSearchParams(location.search), TEST = window.__TEST || Q.has('test'), $ = s => document.querySelector(s), layout = Q.get('level') === '2' ? candy : factory;
const store = { get() { try { return JSON.parse(localStorage.gloomsplat || '{}'); } catch { return {}; } }, set(v) { try { localStorage.gloomsplat = JSON.stringify(v); } catch { } } };
const G = window.__G = { THREE, TEST, events: new Events(), layout, time: { t: 0, dt: 0, raw: 0, scale: 1 }, settings: { sens: 1, fov: 78, volume: .8, invertY: false, quality: 'auto', difficulty: 'normal', showFps: false, stick: 1, rumble: true, ...store.get() }, assetBase: new URL('../../assets/', import.meta.url).href };
// Phones get half-size textures, 24 kHz sound, smaller shadow maps and start on the low tier.
if (G.mobile = isTouch()) { document.documentElement.classList.add('touch'); THREE.DefaultLoadingManager.setURLModifier(u => u.replace(/\/assets\/(textures|models)\/([^/]+\.(webp|jpg))$/, '/assets/mobile/$1/$2')); try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { } }
if (Q.get('q')) G.settings.quality = Q.get('q');
async function boot() {
  const canvas = $('#view'), bar = $('#load i'), prog = (v, t) => { bar.style.width = v * 100 + '%'; $('#load span').textContent = t; };
  G.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: true }); G.renderer.setSize(innerWidth, innerHeight, false);
  G.scene = new THREE.Scene(); G.camera = new THREE.PerspectiveCamera(78, innerWidth / innerHeight, .05, 400); G.scene.add(G.camera);
  G.viewScene = new THREE.Scene(); G.viewCamera = new THREE.PerspectiveCamera(54, innerWidth / innerHeight, .01, 10);
  G.physics = new Physics(); G.physics.bounds = layout.bounds; for (const b of layout.boxes) G.physics.add(b); G.physics.build();
  G.input = new Input(canvas); G.player = new Player(G); G.combat = new Combat(G); G.colour = new Colour(G);
  prog(.05, 'Opening the toy box'); const { createLevel } = await (layout.id === 2 ? import('../level/candy/level.js') : import('../level/level.js')); G.level = await createLevel(G, f => prog(.05 + f * .4, 'Stacking toy blocks'));
  prog(.45, 'Switching on the sun'); G.lighting = await createLighting(G); prog(.6, 'Filling the paint'); G.weapons = await createWeapons(G); prog(.75, 'Waking the Glooms'); G.enemies = await createEnemies(G); if (layout.boss) G.boss = await createBoss(G); for (const d of layout.doors || []) G.physics.add(d); prog(.88, 'Tuning the band'); G.audio = await createAudio(G);
  G.mission = new (layout.id === 2 ? CandyMission : Mission)(G, layout); G.hud = new Hud(G); G.assist = new Assist(G); G.pad = new Pad(G); if (G.mobile) G.touch = new Touch(G); G.player.spawn(layout.start.p, layout.start.yaw);
  prog(.95, 'Compiling shaders'); await G.lighting.warmup?.(f => prog(.95 + f * .05, 'Compiling shaders')); prog(1, 'Ready');
  addEventListener('resize', resize); resize(); ui();
  if (!TEST) requestAnimationFrame(loop); G.ready = true; document.body.classList.add('ready');
}
function resize() { const w = innerWidth, h = innerHeight; for (const c of [G.camera, G.viewCamera]) { c.aspect = w / h; c.updateProjectionMatrix(); } const k = G.mobile ? Math.min(devicePixelRatio || 1, 2) : 1; G.lighting.resize?.(Math.round(w * k), Math.round(h * k)); }
export function step(dt) { // one simulation tick. Order matters.
  const t = G.time; t.dt = dt; t.t += dt; G.touch?.update(); if (G.pad.on) G.assist.update(dt, 2.4); else if (G.mobile) G.assist.update(dt); else G.assist.see = null; G.player.update(dt); G.weapons.update(dt); G.enemies.update(dt); G.boss?.update(dt); G.combat.update(dt); G.mission.update(dt); G.colour.update(dt); G.level.update?.(dt); G.audio.update?.(dt); G.hud.update(dt); G.input.endFrame();
}
function render(dt = 1 / 60) { G.lighting.render(dt); }
let last = 0, playing = false, menuT = 0;
function loop(now) {
  requestAnimationFrame(loop); const raw = (now - last) / 1000; last = now; if (raw > 1) return; G.time.raw = raw; const dt = Math.min(raw, 1 / 20) * G.time.scale;
  G.pad?.update(dt); if (playing) step(dt); else { menuT += dt; if (!G.started) { const a = menuT * .06, c = layout.menuCam; G.camera.position.set(c[0] + Math.sin(a) * 1.2, c[1], c[2] - Math.min(c[3], menuT * .12)); G.camera.rotation.set(.04, Math.sin(a * .7) * .12 - .03, 0, 'YXZ'); G.camera.updateMatrixWorld(); G.level.update?.(dt); } }
  render(playing || !G.started ? dt : 0);
}
G.setPlaying = v => { playing = v; document.body.classList.toggle('playing', v); };
function ui() {
  const S = G.settings, I = G.input, bind = (id, k, f = Number) => { const e = $('#' + id); e.type === 'checkbox' ? e.checked = S[k] : e.value = S[k]; const show = () => { const o = e.parentElement.querySelector('output'); if (o) o.textContent = e.value; }; show(); e.addEventListener('input', () => { S[k] = e.type === 'checkbox' ? e.checked : f(e.value); show(); store.set(S); G.events.emit('settings', { key: k }); }); };
  bind('s-sens', 'sens'); bind('s-fov', 'fov'); bind('s-vol', 'volume'); bind('s-inv', 'invertY'); bind('s-fps', 'showFps'); bind('s-stick', 'stick'); bind('s-rum', 'rumble'); bind('s-diff', 'difficulty', String); bind('s-q', 'quality', String);
  const go = () => { if (G.pad.on) return G.pad.play(); G.audio.resume?.(); I.lock(); };
  const fresh = () => { for (const k in G.combat.stats) G.combat.stats[k] = 0; G.mission.done = false; G.mission.winT = 0; G.player.god = false; G.mission.deaths = 0; G.mission.respawnT = 0; G.weapons.refill?.(); G.started = false; };
  const pick = d => { if (!G.ready) return; $('#s-diff').value = d; $('#s-diff').dispatchEvent(new Event('input')); go(); }; $('#start').onclick = () => pick('normal'); $('#easy').onclick = () => pick('easy'); $('#resume').onclick = go; $('#restart').onclick = () => { fresh(); go(); };
  $('#again').onclick = () => { fresh(); document.body.classList.remove('ended'); go(); }; $('#full').onclick = () => document.documentElement.requestFullscreen?.().catch(() => { });
  const open = n => { const u = new URL(location.href); n === 1 ? u.searchParams.delete('level') : u.searchParams.set('level', n); location.href = u.href; }; for (const b of document.querySelectorAll('[data-level]')) { b.classList.toggle('on', +b.dataset.level === layout.id); b.onclick = () => +b.dataset.level !== layout.id && open(+b.dataset.level); }
  $('#next').hidden = layout.id !== 1; $('#next').onclick = () => open(2); if (layout.id === 2) { document.body.classList.add('candy'); $('.sub').textContent = 'Candy Kingdom has lost its colour. Splat it back!'; }
  I.onlockfail = () => { $('#lockmsg').hidden = false; };
  I.onlock = v => { if (v) { $('#lockmsg').hidden = true; if (!G.started) { G.started = true; G.hud.fadeV = 1; G.hud.fadeTo = 0; G.mission.start(0); } G.setPlaying(true); document.body.classList.remove('paused'); } else if (!G.mission.done) { G.setPlaying(false); if (G.started) document.body.classList.add('paused'); G.audio.pause?.(); } };
  G.events.on('mission:complete', r => { const m = Math.floor(r.time / 60), s = String(Math.floor(r.time % 60)).padStart(2, '0'); const acc = Math.min(100, Math.round(r.hits / Math.max(1, r.shots) * 100)), stars = 1 + (r.deaths <= 2) + (acc >= 35 && r.kills >= 15); $('#stars').innerHTML = [1, 2, 3].map(n => `<i class="${n <= stars ? 'f' : ''}">★</i>`).join(''); $('#stats').innerHTML = [['Friends rescued', r.kills], ['Time', `${m}:${s}`], ['On target', acc + '%'], ['Times slimed', r.deaths], ...(G.mission.sweets ? [['Golden sweets', G.mission.sweets.filter(q => q.got).length + ' of ' + G.mission.sweets.length]] : [])].map(([a, b]) => `<div><b>${b}</b><span>${a}</span></div>`).join(''); G.setPlaying(false); document.body.classList.add('ended'); document.exitPointerLock?.(); });
}
G.test = { step(sec, dt = 1 / 60) { for (let n = Math.round(sec / dt); n-- > 0;) step(dt); }, render(n = 1) { for (; n-- > 0;) render(1 / 60); }, start(i = 0) { G.started = true; G.hud.fadeV = G.hud.fadeTo = 0; G.mission.start(i); document.body.classList.add('playing'); }, pose(x, y, z, yaw, pitch = 0) { G.player.pos.set(x, y, z); G.player.vel.set(0, 0, 0); G.player.yaw = yaw; G.player.pitch = pitch; G.player.update(0); }, resize };
boot().catch(e => { console.error(e); $('#load span').textContent = 'Could not start: ' + e.message; });
