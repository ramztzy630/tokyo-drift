// Versi menengah mobil pemain untuk kamera kejar: titiknya sama, hanya daftar segitiganya yang lebih pendek.
// Dihitung saat memuat (berkas model tidak bertambah). Selisih bentuk maksimal beberapa milimeter, di bawah satu piksel dari 5 meter.
import * as THREE from '../vendor/three.module.js'; import { MeshoptSimplifier as S } from '../vendor/meshopt_simplifier.js';
const UTUH = new Set(['stiker', 'gauge', 'layar', 'spion', 'spionluar']), HALUS = new Set(['cat', 'piano', 'kaca', 'mika', 'drl', 'merah', 'cahaya']) /* pantulannya kelihatan: arah permukaan dijaga ketat */, ada = new Map(); // geometri penuh -> ringan (roda kiri & kanan berbagi)
export async function siapRingan() { try { await S.ready; return true; } catch { return false; } }
function ringkas(m, galat) {
  const g = m.geometry; if (ada.has(g)) return ada.get(g); const p = g.attributes.position, n = g.attributes.normal, c = g.attributes.color, N = p.count, sk = m.scale, P = new Float32Array(N * 3), A = new Float32Array(N * 4);
  for (let i = 0; i < N; i++) { P[i * 3] = p.getX(i) * sk.x; P[i * 3 + 1] = p.getY(i) * sk.y; P[i * 3 + 2] = p.getZ(i) * sk.z; if (n) { A[i * 4] = n.getX(i); A[i * 4 + 1] = n.getY(i); A[i * 4 + 2] = n.getZ(i); } if (c) A[i * 4 + 3] = c.getX(i); }
  const h = HALUS.has(m.name), w = h ? .06 : m.name === 'karbon' ? .02 : .008, I = new Uint32Array(g.index.array), [r] = S.simplifyWithAttributes(I, P, 3, A, 4, [w, w, w, w], null, 0, h ? galat * .45 : galat, h ? ['ErrorAbsolute'] : ['ErrorAbsolute', 'Prune']);
  const q = new THREE.BufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(new THREE.BufferAttribute(N < 65536 ? new Uint16Array(r) : r, 1)); q.boundingSphere = g.boundingSphere; q.boundingBox = g.boundingBox; ada.set(g, q); return q;
}
/** kembalikan fungsi(v): v=true memakai geometri ringan. bagian = [[grup, galat meter], ...] */
export function buatRingan(bagian) {
  const L = []; ada.clear(); for (const [g, galat] of bagian) g.traverse(o => { if (o.isMesh && o.geometry.index && !UTUH.has(o.name) && o.geometry.index.count > 1200) L.push([o, o.geometry, ringkas(o, galat)]); }); ada.clear();
  let kini = false; const f = v => { if (v === kini) return; kini = v; for (const [o, a, b] of L) o.geometry = v ? b : a; }; f.buang = () => { for (const [, , b] of L) b.dispose(); }; f.hitung = () => L.reduce((s, [, a, b]) => [s[0] + a.index.count / 3, s[1] + b.index.count / 3], [0, 0]); return f;
}
