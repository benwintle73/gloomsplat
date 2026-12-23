// Sound bank: fetches the sprite sheets listed in manifest.json, decodes them and cuts them into AudioBuffers.
// Decoding uses an OfflineAudioContext, so it can run on the loading screen before any user gesture.
// mp3 encoder delay differs per browser, so every mp3 sheet carries a click at a known time and cuts are made relative to it.
const ORDER = ['blasters', 'feedback', 'splats', 'rescue', 'handling', 'moves', 'ui', 'c_fx', 'dot', 'barks', 'rooms', 'big', 'c_big', 'c_boss', 'c_wet', 'm_pad', 'm_box', 'm_sneak', 'beds', 'm_pluck', 'm_bass', 'm_beat', 'machines', 'm_bells', 'm_answer', 'm_whistle', 'm_brass', 'far'];
const nap = () => new Promise(r => setTimeout(r));
export class Bank {
  constructor(base, sr, extra = '') { this.extra = extra; /* 'candy/': a second level's own sheets, laid over the shared ones */ this.sr = sr; this.mono = !!sr; /* phones: loops fold to one channel, which halves the big buffers */ this.base = base; this.snd = new Map(); this.failed = []; this.ready = null; this.onsheet = null; }
  load() { return this.ready ||= this._load().catch(e => { console.warn('audio bank unavailable:', e.message); }); }
  get(name) { return this.snd.get(name); }
  async _load() {
    const Off = window.OfflineAudioContext || window.webkitOfflineAudioContext; if (!Off) throw new Error('no Web Audio');
    const r = await fetch(this.base + 'manifest.json'); if (!r.ok) throw new Error('manifest ' + r.status); const man = this.man = this.extra ? await this.overlay(await r.json()) : await r.json(), dec = new Off(1, 1, this.sr || man.sr);
    const names = ORDER.filter(n => man.sheets[n]).concat(Object.keys(man.sheets).filter(n => !ORDER.includes(n)));
    const files = names.map(n => fetch(this.base + man.sheets[n].file).then(q => q.ok ? q.arrayBuffer() : Promise.reject(new Error(String(q.status)))).catch(e => e));  // download in parallel, decode in priority order
    for (let i = 0; i < names.length; i++) {
      const n = names[i], sh = man.sheets[n]; try { const ab = await files[i]; if (ab instanceof Error) throw ab; this.cut(await dec.decodeAudioData(ab), sh, man); this.onsheet?.(n); } catch (e) { this.failed.push(n); console.warn('audio sheet failed:', n, e.message); }
      await nap();
    }
    return this;
  }
  async overlay(shared) { // level 2: its manifest wins; the first level's music, machines and anything replaced by name are never downloaded or never kept
    const r = await fetch(this.base + this.extra + 'manifest.json'); if (!r.ok) throw new Error('manifest ' + r.status); const own = await r.json(), sheets = {}, names = new Set(own.skip); for (const k in own.sheets) { own.sheets[k].file = this.extra + own.sheets[k].file; for (const n in own.sheets[k].s) names.add(n); }
    for (const k in shared.sheets) if (!own.sheets[k] && k !== 'machines' && !k.startsWith('m_')) { const sh = sheets[k] = shared.sheets[k]; for (const n in sh.s) if (names.has(n)) delete sh.s[n]; } for (const k of ['big', 'far', 'rescue', 'c_big']) if (sheets[k] || own.sheets[k]) (sheets[k] || own.sheets[k]).fold = true; /* one channel on phones: this level has more to hold */ return { ...shared, ...own, sheets: { ...sheets, ...own.sheets } };
  }
  cut(src, sh, man) {
    const sr = src.sampleRate, ch = Array.from({ length: src.numberOfChannels }, (_, c) => src.getChannelData(c)); let off = 0; if (this.mono && (sh.loop || sh.fold) && ch.length > 1) { const [a, b] = ch.splice(0, 2, src.getChannelData(0)); for (let i = 0; i < a.length; i++) a[i] = (a[i] + b[i]) * (sh.loop ? .6 : .5); }
    if (sh.file.endsWith('.mp3')) { const a = ch[0], end = Math.min(a.length, sr * .32 | 0); let m = 0, at = 0; for (let i = 0; i < end; i++) { const v = Math.abs(a[i]); if (v > m) { m = v; at = i; } } off = at - Math.round(man.mark * sr); sh.offset = off; }
    for (const name in sh.s) this.snd.set(name, sh.s[name].map(([s, d, g]) => {
      const s0 = Math.max(0, Math.round(s * sr) + off), len = Math.min(Math.round(d * sr), ch[0].length - s0), b = new AudioBuffer({ length: len, numberOfChannels: ch.length, sampleRate: sr });
      ch.forEach((x, c) => { const y = x.slice(s0, s0 + len); if (sh.loop) { const X = Math.round(man.xf * sr); for (let i = 0; i < X; i++) { const k = i / X; y[len - X + i] = y[len - X + i] * (1 - k) + x[s0 - X + i] * k; } } b.copyToChannel(y, c); }); // loops: last 20 ms slides into the rendered pre-roll
      return { b, g };
    }));
  }
}
