// Fase 0: ukur kemampuan HP dengan beban yang meniru anggaran game.
import * as THREE from '../vendor/three.module.js';
export const STAGES = [
  { n: 'Arena ini, resolusi 50%', s: .5, k: 0 }, { n: 'Anggaran Tokyo, 50%', s: .5, k: 1 }, { n: 'Anggaran Tokyo, 65%', s: .65, k: 1 },
  { n: 'Anggaran Tokyo, 80%', s: .8, k: 1 }, { n: 'Anggaran Tokyo, 100%', s: 1, k: 1 }, { n: 'Anggaran x2, 50%', s: .5, k: 2 },
];
export function buildLoad(env) {
  const root = new THREE.Group(), sets = [new THREE.Group(), new THREE.Group()], texs = Array.from({ length: 12 }, (_, k) => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.fillStyle = `hsl(${k * 31},14%,20%)`; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 420; i++) { g.fillStyle = `hsl(${30 + Math.random() * 190},${30 + Math.random() * 40}%,${30 + Math.random() * 50}%)`; g.fillRect(Math.random() * 512, Math.random() * 512, 6 + Math.random() * 22, 6 + Math.random() * 14); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; });
  sets.forEach((s, q) => { for (let i = 0; i < 84; i++) { const g = new THREE.BoxGeometry(9, 14 + (i * 7) % 26, 9, 13, 13, 13), m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: texs[i % 12] })), a = (i + q * .5) / 84 * 6.283 * 3, r = 34 + (i % 3) * 19 + q * 8; m.position.set(Math.cos(a) * r, g.parameters.height / 2, Math.sin(a) * r); m.frustumCulled = false; s.add(m); }
    for (let i = 0; i < 10; i++) { const m = new THREE.Mesh(new THREE.TorusKnotGeometry(1.1, .38, 96, 18), new THREE.MeshStandardMaterial({ color: 0x8ba3b7, metalness: .5, roughness: .25, envMap: env, map: texs[i] })); m.position.set(Math.cos(i * .63 + q) * (9 + q * 5), 1.6, Math.sin(i * .63 + q) * (9 + q * 5)); m.frustumCulled = false; s.add(m); } root.add(s); });
  return { root, set: k => { sets[0].visible = k > 0; sets[1].visible = k > 1; }, dispose() { root.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); texs.forEach(t => t.dispose()); } };
}
export const stats = a => { const s = [...a].sort((x, y) => x - y), q = p => s[Math.min(s.length - 1, Math.floor(s.length * p))] || 0; return { fps: 1000 / (a.reduce((x, y) => x + y, 0) / a.length), low: 1000 / q(.95) }; };
