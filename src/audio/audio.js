// Gloomsplat audio engine. Event driven (docs/CONTRACT.md) plus a light poll of player / creatures / mission / colour.
//   voices -> buses (weapons enemies world ambience | music ui) -> [low energy: lowpass] -> glue compressor -> limiter -> safety clip -> volume
//   sends  -> five soft convolvers (yard lane tunnel hall booth) blended by where the player stands
// Mix levels live in tools/audio/build.py (loudness table); numbers here are only context: distance, state, variation.
import { Bank } from './bank.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const BUSES = ['weapons', 'enemies', 'world', 'ambience', 'music', 'ui'], ROOMS = ['yard', 'lane', 'tunnel', 'hall', 'booth'];
const LIMIT = { shot: 4, handling: 5, impact: 8, goo: 7, whiz: 3, bark: 4, warn: 99, windup: 5, glow: 5, estep: 4, step: 4, body: 3, feedback: 4, rescue: 3, dot: 6, life: 5, misc: 16 }, MAXV = 56; // simultaneous voices per group
const SURF = { metal: 'hollow', wood: 'block', concrete: 'mat' };                 // toy boxes boom, blocks knock, foam and play mat thud
const BARKS = new Set(['spot', 'taunt', 'giggle', 'flank', 'cover', 'reload', 'hurt', 'mandown', 'lost', 'dizzy', 'cheer']);
// inside boxes: [room, x0, x1, z0, z1, feather]
const INSIDE = [['tunnel', -7.4, 4.8, 19.03, 21.37, 1.2], ['hall', 16, 30, -26, -2, 1.6], ['booth', -4.6, -.8, -11.2, -7.5, .7]];
const MUSIC = ['m_pad', 'm_box', 'm_pluck', 'm_bass', 'm_beat', 'm_bells', 'm_answer', 'm_whistle', 'm_brass', 'm_sneak'];
const BOSS = ['m_boss0', 'm_boss1', 'm_boss2'];                                 // level 2: the giant Gloom's gallop, one more layer per phase
const SEAT = { m_box: .18, m_bells: -.1, m_answer: .38, m_whistle: -.32, m_brass: .28, m_sneak: -.22, m_beat: .05 }; // where each player sits (-1 left .. 1 right)
// Who leads in each 24-bar round (51 s, A B A), counted from the moment the tune is won back: rests and turn-taking keep ten minutes from wearing thin. Letters: b bells, a melodica answer, w whistle
const LEAD = ['ba', '', 'w', 'b', 'a', 'baw', '', 'ba', 'w', '', 'bw', 'a'], REST = [0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; // REST: rounds where the ukulele sits out when nothing is happening

class AudioEngine {
  constructor(G) {
    this.G = G; this.candy = G.layout.id === 2; this.band = this.candy ? [...MUSIC, ...BOSS] : MUSIC; this.places = this.candy ? [] : INSIDE; this.bank = new Bank(G.assetBase + 'audio/', G.mobile ? 24000 : 0, this.candy ? 'candy/' : ''); this.ctx = null; this.on = false; this.voices = []; this.last = new Map(); this.count = {}; this.heard = {}; /* asked for / actually started: read by tools/dev/audio */ this.loops = new Map(); this.occ = new WeakMap();
    this.room = { yard: 1, lane: 0, tunnel: 0, hall: 0, booth: 0 }; this.inside = 0; this.heat = 0; this.calm = 9; this.layer = {}; this.duckGun = 0; this.duckRadio = 0; this.duckBig = 0; this.radioEnd = 0; this.t5 = 0; this.t10 = 0; this.rays = 0; this.impacts = 0; this.shots = 0; this.lastShot = -9; this.lastHit = -9; this.streak = 0; this.lastRescue = -9; this.beatT = 0; this.pend = {}; this.chat = [];
    this.lifeT = { toot: rnd(15, 35), chime: rnd(5, 12), bird: 3, toy: rnd(6, 16), hum: 5 }; this.done = false; this.won = false; this.dead = false; this.barkT = {}; this.glow = 0; this.bloomT = 0; this.bubble = false; this.cellN = 0; this.near = 0;
    const V = G.THREE.Vector3; this.v = new V(); this.up = new V(); this.fw = new V(); this.tmp = new V(); this.q = new V();
    const g = G.layout.boxes.find(b => b.kind === 'generator'); this.box = g ? { x: g.x, y: 1.2, z: g.z } : null; this.bind(); this.dom(); if (!G.TEST) this.bank.load().then(() => this.startLoops());
  }
  // ---------------------------------------------------------------- lifecycle
  resume() {
    try {
      if (!this.ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; let c; try { c = new C({ sampleRate: 48000, latencyHint: 'interactive' }); } catch { c = new C(); } this.attach(c); }
      this.on = true; this.bank.load().then(() => this.startLoops()); clearTimeout(this.offT); this.ctx.resume?.().catch(() => { }); const t = this.ctx.currentTime, v = this.vol.gain; v.cancelScheduledValues(t); v.setTargetAtTime(this.volume(), t, .06);
      if (this.done) this.fresh();
    } catch (e) { console.warn('audio off:', e.message); this.ctx = null; this.on = false; }
  }
  pause() { if (!this.ctx) return; const t = this.ctx.currentTime; this.vol.gain.cancelScheduledValues(t); this.vol.gain.setTargetAtTime(0, t, .025); clearTimeout(this.offT); this.offT = setTimeout(() => { this.on = false; this.ctx.suspend?.().catch(() => { }); }, 130); }
  volume() { return clamp(this.G.settings.volume ?? .8, 0, 1) ** 1.6; }
  fresh() { // a new game after the ending
    this.done = this.won = this.dead = false; this.heat = 0; this.layer = {}; this.fillEnd = this.party = this.lull = 0; if (this.jingle) { this.kill(this.jingle, .15); this.jingle = null; } if (!this.ctx) return; const t = this.ctx.currentTime; for (const k of this.band) { const l = this.loops.get(k); if (l) { l.g.gain.cancelScheduledValues(t); l.g.gain.setTargetAtTime(0, t, .1); l.v = 0; } }
  }
  attach(ctx) { // builds the graph on any BaseAudioContext (tests pass an OfflineAudioContext)
    const x = this.ctx = ctx, gain = (v = 1) => { const g = x.createGain(); g.gain.value = v; return g; }; this.voices.length = 0; this.loops.clear(); this.layer = {}; this.bus = {}; this.duck = {};
    this.vol = gain(this.volume()); this.vol.connect(x.destination);
    const clip = x.createWaveShaper(), n = 4097, c = new Float32Array(n); for (let i = 0; i < n; i++) { const v = (i / (n - 1) * 2 - 1), a = Math.abs(v); c[i] = Math.sign(v) * (a < .65 ? a : .65 + .15 * Math.tanh((a - .65) / .15)); } clip.curve = c; clip.connect(this.vol); // nothing ever leaves above 0.8 (-2 dBFS), rounded, not chopped
    const dyn = (th, knee, ratio, a, r, out, mk) => { const d = x.createDynamicsCompressor(); d.threshold.value = th; d.knee.value = knee; d.ratio.value = ratio; d.attack.value = a; d.release.value = r; const g = gain(mk); d.connect(g).connect(out); return d; };
    this.lim = dyn(-7, 3, 16, .002, .09, clip, .675); this.glue = dyn(-18, 12, 2, .015, .18, this.lim, .668); // trims cancel the node's built-in make-up gain (measured by tools/dev/audio/bench.mjs)
    const pre = this.pre = gain(1); pre.connect(this.glue); this.muffle = x.createBiquadFilter(); this.muffle.type = 'lowpass'; this.muffle.frequency.value = 20000; this.muffle.Q.value = .4; this.muffle.connect(pre);
    for (const b of BUSES) { const g = this.bus[b] = gain(), d = this.duck[b] = gain(); g.connect(d); d.connect(b === 'music' || b === 'ui' ? pre : this.muffle); }
    this.send = gain(); this.wet = gain(.8); this.wet.connect(this.muffle); this.roomIn = {}; for (const r of ROOMS) { this.roomIn[r] = gain(this.room[r]); this.send.connect(this.roomIn[r]); } this.panner(0, 0, 0, true); /* makes the browser load its HRTF set now, not on the first shot */ if (this.bank.snd.size) this.startLoops();
  }
  startLoops() { // called when both the context and the bank exist; safe to call twice. Everything rhythmic shares t0, so music, factory and music box stay in step
    if (!this.ctx || this.loops.size) return; const x = this.ctx, t0 = this.t0 = x.currentTime + .12; this.beat = this.bank.man?.beat || .5333333; this.meter = this.bank.man?.meter || 4; this.round = (this.bank.man?.bars || 24) * this.meter; // beats in a bar, beats in a loop
    for (const r of ROOMS) { const ir = this.bank.get('ir_' + r)?.[0]; if (!ir) continue; const c = x.createConvolver(), g = x.createGain(); c.normalize = false; c.buffer = this.atRate(ir.b); g.gain.value = ir.g * ir.b.sampleRate / x.sampleRate; this.roomIn[r].connect(c).connect(g).connect(this.wet); }
    const sr = this.G.mobile ? null : this.bank.get('ir_lane')?.[0]; this.stage = null; if (sr) { const c = x.createConvolver(), g = x.createGain(); c.normalize = false; c.buffer = this.atRate(sr.b); g.gain.value = sr.g * sr.b.sampleRate / x.sampleRate; this.stage = x.createGain(); this.stage.connect(c).connect(g).connect(this.bus.music); } // the band's own small stereo room (desktop only: a phone speaker would not show it)
    for (const k of this.band) this.loop(k, k, 'music', t0); this.loop('breeze', 'breeze', 'ambience', t0); this.loop('factory', 'factory', 'ambience', t0);
    for (const k of ['river', 'fountain']) if (this.candy) this.loop(k, k, 'ambience', t0, true); this.loop('canal', 'canal', 'ambience', t0, true); this.loop('musicbox', 'musicbox', 'world', t0, true); this.loop('claw', 'claw', 'world', t0, true); this.loop('ding', 'ding', 'world', t0, true); this.beds(1, true);
  }
  atRate(b) { // a ConvolverNode refuses a buffer whose rate differs from the context's (phones decode at 24 kHz): stretch it by linear interpolation
    const sr = this.ctx.sampleRate; if (b.sampleRate === sr) return b; const k = b.sampleRate / sr, n = Math.floor((b.length - 1) / k), o = new AudioBuffer({ length: n, numberOfChannels: b.numberOfChannels, sampleRate: sr }); for (let c = 0; c < b.numberOfChannels; c++) { const s = b.getChannelData(c), d = o.getChannelData(c); for (let i = 0; i < n; i++) { const p = i * k, j = p | 0; d[i] = s[j] + (s[j + 1] - s[j]) * (p - j); } } return o;
  }
  loop(key, name, bus, t, spatial) {
    const s = this.bank.get(name)?.[0]; if (!s) return; const x = this.ctx, src = x.createBufferSource(), g = x.createGain(), lp = x.createBiquadFilter(); src.buffer = s.b; src.loop = true; g.gain.value = 0; lp.type = 'lowpass'; lp.frequency.value = 20000; lp.Q.value = .3; src.connect(lp).connect(g); let p = null, k = s.g, out = g;
    if (spatial) { p = this.panner(0, 0, 0, false); g.connect(p).connect(this.bus[bus]); const w = x.createGain(); w.gain.value = .2; p.connect(w).connect(this.send); } else {
      if (SEAT[key] && x.createStereoPanner) { const q = x.createStereoPanner(); q.pan.value = SEAT[key]; g.connect(q); out = q; k *= Math.SQRT2; } out.connect(this.bus[bus]); // a panner feeds each side 3 dB less than a plain mono source would
      if (this.stage && bus === 'music' && key !== 'm_bass') { const w = x.createGain(); w.gain.value = key === 'm_beat' ? .10 : .20; out.connect(w).connect(this.stage); }
    } src.start(t); this.loops.set(key, { g, lp, p, k, v: 0, src });
  }
  setLoop(key, v, tau = .25, at) { const l = this.loops.get(key); if (!l || Math.abs(l.v - v) < .003 && (v || !l.v)) return; l.v = v; const t = this.ctx.currentTime, g = l.g.gain; g.cancelScheduledValues(t); l.at = at ?? t; g.setTargetAtTime(v * l.k, l.at, tau); }
  tint(key, f, tau = .4) { const l = this.loops.get(key); if (l && Math.abs(f / (l.f || 1) - 1) > .02) { l.f = f; l.lp.frequency.setTargetAtTime(f, this.ctx.currentTime, tau); } }
  // ---------------------------------------------------------------- voices
  panner(px, py, pz, hrtf) { const p = this.ctx.createPanner(); p.panningModel = hrtf ? 'HRTF' : 'equalpower'; p.distanceModel = 'linear'; p.rolloffFactor = 0; this.place(p, px, py, pz); return p; }
  place(p, a, b, c) { if (p.positionX) { p.positionX.value = a; p.positionY.value = b; p.positionZ.value = c; } else p.setPosition(a, b, c); }
  pick(name, a) { const n = a.length; if (n < 2) return 0; const l = this.last.get(name) || [-1, -1]; let i; do i = Math.random() * n | 0; while (i === l[0] || n > 3 && i === l[1]); l[1] = l[0]; l[0] = i; this.last.set(name, l); return i; } // random, never the last one (or two)
  // occlusion 0 open .. 1 blocked: a direct ray, then one over the top. Cached per source and rate limited.
  occlusion(pos, key) {
    const e = this.G.camera.position, t = this.G.time.t; let c = key && this.occ.get(key); if (c && t - c.t < .2) return c.v; if (this.rays > 7) return c ? c.v : .4; this.rays++;
    const a = this.tmp.set(pos.x, pos.y, pos.z), d = a.distanceTo(e); if (d < 1.2) return 0; a.x += (e.x - a.x) / d * .12; a.y += (e.y - a.y) / d * .12; a.z += (e.z - a.z) / d * .12; // start just off the surface that was hit
    let v = 0; if (!this.G.physics.clear(e, a)) { this.v.set((e.x + a.x) / 2, 3.4, (e.z + a.z) / 2); v = this.G.physics.clear(e, this.v) && this.G.physics.clear(this.v, a) ? .5 : 1; } if (key) { if (!c) this.occ.set(key, c = {}); c.v = v; c.t = t; } return v;
  }
  /** o: {pos, bus, group, gain, rate, vary (pitch +-), i (fixed variant), ref, max, hrtf, send, key, delay, pan, lp, occ:false} */
  play(name, o = {}) {
    const n = this.count; n[name] = (n[name] || 0) + 1; if (!this.on || !this.ctx) return null; const set = this.bank.get(name); if (!set) return null;
    const x = this.ctx, G = this.G, group = o.group || 'misc'; let g = (o.gain ?? 1) * 10 ** (rnd(-.7, .7) / 20), fc = o.lp || 20000, d = 0, send = o.send ?? .12;
    if (o.pos) {
      const c = G.camera.position; d = Math.hypot(o.pos.x - c.x, o.pos.y - c.y, o.pos.z - c.z); if (d > (o.max || 70)) return null; const ref = o.ref || 3; g *= ref / Math.max(ref, d) * (1 - smooth((o.max || 70) * .7, o.max || 70, d));
      const k = o.occ === false ? 0 : this.occlusion(o.pos, o.key); fc = Math.min(fc, 20000 * Math.exp(-d / 42)) * lerp(1, .16, k); g *= lerp(1, .55, k); send *= 1 + Math.min(3, d / 10) + k; if (g < .0012) return null;
    }
    let same = 0, old = null; for (const v of this.voices) if (v.group === group && !v.dying) { same++; if (!old) old = v; } if (same >= (LIMIT[group] || 6)) this.kill(old, .02);
    if (this.voices.length >= MAXV) { if (group === 'life' || group === 'estep' || group === 'step') return null; const q = this.voices.find(v => !v.dying && !KEEP.has(v.group)); if (q) this.kill(q, .02); }
    const s = set[o.i !== undefined ? o.i % set.length : this.pick(name, set)], src = x.createBufferSource(), a = x.createGain(), nodes = [src, a], at = x.currentTime + (o.delay || 0); src.buffer = s.b; src.playbackRate.value = (o.rate || 1) * (1 + rnd(-1, 1) * (o.vary ?? .025)); a.gain.value = g * s.g; let tail = src;
    if (fc < 16000) { const f = x.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.max(300, fc); f.Q.value = .3; tail.connect(f); tail = f; nodes.push(f); } tail.connect(a); tail = a;
    if (o.pos) { const p = this.panner(o.pos.x, o.pos.y, o.pos.z, o.hrtf && d < 45); tail.connect(p); tail = p; nodes.push(p); } else if (o.pan && x.createStereoPanner) { const p = x.createStereoPanner(); p.pan.value = o.pan; tail.connect(p); tail = p; nodes.push(p); }
    tail.connect(this.bus[o.bus || 'world']); if (send > .001) { const w = x.createGain(); w.gain.value = send; tail.connect(w).connect(this.send); nodes.push(w); }
    const v = { src, g: a, group, key: o.key, dying: false }; src.onended = () => { for (const q of nodes) q.disconnect(); const i = this.voices.indexOf(v); if (i >= 0) this.voices.splice(i, 1); }; src.start(at); this.voices.push(v); this.heard[name] = (this.heard[name] || 0) + 1; return v;
  }
  kill(v, tau = .02) { if (!v || v.dying) return; v.dying = true; const t = this.ctx.currentTime; v.g.gain.cancelScheduledValues(t); v.g.gain.setTargetAtTime(0, t, tau); try { v.src.stop(t + tau * 6); } catch { } }
  hush(enemy, ...groups) { for (const v of this.voices) if (v.key === enemy && groups.includes(v.group)) this.kill(v, .015); }
  voiceOf(e) { const v = e?.variant ?? e?.id ?? 0; if (typeof v === 'number') return Math.abs(Math.round(v)) % 3; let h = 0; for (const c of String(v)) h = h * 31 + c.charCodeAt(0) >>> 0; return h % 3; } // 0 tiny, 1 round, 2 big
  speak(kind, e, o = {}) { const p = e.pos, q = this.q.set(p.x, p.y + 1, p.z); return this.play(kind + this.voiceOf(e), { pos: q, key: e, bus: 'enemies', group: 'bark', ref: 5, max: 60, rate: .96 + ((e.id ?? 3) * 37 % 9) / 100, vary: .012, hrtf: true, send: .16, ...o }); }
  // ---------------------------------------------------------------- events
  bind() {
    const G = this.G, E = G.events, on = (n, f) => E.on(n, p => { try { f(p || {}); } catch (e) { if (!this.warned) { this.warned = true; console.warn('audio event', n, e.stack); } } }), now = () => this.ctx?.currentTime || 0, isB = id => /bubble/i.test(String(id));
    on('weapon:fire', p => {
      const b = this.bubble = isB(p.id), t = now(), burst = t - this.lastShot < .22; this.lastShot = t; this.shots = burst ? this.shots + 1 : 0; this.duckGun = 1; this.stir(this.live ? .02 : 0, .45);
      this.play(b ? 'bubble' : 'blast', { bus: 'weapons', group: 'shot', gain: burst ? .86 : 1.05, vary: .035, send: burst ? .07 : .12 });
      if (!b && p.mag > 0 && p.mag <= 6) this.play('lowpaint', { bus: 'weapons', group: 'handling', i: 6 - p.mag, vary: 0, send: 0 }); // nearly out: little plips climb over the last six shots
    });
    on('weapon:dry', () => this.play('dry', { bus: 'weapons', group: 'handling' }));
    on('weapon:reload', p => {
      const o = { bus: 'weapons', group: 'handling', send: .06 }, s = p.step; if (s === 'start') { this.cellN = 0; this.play('grab', o); } else if (s === 'end') this.play('grab', { ...o, gain: .7 });
      else if (s === 'shell') this.play('cell', { ...o, i: Math.min(5, this.cellN++), vary: .005 }); else if (s === 'magout') this.play('canpop', o); else if (s === 'magin') this.play('slam', o); else if (s === 'bolt') this.play('prime', o); else if (s === 'shake' || s === 'pump') this.play(s, o);
    });
    on('weapon:switch', p => this.play('swap', { bus: 'weapons', group: 'handling', i: isB(p.id) ? 1 : 0 })); on('weapon:ads', p => this.play('ads', { bus: 'weapons', group: 'handling', i: p.on ? 0 : 1, send: .02 }));
    on('impact', p => {
      if (p.source && p.source !== 'player' || this.impacts++ > 3) return; const pop = this.bubble && now() - this.lastShot < .6, o = { pos: p.point, group: 'impact', ref: 4, max: 60, send: .14 }; // a bubble burst lands many hits in a frame: four are plenty
      if (pop) this.play('bpop', { ...o, vary: .14, delay: rnd(.07), gain: 1.1 }); this.play('splat_' + (SURF[p.surface] || 'mat'), { ...o, vary: .08, gain: pop ? .5 : .75 + .2 * Math.min(1.5, p.power || 1) });
    });
    on('enemy:hit', p => {
      const t = now(), gap = t - this.lastHit, o = { bus: 'ui', group: 'feedback', send: 0, vary: 0 }; if (gap > .045) { this.streak = gap < 1.5 ? this.streak + 1 : 0; this.lastHit = t; const i = this.streak; this.play('hit', { ...o, i: i < 12 ? i : 7 + (i - 7) % 5 }); if (p.part === 'head') this.play('head', { ...o, i: i % 3 }); } // each hit in a run is one step higher
      if (this.impacts++ < 4 && p.point) this.play('splat_body', { pos: p.point, group: 'impact', ref: 4, max: 50, vary: .08, occ: false }); this.stir(.04, .8);
      if (!p.killed && p.enemy !== this.G.boss && this.streak > 2 && p.enemy?.pos && Math.random() < .22 && this.room4bark('dizzy', t)) this.speak('dizzy', p.enemy);
    });
    on('enemy:death', p => { // rescued!
      if (p.enemy && p.enemy === G.boss) return; const t = now(), q = p.pos || p.enemy?.pos; this.hush(p.enemy, 'bark', 'warn', 'windup'); if (!q || t - this.lastRescue < .13) return; this.lastRescue = t; this.duckBig = Math.max(this.duckBig, .5); this.play('rescue', { pos: this.q.set(q.x, q.y + 1, q.z), bus: 'ui', group: 'rescue', ref: 14, max: 140, occ: false, vary: 0, send: .1, gain: this.won ? .5 : 1 }); // full size at any fighting distance: this is the reward
    });
    on('glow:land', p => p.pos && this.play('glow_land', { pos: p.pos, bus: 'enemies', group: 'glow', ref: 5, max: 45, occ: false })); on('glow:hop', p => p.pos && this.play('glow_hop', { pos: p.pos, bus: 'enemies', group: 'glow', ref: 3, max: 25 }));
    on('glow:cheer', p => { const t = now(); if (!p.enemy?.pos || t - (this.barkT.cheer ?? -9) < .3) return; this.barkT.cheer = t; this.speak('cheer', p.enemy, { group: 'glow', ref: 6, occ: false }); }); on('glow:bye', p => p.pos && this.play('glow_bye', { pos: p.pos, bus: 'enemies', group: 'glow', ref: 5, max: 45, occ: false }));
    on('enemy:windup', p => { const q = p.pos || p.enemy?.pos; if (q) this.play('windup', { pos: q, key: p.enemy, bus: 'enemies', group: 'windup', ref: 5, max: 50, rate: clamp(1 / (p.dur || 1), .5, 2.2), vary: .02, hrtf: true, send: .1 }); });
    on('goo:launch', p => { if (p.enemy) this.hush(p.enemy, 'windup'); if (p.pos) this.play('goo_launch', { pos: p.pos, bus: 'enemies', group: 'goo', ref: 6, max: 80, vary: .05, hrtf: true, send: .13 }); this.stir(.05, .9); });
    on('goo:splat', p => p.point && this.play('goo_splat', { pos: p.point, bus: 'enemies', group: 'goo', ref: 3.5, max: 45, vary: .08, send: .14 })); on('bullet:whiz', p => this.play('goo_whoosh', { pos: p.point, bus: 'enemies', group: 'whiz', ref: 1.4, max: 9, gain: clamp(1.25 - p.dist * .3, .6, 1.1), vary: .08, hrtf: true, occ: false, send: .05 }));
    on('enemy:bark', p => {
      const e = p.enemy, y = p.type; if (!e?.pos || !BARKS.has(y)) return; if (y === 'giggle') { this.duckBig = Math.max(this.duckBig, .35); this.speak(y, e, { group: 'warn', ref: 9, max: 90, occ: false, send: .08 }); return this.stir(.05, .8); } // a throw is coming from out of sight: always heard, never stolen
      if (!this.room4bark(y, now())) return; this.speak(y, e); if (y !== 'lost') this.stir(.08, .5);
    });
    on('enemy:step', p => p.pos && this.play('step_mat', { pos: p.pos, bus: 'enemies', group: 'estep', ref: 3, max: 20, gain: 1.6, rate: 1.35, vary: .08, key: p.enemy }));
    on('player:damage', p => { this.play('splatted', { bus: 'ui', group: 'body', gain: clamp(.7 + (p.amount || 10) / 50, .7, 1.1), send: 0 }); this.duckBig = Math.max(this.duckBig, .5); this.stir(.2); });
    on('player:death', () => { this.dead = true; this.streak = 0; this.duckBig = 1.4; this.play('slimed', { bus: 'music', vary: 0, send: 0 }); });
    on('player:step', p => this.play('step_' + (SURF[p.surface] || 'mat'), { group: 'step', gain: p.crouch ? .45 : p.sprint ? 1.4 : 1, rate: p.sprint ? 1.04 : 1, vary: .06, pan: p.foot ? .1 : -.1, send: .08 }));
    on('player:land', p => this.play('land', { group: 'step', gain: clamp((p.speed || 4) / 5, .5, 1.3) })); on('player:jump', () => this.play('jump', { group: 'step' }));
    on('mission:radio', p => this.radio(p)); on('mission:stage', p => { this.pend.stage = p.stage; this.dead = false; if (p.stage > 0) this.fill(1.5); if (this.won) this.fresh(); if (p.stage === 0) this.heat = 0; }); on('mission:objective', () => { this.pend.obj = true; }); on('mission:checkpoint', () => { this.pend.check = true; });
    on('mission:respawn', () => { this.dead = false; this.heat = 0; this.quiet = true; this.play('respawn', { bus: 'ui', vary: 0, send: 0 }); }); on('mission:crane', p => { this.craneOn = !!p.on; if (p.on) this.play('ui_use', { bus: 'ui', vary: 0, send: 0 }); });
    on('colour:flood', () => { if (this.won) return; this.pend.flood = true; const t = now(); if (t - (this.lastFlood ?? -9) < 1) return; this.lastFlood = t; this.duckBig = 1.6; this.bloomT = 20; this.play('flood', { bus: 'music', vary: 0, send: 0, gain: 1.1 }); this.fill(2.2); this.party = t + 40; });
    on('mission:win', () => this.finale()); on('mission:complete', () => { this.done = true; this.craneOn = false; if (!this.won) this.finale(); this.settle(); });
    if (this.candy) this.sweets(on, now);
    on('settings', p => { if (p.key === 'volume' && this.ctx && this.on) this.vol.gain.setTargetAtTime(this.volume(), now(), .03); });
  }
  sweets(on, now) { // Candy Kingdom's own events
    const at = p => p && (p.isVector3 ? p : Array.isArray(p) ? { x: p[0], y: p[1], z: p[2] } : p), ui = { bus: 'ui', send: .04, vary: 0 }, voice = (name, p, o = {}) => { const q = at(p.pos) || this.G.boss?.pos; if (!q) return; this.hush('boss', 'warn'); return this.play(name, { pos: { x: q.x, y: q.y + 2.5, z: q.z }, key: 'boss', bus: 'enemies', group: 'warn', ref: 16, max: 120, occ: false, vary: .02, hrtf: true, send: .14, ...o }); };
    on('pad:bounce', p => this.play('pad_bounce', { bus: 'world', group: 'step', vary: .03, rate: (9.5 / (p.pad?.vy || 9.5)) ** .5, send: .1 }));
    on('machine:on', p => { this.duckBig = Math.max(this.duckBig, .8); this.play('machine_on', { ...ui, pos: at(p.pos), ref: 10, max: 90, occ: false, i: (this.machN = (this.machN ?? -1) + 1) }); this.fill(1.2); });
    on('target:hit', p => { this.play('target_hit', { ...ui, group: 'feedback', i: Math.round(clamp(p.k ?? 1, 0, 1) * 7) }); if (p.done) { this.duckBig = Math.max(this.duckBig, .5); this.play('target_done', { ...ui, delay: .12 }); } });
    on('gate:open', p => { this.duckBig = Math.max(this.duckBig, .8); this.play('gate_open', { pos: at(p.pos), bus: 'world', ref: 18, max: 120, occ: false, vary: 0, send: .15, delay: .5 }); });
    on('sweet:get', p => { this.duckBig = Math.max(this.duckBig, .5); this.play('sweet', { ...ui, i: (p.n || 1) - 1 }); }); on('level:reset', () => { this.machN = -1; });
    on('ring:start', p => { const q = at(p.pos); if (q) this.play('ring', { pos: { x: q.x, y: .3, z: q.z }, bus: 'enemies', group: 'goo', ref: 12, max: 90, occ: false, vary: .05, send: .12 }); });
    on('boss:slam', p => { this.duckBig = Math.max(this.duckBig, .5); this.play('boss_slam', { pos: at(p.pos), bus: 'enemies', group: 'rescue', ref: 14, max: 120, occ: false, vary: .05, send: .2 }); });
    const land = (name, wait, beats, o) => { const t = now(), g = 4 * (this.beat || .4), a = Math.max(0, t + wait - (this.t0 || 0)), at = (this.t0 || 0) + Math.ceil(a / g) * g; this.fillEnd = at + beats * (this.beat || .4); this.play(name, { bus: 'music', vary: 0, send: 0, delay: Math.max(0, at - t), ...o }); }; // starts on the gallop's bar line; the next layer comes in as it lands
    on('boss:land', p => this.play('boss_slam', { pos: at(p.pos), bus: 'enemies', group: 'rescue', ref: 14, max: 120, occ: false, vary: .05, rate: 1.18, gain: .6, send: .16 }));
    on('boss:wake', p => { this.bossT = now() + 2.4; voice('b_wake', p, { delay: .25 }); land('st_wave', .8, 8); }); on('boss:windup', p => { this.bossT = now() + (p.dur || 1); voice({ slam: 'b_slam', volley: 'b_volley', hop: 'b_hop' }[p.kind] || 'b_slam', p, { rate: clamp(1.05 / (p.dur || 1), .72, 1.4), gain: 1.15 }); });
    on('boss:hit', () => { const t = now(); if (t < (this.bossT || 0)) return; this.bossT = t + rnd(.7, 1.3); voice('b_hit', {}, { group: 'bark' }); }); // never talks over its own warning
    on('boss:phase', p => { this.bossT = now() + 2; this.duckBig = Math.max(this.duckBig, 1); voice('b_phase', p, { i: (p.phase || 1) - 1 }); land('st_phase', .1, 4, { i: (p.phase || 1) - 1 }); });
    on('boss:rescued', p => { this.bossT = now() + 9; voice('b_saved', p, { bus: 'ui' }); this.play('rescue', { ...ui, group: 'rescue', rate: .72 }); });
  }
  room4bark(y, t) { const quick = y === 'hurt'; if (this.won || !quick && t - (this.barkT.any ?? -9) < .5 || t - (this.barkT[y] ?? -9) < (quick ? .3 : 1.2)) return false; this.barkT.any = this.barkT[y] = t; return true; }
  dom() { document.addEventListener('pointerover', e => { if (this.on && e.target.closest?.('button') && !e.target.closest('button').contains(e.relatedTarget)) this.play('ui_hover', { bus: 'ui', send: 0 }); }); document.addEventListener('click', e => { if (this.on && e.target.closest?.('button')) this.play('ui_click', { bus: 'ui', send: 0 }); }); }
  // Dot talks in chirps: one to three beeps per word, up at the start of a phrase and for ! and ?, a breath at punctuation. At most about 2.4 s, then the subtitle carries on in peace.
  radio(p) {
    this.chat.length = 0; if (this.won) return; const t0 = this.ctx?.currentTime || 0, dur = Math.min((p.dur || 4) - .3, 2.4), low = String(p.who || 'DOT').toUpperCase() !== 'DOT'; let t = t0 + .1, ph = 0;
    for (const w of String(p.text || '').split(/\s+/)) { const n = clamp(Math.round(w.length / 3), 1, 3), end = /[.,!?]/.test(w.slice(-1)); for (let k = 0; k < n && t < t0 + dur; k++) { const last = end && k === n - 1; this.chat.push({ t, rate: (low ? .6 : 1) * (1.08 - Math.min(.16, ph * .02) + (last ? /[!?]/.test(w) ? .22 : -.12 : 0)), gain: last ? 1.1 : k ? .8 : 1 }); t += .098; ph++; } t += end ? .17 : .028; if (end) ph = 0; }
    this.radioEnd = Math.max(t0 + .3, t);
  }
  finale() { // the band takes over: loops drop out under the first notes; the jingle plays on through the score screen
    this.won = true; this.heat = 0; this.chat.length = 0; this.jingle = this.play('st_complete', { bus: 'music', vary: 0, send: 0 }); if (!this.ctx) return; for (const k of [...this.band, 'claw', 'ding']) this.setLoop(k, 0, .22); this.layer = {}; const t = this.ctx.currentTime; this.muffle.frequency.setTargetAtTime(20000, t, .2); this.after = t + 13.2;
  }
  settle() { // update() stops at the score screen: leave a calm, colourful version of the tune running for as long as they look at it
    if (!this.ctx) return; const t = this.ctx.currentTime, at = Math.max(t, this.after || t); for (const [k, v] of [['m_pad', 1], ['m_box', .8], ['m_pluck', .8]]) { this.setLoop(k, v, 1.2, at); this.tint(k, 9000); } for (const k of ['musicbox', 'claw', 'ding']) this.setLoop(k, 0, .4); for (const b of BUSES) this.duck[b].gain.setTargetAtTime(b === 'ambience' ? .7 : 1, t, .4);
  }
  fill(wait = 0) { // one bar of hands and drums on the next bar line; the drummer rests under it and every new instrument waits for its landing
    if (!this.ctx || !this.loops.size || this.won || this.dead) return; const t = this.ctx.currentTime, bar = this.meter * this.beat; if (this.bossOn || t < (this.fillEnd || 0) + 9) return; const at = this.t0 + Math.ceil(Math.max(0, t + wait + .06 - this.t0) / bar) * bar, l = this.loops.get('m_beat'); this.fillEnd = at + bar;
    this.play('fill', { bus: 'music', delay: at - t, vary: 0, send: 0, gain: .7 + .3 * (this.G.colour?.shown ?? 1) }); if (l?.v) { l.g.gain.setTargetAtTime(l.v * l.k * .15, at, .02); l.g.gain.setTargetAtTime(l.v * l.k, at + bar - .03, .012); }
  }
  stir(a, cap = 1) { if (this.heat < cap) this.heat = Math.min(cap, this.heat + a); this.calm = 0; }
  // ---------------------------------------------------------------- per frame
  update(dt) {
    const G = this.G, M = G.mission; this.impacts = this.rays = 0; if (!this.on || !this.ctx || !dt) { this.pend = {}; return; } const x = this.ctx, t = x.currentTime, P = G.player, c = G.camera;
    const L = x.listener, f = this.fw.set(0, 0, -1).applyQuaternion(c.quaternion), u = this.up.set(0, 1, 0).applyQuaternion(c.quaternion), p = c.position; if (L.positionX) { L.positionX.value = p.x; L.positionY.value = p.y; L.positionZ.value = p.z; L.forwardX.value = f.x; L.forwardY.value = f.y; L.forwardZ.value = f.z; L.upX.value = u.x; L.upY.value = u.y; L.upZ.value = u.z; } else { L.setPosition(p.x, p.y, p.z); L.setOrientation(f.x, f.y, f.z, u.x, u.y, u.z); }
    const e = this.pend; if (e.stage !== undefined || e.obj || e.check || e.flood) { // one announcement at a time: a blooming zone says it all, otherwise jingle, then blip
      if (!e.flood && !this.won) { if (e.stage === 3 && this.candy) { /* the giant Gloom brings its own fanfare */ } else if (e.stage === 3 && !this.quiet) this.play('st_wave', { bus: 'music', vary: 0, send: 0 }); else if (e.stage > 0 && !this.quiet) this.play('st_stage', { bus: 'music', vary: 0, send: 0 }); else if (!this.quiet) this.play(e.check ? 'ui_checkpoint' : 'ui_objective', { bus: 'ui', send: 0, vary: 0, delay: .2 }); } this.pend = {}; this.quiet = false;
    }
    while (this.chat.length && this.chat[0].t < t + .04) { const s = this.chat.shift(); if (s.t > t - .1) this.play('dot', { bus: 'ui', group: 'dot', rate: s.rate, gain: s.gain, vary: .01, send: 0, delay: Math.max(0, s.t - t) }); }
    // low energy: a soft two-note reminder, unhurried
    if (P.alive && P.health < 35 && !this.won) { if ((this.beatT -= dt) <= 0) { this.beatT = 1.1; this.play('lowglow', { bus: 'ui', group: 'body', send: 0, vary: 0 }); } } else this.beatT = 0;
    this.duckGun = Math.max(0, this.duckGun - dt * (t - this.lastShot < .16 ? 0 : 2)); this.duckBig = Math.max(0, this.duckBig - dt * .7); this.duckRadio = lerp(this.duckRadio, t < this.radioEnd ? 1 : 0, 1 - Math.exp(-dt * 7)); this.bloomT = Math.max(0, this.bloomT - dt);
    if ((this.t10 -= dt) > 0) return; const st = .066 - Math.min(0, this.t10); this.t10 = .066;
    const dg = this.duckGun, dr = this.duckRadio, db = Math.min(1, this.duckBig), D = this.duck, set = (g, v, k) => g.gain.setTargetAtTime(v, t, k), a = dg > .9 || db > .9 ? .03 : .15; set(D.ambience, (1 - .45 * dg) * (1 - .3 * dr) * (1 - .4 * db), a); set(D.enemies, 1 - .1 * dr, .1); set(D.weapons, 1 - .1 * dr, .1); set(D.world, 1 - .3 * dr, .1);
    set(D.music, (1 - .2 * dg) * (1 - .3 * dr), a); // stings share the music bus, so big moments thin the layers in score() instead
    const h = P.alive ? P.health : 0; this.muffle.frequency.setTargetAtTime(this.dead ? 1400 : h < 35 && P.alive ? 4500 + (h / 35) * 9000 : 20000, t, .12); this.beds(st); this.score(st, M, db); this.life(st, P);
  }
  zone(x, z) { // target reverb weights at a position
    const w = { yard: 0, lane: 0, tunnel: 0, hall: 0, booth: 0 }; let left = 1; for (const [r, x0, x1, z0, z1, f] of this.places) { const d = Math.min(x - x0, x1 - x, z - z0, z1 - z), k = r === 'tunnel' ? smooth(-.5, f, Math.min(x - x0, x1 - x)) * (z > z0 && z < z1 ? 1 : 0) : smooth(-.2, f, d); w[r] = k * left; left -= w[r]; }
    if (this.candy) { const a = 1 - smooth(-23, -19, z), f = smooth(4, 9, z) * (1 - smooth(32, 37, z)); w.hall = .3 * a; w.lane = .4 * f; w.yard = 1 - w.hall - w.lane; return w; } /* castle walls answer a little, sugar trees soften */ const c = smooth(3, 7, z) * (1 - smooth(34, 37, z)); w.lane = left * c * .85; w.yard = left * (1 - c * .85); return w;
  }
  beds(dt, snap) { // air, factory, canal, machines. A grey place sounds hushed; colour opens it up
    const G = this.G, P = G.player, x = P.pos.x, z = P.pos.z, t = this.ctx.currentTime, w = this.zone(x, z), k = snap ? 1 : 1 - Math.exp(-dt * 5); for (const r of ROOMS) { this.room[r] += (w[r] - this.room[r]) * k; const v = this.room[r] < .004 ? 0 : Math.sqrt(this.room[r]); this.roomIn[r].gain.setTargetAtTime(v, t, .06); }
    const R = this.room, ins = this.inside = this.candy ? 0 : R.tunnel + R.hall + R.booth; this.glow += ((G.colour?.at?.(x, z) ?? 1) - this.glow) * (snap ? 1 : 1 - Math.exp(-dt * 1.2)); const c = this.glow;
    this.setLoop('breeze', (1 - .6 * ins) * (1.1 - .3 * c), .6); this.setLoop('factory', (.4 + .6 * c) * (1 - .5 * R.booth - .4 * R.tunnel + (this.candy ? 0 : .5) * R.hall), .5); this.tint('factory', lerp(700, 16000, c * c));
    const W = this.loops.get('canal'); if (W) { const d = Math.max(0, z + 50); this.setLoop('canal', 1 / (1 + (d / 9) ** 1.7) * (1 - .5 * ins), .3); this.place(W.p, clamp(x, -28, 28), -1.4, -51.5); }
    if ((this.t5 -= dt) > 0 && !snap) return; this.t5 = .3; const q = this.box; this.emit('musicbox', this.won ? null : q, 3, 34, .55 + .45 * (q ? G.colour?.at?.(q.x, q.z) ?? 1 : 1));
    if (this.candy) { // chocolate: the nearest stretch of the river, and the fountain in the courtyard
      const L = G.layout, r = L.river, f = L.boxes.find(b => b.kind === 'fountain'); if (r) { this.rp ||= { x: 0, y: -.4, z: 0 }; this.rp.x = clamp(x, -28, 28); this.rp.z = clamp(z, r.z0 + .5, r.z1 - .5); this.emit('river', this.won ? null : this.rp, 3, 24, .55 + .45 * c, true); } if (f) this.emit('fountain', this.won ? null : this.fp ||= { x: f.x, y: 1.8, z: f.z }, 4, 26, .5 + .5 * (G.colour?.at?.(f.x, f.z) ?? 1), true);
    }
    if (!G.layout.crane?.load) return; // everything below is the factory's giant claw
    const M = G.mission, run = this.craneOn && M?.stage === 3 && (M.hold || 0) < .93 && !this.won, C = G.layout.crane.load, f = M?.hold || 0, m = this.cp ||= { x: 0, y: 0, z: 0 }; if (this.clawOn && !run && f > .9 && !this.won) this.play('clunk', { pos: m, ref: 14, max: 120, occ: false, vary: 0, send: .3 }); this.clawOn = run; if (M && M.stage !== 3) this.craneOn = false; // the Rainbow Engine sits down in its cradle
    m.x = lerp(C.from[0], C.to[0], f); m.y = lerp(11, 7, f); m.z = lerp(C.from[2], C.to[2], f); this.emit('claw', run ? m : null, 9, 90); this.emit('ding', run ? this.ap ||= { x: 9.6, y: 5, z: -4 } : null, 7, 90, this.duckRadio > .5 ? .5 : .8);
  }
  emit(key, pos, ref, max, k = 1, open) { const l = this.loops.get(key); if (!l) return; if (!pos) return this.setLoop(key, 0, .4); const e = this.G.camera.position, d = Math.hypot(pos.x - e.x, pos.y - e.y, pos.z - e.z); if (d > max) return this.setLoop(key, 0, .4); const o = open ? 0 : this.occlusion(pos, l), t = this.ctx.currentTime; this.place(l.p, pos.x, pos.y, pos.z); this.setLoop(key, k * ref / Math.max(ref, d) * (1 - smooth(max * .6, max, d)) * lerp(1, .55, o), .18); l.lp.frequency.setTargetAtTime(18000 * Math.exp(-d / 40) * lerp(1, .15, o) + 300, t, .15); }
  score(dt, M, db = 0) { // colour won back -> how many instruments; creatures nearby -> how lively. Entries land on the bar (tiptoe layer: on the beat)
    if (this.won) return; this.calm += dt; let n = 0, close = 0; const e = this.G.player.pos; for (const q of this.G.enemies.list || []) if (q.alive) { n++; const d = Math.hypot(q.pos.x - e.x, q.pos.z - e.z); close = Math.max(close, 1 - smooth(14, 26, d)); } this.live = n; if (this.calm > 2.5) this.heat = Math.max(0, this.heat - dt * (n ? .05 : .16)); this.near += (close - this.near) * (1 - Math.exp(-dt * 1.5));
    let h = this.dead ? 0 : Math.max(this.heat, .4 * this.near); if (M?.stage === 3 && !this.dead && !this.candy) h = Math.max(h, .5 + .35 * (M.hold || 0)); this.threat = h; const c = this.dead ? 0 : clamp((this.G.colour?.shown ?? 0) + .15 * smooth(0, 12, this.bloomT), 0, 1);
    const t = this.ctx.currentTime, bt = this.beat, el = Math.max(0, t - this.t0), next = k => this.t0 + Math.ceil(el / k) * k, round = Math.floor((el + bt) / (this.round * bt)), tune = smooth(.38, .5, c), turn = round - (tune > .5 ? this.tuneAt ??= round : this.tuneAt = round), lead = LEAD[turn % LEAD.length] || (t < (this.party || 0) ? 'ba' : ''), rest = REST[turn % REST.length] && h < .2 ? .35 : 1, thin = 1 - .55 * db;
    if (h < .22) this.lull = (this.lull || 0) + dt; else if (h > .42) { if (this.lull > 6) this.fill(); this.lull = 0; } // calm to action: a pick-up, then the whole band lands together
    const boss = this.bossOn = this.candy && M?.stage === 3 && !!this.G.boss?.alive, bar = this.meter * bt; if (boss !== !!this.bossWas) { this.bossWas = boss; for (const k of MUSIC) if (boss) { this.setLoop(k, 0, .35); this.layer[k] = 0; } }
    const lv = (k, v, q = bar) => { v *= k === 'm_pad' ? 1 : thin; const o = this.layer[k] || 0; if (Math.abs(o - v) < .04 && (v || !o)) return; this.layer[k] = v; const w = this.loops.get(k)?.at || 0; this.setLoop(k, v, v > o ? .18 : .9, v > o && o < .05 ? Math.max(t, next(q), q > bt && this.fillEnd > t ? this.fillEnd : 0) : v && w > t ? w : t); };
    if (this.candy) { const p = boss ? this.G.boss.phase : -1, k = this.dead ? .4 : 1; lv('m_boss0', p < 0 ? 0 : k, 4 * bt); lv('m_boss1', p < 1 ? 0 : k, 4 * bt); lv('m_boss2', p < 2 ? 0 : k, 4 * bt); if (boss) return; } // its gallop is in four, on its own grid
    lv('m_pad', this.dead ? .5 : (1 - .3 * smooth(.4, .9, h)) * (.72 + .28 * smooth(0, .3, c))); this.tint('m_pad', lerp(650, 9000, c * c)); lv('m_box', this.dead ? .4 : (.72 + .28 * smooth(0, .2, c)) * (1 - .45 * smooth(.2, .5, c)) * (1 - .4 * smooth(.3, .6, h)) * (tune > .5 && /b/.test(lead) ? .4 : 1)); this.tint('m_box', lerp(1900, 12000, c)); for (const k of ['m_pluck', 'm_beat', 'm_sneak', 'm_answer']) this.tint(k, lerp(2400, 16000, c)); // a grey factory sounds like it is behind a blanket
    lv('m_pluck', Math.max(smooth(.04, .16, c), .7 * smooth(.45, .65, h)) * rest); lv('m_bass', Math.max(smooth(.12, .24, c) * .9, smooth(.35, .55, h)) * (rest < 1 ? .5 : 1)); lv('m_beat', Math.max(smooth(.28, .44, c) * .8, smooth(.42, .65, h)) * (rest < 1 ? .6 : 1)); lv('m_sneak', smooth(.12, .3, h) * (1 - .35 * smooth(.6, .9, c)), bt);
    // before the tune is back, the melodica quietly answers the music box; a zone won always gets the full call and answer
    lv('m_bells', /b/.test(lead) ? tune : 0); lv('m_whistle', /w/.test(lead) ? tune * (/b/.test(lead) ? .6 : 1) : 0); lv('m_answer', tune > .5 ? (/a/.test(lead) ? 1 : 0) : .65 * smooth(.2, .3, c) * (round % 2)); lv('m_brass', Math.max(smooth(.66, .8, c) * (rest < 1 ? 0 : lead ? .6 : .8), smooth(.75, .95, h)));
  }
  life(dt, P) { // small things happening elsewhere. Birds come back with the colour; rescued friends hum to themselves
    const T = this.lifeT, e = P.pos, c = this.glow, o = (r0, r1, y) => { const a = rnd(6.283), r = rnd(r0, r1); return { pos: { x: e.x + Math.cos(a) * r, y, z: e.z + Math.sin(a) * r }, bus: 'ambience', group: 'life', ref: 14, max: 60, occ: false, vary: .03 }; }, due = (k, a, b) => (T[k] -= dt) <= 0 ? (T[k] = rnd(a, b), true) : false;
    if (due('bird', 2.2, 7) && this.inside < .5 && Math.random() < .12 + .8 * c) this.play('bird', { ...o(10, 24, 7), gain: .5 + .5 * c, vary: .06 }); if (due('chime', 13, 30)) this.play('chime', { ...o(10, 20, 5), gain: .6 + .4 * c, lp: lerp(1800, 20000, c), vary: 0 });
    if (due('toy', 11, 28)) this.play('toy', { ...o(12, 24, 2), gain: .5 + .5 * c, vary: 0 }); if (due('toot', 45, 95) && this.threat < .6) this.play('toot', { ...o(16, 26, 4), vary: 0, lp: this.inside > .5 ? 900 : 0 });
    if (due('hum', 4, 9) && this.threat < .7) { let b = null, bd = 13; for (const q of this.G.enemies.list || []) if (!q.alive && q.pos) { const d = Math.hypot(q.pos.x - e.x, q.pos.z - e.z); if (d < bd) { bd = d; b = q; } } if (b && this.G.time.t > 3) this.speak('hum', b, { group: 'life', ref: 4, max: 16, rate: 1, vary: 0 }); }
  }
}
const KEEP = new Set(['shot', 'feedback', 'warn', 'rescue', 'windup', 'misc']); // never sacrificed when the voice pool is full
export async function createAudio(G) { try { return new AudioEngine(G); } catch (e) { console.warn('audio disabled:', e.message); return { update() { }, resume() { }, pause() { } }; } }
