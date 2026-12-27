// Memuat 911 GT3 RS hasil Blender (blender/ekspor.py) dan memasangnya ke fisika.
import * as THREE from '../vendor/three.module.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js';

export async function loadCar(env, spec, onProgress) {
  const r = await fetch(new URL('../model/gt3rs.glb', import.meta.url)); if (!r.ok) throw new Error('model mobil tidak ditemukan');
  const total = +r.headers.get('content-length') || 4e6, parts = []; let got = 0; const rd = r.body.getReader();
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onProgress?.(Math.min(1, got / total)); }
  const buf = await new Blob(parts).arrayBuffer(), gltf = await new Promise((ok, no) => new GLTFLoader().register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'img' }; }).parse(buf, '', ok, no));
  return assemble(gltf.scene, env, spec);
}

// tekstur halus kabin dibuat di tempat: bulu alcantara dan butir kulit (skala abu-abu, dipakai juga sebagai bump)
function serat(jenis) {
  const N = 256, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, wrap = f => { for (const x of [-N, 0, N]) for (const y of [-N, 0, N]) f(x, y); };
  if (jenis === 'alkantara') { g.fillStyle = '#c4c4c4'; g.fillRect(0, 0, N, N); for (let i = 0; i < 7000; i++) { const x = rnd() * N, y = rnd() * N, a = rnd() * 6.28, l = 2 + rnd() * 4, v = rnd() > .5 ? 255 : 70; g.strokeStyle = `rgba(${v},${v},${v},${.10 + rnd() * .16})`; g.lineWidth = .8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } for (let i = 0; i < 26; i++) { const x = rnd() * N, y = rnd() * N, r = 20 + rnd() * 40, v = rnd() > .5 ? 255 : 90; wrap((ox, oy) => { const q = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r); q.addColorStop(0, `rgba(${v},${v},${v},.10)`); q.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = q; g.fillRect(x + ox - r, y + oy - r, r * 2, r * 2); }); } }
  else { g.fillStyle = '#8c8c8c'; g.fillRect(0, 0, N, N); for (let i = 0; i < 2600; i++) { const x = rnd() * N, y = rnd() * N, r = 2 + rnd() * 3.2; wrap((ox, oy) => { if (x + ox < -8 || x + ox > N + 8 || y + oy < -8 || y + oy > N + 8) return; g.fillStyle = 'rgba(236,236,236,.55)'; g.strokeStyle = 'rgba(60,60,60,.6)'; g.lineWidth = .9; g.beginPath(); g.ellipse(x + ox, y + oy, r, r * .75, x, 0, 7); g.fill(); g.stroke(); }); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function assemble(src, env, spec) {
  const std = (o) => new THREE.MeshStandardMaterial({ vertexColors: true, envMap: env, ...o }), tex = {};
  src.traverse(o => { if (o.isMesh && o.material.map) { o.material.map.anisotropy = 4; tex[o.name.split('__')[1]] = o.material.map; } });
  const cv = document.createElement('canvas'); cv.width = 768; cv.height = 288; const gtex = new THREE.CanvasTexture(cv); gtex.flipY = false; gtex.colorSpace = THREE.SRGBColorSpace; gtex.generateMipmaps = false; gtex.minFilter = THREE.LinearFilter;
  const M = {
    cat: std({ color: new THREE.Color(.215, .305, .405), metalness: .42, roughness: .24, envMapIntensity: 1.25 }), karbon: std({ map: tex.karbon, metalness: .25, roughness: .36, envMapIntensity: .9 }),
    polos: std({ metalness: 0, roughness: .62, envMapIntensity: .8 }), kilap: std({ metalness: .85, roughness: .26, envMapIntensity: 1.5 }),
    kaca: new THREE.MeshStandardMaterial({ color: 0x0a1112, metalness: .2, roughness: .05, envMap: env, envMapIntensity: 1.6, transparent: true, opacity: .50, depthWrite: false }), mika: new THREE.MeshStandardMaterial({ color: 0x20262a, metalness: .3, roughness: .04, envMap: env, envMapIntensity: 1.8, transparent: true, opacity: .22, depthWrite: false }),
    merah: new THREE.MeshBasicMaterial({ color: 0x9c120b }), drl: new THREE.MeshBasicMaterial({ color: 0xeaf4ff }), stiker: new THREE.MeshStandardMaterial({ map: tex.stiker, transparent: true, depthWrite: false, roughness: .4, envMap: env, polygonOffset: true, polygonOffsetFactor: -2 }), layar: new THREE.MeshBasicMaterial({ map: tex.layar, color: 0xb8b8b8 }), gauge: new THREE.MeshBasicMaterial({ map: gtex }),
  };
  const sA = serat('alkantara'), sK = serat('kulit'); M.alkantara = std({ map: sA, bumpMap: sA, bumpScale: 1.1, color: 0xffffff, roughness: 1, envMapIntensity: .55 }); M.kulit = std({ map: sK, bumpMap: sK, bumpScale: 1.4, color: 0xf2f2f2, roughness: .52, envMapIntensity: .75 });
  M.spion = new THREE.MeshBasicMaterial({ color: 0x39424c }); M.spionluar = new THREE.MeshBasicMaterial({ color: 0x39424c }); M.layar.color.set(0xc9c9c9);
  const nodes = {}; src.traverse(o => { if (o.isMesh) { const [n, m] = o.name.split('__'); (nodes[n] ||= {})[m] = o; } });
  const grab = (n, skip = []) => { const g = new THREE.Group(); for (const [m, o] of Object.entries(nodes[n])) { if (skip.includes(m)) continue; const c = new THREE.Mesh(o.geometry, M[m]); c.position.copy(o.position); c.quaternion.copy(o.quaternion); c.scale.copy(o.scale); c.name = m; c.renderOrder = m === 'kaca' ? 7 : m === 'mika' ? 6 : m === 'stiker' ? 5 : 0; g.add(c); } return g; };
  const off = spec.wheelbase * (.5 - spec.frontWeight), cg = spec.cgH, make = (body, inside) => {
    const car = new THREE.Group(), shell = grab(body); shell.position.set(0, -cg, off); car.add(shell);
    const wheels = [0, 1, 2, 3].map(i => { const f = i < 2, piv = new THREE.Group(), side = new THREE.Group(), spin = new THREE.Group(); side.scale.x = i % 2 ? -1 : 1; spin.add(grab((f ? 'roda_depan' : 'roda_belakang') + (inside ? '' : '_jauh'))); const cal = grab(f ? 'kaliper_depan' : 'kaliper_belakang'); if (!f) cal.rotation.x = Math.PI; side.add(spin, cal); piv.add(side); piv.position.set((i % 2 ? -1 : 1) * (f ? spec.trackF : spec.trackR) / 2, (f ? spec.tyre.rF : spec.tyre.rR) - cg, f ? spec.wheelbase * (1 - spec.frontWeight) : -spec.wheelbase * spec.frontWeight); car.add(piv); return { piv, spin }; });
    let cabin = null, spin = null; if (inside) { cabin = grab('kabin'); cabin.position.copy(shell.position); const col = new THREE.Group(); col.position.set(.36, .808, .185); col.rotation.x = .36; spin = grab('setir'); col.add(spin); cabin.add(col); car.add(cabin); }
    return { car, shell, wheels, cabin, spin };
  };
  const LUAR = new Set(['alkantara', 'kulit']); const main = make('bodi', true), ref = make('bodi_jauh', false);
  const view = inside => { for (const o of main.shell.children) if (o.name === 'kaca' || o.name === 'mika') o.visible = !inside; for (const o of main.cabin.children) if (o.isMesh) o.visible = inside || LUAR.has(o.name); for (const o of main.spin.children) o.visible = inside || LUAR.has(o.name); }; view(false);
  return { ...main, ref, view, lampR: M.merah, spion: [M.spion, M.spionluar], cockpit: { spin: main.spin, g: cv.getContext('2d'), tex: gtex, eye: new THREE.Vector3(.36, 1.088 - cg, -.40 + off) } };
}

let latar = null; // bagian jam yang tidak berubah digambar sekali
function latarJam() {
  const c = document.createElement('canvas'); c.width = 768; c.height = 288; const g = c.getContext('2d'), F = n => `700 ${n}px Overpass,sans-serif`, T = Math.PI * 2, cy = 144; g.fillStyle = '#050608'; g.fillRect(0, 0, 768, 288); g.textAlign = 'center'; g.textBaseline = 'middle';
  const cx = 384, A = v => Math.PI * .75 + v / 10000 * Math.PI * 1.5; let q = g.createRadialGradient(cx, cy, 60, cx, cy, 124); q.addColorStop(0, '#101214'); q.addColorStop(.62, '#191c1f'); q.addColorStop(.66, '#3b4045'); q.addColorStop(1, '#4b5157'); g.fillStyle = q; g.beginPath(); g.arc(cx, cy, 122, 0, T); g.fill(); g.fillStyle = '#0b0c0e'; g.beginPath(); g.arc(cx, cy, 66, 0, T); g.fill();
  g.strokeStyle = '#d8251c'; g.lineWidth = 9; g.beginPath(); g.arc(cx, cy, 113, A(9000), A(10000)); g.stroke();
  for (let i = 0; i <= 50; i++) { const a = A(i * 200), b = i % 5 === 0, k = b ? 98 : 107; g.strokeStyle = i >= 45 ? '#ff5a4a' : '#f3d01a'; g.lineWidth = b ? 4.5 : 1.8; g.beginPath(); g.moveTo(cx + Math.cos(a) * 118, cy + Math.sin(a) * 118); g.lineTo(cx + Math.cos(a) * k, cy + Math.sin(a) * k); g.stroke(); }
  g.fillStyle = '#f4f6f7'; g.font = F(23); for (let i = 0; i <= 10; i++) g.fillText(i, cx + Math.cos(A(i * 1000)) * 82, cy + Math.sin(A(i * 1000)) * 82); g.font = 'italic 700 15px Overpass,sans-serif'; g.fillStyle = '#c9ced2'; g.fillText('GT3 RS', cx, cy - 42);
  for (const x of [121, 647]) { g.strokeStyle = '#2b4f96'; g.lineWidth = 3; g.beginPath(); g.arc(x, cy, 104, 0, T); g.stroke(); q = g.createRadialGradient(x, cy, 20, x, cy, 104); q.addColorStop(0, '#0d1219'); q.addColorStop(1, '#060709'); g.fillStyle = q; g.beginPath(); g.arc(x, cy, 102, 0, T); g.fill(); }
  g.strokeStyle = '#dfe5ea'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(52, 116); g.quadraticCurveTo(70, 103, 92, 101); g.quadraticCurveTo(120, 82, 148, 92); g.quadraticCurveTo(170, 98, 188, 108); g.moveTo(176, 88); g.lineTo(192, 88); g.moveTo(180, 88); g.lineTo(178, 101); g.stroke(); g.fillStyle = '#f2f4f5'; g.font = 'italic 700 27px Overpass,sans-serif'; g.fillText('GT3 RS', 121, 146);
  g.font = F(17); g.fillText('Kendaraan', 647, 66); g.font = F(15); [['Air', '90°C'], ['Oli', '102°C']].forEach(([a, b], i) => { g.textAlign = 'left'; g.fillStyle = '#9fabb5'; g.fillText(a, 578, 94 + i * 22); g.fillStyle = '#22303f'; g.fillRect(612, 90 + i * 22, 52, 6); g.fillStyle = '#e8edf0'; g.fillRect(612, 90 + i * 22, 30 + i * 4, 6); g.textAlign = 'right'; g.fillText(b, 722, 94 + i * 22); }); return c;
}
export function drawGauge(ck, rpm, gear, kph, lamps) {
  const g = ck.g, cx = 384, cy = 144, F = n => `700 ${n}px Overpass,sans-serif`; g.drawImage(latar ||= latarJam(), 0, 0); g.textAlign = 'center'; g.textBaseline = 'middle'; const a = Math.PI * .75 + rpm / 10000 * Math.PI * 1.5;
  g.fillStyle = '#050607'; g.fillRect(cx - 40, cy + 22, 80, 40); g.fillStyle = '#fff'; g.font = F(36); g.fillText(Math.round(kph), cx, cy + 40); g.fillStyle = '#9fb2bd'; g.font = F(13); g.fillText('km/jam', cx, cy + 66);
  g.strokeStyle = '#ffd91c'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx - Math.cos(a) * 16, cy - Math.sin(a) * 16); g.lineTo(cx + Math.cos(a) * 104, cy + Math.sin(a) * 104); g.stroke(); g.fillStyle = '#22262a'; g.beginPath(); g.arc(cx, cy, 13, 0, 7); g.fill();
  g.fillStyle = rpm > 8300 ? '#ff4a3c' : '#fff'; g.font = F(58); g.fillText(gear, 121, 200); g.font = F(19); lamps.forEach(([n, on], i) => { g.fillStyle = on ? '#ffd91c' : '#43525e'; g.fillText(n, 600 + i * 47, 158); }); if (rpm > 8300) { g.strokeStyle = '#ff3b2c'; g.lineWidth = 7; g.beginPath(); g.arc(cx, cy, 124, 0, 7); g.stroke(); } ck.tex.needsUpdate = true;
}
