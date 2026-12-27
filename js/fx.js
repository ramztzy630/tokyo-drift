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
// Suara: loop mesin per putaran (alat/suara.py) disilang mulus, letupan, ban, angin, gema jalanan
export class Sound {
  constructor(url) { this.url = url; this.ruang = 0; }
  async load() { try { const r = await fetch(this.url), s = r.body.pipeThrough(new DecompressionStream('deflate')); this.data = await new Response(s).arrayBuffer(); if (this.ctx) this.build(); } catch (e) { console.warn('suara tidak termuat', e); } }
  start() { if (this.ctx) return this.ctx.resume(); const A = window.AudioContext || window.webkitAudioContext; if (!A) return; this.ctx = new A({ latencyHint: 'interactive' }); if (this.data) this.build(); }
  build() {
    if (this.out) return; const c = this.ctx, d = this.data, L = new DataView(d).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(d, 4, L))), pcm = new Int16Array(d, 4 + L);
    const buf = i => { const b = c.createBuffer(1, i.n, J.sr), f = b.getChannelData(0); for (let k = 0; k < i.n; k++) f[k] = pcm[i.o + k] / 32768; return b; }, G = (v = 0) => { const g = c.createGain(); g.gain.value = v; return g; }, F = (t, f, q = .7, g = 0) => { const b = c.createBiquadFilter(); b.type = t; b.frequency.value = f; b.Q.value = q; b.gain.value = g; return b; };
    const out = this.out = G(.9), cmp = c.createDynamicsCompressor(); cmp.threshold.value = -14; cmp.ratio.value = 5; cmp.attack.value = .004; cmp.release.value = .16; out.connect(cmp).connect(c.destination);
    // gema lorong gedung: pantulan awal kiri-kanan lalu ekor pendek
    const n = Math.round(c.sampleRate * 1.1), ir = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const f = ir.getChannelData(k); let lp = 0; for (let i = 0; i < n; i++) { const t = i / c.sampleRate; lp += ((Math.random() * 2 - 1) - lp) * (.55 - .4 * t); f[i] = lp * Math.exp(-t * 5.2) * .28; } for (const [t, a] of k ? [[.021, .5], [.047, .34], [.083, .22]] : [[.027, .5], [.039, .36], [.094, .2]]) f[t * c.sampleRate | 0] += a; }
    const rev = c.createConvolver(); rev.buffer = ir; this.kirim = G(.2); this.kirim.connect(rev).connect(out);
    // mesin: gas & lepas gas -> kabin / luar
    this.mesin = G(1); this.kab = F('lowpass', 9000, .5); this.bass = F('peaking', 130, 1, 0); this.mesin.connect(this.bass).connect(this.kab).connect(out); this.kab.connect(this.kirim);
    this.loop = {}; for (const k of ['on', 'off']) this.loop[k] = J.items.filter(i => i.k === k).map(i => { const s = c.createBufferSource(), g = G(); s.buffer = buf(i); s.loop = true; s.connect(g).connect(this.mesin); s.start(0, Math.random() * .5); return { r: i.rpm, s, g, v: 0 }; });
    const one = k => J.items.filter(i => i.k === k).map(buf); this.pop = one('pop'); this.crash = one('tabrak')[0];
    const bed = (k, to = out) => { const s = c.createBufferSource(), g = G(); s.buffer = one(k)[0]; s.loop = true; s.connect(g).connect(to); s.start(); return { s, g }; }; this.decit = bed('decit'); this.basah = bed('basah'); this.gulir = bed('gulir'); this.angin = bed('angin'); this.decit.g.connect(this.kirim); this.L = 0; this.rpm = 950; this.tp = 0; this.tc = 0;
  }
  letup(v, r = 1) { if (!this.out) return; const s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = this.pop[Math.random() * this.pop.length | 0]; s.playbackRate.value = r * (.85 + Math.random() * .3); g.gain.value = v; s.connect(g).connect(this.mesin); s.start(); }
  update(car, on, inside, dt = .016, wet = true) {
    if (!this.out) return; const t = this.ctx.currentTime, set = (p, v, k = .02) => p.setTargetAtTime(v, t, k); set(this.out.gain, on ? .9 : 0, .06); if (!on) return;
    const thr = car.shiftT > 0 ? Math.min(car.thr, .25) : car.thr, up = thr > this.L; this.L += (thr - this.L) * Math.min(1, dt * (up ? 26 : 16)); const r = this.rpm = Math.max(700, car.rpm), L = Math.sqrt(Math.max(0, this.L));
    for (const [k, m] of [['on', Math.sin(L * 1.5708)], ['off', Math.cos(L * 1.5708)]]) { const A = this.loop[k]; for (let i = 0; i < A.length; i++) { const o = A[i], a = A[i - 1]?.r ?? 0, b = A[i + 1]?.r ?? 1e9; let w = r <= o.r ? (i ? (r - a) / (o.r - a) : 1) : (i < A.length - 1 ? (b - r) / (b - o.r) : 1); w = Math.sin(Math.max(0, Math.min(1, w)) * 1.5708) * m; if (w > .001 || o.v > .001) { set(o.g.gain, w, .012); set(o.s.playbackRate, r / o.r, .012); } o.v = w; } }
    set(this.mesin.gain, inside ? .92 : .8); set(this.kab.frequency, inside ? 1500 + this.L * 2600 : 11000, .05); set(this.bass.gain, inside ? 5 : 1, .1); set(this.kirim.gain, (inside ? .10 : .20) + this.ruang * .45, .15);
    // letupan: pindah gigi saat gas dalam, dan saat gas dilepas di putaran tinggi
    this.tp -= dt; if (car.shiftT > 0 && !this.sh && this.gasLalu > .55 && r > 4200) this.letup(.55, 1.1); this.sh = car.shiftT > 0; if (thr < .06 && r > 3600 && this.tp <= 0 && !this.sh) { if (Math.random() < .55) this.letup(.10 + Math.random() * .30 * Math.min(1, r / 7000), .9); this.tp = .05 + Math.random() * .22; } this.gasLalu = car.thr;
    let s = 0, v = 0, ld = 0; for (const w of car.wheels) if (w.ground) { const q = Math.max(0, Math.min(1, (w.slip - .9) * .5)) * Math.min(1, w.slipV / 4) * Math.min(1.4, w.Fz / 4000); s += q; v = Math.max(v, w.slipV); ld += q * w.slipV; }
    s = Math.min(1, s * .42); set(this.decit.g.gain, s * (wet ? .30 : .85), .04); set(this.decit.s.playbackRate, .84 + Math.min(.34, v * .014) - (inside ? .02 : 0), .08); const sp = car.speed; set(this.basah.g.gain, wet ? Math.min(.7, sp / 48 + s * .5) * (inside ? .4 : .8) : s * .12, .06); set(this.basah.s.playbackRate, .8 + Math.min(.6, sp / 90), .1); set(this.gulir.g.gain, Math.min(.8, sp / 40) * (inside ? 1 : .6), .06); set(this.angin.g.gain, Math.min(.8, (sp / 62) ** 2) * (inside ? .55 : .8), .1);
    this.tc -= dt; if (car.hit > 1.2 && this.tc <= 0) { this.tc = .16; const b = this.ctx.createBufferSource(), g = this.ctx.createGain(); b.buffer = this.crash; b.playbackRate.value = .8 + Math.random() * .35; g.gain.value = Math.min(1, car.hit * .11); b.connect(g); g.connect(this.out); g.connect(this.kirim); b.start(); }
  }
}
