// Arena uji malam hari di tepi teluk. Cahaya "dimasak" ke satu lightmap; pantulan aspal = salinan terbalik di bawah aspal tembus.
import * as THREE from '../vendor/three.module.js'; import { gedungArena, buatLangit, WAKTU, KABUT } from './kota.js';
const AREA = 320;
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const cvs = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; };
const tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; } return t; };

export const TRACK = [[-88, 52], [-30, 58], [40, 57], [86, 46], [92, 12], [66, -4], [58, -30], [88, -48], [60, -62], [14, -52], [2, -22], [-14, 8], [-40, 14], [-52, -12], [-40, -44], [-66, -60], [-94, -44], [-97, 4]];
const LAMPS = [[-104, 66, 0], [-52, 70, 1], [0, 70, 0], [52, 70, 1], [104, 62, 0], [106, 0, 1], [104, -66, 0], [44, -72, 1], [-10, -70, 0], [-72, -72, 1], [-108, -26, 0], [22, 26, 0], [-74, 22, 1], [34, -10, 1], [-22, -30, 0]];
const SIGNS = [['湾岸', '#ff4a3a', -60, 78, 9, 5], ['ドリフト', '#4fd6e6', 22, 80, 16, 5], ['駐車場', '#f7f3e4', 112, 34, 12, 5, 1], ['深夜営業', '#ff7ab0', -114, -52, 15, 4.6, 1], ['東京港', '#7fe08a', 62, -80, 12, 5], ['珈琲', '#ffb566', -34, -80, 8, 5]];

