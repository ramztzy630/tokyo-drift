// Gambar -> KTX2 (Basis Universal) supaya dibaca GPU langsung dalam bentuk terkompresi (ASTC di Mali): node alat/kemas_ktx2.mjs <folder fasad>|zona <nama...>|papan <png>
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; const rq = createRequire(import.meta.url), sharp = rq('sharp');
const dir = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../node_modules/ktx2-encoder'), BASIS = (await import(dir + '/dist/basis/basis_encoder.js')).default, M = await BASIS({ wasmBinary: fs.readFileSync(dir + '/dist/basis/basis_encoder.wasm') }); M.initializeBasis();
export async function ktx2(slices, W, H, out, { uastc = false, srgb = true, q = 200, rdo = 0, array = slices.length > 1, cepat = false } = {}) {
  const t = Date.now(), e = new M.BasisEncoder(); e.setTexType(array ? 1 : 0); e.setDebug(false); e.setComputeStats?.(false); e.setCreateKTX2File(true); e.setUASTC(uastc); e.setMipGen(true); e.setPerceptual(srgb); (e.setKTX2AndBasisSRGBTransferFunc || e.setKTX2SRGBTransferFunc).call(e, srgb); e.setMipSRGB?.(srgb);
  if (uastc) { e.setKTX2UASTCSupercompression(true); e.setPackUASTCFlags(cepat ? 0 : 1); if (rdo) { e.setRDOUASTC(true); e.setRDOUASTCQualityScalar(rdo); } } else { e.setQualityLevel(q); (e.setETC1SCompressionLevel || e.setCompressionLevel).call(e, 2); }
  slices.forEach((d, i) => { if (!e.setSliceSourceImage(i, new Uint8Array(d), W, H, 0)) throw new Error('slice ' + i); });
  const o = new Uint8Array(W * H * slices.length * 2 + 65536), n = e.encode(o); e.delete(); if (!n) throw new Error('gagal ' + out); fs.writeFileSync(out, o.slice(0, n)); console.log(path.basename(out), W + 'x' + H, 'x' + slices.length, (n / 1024 | 0) + ' KB', ((Date.now() - t) / 1000).toFixed(1) + ' s');
}
const rgba = (f, W, H, balik) => { let s = sharp(f).resize(W, H, { kernel: 'lanczos3', fit: 'fill' }); if (balik) s = s.flip(); return s.ensureAlpha().raw().toBuffer(); };
const [mode, ...a] = process.argv.slice(2), O = process.env.KELUAR || 'model/';
if (mode === 'zona') for (const z of a) {
  { const L = await sharp(`model/${z}-cahaya.webp`).resize(512, 512).removeAlpha().raw().toBuffer(), M = await sharp(`model/${z}-senja.webp`).resize(512, 512).removeAlpha().raw().toBuffer(), o = Buffer.alloc(512 * 1024 * 3); L.copy(o); for (let i = 0; i < 512 * 512; i++) { o[(512 * 512 + i) * 3] = M[i * 3 + 1]; o[(512 * 512 + i) * 3 + 1] = M[i * 3 + 2]; } await sharp(o, { raw: { width: 512, height: 1024, channels: 3 } }).webp({ quality: 90 }).toFile(`${O}${z}-kecil.webp`); } if (!process.env.LEWATI) await ktx2([await rgba(`model/${z}-cahaya.webp`, 2048, 2048)], 2048, 2048, `${O}${z}-cahaya.ktx2`, { srgb: false, q: 230 }); await ktx2([await rgba(`model/${z}-senja.webp`, 2048, 2048)], 2048, 2048, `${O}${z}-senja.ktx2`, { srgb: false, uastc: true, rdo: process.env.CEPAT ? 0 : 1.5, cepat: !!process.env.CEPAT }); }
else if (mode === 'rambu') await ktx2([await sharp(a[0]).ensureAlpha().raw().toBuffer()], 1024, 1024, O + 'rambu.ktx2', { q: 240 });
else if (mode === 'papan') await ktx2([await sharp(a[0]).extract({ left: 0, top: 0, width: 2048, height: 2048 }).ensureAlpha().raw().toBuffer()], 2048, 2048, O + 'papan.ktx2', { q: 230 });
else if (mode) for (const [j, n, W, H, nm] of [['u', 18, 512, 512, 'fasad'], ['s', 16, 1024, 512, 'toko']]) {
  const L = async (m, w = W) => Promise.all(Array.from({ length: n }, (_, k) => rgba(`${mode}/${j}${String(k).padStart(2, '0')}_${m}.png`, w, H, true)));
  if (a[0] && a[0] !== nm) continue; const d = await L('dasar'), t = await L('topeng'); d.forEach((b, k) => { for (let i = 0; i < b.length; i += 4) b[i + 3] = t[k][i]; });
  await ktx2(d, W, H, `${O}${nm}-dasar.ktx2`, { q: 210 }); await ktx2(await L('glow'), W, H, `${O}${nm}-nyala.ktx2`, { q: 210 }); await ktx2(await L('relief', 512), 512, H, `${O}${nm}-relief.ktx2`, { srgb: false, uastc: true, rdo: 2 });
}
