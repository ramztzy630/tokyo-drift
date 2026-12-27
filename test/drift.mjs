// Tiap teknik harus benar-benar memicu slide, dan slide harus bisa ditahan lalu ditutup.
import { mk, run, DT, deg } from './sim.mjs';
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
let bad = 0; const say = (ok, n, x) => { bad += !ok; console.log(ok ? 'OK   ' : 'GAGAL', n.padEnd(40), x); };
const D = (s = 'drift', as = {}) => mk(s, { esc: false, tc: false, ...as });
// Pengemudi: jaga sudut hanyut target dengan gas dan setir (dir=+1 tikungan kiri)
const hold = (c, dir, tgt, thr0 = 0.55) => { const b = -c.beta * dir, e = tgt - b; return { steer: dir * cl(0.15 + e * 1.6 - (c.w[1] * dir - 0.75) * 0.35, -1, 1), throttle: cl(thr0 + e * 0.9 + (11 - c.speed) * 0.04, 0, 1) }; };
function sustain(c, dir, sec, tgt = 0.55, thr = 0.55) { let mn = 9, mx = -9, vmin = 99; run(c, sec, (t, c) => hold(c, dir, tgt, thr), (t, c) => { if (t > 1.2) { const b = -c.beta * dir; mn = Math.min(mn, b); mx = Math.max(mx, b); vmin = Math.min(vmin, c.speed); } }); return { mn: deg(mn), mx: deg(mx), vmin }; }
const start = (c, v) => { c.reset(0, 0, 0, v); c.gear = 2; c.we = Math.min(c.rpmAt(2, v) / 9.549, 900); };

