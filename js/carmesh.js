// Memuat mobil hasil Blender (blender/ekspor.py) dan memasangnya ke fisika.
import * as THREE from '../vendor/three.module.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js'; import { JAM } from './jam/index.js'; import { draco } from './aset.js'; import { siapRingan, buatRingan } from './ringan.js';

export async function loadCar(env, spec, onProgress) {
  const r = await fetch(new URL(`../model/${spec.id}.glb`, import.meta.url)); if (!r.ok) throw new Error('model ' + spec.nama + ' tidak ditemukan');
  const total = +r.headers.get('content-length') || 4e6, parts = []; let got = 0; const rd = r.body.getReader();
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onProgress?.(Math.min(1, got / total)); }
  const buf = await new Blob(parts).arrayBuffer(), gltf = await new Promise((ok, no) => new GLTFLoader().setDRACOLoader(draco).register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'img' }; }).parse(buf, '', ok, no));
  const bisa = await siapRingan(); return assemble(gltf.scene, env, spec, bisa);
}

// tekstur halus kabin dibuat di tempat: bulu alcantara dan butir kulit (skala abu-abu, dipakai juga sebagai bump)
function serat(jenis) {
  const N = 256, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, wrap = f => { for (const x of [-N, 0, N]) for (const y of [-N, 0, N]) f(x, y); };
  if (jenis === 'alkantara') { g.fillStyle = '#c4c4c4'; g.fillRect(0, 0, N, N); for (let i = 0; i < 7000; i++) { const x = rnd() * N, y = rnd() * N, a = rnd() * 6.28, l = 2 + rnd() * 4, v = rnd() > .5 ? 255 : 70; g.strokeStyle = `rgba(${v},${v},${v},${.10 + rnd() * .16})`; g.lineWidth = .8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } for (let i = 0; i < 26; i++) { const x = rnd() * N, y = rnd() * N, r = 20 + rnd() * 40, v = rnd() > .5 ? 255 : 90; wrap((ox, oy) => { const q = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r); q.addColorStop(0, `rgba(${v},${v},${v},.10)`); q.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = q; g.fillRect(x + ox - r, y + oy - r, r * 2, r * 2); }); } }
  else { g.fillStyle = '#8c8c8c'; g.fillRect(0, 0, N, N); for (let i = 0; i < 2600; i++) { const x = rnd() * N, y = rnd() * N, r = 2 + rnd() * 3.2; wrap((ox, oy) => { if (x + ox < -8 || x + ox > N + 8 || y + oy < -8 || y + oy > N + 8) return; g.fillStyle = 'rgba(236,236,236,.55)'; g.strokeStyle = 'rgba(60,60,60,.6)'; g.lineWidth = .9; g.beginPath(); g.ellipse(x + ox, y + oy, r, r * .75, x, 0, 7); g.fill(); g.stroke(); }); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function assemble(src, env, spec, bisa) {
  const std = (o) => new THREE.MeshStandardMaterial({ vertexColors: true, envMap: env, ...o }), tex = {};
  src.traverse(o => { if (o.isMesh && o.material.map) { o.material.map.anisotropy = 4; tex[o.name.split('__')[1]] = o.material.map; } });
  const cv = document.createElement('canvas'); cv.width = 768; cv.height = 288; const gtex = new THREE.CanvasTexture(cv); gtex.flipY = false; gtex.colorSpace = THREE.SRGBColorSpace; gtex.generateMipmaps = false; gtex.minFilter = THREE.LinearFilter;
  const M = {
    cat: std({ metalness: .42, roughness: .24, envMapIntensity: 1.25 }), piano: std({ metalness: .1, roughness: .07, envMapIntensity: 1.5 }), karbon: std({ map: tex.karbon || null, metalness: .25, roughness: .36, envMapIntensity: .9 }),
    polos: std({ metalness: 0, roughness: .62, envMapIntensity: .8 }), kilap: std({ metalness: .85, roughness: .26, envMapIntensity: 1.5 }),
    kaca: new THREE.MeshStandardMaterial({ color: 0x0a1112, metalness: .2, roughness: .05, envMap: env, envMapIntensity: 1.6, transparent: true, opacity: .50, depthWrite: false }), mika: new THREE.MeshStandardMaterial({ color: 0x20262a, metalness: .3, roughness: .04, envMap: env, envMapIntensity: 1.8, transparent: true, opacity: .22, depthWrite: false }),
    merah: new THREE.MeshBasicMaterial({ color: new THREE.Color(.72, .030, .016) }), drl: new THREE.MeshBasicMaterial({ color: new THREE.Color(1.9, 2.15, 2.45) }), cahaya: new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(.14, .20, .28) }), stiker: new THREE.MeshStandardMaterial({ map: tex.stiker, transparent: true, depthWrite: false, roughness: .4, envMap: env, polygonOffset: true, polygonOffsetFactor: -2 }), layar: new THREE.MeshBasicMaterial({ map: tex.layar, color: 0xb8b8b8 }), gauge: new THREE.MeshBasicMaterial({ map: gtex }),
  };
  for (const [k, o] of Object.entries(spec.look || {})) for (const [p, v] of Object.entries(o)) if (p === 'color') M[k].color.setRGB(...v); else M[k][p] = v;
  const [sx, sy, sz, miring] = spec.cockpit.setir, mata = spec.cockpit.mata;
  const sA = serat('alkantara'), sK = serat('kulit'); M.alkantara = std({ map: sA, bumpMap: sA, bumpScale: 1.1, color: 0xffffff, roughness: 1, envMapIntensity: .55 }); M.kulit = std({ map: sK, bumpMap: sK, bumpScale: 1.4, color: 0xf2f2f2, roughness: .52, envMapIntensity: .75 });
  M.spion = new THREE.MeshBasicMaterial({ color: 0x39424c }); M.spionluar = new THREE.MeshBasicMaterial({ color: 0x39424c }); M.layar.color.set(0xc9c9c9);
  const nodes = {}; src.traverse(o => { if (o.isMesh) { const [n, m] = o.name.split('__'); (nodes[n] ||= {})[m] = o; } });
  const grab = (n, skip = []) => { const g = new THREE.Group(); for (const [m, o] of Object.entries(nodes[n])) { if (skip.includes(m)) continue; const c = new THREE.Mesh(o.geometry, M[m] || M.polos); c.position.copy(o.position); c.quaternion.copy(o.quaternion); c.scale.copy(o.scale); c.name = m; c.renderOrder = m === 'kaca' ? 7 : m === 'mika' ? 6 : m === 'stiker' ? 5 : 0; g.add(c); } return g; };
  const off = spec.wheelbase * (.5 - spec.frontWeight), cg = spec.cgH, make = (body, inside) => {
    const car = new THREE.Group(), shell = grab(body); shell.position.set(0, -cg, off); car.add(shell);
    const wheels = [0, 1, 2, 3].map(i => { const f = i < 2, piv = new THREE.Group(), side = new THREE.Group(), spin = new THREE.Group(); side.scale.x = i % 2 ? -1 : 1; spin.add(grab((f ? 'roda_depan' : 'roda_belakang') + (inside ? '' : '_jauh'))); const cal = grab(f ? 'kaliper_depan' : 'kaliper_belakang'); if (!f) cal.rotation.x = Math.PI; side.add(spin, cal); piv.add(side); piv.position.set((i % 2 ? -1 : 1) * (f ? spec.trackF : spec.trackR) / 2, (f ? spec.tyre.rF : spec.tyre.rR) - cg, f ? spec.wheelbase * (1 - spec.frontWeight) : -spec.wheelbase * spec.frontWeight); car.add(piv); return { piv, spin }; });
    let cabin = null, spin = null; if (inside) { cabin = grab('kabin'); cabin.position.copy(shell.position); const col = new THREE.Group(); col.position.set(sx, sy, sz); col.rotation.x = miring; spin = grab('setir'); col.add(spin); cabin.add(col); car.add(cabin); }
    return { car, shell, wheels, cabin, spin };
  };
  const LUAR = new Set(['alkantara', 'kulit']); const main = make('bodi', true), ref = make('bodi_jauh', false);
  const view = inside => { for (const o of main.shell.children) if (o.name === 'kaca' || o.name === 'mika') o.visible = !inside; for (const o of main.cabin.children) if (o.isMesh) o.visible = inside || LUAR.has(o.name); for (const o of main.spin.children) o.visible = inside || LUAR.has(o.name); }; view(false);
  let ringan = () => {}; if (bisa) try { ringan = buatRingan([[main.shell, .004], [main.cabin, .008], ...main.wheels.map(w => [w.piv, .003])]); } catch (e) { console.warn('versi ringan dilewati', e); }
  return { ...main, ref, view, ringan, setEnv: e => { env = e; for (const m of Object.values(M)) if (m?.envMap) m.envMap = e; }, redup: f => { if (Math.abs(f - (M.f ?? 1)) < .01) return; M.f = f; for (const m of Object.values(M)) if (m?.envMap) { m.userData.e ??= m.envMapIntensity; m.envMapIntensity = m.userData.e * f; } }, lampR: M.merah, spion: [M.spion, M.spionluar], cockpit: { spin: main.spin, g: cv.getContext('2d'), tex: gtex, putar: spec.cockpit.putar, jam: JAM[spec.id], eye: new THREE.Vector3(mata[0], mata[1] - cg, mata[2] + off) },
    buang() { ringan.buang?.(); const T = new Set(); src.traverse(o => o.geometry?.dispose()); for (const m of Object.values(M)) { if (!m.isMaterial) continue; for (const k in m) if (m[k]?.isTexture && m[k] !== env && !m[k].isRenderTargetTexture) T.add(m[k]); m.dispose(); } T.forEach(t => t.dispose()); } };
}

// Jam digambar per mobil: js/jam/<id>.js. latar(g) sekali, hidup(g, data) tiap ~15x per detik.
export function drawGauge(ck, d) {
  const J = ck.jam; if (!ck.latar) { ck.latar = document.createElement('canvas'); ck.latar.width = 768; ck.latar.height = 288; const g = ck.latar.getContext('2d'); g.textAlign = 'center'; g.textBaseline = 'middle'; J.latar(g); }
  ck.g.drawImage(ck.latar, 0, 0); ck.g.save(); ck.g.textAlign = 'center'; ck.g.textBaseline = 'middle'; J.hidup(ck.g, d); ck.g.restore(); ck.tex.needsUpdate = true;
}
