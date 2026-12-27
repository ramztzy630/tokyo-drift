import * as THREE from '../vendor/three.module.js';
// Jejak ban: satu mesh, buffer melingkar
export class Skids {
  constructor(scene, n = 520) { this.n = n; this.i = 0; this.last = [null, null, null, null]; const g = this.g = new THREE.BufferGeometry(); this.p = new Float32Array(n * 18); this.c = new Float32Array(n * 24); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('color', new THREE.BufferAttribute(this.c, 4).setUsage(THREE.DynamicDrawUsage)); this.m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); this.m.frustumCulled = false; this.m.renderOrder = 3; scene.add(this.m); }
  clear() { this.c.fill(0); this.g.attributes.color.needsUpdate = true; this.last = [null, null, null, null]; }
  update(car) {
    let dirty = false; const lo = this.i;
    car.wheels.forEach((w, k) => {
      const a = w.ground ? Math.min(.62, Math.max(0, (w.slip - 1.25) * .3) * Math.min(1, w.slipV / 3)) : 0, L = this.last[k]; if (a < .03) { this.last[k] = null; return; }
      if (!L) { this.last[k] = { x: w.cx, z: w.cz, a, e: null }; return; } const dx = w.cx - L.x, dz = w.cz - L.z, d = Math.hypot(dx, dz); if (d < .22) return;
      const h = w.front ? .12 : .15, nx = dz / d * h, nz = -dx / d * h, e = [w.cx + nx, w.cz + nz, w.cx - nx, w.cz - nz], s = L.e && d < 3 ? L.e : [L.x + nx, L.z + nz, L.x - nx, L.z - nz], i = this.i, y = w.cy + .014;
      this.p.set([s[0], y, s[1], s[2], y, s[3], e[2], y, e[3], s[0], y, s[1], e[2], y, e[3], e[0], y, e[1]], i * 18); const A = [0, 0, 0, L.a], B = [0, 0, 0, a]; this.c.set([...A, ...A, ...B, ...A, ...B, ...B], i * 24);
      this.i = (i + 1) % this.n; this.last[k] = { x: w.cx, z: w.cz, a, e }; dirty = true;
    });
    if (dirty) for (const [at, s] of [[this.g.attributes.position, 18], [this.g.attributes.color, 24]]) { at.clearUpdateRanges(); if (this.i > lo) at.addUpdateRange(lo * s, (this.i - lo) * s); at.needsUpdate = true; }
  }
}
// Asap ban
export class Smoke {
  constructor(scene, map, n = 44) { this.n = n; this.i = 0; this.acc = 0; this.d = Array.from({ length: n }, () => ({ t: 9, x: 0, y: 0, z: 0, vx: 0, vz: 0 })); this.pos = new Float32Array(n * 3); this.s = new Float32Array(n * 2); const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); g.setAttribute('s', new THREE.BufferAttribute(this.s, 2));
    this.mat = new THREE.ShaderMaterial({ uniforms: { map: { value: map }, h: { value: 400 } }, vertexShader: 'attribute vec2 s;varying float a;uniform float h;void main(){a=s.y;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=min(s.x*h/max(.5,-p.z),h*.42);}', fragmentShader: 'uniform sampler2D map;varying float a;void main(){gl_FragColor=vec4(.74,.77,.80,texture2D(map,gl_PointCoord).a*a);}', transparent: true, depthWrite: false }); this.m = new THREE.Points(g, this.mat); this.m.frustumCulled = false; this.m.renderOrder = 5; scene.add(this.m); }
  update(car, dt) {
    this.acc += dt; if (this.acc > .028) { this.acc = 0; for (const w of car.wheels) if (w.ground && w.slip > 1.6 && w.slipV > 3.5 && Math.random() < Math.min(1, w.slipV / 9)) { const o = this.d[this.i++ % this.n]; o.t = 0; o.x = w.cx; o.y = w.cy + .2; o.z = w.cz; o.k = Math.min(1, w.slipV / 12); o.vx = car.vel[0] * .28 + (Math.random() - .5) * 1.4; o.vz = car.vel[2] * .28 + (Math.random() - .5) * 1.4; } }
    this.d.forEach((o, i) => { if (o.t < 1.7) { o.t += dt; o.x += o.vx * dt; o.z += o.vz * dt; o.y += (.55 + o.t * .3) * dt; o.vx *= 1 - dt; o.vz *= 1 - dt; } const f = o.t / 1.7; this.pos[i * 3] = o.x; this.pos[i * 3 + 1] = o.y; this.pos[i * 3 + 2] = o.z; this.s[i * 2] = .8 + f * 3.6; this.s[i * 2 + 1] = f < 1 ? (1 - f) * .30 * o.k : 0; }); this.g.attributes.position.needsUpdate = this.g.attributes.s.needsUpdate = true;
  }
}
// Api knalpot saat letupan keras: dua kuad silang per ujung pipa, menempel di mobil
export class Api {
  constructor(induk) {
    const c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d'); for (const [x, r, w] of [[34, 30, 'rgba(255,120,24,.55)'], [46, 24, 'rgba(255,170,60,.7)'], [30, 16, 'rgba(255,236,190,.95)'], [20, 11, 'rgba(150,190,255,.9)']]) { const q = g.createRadialGradient(x, 32, 0, x, 32, r); q.addColorStop(0, w); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.save(); g.translate(x, 32); g.scale(1.6, .72); g.translate(-x, -32); g.fillRect(-60, -40, 260, 160); g.restore(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; this.mat = new THREE.MeshBasicMaterial({ map: t, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }); this.g = new THREE.Group(); induk.add(this.g); this.t = 0; this.g.visible = false; this.geo = new THREE.PlaneGeometry(1, .42).translate(.44, 0, 0).rotateY(Math.PI / 2);
  }
  pasang(titik, cg, off) { this.g.clear(); for (const [x, y, z] of titik) for (const s of [1, -1]) for (const r of [0, Math.PI / 2]) { if (s < 0 && Math.abs(x) < .01) continue; const m = new THREE.Mesh(this.geo, this.mat); m.position.set(x * s, y - cg, z + off); m.rotation.z = r; m.renderOrder = 8; this.g.add(m); } }
  nyala(v) { this.t = Math.max(this.t, .05 + v * .09); this.v = v; }
  update(dt) { this.t -= dt; const on = this.t > 0; this.g.visible = on; if (on) for (const m of this.g.children) { const k = (.35 + Math.random() * .75) * (.5 + this.v); m.scale.set(.7 + k * .5, .7 + k * .5, k); } }
}
// Suara: satu berkas mesin per mobil (alat/suara.py) disilang mulus per putaran; oper gigi, blip, letupan beruntun, turbo, motor listrik, ban, angin, gema jalanan
const buka = async u => { const r = await fetch(u); if (!r.ok) throw new Error(u); return new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(); };
export class Sound {
  constructor() { this.ruang = 0; this.onLetup = null; this.umum = buka(new URL('../model/suara-umum.bin', import.meta.url)).catch(e => { console.warn('suara tidak termuat', e); }); }
  // ganti mesin: berkas dimuat sekali per mobil terakhir yang dipakai
  async mobil(spec) { this.spec = spec; const d = await buka(new URL(`../model/suara-${spec.id}.bin`, import.meta.url)).catch(e => { console.warn('suara tidak termuat', e); }); if (this.spec !== spec || !d) return; this.data = d; if (this.ctx) await this.build(); }
  start() { if (this.ctx) return this.ctx.resume(); const A = window.AudioContext || window.webkitAudioContext; if (!A) return; this.ctx = new A({ latencyHint: 'interactive' }); if (this.data) this.build(); }
  urai(d) { const L = new DataView(d).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(d, 4, L))), pcm = new Int16Array(d, 4 + L), c = this.ctx; const buf = i => { const b = c.createBuffer(1, i.n, J.sr), f = b.getChannelData(0); for (let k = 0; k < i.n; k++) f[k] = pcm[i.o + k] / 32768; return b; }; return { items: J.items, buf, semua: k => J.items.filter(i => i.k === k).map(buf) }; }
  /** klakson dua nada; tiap mobil punya nada sendiri. sisi -1 kiri..1 kanan */
  klakson(jarak, sisi, i = 0) { const c = this.ctx; if (!this.out || c.state !== 'running' || jarak > 90) return; const t = c.currentTime, g = c.createGain(), f = c.createBiquadFilter(), p = c.createStereoPanner ? c.createStereoPanner() : null, k = .16 / (1 + jarak * .09), l = .22 + (i * 7 % 5) * .09, n = 1 + (i * 13 % 9 - 4) * .035; f.type = 'lowpass'; f.frequency.value = 3400 / (1 + jarak * .03); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(k, t + .012); g.gain.setValueAtTime(k, t + l); g.gain.exponentialRampToValueAtTime(1e-4, t + l + .06); for (const h of [415, 523]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = h * n; o.connect(f); o.start(t); o.stop(t + l + .08); } f.connect(g); if (p) { p.pan.value = Math.max(-1, Math.min(1, sisi)) * .8; g.connect(p).connect(this.out); } else g.connect(this.out); g.connect(this.kirim); }
  bentur(kuat, jarak) { if (this.out && this.ctx.state === 'running') this.bunyi(this.crash, Math.min(1, kuat * .1) / (1 + jarak * .08), .9 + Math.random() * .2, this.out); }
  async build() {
    const c = this.ctx, G = (v = 0) => { const g = c.createGain(); g.gain.value = v; return g; }, F = (t, f, q = .7, g = 0) => { const b = c.createBiquadFilter(); b.type = t; b.frequency.value = f; b.Q.value = q; b.gain.value = g; return b; };
    if (!this.out) {
      const du = await this.umum; if (!du || this.out) return; const U = this.urai(du);
      const out = this.out = G(.9), cmp = c.createDynamicsCompressor(); cmp.threshold.value = -16; cmp.ratio.value = 6; cmp.attack.value = .003; cmp.release.value = .14; out.connect(cmp).connect(c.destination);
      // gema lorong gedung: pantulan awal kiri-kanan lalu ekor pendek
      const n = Math.round(c.sampleRate * 1.1), ir = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const f = ir.getChannelData(k); let lp = 0; for (let i = 0; i < n; i++) { const t = i / c.sampleRate; lp += ((Math.random() * 2 - 1) - lp) * (.55 - .4 * t); f[i] = lp * Math.exp(-t * 5.2) * .28; } for (const [t, a] of k ? [[.021, .5], [.047, .34], [.083, .22]] : [[.027, .5], [.039, .36], [.094, .2]]) f[t * c.sampleRate | 0] += a; }
      const rev = c.createConvolver(); rev.buffer = ir; this.kirim = G(.2); this.kirim.connect(rev).connect(out);
      // jalur mesin: penguat -> pelat distorsi (garang saat gas dalam) -> bas & gigitan -> kabin/luar
      this.mesin = G(1); const w = c.createWaveShaper(), kur = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = i / 512 - 1; kur[i] = Math.tanh(x * 2.6 + .12) / 1.02 - .117; } w.curve = kur; w.oversample = '2x'; this.kotor = G(0); this.bersih = G(1);
      this.bass = F('peaking', 120, .9, 2); this.gigit = F('peaking', 1900, .8, 2); this.kab = F('lowpass', 9000, .5); this.mesin.connect(this.bersih).connect(this.bass); this.mesin.connect(this.kotor).connect(w).connect(this.bass); this.bass.connect(this.gigit).connect(this.kab).connect(out); this.kab.connect(this.kirim);
      this.letus = G(1); this.letus.connect(this.kab); this.crash = U.semua('tabrak')[0]; this.klik = U.semua('klik')[0];
      const bed = (k, f) => { const s = c.createBufferSource(), g = G(); s.buffer = U.semua(k)[0]; s.loop = true; if (f) s.connect(f).connect(g).connect(out); else s.connect(g).connect(out); s.start(); return { s, g, f }; }; this.decit = bed('decit'); this.basah = bed('basah'); this.gulir = bed('gulir'); this.angin = bed('angin'); this.turbo = bed('desis', F('bandpass', 5200, 5)); this.buang = bed('desis', F('bandpass', 2600, .8)); this.decit.g.connect(this.kirim);
      this.listrik = [1, 2.02].map(m => { const o = c.createOscillator(), g = G(); o.type = 'sine'; o.connect(g).connect(out); o.start(); return { o, g, m }; });
    }
    if (this.punya === this.spec) return; this.punya = this.spec; const V = this.urai(this.data); this.data = null;
    for (const A of Object.values(this.loop || {})) for (const o of A) { o.g.gain.setTargetAtTime(0, c.currentTime, .05); o.s.stop(c.currentTime + .4); }
    const loop = {}; for (const k of ['on', 'off']) loop[k] = V.items.filter(i => i.k === k).map(i => { const s = c.createBufferSource(), g = G(); s.buffer = V.buf(i); s.loop = true; s.connect(g).connect(this.mesin); s.start(0, Math.random() * .5); return { r: i.rpm, s, g, v: 0 }; });
    this.pop = V.semua('pop'); this.dar = V.semua('dar'); this.runtun = V.semua('beruntun'); this.loop = loop; this.L = 0; this.rpm = 950; this.tp = 0; this.tc = 0; this.blip = 0; this.gigi = 1; this.bst = 0; this.panas = 0;
  }
  bunyi(b, v, r = 1, ke = this.letus) { const s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = b; s.playbackRate.value = r; g.gain.value = v; s.connect(g).connect(ke); s.start(); return { s, g }; }
  letup(v, r = 1) { if (!this.loop) return; this.bunyi(this.pop[Math.random() * this.pop.length | 0], v, r * (.85 + Math.random() * .3)); if (v > .3) this.onLetup?.(v); }
  update(car, on, inside, dt = .016, wet = true) {
    if (!this.out || !this.loop) return; const t = this.ctx.currentTime, set = (p, v, k = .02) => p.setTargetAtTime(v, t, k); set(this.out.gain, on ? .9 : 0, .06); if (!on) return; const lim = car.s.engine.limit, X = this.punya.suara || {};
    // oper gigi: naik = pengapian putus lalu dentuman; turun = blip gas + letupan
    const g0 = this.gigi, g1 = car.gear, r0 = car.rpm / lim; if (g1 !== g0) { this.gigi = g1; if (g1 > g0 && g0 > 0) { this.putus = .045; const k = (this.gasLalu || 0) * Math.min(1, r0 * 1.15); if (k > .3) { this.bunyi(this.dar[Math.random() * this.dar.length | 0], (.45 + .75 * k) * (inside ? .8 : 1), .92 + Math.random() * .16); this.onLetup?.(k); } } else if (g1 > 0 && g1 < g0) { this.blip = .20; if (r0 > .4) setTimeout(() => this.letup(.45 + Math.random() * .3, 1), 130); } if (this.klik) this.bunyi(this.klik, inside ? .5 : .16, .9 + Math.random() * .2, this.out); }
    this.blip -= dt; this.putus -= dt; const lep = car.limiter > 0; let thr = this.putus > 0 ? .02 : car.shiftT > 0 ? Math.min(car.thr, .25) : car.thr; if (this.blip > 0) thr = Math.max(thr, .95);
    const up = thr > this.L; this.L += (thr - this.L) * Math.min(1, dt * (up ? 30 : 22)); const lompat = this.blip > 0 ? 1 + .10 * Math.sin(Math.min(1, (.20 - this.blip) / .20) * Math.PI) : 1, r = this.rpm = Math.max(700, car.rpm * lompat), L = Math.sqrt(Math.max(0, this.L));
    for (const [k, m] of [['on', Math.sin(L * 1.5708)], ['off', Math.cos(L * 1.5708)]]) { const A = this.loop[k]; for (let i = 0; i < A.length; i++) { const o = A[i], a = A[i - 1]?.r ?? 0, b = A[i + 1]?.r ?? 1e9; let w = r <= o.r ? (i ? (r - a) / (o.r - a) : 1) : (i < A.length - 1 ? (b - r) / (b - o.r) : 1); w = Math.sin(Math.max(0, Math.min(1, w)) * 1.5708) * m; if (w > .001 || o.v > .001) { set(o.g.gain, w, .012); set(o.s.playbackRate, r / o.r, .012); } o.v = w; } }
    const gr = this.L * (.35 + .65 * Math.min(1, r / lim)); set(this.kotor.gain, gr * (X.garang ?? .5), .03); set(this.bersih.gain, 1 - gr * .35, .03); set(this.gigit.gain, 1 + gr * 5, .05);
    set(this.mesin.gain, inside ? .95 : .88); set(this.kab.frequency, inside ? 1900 + this.L * 3600 : 13000, .05); set(this.bass.gain, inside ? 6 : 3.5, .1); set(this.kirim.gain, (inside ? .10 : .20) + this.ruang * .45, .15);
    // lepas gas / ngerem dari putaran tinggi: letupan beruntun, makin panas knalpotnya makin ramai
    this.panas += ((thr > .7 ? 1 : 0) - this.panas) * Math.min(1, dt * .9); this.tp -= dt; const lepas = thr < .06 && r > lim * .38 && this.blip <= 0 && car.gear > 0;
    if (lepas && !this.lepas && this.panas > .25) { const v = (.35 + .55 * this.panas) * Math.min(1, r / lim + .1); this.ekor = this.bunyi(this.runtun[Math.random() * this.runtun.length | 0], v, .9 + Math.random() * .2); this.onLetup?.(v * .8); this.tp = .7; } else if (lepas && this.tp <= 0) { if (Math.random() < .3 + .5 * this.panas) this.letup((.12 + Math.random() * .4) * Math.min(1, r / lim + .15), .95); this.tp = .05 + Math.random() * .2; }
    if (!lepas && this.lepas && this.ekor) { set(this.ekor.g.gain, 0, .04); this.ekor = null; } this.lepas = lepas; if (lep && Math.random() < dt * 18) this.letup(.35 + Math.random() * .3, 1.1); this.gasLalu = car.thr;
    // turbo: siulan naik bersama tekanan, "psst" saat gas dilepas; motor listrik & gigi lurus ikut laju
    const T = X.turbo || 0, b0 = car.boost || 0; if (T) { set(this.turbo.g.gain, T * b0 * b0 * (inside ? .22 : .14), .05); set(this.turbo.f.frequency, 2600 + 5200 * b0 * (.6 + .4 * r / lim), .06); if (thr < .15 && this.bst > .55) { this.psst = .28; this.bst = 0; } else this.bst += (b0 - this.bst) * Math.min(1, dt * 6); this.psst = (this.psst || 0) - dt; set(this.buang.g.gain, this.psst > 0 ? T * .5 * (this.psst / .28) : 0, .02); } else { set(this.turbo.g.gain, 0); set(this.buang.g.gain, 0); }
    const e = X.listrik || 0, dn = X.gir || 0, sp = car.speed; for (const o of this.listrik) { set(o.o.frequency, Math.max(20, (e ? 26 * sp : 19 * sp) * o.m), .03); set(o.g.gain, (e * (.35 + this.L) * .05 * Math.min(1, sp / 6) * Math.max(.15, 1 - sp / 75) + dn * .035 * Math.min(1, sp / 25)) * (inside ? 1.3 : .7), .05); }
    let s = 0, v = 0; for (const w of car.wheels) if (w.ground) { const q = Math.max(0, Math.min(1, (w.slip - .9) * .5)) * Math.min(1, w.slipV / 4) * Math.min(1.4, w.Fz / 4000); s += q; v = Math.max(v, w.slipV); }
    s = Math.min(1, s * .42); set(this.decit.g.gain, s * (wet ? .30 : .85), .04); set(this.decit.s.playbackRate, .84 + Math.min(.34, v * .014) - (inside ? .02 : 0), .08); set(this.basah.g.gain, wet ? Math.min(.7, sp / 48 + s * .5) * (inside ? .4 : .8) : s * .12, .06); set(this.basah.s.playbackRate, .8 + Math.min(.6, sp / 90), .1); set(this.gulir.g.gain, Math.min(.8, sp / 40) * (inside ? 1 : .6), .06); set(this.angin.g.gain, Math.min(.8, (sp / 62) ** 2) * (inside ? .55 : .8), .1);
    this.tc -= dt; if (car.hit > 1.2 && this.tc <= 0) { this.tc = .16; const q = this.bunyi(this.crash, Math.min(1, car.hit * .11), .8 + Math.random() * .35, this.out); q.g.connect(this.kirim); }
  }
}