export function buildWorld(scene, env, T) {
  const mirror = new THREE.Group(); mirror.scale.y = -1; scene.add(mirror);
  const both = o => { scene.add(o); const m = o.clone(); mirror.add(m); return o; };
  const colliders = { boxes: [], posts: [] };
  scene.background = new THREE.Color(0x141b22); scene.fog = new THREE.Fog(0x141b22, 120, 620);
  const langit = buatLangit(T.n); scene.add(langit); const hemi = new THREE.HemisphereLight(0x9db4c6, 0x2a2622, 1.5); scene.add(hemi); const sun = new THREE.DirectionalLight(0xffdfb8, 1.6); sun.position.set(-30, 60, 25); scene.add(sun);

  // ---- lightmap ----
  const px = v => (v / AREA + .5) * 1024;
  const lm = tex(cvs(1024, 1024, g => {
    g.fillStyle = '#28303a'; g.fillRect(0, 0, 1024, 1024); g.globalCompositeOperation = 'lighter';
    const pool = (x, z, r, c) => { const q = g.createRadialGradient(px(x), px(z), 0, px(x), px(z), r * 3.2); q.addColorStop(0, c + 'd0'); q.addColorStop(.35, c + '66'); q.addColorStop(1, c + '00'); g.fillStyle = q; g.fillRect(0, 0, 1024, 1024); };
    for (const [x, z, k] of LAMPS) pool(x, z, 42, k ? '#cfdcea' : '#f2b877');
    for (const [, c, x, z] of SIGNS) pool(x * .93, z * .9, 24, c);
  })); lm.channel = 1; lm.flipY = false;
  const lit = g => { const p = g.attributes.position, u = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { u[i * 2] = p.getX(i) / AREA + .5; u[i * 2 + 1] = p.getZ(i) / AREA + .5; } g.setAttribute('uv1', new THREE.BufferAttribute(u, 2)); return g; };

  // ---- aspal ----
  const N = 512, asphalt = tex(cvs(N, N, g => {
    const im = g.createImageData(N, N), low = Array.from({ length: 14 }, () => [rnd() * N, rnd() * N, 40 + rnd() * 90, rnd()]);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4; let wet = 0;
      for (const [a, b, r, s] of low) { let dx = Math.abs(x - a), dy = Math.abs(y - b); dx = Math.min(dx, N - dx); dy = Math.min(dy, N - dy) * 1.5; const d = Math.hypot(dx, dy) / r; if (d < 1) wet = Math.max(wet, (1 - d) * (.6 + s)); }
      wet = Math.min(1, wet * 1.7); const n = rnd() * 34 + (rnd() > .985 ? 40 : 0), v = 84 + n - wet * 38;
      im.data[i] = v; im.data[i + 1] = v * 1.015; im.data[i + 2] = v * 1.04; im.data[i + 3] = 236 - wet * 105;
    }
    g.putImageData(im, 0, 0);
  }), true); asphalt.repeat.set(1100 / 26, 1100 / 26);
  const groundMat = new THREE.MeshBasicMaterial({ map: asphalt, lightMap: lm, lightMapIntensity: 5.4, transparent: true, opacity: .93 });
  const ground = new THREE.Mesh(lit(new THREE.PlaneGeometry(1100, 1100).rotateX(-Math.PI / 2)), groundMat); ground.renderOrder = 1; scene.add(ground);

  // ---- marka & kerb sirkuit ----
  const curve = new THREE.CatmullRomCurve3(TRACK.map(([x, z]) => new THREE.Vector3(x, 0, z)), true, 'centripetal');
  const L = curve.getLength(), n = Math.round(L / 1.5), pts = curve.getSpacedPoints(n).slice(0, n), pos = [], col = [];
  const at = (i, o) => { const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n], p = pts[i % n], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz); return [p.x + dz / l * o, p.z - dx / l * o]; };
  const strip = (i, o1, o2, c) => { const [ax, az] = at(i, o1), [bx, bz] = at(i, o2), [cx, cz] = at(i + 1, o2), [dx, dz] = at(i + 1, o1); let v = [ax, .01, az, bx, .01, bz, cx, .01, cz, ax, .01, az, cx, .01, cz, dx, .01, dz]; if ((bx - ax) * (cz - az) - (bz - az) * (cx - ax) > 0) v = [...v.slice(0, 3), ...v.slice(6, 9), ...v.slice(3, 6), ...v.slice(9, 12), ...v.slice(15, 18), ...v.slice(12, 15)]; pos.push(...v); for (let k = 0; k < 6; k++) col.push(...c); };
  const turn = i => { const a = pts[(i + n - 5) % n], b = pts[i % n], c = pts[(i + 5) % n]; return (b.x - a.x) * (c.z - b.z) - (b.z - a.z) * (c.x - b.x); };
  for (let i = 0; i < n; i++) {
    const w = [.86, .86, .82], r = [.80, .10, .07], t = turn(i);
    for (const s of [-1, 1]) { strip(i, s * 6, s * 6.16, w); if (Math.abs(t) > 8 && Math.sign(t) === s * -1) strip(i, s * 6.2, s * 7.1, i % 4 < 2 ? r : w); }
    if (i % 6 < 2) strip(i, -.07, .07, [.75, .6, .12]);
  }
  for (const [x, z, r] of [[62, 24, 9], [-72, -22, 9]]) for (let i = 0; i < 72; i++) { const a = i / 72 * 6.283, b = a + .0873; for (const [q, w] of [[r, .16]]) { const f = (t, o) => [x + Math.cos(t) * o, .011, z + Math.sin(t) * o]; pos.push(...f(a, q), ...f(b, q + w), ...f(a, q + w), ...f(a, q), ...f(b, q), ...f(b, q + w)); for (let k = 0; k < 6; k++) col.push(.86, .86, .82); } }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); pg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  const paint = new THREE.Mesh(lit(pg), new THREE.MeshBasicMaterial({ vertexColors: true, lightMap: lm, lightMapIntensity: 3.2, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, transparent: true, opacity: .86, depthWrite: false })); paint.renderOrder = 2; scene.add(paint);

  // ---- gedung ----
  const m4 = new THREE.Matrix4(), c3 = new THREE.Color();
  { const L = []; for (let i = 0; i < 170; i++) { const a = rnd() * 6.283, r = 178 + rnd() * 250, h = 20 + Math.pow(rnd(), 2) * 120; L.push({ x: Math.cos(a) * r * 1.15, z: Math.sin(a) * r, w: 6.4 + (rnd() * 6 | 0) * 1.6, d: 6.4 + (rnd() * 5 | 0) * 1.6, h, a: Math.round(a * 3) * .5 + .02, l: h > 70 ? [9, 2, 0][rnd() * 3 | 0] : [0, 1, 3, 5, 10, 11, 2, 4][rnd() * 8 | 0], s: 1 + rnd() * 250 | 0 }); }
    const [g, m] = gedungArena(L, T); g.frustumCulled = m.frustumCulled = false; scene.add(g); mirror.add(m); }
  // menara merah-putih bergaya Tokyo dan jembatan gantung
  { const p = [], c = [], seg = (a, b, w, k) => { const g = new THREE.BoxGeometry(w, a.distanceTo(b), w).toNonIndexed(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); g.applyQuaternion(q).translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); p.push(...g.attributes.position.array); for (let i = 0; i < g.attributes.position.count; i++) c.push(...k); };
    const V = (x, y, z) => new THREE.Vector3(x, y, z), tx = -250, tz = 250, red = [1, .34, .12], wh = [1, .86, .66], hw = y => 24 * Math.pow(1 - y / 175, 1.9) + 1;
    for (let y = 0; y < 170; y += 14) for (const [a, b] of [[1, 1], [1, -1], [-1, -1], [-1, 1]]) { const y2 = Math.min(y + 14, 172), k = (y / 14 | 0) % 3 === 2 ? wh : red; seg(V(tx + a * hw(y), y, tz + b * hw(y)), V(tx + a * hw(y2), y2, tz + b * hw(y2)), 1.9, k); if (y < 120) seg(V(tx + a * hw(y), y, tz + b * hw(y)), V(tx + (a === b ? -a : a) * hw(y2), y2, tz + (a === b ? b : -b) * hw(y2)), .9, k); }
    seg(V(tx - 11, 74, tz), V(tx + 11, 74, tz), 9, wh); seg(V(tx - 4, 124, tz), V(tx + 4, 124, tz), 5, wh);
    const bz = -330, by = 30; seg(V(-420, by, bz), V(420, by, bz), 4, [.55, .62, .68]); for (const s of [-1, 1]) { for (const o of [-9, 9]) seg(V(s * 130, 0, bz + o), V(s * 130, 92, bz + o), 6, [.85, .92, .96]); for (let i = 0; i < 26; i++) { const f = t => by + 5 + 55 * (1 - Math.min(1, Math.abs(Math.abs(t) - 130) / 130)) ** 2, a = i * 10, b = a + 10; seg(V(s * a, f(a), bz + 7), V(s * b, f(b), bz + 7), 1.3, [.5, .95, .82]); if (i % 2) seg(V(s * a, by, bz + 7), V(s * a, f(a), bz + 7), .5, [.35, .5, .52]); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); both(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, fog: false }))); }

  // ---- kontainer, pembatas, tiang ----
  const ctex = tex(cvs(128, 64, g => { for (let x = 0; x < 128; x += 8) { g.fillStyle = '#d8d8d8'; g.fillRect(x, 0, 8, 64); g.fillStyle = '#8d8d8d'; g.fillRect(x + 4, 0, 3, 64); } g.fillStyle = '#777'; g.fillRect(0, 0, 128, 3); g.fillRect(0, 61, 128, 3); })), conts = [];
  const addC = (x, z, r, h = 0) => conts.push([x, z, r, h]);
  for (const [x, z, r] of [[-20, -10, .2], [-27, -9, .2], [28, 14, 1.2], [30, 30, 0], [80, -22, 1.4], [-70, -4, 1.57], [-2, 32, .1], [12, 32, .1], [-24, 36, -.1]]) { addC(x, z, r); if (rnd() > .35) addC(x, z, r, 1); }
  for (let i = 0; i < 12; i++) { addC(-100 + i * 18, 88 + (i % 2) * 3, 0, 0); addC(-100 + i * 18, -90 - (i % 2) * 3, 0, 0); if (i % 3) addC(-100 + i * 18, 88 + (i % 2) * 3, 0, 1); }
  const ci = new THREE.InstancedMesh(new THREE.BoxGeometry(12.2, 2.6, 2.44).translate(0, 1.3, 0), new THREE.MeshLambertMaterial({ map: ctex }), conts.length), cc = [0x9a3428, 0x2c5b73, 0x4b6b4a, 0xb98a3a, 0x7d858c];
  conts.forEach(([x, z, r, h], i) => { m4.makeRotationY(r).setPosition(x, h * 2.62, z); ci.setMatrixAt(i, m4); ci.setColorAt(i, c3.set(cc[i % 5])); if (!h) colliders.boxes.push({ x, z, hx: 6.1, hz: 1.22, c: Math.cos(r), s: Math.sin(r) }); }); ci.frustumCulled = false; both(ci);
  const bar = []; for (let x = -116; x <= 116; x += 4) bar.push([x, 76, 0], [x, -76, 0]); for (let z = -74; z <= 74; z += 4) bar.push([118, z, 1], [-118, z, 1]);
  const bi = new THREE.InstancedMesh(new THREE.BoxGeometry(3.9, .85, .5).translate(0, .42, 0), new THREE.MeshLambertMaterial({ color: 0xffffff }), bar.length); bar.forEach(([x, z, r], i) => { m4.makeRotationY(r * Math.PI / 2).setPosition(x, 0, z); bi.setMatrixAt(i, m4); bi.setColorAt(i, c3.set(i % 4 < 2 ? 0xc9c6bb : 0xb3352a)); }); bi.frustumCulled = false; both(bi);
  colliders.boxes.push({ x: 0, z: 78.7, hx: 125, hz: 3, c: 1, s: 0 }, { x: 0, z: -78.7, hx: 125, hz: 3, c: 1, s: 0 }, { x: 120.7, z: 0, hx: 3, hz: 85, c: 1, s: 0 }, { x: -120.7, z: 0, hx: 3, hz: 85, c: 1, s: 0 });
  const pi = new THREE.InstancedMesh(new THREE.CylinderGeometry(.09, .15, 11, 8).translate(0, 5.5, 0), new THREE.MeshLambertMaterial({ color: 0x8d979e }), LAMPS.length), hi = new THREE.InstancedMesh(new THREE.BoxGeometry(1.5, .14, .5).translate(0, 11, 0), new THREE.MeshBasicMaterial({ fog: false }), LAMPS.length);
  LAMPS.forEach(([x, z, k], i) => { m4.makeTranslation(x, 0, z); pi.setMatrixAt(i, m4); hi.setMatrixAt(i, m4); hi.setColorAt(i, c3.set(k ? 0xf2f8ff : 0xffd9a0)); if (Math.abs(x) < 117 && Math.abs(z) < 75) colliders.posts.push({ x, z, r: .2 }); }); pi.frustumCulled = hi.frustumCulled = false; both(pi); both(hi);
  const glow = tex(cvs(64, 64, g => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,.9)'); q.addColorStop(.2, 'rgba(255,255,255,.32)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }));
  { const g = new THREE.BufferGeometry(), p = [], c = []; for (const [x, z, k] of LAMPS) { p.push(x, 11, z); c.push(...(k ? [.8, .9, 1] : [1, .74, .42])); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const pt = new THREE.Points(g, new THREE.PointsMaterial({ map: glow, size: 13, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); pt.renderOrder = 4; pt.frustumCulled = false; scene.add(pt); const m = pt.clone(); m.renderOrder = 0; mirror.add(m); }

  // ---- neon ----
  for (const [t, c, x, z, w, h, side] of SIGNS) {
    const v = cvs(512, Math.round(512 * h / w), (g, W, H) => { g.fillStyle = '#0b0e11'; g.fillRect(0, 0, W, H); g.strokeStyle = c; g.lineWidth = 7; g.strokeRect(12, 12, W - 24, H - 24); let fs = H * .66; g.font = `800 ${fs}px "M PLUS 1p","Noto Sans CJK JP","Noto Sans JP",sans-serif`; const mw = g.measureText(t).width; if (mw > W * .84) { fs *= W * .84 / mw; g.font = `800 ${fs}px "M PLUS 1p","Noto Sans CJK JP","Noto Sans JP",sans-serif`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.shadowColor = c; g.shadowBlur = 26; g.fillStyle = c; g.fillText(t, W / 2, H * .53); g.shadowBlur = 0; g.globalAlpha = .16; g.fillStyle = '#fff'; g.fillText(t, W / 2, H * .53); });
    const s = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex(v), side: THREE.DoubleSide, fog: false, toneMapped: false })); s.position.set(x, 9.5, z); s.rotation.y = side ? (x > 0 ? -Math.PI / 2 : Math.PI / 2) : (z > 0 ? Math.PI : 0); both(s);
  }

  // ---- kerucut ----
  const cones = []; for (const [x, z, r, k] of [[62, 24, 1.2, 5], [-72, -22, 1.2, 5]]) for (let i = 0; i < k; i++) cones.push([x + Math.cos(i / k * 6.28) * r, z + Math.sin(i / k * 6.28) * r]); for (let i = 0; i < 9; i++) cones.push([-40 + i * 10, 45]); for (let i = 0; i < n; i += 9) if (Math.abs(turn(i)) > 10) cones.push(at(i, Math.sign(turn(i)) * -7.9));
  const kg = new THREE.ConeGeometry(.17, .62, 10).translate(0, .33, 0), ki = new THREE.InstancedMesh(kg, new THREE.MeshLambertMaterial({ color: 0xff5a1f, emissive: 0x5a1600 }), cones.length); ki.frustumCulled = false; scene.add(ki);
  const cs = cones.map(([x, z]) => ({ x0: x, z0: z })), coneReset = () => { cs.forEach((c, i) => { Object.assign(c, { x: c.x0, y: 0, z: c.z0, vx: 0, vy: 0, vz: 0, a: 0, va: 0, ry: 0, live: false }); ki.setMatrixAt(i, m4.makeTranslation(c.x, 0, c.z)); }); ki.instanceMatrix.needsUpdate = true; }; coneReset();
  const e3 = new THREE.Euler(), q3 = new THREE.Quaternion(), v3 = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  const coneStep = (car, dt) => { let hit = 0, dirty = false; cs.forEach((c, i) => {
    const dx = c.x - car.pos[0], dz = c.z - car.pos[2];
    if (car.speed > .5 && dx * dx + dz * dz < 9 && c.y < 1) { const lx = dx * car.R[0] + dz * car.R[2], lz = dx * car.R[6] + dz * car.R[8]; if (Math.abs(lx) < 1.08 && Math.abs(lz) < 2.4) { if (!c.live) hit++; const k = 1.05 + Math.random() * .25; c.live = true; c.vx = car.vel[0] * k + dx * 1.5; c.vz = car.vel[2] * k + dz * 1.5; c.vy = 1.4 + car.speed * .09; c.va = 9; c.ry = Math.atan2(c.vx, c.vz); } }
    if (!c.live) return; c.vy -= 9.8 * dt; c.x += c.vx * dt; c.y += c.vy * dt; c.z += c.vz * dt; c.a += c.va * dt; if (c.y <= .14) { c.y = .14; c.vy = c.vy < -1.2 ? -c.vy * .35 : 0; const f = Math.exp(-dt * 3.5); c.vx *= f; c.vz *= f; c.va *= f; if (Math.abs(c.vx) + Math.abs(c.vz) < .15) { c.live = false; c.a = 1.57; } }
    ki.setMatrixAt(i, m4.compose(v3.set(c.x, c.y, c.z), q3.setFromEuler(e3.set(c.a, c.ry, 0, 'YXZ')), one)); dirty = true;
  }); if (dirty) ki.instanceMatrix.needsUpdate = true; return hit; };

  const setWet = w => { groundMat.opacity = w ? .9 : 1; groundMat.needsUpdate = true; mirror.visible = true; asphalt.userData = w; waktu(); };
  const waktu = () => { const s = WAKTU.senja.value; if (s) WAKTU.S.value.set(-.80, .25, .545); scene.background.copy(s ? KABUT.warna : c3.set(0x141b22)); scene.fog.color.copy(scene.background); hemi.color.set(s ? 0x8f8fc4 : 0x9db4c6); hemi.groundColor.set(s ? 0x7a4a38 : 0x2a2622); hemi.intensity = s ? 2 : 1.5; sun.color.set(s ? 0xff9550 : 0xffdfb8); sun.intensity = s ? 6 : 1.6; if (s) sun.position.copy(WAKTU.S.value).multiplyScalar(60); else sun.position.set(-30, 60, 25); groundMat.lightMapIntensity = s ? 8.5 : 5.4; groundMat.color.setRGB(...(s ? [1.05, .84, .78] : [.86, .95, 1.12])).multiplyScalar(asphalt.userData ? .86 : 1.12); };
  return { waktu, terang: () => 1, colliders, mirror, glow, coneStep, coneReset, setWet, start: { x: pts[0].x + 14, z: at(6, 0)[1], yaw: Math.atan2(pts[4].x - pts[0].x, pts[4].z - pts[0].z) } };
}

