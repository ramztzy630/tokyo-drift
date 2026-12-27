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
// Suara: mesin flat-six sintetis + decit ban + angin
export class Sound {
  start() { if (this.ctx) return this.ctx.resume(); const A = window.AudioContext || window.webkitAudioContext; if (!A) return; const c = this.ctx = new A(), sr = c.sampleRate, out = this.out = c.createGain(); out.gain.value = .5; const cmp = c.createDynamicsCompressor(); out.connect(cmp).connect(c.destination);
    // satu putaran = 3 ledakan; loop 2 putaran pada 3000 rpm
    const n = Math.round(sr * .04 * 8), mk = f => { const b = c.createBuffer(1, n, sr), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = f(i / n * 16); return b; }; const H = [[.5, .30], [1, .34], [1.5, .55], [3, 1], [4.5, .36], [6, .55], [9, .32], [12, .16], [15, .09]]; const low = mk(r => H.reduce((s, [h, a], i) => s + a * Math.sin(6.2832 * h * r + i * 1.7), 0) * .28), hi = mk(r => { let s = 0; for (let h = 3; h < 40; h += 3) s += Math.sin(6.2832 * h * r + h) / Math.pow(h / 3, .75); return Math.tanh(s * .8) * .42; });
    const node = b => { const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true; g.gain.value = 0; s.start(); return { s, g }; }; this.low = node(low); this.hi = node(hi); this.f = c.createBiquadFilter(); this.f.type = 'lowpass'; this.low.s.connect(this.low.g).connect(this.f); this.hi.s.connect(this.hi.g).connect(this.f); this.f.connect(out);
    const nb = c.createBuffer(1, sr * 2, sr), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1; const noise = (type, f, q) => { const o = node(nb), b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; o.s.connect(b).connect(o.g).connect(out); o.b = b; return o; }; this.sq = noise('bandpass', 950, 5); this.wind = noise('lowpass', 420, .3); this.thud = noise('lowpass', 160, .6); }
  update(car, on, inside) { if (!this.ctx) return; const t = this.ctx.currentTime, set = (p, v, k = .03) => p.setTargetAtTime(v, t, k); if (!on) { for (const o of [this.low, this.hi, this.sq, this.wind]) set(o.g.gain, 0, .08); return; }
    const r = car.rpm / 3000, L = car.thr; set(this.low.s.playbackRate, r, .015); set(this.hi.s.playbackRate, r, .015); set(this.low.g.gain, .30 + L * .16); set(this.hi.g.gain, (.05 + L * .30) * Math.min(1, .35 + car.rpm / 8000)); set(this.f.frequency, (inside ? 900 : 1500) + L * 2600 + car.rpm * .42);
    let s = 0, v = 0; for (const w of car.wheels) if (w.ground) { s += Math.max(0, Math.min(1, (w.slip - .95) * .55)) * Math.min(1, w.slipV / 4); v = Math.max(v, w.slipV); } set(this.sq.g.gain, Math.min(.5, s * .20)); set(this.sq.b.frequency, 720 + Math.min(500, v * 28), .06); set(this.wind.g.gain, Math.min(.35, (car.speed / 80) ** 2 * .6)); if (car.hit > 1.5) { this.thud.g.gain.setValueAtTime(Math.min(1.2, car.hit * .14), t); this.thud.g.gain.setTargetAtTime(0, t + .03, .09); } }
}
