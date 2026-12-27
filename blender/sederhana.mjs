// Menyederhanakan mesh (tepi panel dikunci supaya tidak retak). Masuk/keluar: berkas biner sementara.
import { readFileSync, writeFileSync } from 'fs'; import { MeshoptSimplifier as S } from 'meshoptimizer'; await S.ready;
const [, , dir] = process.argv, J = JSON.parse(readFileSync(dir + '/masuk.json')); let tot = [0, 0];
for (const p of J) { const rd = n => readFileSync(`${dir}/${p.id}.${n}`), f = b => new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), pos = f(rd('v')), at = f(rd('a')), ib = rd('f'), idx = new Uint32Array(ib.buffer.slice(ib.byteOffset, ib.byteOffset + ib.length));
  const W = [.012, .012, .012, .02, .02], [r, err] = p.err > 0 ? S.simplifyWithAttributes(idx, pos, 3, at, 5, W, null, 0, p.err, p.kunci ? ['LockBorder', 'ErrorAbsolute'] : ['ErrorAbsolute']) : [idx, 0]; writeFileSync(`${dir}/${p.id}.o`, Buffer.from(r.buffer, r.byteOffset, r.byteLength)); tot[0] += idx.length / 3; tot[1] += r.length / 3; }
console.log('sederhana', tot[0], '->', tot[1]);