// Lingkungan kecil untuk pantulan di bodi mobil
export function buildEnv(renderer, senja) {
  const s = new THREE.Scene(); s.background = new THREE.Color(senja ? 0x6a4a5c : 0x161d25);
  const add = (c, i, w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  if (senja) { // langit senja: jingga di arah matahari (-x), ungu ke biru di atas, siluet gedung di cakrawala
    const g = new THREE.SphereGeometry(30, 32, 20), p = g.attributes.position, c = [], a = new THREE.Color(), b = new THREE.Color(); for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 30, x = p.getX(i) / 30; a.setRGB(.95, .46, .27).multiplyScalar(.55 + .75 * Math.max(0, -x)); b.setRGB(.10, .15, .34); a.lerp(b, Math.min(1, Math.max(0, y) * 1.7)); if (y < 0) a.setRGB(.055, .042, .045); c.push(a.r, a.g, a.b); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
    add(0xffb070, 14, 2.6, 2.6, -13, 3.6, 2.5); add(0xffc890, 3.2, 9, .7, -9, 5.5, -5); add(0xff8a70, 1.6, 12, .8, 3, 7, 9); let q = 5; const rr = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 26; i++) { const t = i / 26 * 6.283, h = 2 + rr() * 5; add(i % 3 ? 0x2a2230 : 0x6a4630, 1, 3.2, h, Math.cos(t) * 15, h / 2 - .5, Math.sin(t) * 15); }
  } else { add(0xffd2a0, 9, 5, 1.2, 4, 7, 2); add(0xe6f1ff, 9, 5, 1.2, -5, 7, -3); add(0xff5a44, 3, 3, 1.4, -8, 2, 6); add(0x55d8ea, 3, 4, 1.3, 8, 2, -5); add(0x5a6672, 1.6, 30, 2.5, 0, 2, 14); add(0x5a6672, 1.6, 30, 2.5, 0, 2, -14); add(0x6b7480, 1.2, 2.5, 30, 14, 1, 0); add(0x0b0d10, 1, 40, 40, 0, -4, 0); }
  const g = new THREE.PMREMGenerator(renderer), r = g.fromScene(s, senja ? .01 : .02).texture; g.dispose(); return r;
}
