// Pemuat aset terkompresi: tekstur KTX2/Basis (dibaca GPU langsung sebagai ASTC/ETC2), geometri Draco, langit HDR kecil.
import * as THREE from '../vendor/three.module.js'; import { KTX2Loader } from '../vendor/KTX2Loader.js'; import { DRACOLoader } from '../vendor/DRACOLoader.js'; import { HDRLoader } from '../vendor/HDRLoader.js';
const url = f => new URL('../' + f, import.meta.url).href, ktx = new KTX2Loader().setTranscoderPath(url('vendor/basis/')).setWorkerLimit(3); let R = null;
export const draco = new DRACOLoader().setDecoderPath(url('vendor/draco/')).setWorkerLimit(2);
export const kemajuan = { n: 0, dari: 0, kabar: null }; const hitung = p => { kemajuan.dari++; const f = () => { kemajuan.n++; kemajuan.kabar?.(kemajuan.n / Math.max(1, kemajuan.dari)); }; p.then(f, f); return p; };
export function siapkanAset(renderer) { R = renderer; ktx.detectSupport(renderer); }
/** Tekstur KTX2 dari model/. srgb = false untuk data (cahaya, relief) */
export async function ktx2(f, { srgb = true, aniso = 4, ulang = false } = {}) {
  const t = await hitung(ktx.loadAsync(url('model/' + f + '.ktx2'))); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = ulang ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.anisotropy = aniso; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true; t.onUpdate = () => { t.mipmaps.forEach(m => { m.data = null; }); t.onUpdate = null; }; return t; }
/** Langit HDR 512x256: pantulan bodi mobil (PMREM) dan kubus kecil untuk kaca gedung, aspal basah, air */
export async function langitHdr(n) {
  const t = await hitung(new HDRLoader().loadAsync(url(`model/langit-${n}.hdr`))); t.mapping = THREE.EquirectangularReflectionMapping; if (n === 'malam') { const d = t.image.data, D = THREE.DataUtils; for (let i = 0; i < d.length; i += 4) { const v = [0, 1, 2].map(k => D.fromHalfFloat(d[i + k])), l = v[0] * .3 + v[1] * .55 + v[2] * .15; for (let k = 0; k < 3; k++) d[i + k] = D.toHalfFloat(Math.min(24, v[k] + (l * [.98, .98, 1.12][k] - v[k]) * .5)); } t.needsUpdate = true; } const g = new THREE.PMREMGenerator(R), env = g.fromEquirectangular(t).texture; g.dispose();
  { const d = t.image.data, D = THREE.DataUtils, b = n === 'malam' ? 1.5 : 9; for (let i = 0; i < d.length; i += 4) { const r = D.fromHalfFloat(d[i]), g = D.fromHalfFloat(d[i + 1]), h = D.fromHalfFloat(d[i + 2]), m = Math.max(r, g, h); if (m > b) { const k = b / m, w = b * .25; d[i] = D.toHalfFloat(r * k * .75 + w); d[i + 1] = D.toHalfFloat(g * k * .75 + w); d[i + 2] = D.toHalfFloat(h * k * .75 + w); } } t.needsUpdate = true; } // lampu sangat terang dibatasi: pantulan kaca & air tidak menyilaukan
  const k = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); k.fromEquirectangularTexture(R, t); t.dispose(); return { env, kubus: k.texture };
}
export { hitung };
