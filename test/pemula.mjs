// Pengemudi pemula: injak gas penuh, setir dibanting, telat membalas setir. Berapa kali mobil berputar balik?
import { Car } from '../js/physics.js'; import { GT3RS, CARS, SETUPS, GRIPS } from '../js/cars.js'; import { run, deg } from './sim.mjs';
let seed = 3; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function coba(g, spin, wet, n = 40, S = GT3RS) {
  let putar = 0, drift = 0, sudut = 0; seed = 3;
  for (let i = 0; i < n; i++) {
    const c = new Car(S, SETUPS.drift, { sample(x, z, o) { o.h = 0; o.nx = 0; o.ny = 1; o.nz = 0; o.mu = wet ? GRIPS[g].wet : 1; } }); c.configure(S, SETUPS.drift, GRIPS[g]); Object.assign(c.assist, { esc: false, tc: false, spin }); const v = 11 + rnd() * 10, d = rnd() < .5 ? -1 : 1, st = .55 + rnd() * .45, hb = rnd() < .6, gas = .7 + rnd() * .3, lat = .35 + rnd() * .5; c.reset(0, 0, 0, v); c.gear = 2; c.we = c.rpmAt(2, v) / 9.549;
    let mx = 0, t0 = 0, sl = null; run(c, 5, t => { if (sl === null && Math.abs(c.beta) > .25) sl = t; const balas = sl !== null && t > sl + lat; return { steer: balas ? -d * .35 * Math.sign(-c.beta * d) : d * st, throttle: t < .4 && hb ? .3 : gas, hand: hb && t > .2 && t < .6 ? 1 : 0 }; }, (t, c) => { const b = c.vz < -.5 ? 180 : Math.abs(deg(c.beta)); if (c.speed > 2) mx = Math.max(mx, b); if (b > 12 && b < 75) t0 += 1 / 480; });
    putar += mx > 95; drift += t0; sudut += Math.min(mx, 180);
  }
  return { putar: putar / n * 100, drift: drift / n, sudut: sudut / n };
}
let bad = 0; const H = {}; for (const wet of [1, 0]) for (const [g, s] of [['licin', 0], ['licin', 1], ['sedang', 0], ['sedang', 1], ['lengket', 1]]) { const r = H[g + s + wet] = coba(g, s, wet); console.log('info ', (wet ? 'basah ' : 'kering'), g.padEnd(8), s ? 'penahan putar' : 'tanpa bantuan', ` berputar ${r.putar.toFixed(0)}%, lama drift ${r.drift.toFixed(1)} dtk, sudut puncak ${r.sudut.toFixed(0)}°`); }
const say = (ok, n) => { bad += !ok; console.log(ok ? 'OK   ' : 'GAGAL', n); };
say(H.sedang11.putar <= 10 && H.sedang10.putar <= 10, 'setelan bawaan baru jarang berputar di tangan pemula'); say(H.sedang11.drift > 1.2 && H.sedang10.drift > 1 && H.sedang11.sudut > 32, 'setelan bawaan baru tetap bisa drift'); say(H.lengket11.putar <= 5, 'lengket: hampir tidak pernah berputar'); for (const S of Object.values(CARS).slice(1)) for (const wet of [1, 0]) { const r = coba('sedang', 1, wet, 30, S); say(r.putar <= 10 && r.drift > .8 && r.sudut > 25, `${S.nama} ${wet ? 'basah' : 'kering'}: berputar ${r.putar.toFixed(0)}%, drift ${r.drift.toFixed(1)} dtk, sudut ${r.sudut.toFixed(0)}`); }
process.exitCode = bad ? 1 : 0;
