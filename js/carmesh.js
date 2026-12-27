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
  const nodes = {}; src.traverse(o => { if (o.isMesh) { const [n, m] = o.name.split('__'); (nodes[n] ||= {})[m] = o; } });
  const grab = (n, skip = []) => { const g = new THREE.Group(); for (const [m, o] of Object.entries(nodes[n])) { if (skip.includes(m)) continue; const c = new THREE.Mesh(o.geometry, M[m]); c.position.copy(o.position); c.quaternion.copy(o.quaternion); c.scale.copy(o.scale); c.name = m; c.renderOrder = m === 'kaca' ? 7 : m === 'mika' ? 6 : m === 'stiker' ? 5 : 0; g.add(c); } return g; };
  const off = spec.wheelbase * (.5 - spec.frontWeight), cg = spec.cgH, make = (body, inside) => {
    const car = new THREE.Group(), shell = grab(body); shell.position.set(0, -cg, off); car.add(shell);
    const wheels = [0, 1, 2, 3].map(i => { const f = i < 2, piv = new THREE.Group(), side = new THREE.Group(), spin = new THREE.Group(); side.scale.x = i % 2 ? -1 : 1; spin.add(grab(f ? 'roda_depan' : 'roda_belakang')); const cal = grab(f ? 'kaliper_depan' : 'kaliper_belakang'); if (!f) cal.rotation.x = Math.PI; side.add(spin, cal); piv.add(side); piv.position.set((i % 2 ? -1 : 1) * (f ? spec.trackF : spec.trackR) / 2, (f ? spec.tyre.rF : spec.tyre.rR) - cg, f ? spec.wheelbase * (1 - spec.frontWeight) : -spec.wheelbase * spec.frontWeight); car.add(piv); return { piv, spin }; });
    let cabin = null, spin = null; if (inside) { cabin = grab('kabin'); cabin.position.copy(shell.position); const col = new THREE.Group(); col.position.set(.36, .808, .185); col.rotation.x = .36; spin = grab('setir'); col.add(spin); cabin.add(col); car.add(cabin); }
    return { car, shell, wheels, cabin, spin };
  };
  const main = make('bodi', true), ref = make('bodi_jauh', false);
  const view = inside => { for (const o of main.shell.children) if (o.name === 'kaca' || o.name === 'mika') o.visible = !inside; for (const o of main.cabin.children) if (o.isMesh) o.visible = inside || o.name === 'polos'; for (const o of main.spin.children) o.visible = inside || o.name === 'polos'; }; view(false);
  return { ...main, ref, view, lampR: M.merah, cockpit: { spin: main.spin, g: cv.getContext('2d'), tex: gtex, eye: new THREE.Vector3(.36, 1.088 - cg, -.40 + off) } };
}

export function drawGauge(ck, rpm, gear, kph, lamps) {
  const g = ck.g, W = 768, H = 288, cx = 398, cy = 144, r = 122, T = Math.PI * 2, F = n => `700 ${n}px Overpass,sans-serif`; g.fillStyle = '#050608'; g.fillRect(0, 0, W, H); g.textAlign = 'center'; g.textBaseline = 'middle';
  const A = v => Math.PI * .75 + v / 10000 * Math.PI * 1.5, arc = (a, b, c, w, q = r) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.arc(cx, cy, q, a, b); g.stroke(); };
  arc(A(0), A(9000), '#8b9298', 14); arc(A(9000), A(10000), '#d8251c', 14); for (let i = 0; i <= 20; i++) { const a = A(i * 500), k = i % 2 ? 108 : 100; g.strokeStyle = i >= 18 ? '#ff4a3c' : '#f0cf1c'; g.lineWidth = i % 2 ? 2 : 4; g.beginPath(); g.moveTo(cx + Math.cos(a) * 115, cy + Math.sin(a) * 115); g.lineTo(cx + Math.cos(a) * k, cy + Math.sin(a) * k); g.stroke(); }
  g.fillStyle = '#f2f4f5'; g.font = F(24); for (let i = 0; i <= 10; i++) g.fillText(i, cx + Math.cos(A(i * 1000)) * 82, cy + Math.sin(A(i * 1000)) * 82);
  const a = A(rpm); g.strokeStyle = '#ffd91c'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx + Math.cos(a) * 34, cy + Math.sin(a) * 34); g.lineTo(cx + Math.cos(a) * 108, cy + Math.sin(a) * 108); g.stroke(); g.fillStyle = '#fff'; g.font = F(56); g.fillText(gear, cx, cy + 4);
  g.strokeStyle = '#28508f'; g.lineWidth = 4; for (const x of [136, 660]) { g.beginPath(); g.arc(x, cy, 104, 0, T); g.stroke(); } g.fillStyle = '#fff'; g.font = F(74); g.fillText(Math.round(kph), 136, 128); g.fillStyle = '#9fb2bd'; g.font = F(24); g.fillText('km/h', 136, 182);
  g.font = F(30); lamps.forEach(([n, on], i) => { g.fillStyle = on ? '#ffd91c' : '#3a4a54'; g.fillText(n, 660, 98 + i * 46); }); ck.tex.needsUpdate = true;
}
