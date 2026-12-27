import { mk, run, DT, deg } from './sim.mjs';
const rows = [], add = (n, v, ref, u, tol = 10) => rows.push({ n, v, ref, u, e: (v / ref - 1) * 100, tol });
{ const c = mk(); let d = 0, t100, t200, tq, vq; run(c, 24, () => ({ throttle: 1 }), (t, c) => { d += c.speed * DT; if (!t100 && c.kph >= 100) t100 = t; if (!t200 && c.kph >= 200) t200 = t; if (!tq && d >= 402.3) { tq = t; vq = c.kph; } if (t200 && tq) return false; });
  add('0-100 km/j', t100, 3.2, 's'); add('400 m (1/4 mil)', tq, 10.9, 's'); add('Laju di 1/4 mil', vq, 204, 'km/j'); console.log('info 0-200', t200?.toFixed(2)); }
{ const c = mk(); c.reset(0, 0, 0, 78); run(c, 45, () => ({ throttle: 1 })); add('Top speed', c.kph, 296, 'km/j'); console.log('info gigi', c.gear, 'rpm', c.rpm | 0); }
{ const c = mk(); c.reset(0, 0, 0, 31.29); let d = 0; run(c, 6, () => ({ brake: 1 }), (t, c) => { d += c.speed * DT; if (c.speed < 0.15) return false; }); add('Rem 70-0 mph', d, 40.5, 'm'); }
{ const c = mk('grip', { esc: false }); c.reset(0, 0, 0, 12); let st = 0, best = 0, acc = 0, n = 0, v = 12;
  // skidpad jari-jari 45,7 m: naikkan laju perlahan, jaga radius lewat setir
  run(c, 40, (t, c) => { v = 12 + t * 0.35; const cx = 45.7, dx = c.pos[0] - cx, dz = c.pos[2], r = Math.hypot(dx, dz); const want = v / 45.7; st += ((r - 45.7) * 0.02 + (want - c.w[1]) * 1.2) * DT * 3; st = Math.max(-1, Math.min(1, st)); c._r = r; return { steer: Math.max(-1, Math.min(1, st + (r - 45.7) * 0.08 + (want - c.w[1]) * 0.8)), throttle: Math.max(0, Math.min(1, (v - c.speed) * 0.5 + 0.12)) }; },
    (t, c) => { if (Math.abs(c._r - 45.7) < 1.5) { acc += (c.speed ** 2 / c._r / 9.81 - acc) * DT * 2; if (t > 4) best = Math.max(best, acc); } });
  add('Skidpad', best, 1.16, 'g'); }
{ const s = mk().s, v = 285 / 3.6; add('Downforce 285 km/j', 0.6 * v * v * (s.aero.clF + s.aero.clR) / 9.81, 860, 'kg'); }
let bad = 0; for (const r of rows) { const ok = Math.abs(r.e) <= r.tol; bad += !ok; console.log((ok ? 'OK  ' : 'BEDA'), r.n.padEnd(20), r.v?.toFixed(2).padStart(7), r.u.padEnd(5), 'asli', String(r.ref).padStart(6), (r.e > 0 ? '+' : '') + r.e.toFixed(1) + '%'); }
process.exitCode = bad ? 1 : 0;
