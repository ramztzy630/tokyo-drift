// Pastikan tidak ada tiang/kontainer di atas sirkuit (lebar 12 m + kerb)
import { readFileSync } from 'fs'; import * as THREE from '../vendor/three.module.js';
const src = readFileSync(new URL('../js/world.js', import.meta.url), 'utf8');
const T = eval(src.match(/TRACK = (\[\[.*?\]\]);/)[1]), L = eval(src.match(/LAMPS = (\[\[.*?\]\]);/)[1]), C = eval('[' + src.match(/for \(const \[x, z, r\] of \[(\[-20.*?)\]\) \{ addC/)[1] + ']');
const c = new THREE.CatmullRomCurve3(T.map(([x, z]) => new THREE.Vector3(x, 0, z)), true, 'centripetal').getSpacedPoints(500), d = (x, z) => Math.min(...c.map(p => Math.hypot(p.x - x, p.z - z))); let bad = 0;
for (const [x, z] of L) { const v = d(x, z); if (v < 8) { bad++; console.log('tiang', x, z, 'jarak', v.toFixed(1)); } }
for (const [x, z, r] of C) { let v = 99; for (let t = -6; t <= 6; t += 1) v = Math.min(v, d(x + t * Math.cos(r), z - t * Math.sin(r))); if (v < 9) { bad++; console.log('kontainer', x, z, 'jarak', v.toFixed(1)); } }
console.log(bad ? 'GAGAL' : 'OK    sirkuit bebas halangan'); process.exitCode = bad ? 1 : 0;