// Setelan grip di aspal kering memang butuh gas hampir penuh: ban aslinya sangat lengket.
for (const [set, mu, v, thr] of [['drift', 1, 17, 0.55], ['drift', 0.8, 15, 0.5], ['grip', 1, 15, 0.9]]) {
  const c = D(set); c.ground = { sample(x, z, o) { o.h = 0; o.nx = 0; o.ny = 1; o.nz = 0; o.mu = mu; } };
  start(c, v); run(c, 0.55, t => ({ steer: 0.7, hand: t > 0.15 ? 1 : 0 })); const b0 = deg(-c.beta), s = sustain(c, 1, 6, 0.55, thr);
  say(s.mn > 12 && s.mx < 65 && s.vmin > 4, `handbrake + tahan 6 dtk (${set}, ${mu < 1 ? 'basah' : 'kering'})`, `masuk ${b0.toFixed(0)}°, bertahan ${s.mn.toFixed(0)}-${s.mx.toFixed(0)}°, laju min ${(s.vmin * 3.6).toFixed(0)} km/j`);
}
{ const peak = kick => { const c = D('drift'); start(c, 14); run(c, 1.0, () => ({ steer: 0.35, throttle: 0.35 })); let m = 0; run(c, 1.1, t => ({ steer: 0.35, throttle: t < 0.75 ? 0.9 * kick + 0.35 * (1 - kick) : 0.35, clutch: kick && t < 0.28 ? 1 : 0 }), (t, c) => { m = Math.max(m, -deg(c.beta)); }); return m; };
  const a = peak(0), b = peak(1); say(b > a + 8, 'clutch kick', `tanpa ${a.toFixed(0)}°, dengan ${b.toFixed(0)}°`); }
{ const peak = th => { const c = D('drift'); start(c, 12); run(c, 0.8, () => ({ steer: 0.5, throttle: 0.25 })); let m = 0; run(c, 1.3, () => ({ steer: 0.5, throttle: th }), (t, c) => { m = Math.max(m, -deg(c.beta)); }); return m; };
  const a = peak(0.2), b = peak(1); say(b > a + 10, 'power over', `gas 20% ${a.toFixed(0)}°, gas penuh ${b.toFixed(0)}°`); }
{ const yaw = lift => { const c = D('grip'); start(c, 25); c.gear = 3; run(c, 1.6, () => ({ steer: 0.75, throttle: 0.45 })); const y = c.w[1]; run(c, 1.2, () => ({ steer: 0.75, throttle: lift ? 0 : 0.45, brake: lift ? 0.12 : 0 })); return (c.w[1] / y - 1) * 100; };
  const a = yaw(0), b = yaw(1); say(b > a + 15, 'lift-off (hidung masuk tikungan)', `putaran: gas tetap ${a.toFixed(0)}%, gas dilepas +${b.toFixed(0)}%`); }
{ const c = D('drift'); start(c, 17); run(c, 0.55, t => ({ steer: 0.7, hand: t > 0.15 ? 1 : 0 })); sustain(c, 1, 2.5); let flip = null; run(c, 2.5, (t, c) => hold(c, -1, 0.5, 0.6), (t, c) => { if (deg(c.beta) > 15) { flip = t; return false; } }); const s = flip ? sustain(c, -1, 3.5, 0.5) : null;
  say(flip && s.mn > 8 && s.mx < 70, 'transisi kiri ke kanan', flip ? `pindah ${flip.toFixed(1)} dtk, bertahan ${s.mn.toFixed(0)}-${s.mx.toFixed(0)}°` : 'tidak berpindah'); }
{ const c = D('drift'); start(c, 17); run(c, 0.55, t => ({ steer: 0.7, hand: t > 0.15 ? 1 : 0 })); sustain(c, 1, 2.5); run(c, 2, () => ({ throttle: 0.15 })); say(Math.abs(deg(c.beta)) < 4, 'keluar drift saat setir dilepas', `sisa ${Math.abs(deg(c.beta)).toFixed(1)}°`); }
{ const c = mk('grip'); c.reset(0, 0, 0, 25); let m = 0; run(c, 4, t => ({ steer: t < 2 ? 1 : -1, throttle: 1 }), (t, c) => { m = Math.max(m, Math.abs(deg(c.beta))); }); say(m < 14, 'ESC menahan mobil (setir kasar)', `hanyut maks ${m.toFixed(0)}°`); }
{ const c = D('drift'); c.ground = { sample(x, z, o) { o.h = 0; o.nx = 0; o.ny = 1; o.nz = 0; o.mu = 0.8; } }; let m = 0; run(c, 6, () => ({ throttle: 1 }), (t, c) => { m = Math.max(m, Math.abs(deg(c.beta))); }); say(m < 6 && c.kph > 100, 'gas penuh lurus, basah, tanpa bantuan', `${c.kph.toFixed(0)} km/j dlm 6 dtk, melenceng ${m.toFixed(1)}°`); }
{ const c = D('drift'); run(c, 4, () => ({ throttle: 1 })); c.assist.auto = false; run(c, 6, () => ({ brake: 1 })); c.gear = -1; run(c, 3, () => ({ throttle: 0.5 })); say(c.vz < -2 && c.vz > -20, 'mundur', `${(c.vz * 3.6).toFixed(0)} km/j`); }
{ const c = mk('grip'); run(c, 8, () => ({})); const p = Math.hypot(c.pos[0], c.pos[2]); say(p < 0.05 && c.speed < 0.02 && isFinite(c.pos[1]), 'diam total saat parkir', `geser ${(p * 1000).toFixed(1)} mm, laju ${c.speed.toFixed(4)}`); }
{ let ok = true; let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647; const c = D('drift'); let i = {}; run(c, 60, t => { if (rnd() < 0.004) i = { steer: rnd() * 2 - 1, throttle: rnd(), brake: rnd() > 0.7 ? rnd() : 0, hand: rnd() > 0.85 ? 1 : 0, clutch: rnd() > 0.9 ? 1 : 0 }; return i; }, (t, c) => { if (!isFinite(c.speed) || c.speed > 90 || c.R[4] < 0.8) return ok = false; }); say(ok, 'input acak 60 dtk tetap stabil', `laju akhir ${c.kph.toFixed(0)} km/j`); }
process.exitCode = bad ? 1 : 0;
