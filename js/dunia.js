// Satu dunia tersambung: Shibuya, Ginza, Odaiba, arena teluk, dan jalan penghubungnya. Semua dimuat di awal, jadi tidak ada loading saat menyetir;
// yang digambar hanya tempat di sekitar kamera (di terowongan, kota tidak digambar sama sekali).
import * as THREE from '../vendor/three.module.js'; import { bangunKota, muatFasad, buatLangit, texAspal, WAKTU, KABUT, LANGIT } from './kota.js'; import { bangunTol } from './tol.js'; import { buildWorld } from './world.js'; import { langitHdr } from './aset.js'; import { rapikan } from './medan.js';
const cl = (v, a, b) => v < a ? a : v > b ? b : v, halus = (a, b, v) => { v = cl((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); }, jarak = (b, x, z) => Math.hypot(Math.max(b[0] - x, 0, x - b[2]), Math.max(b[1] - z, 0, z - b[3]));
export const NAMA = { shibuya: 'Shibuya', ginza: 'Ginza', odaiba: 'Odaiba', arena: 'Arena teluk', roppongi: 'Terowongan Roppongi', pelangi: 'Rainbow Bridge', wangan: 'Tol Wangan' };
export class Dunia {
  static async muat(scene, kabar) { const D = new Dunia(); await D.bangun(scene, kabar); return D; }
  async bangun(scene, kabar) {
    this.scene = scene; const J = await (await fetch(new URL('../model/dunia.json', import.meta.url))).json(); this.tata = J; const T = await muatFasad(), aspal = texAspal();
    this.tol = await bangunTol(aspal, T.n); scene.add(this.tol.akar); const [a, b] = await Promise.all([langitHdr('senja'), langitHdr('malam')]); this.env = { senja: a, malam: b };
    this.zona = await Promise.all(['shibuya', 'ginza', 'odaiba'].filter(z => J.zona[z] && J.ada.includes(z)).map(z => bangunKota(z, J.zona[z].geser))); kabar?.('Menyambung jalan'); this.tol.sambung(this.zona); for (const z of this.zona) z.bukaGerbang((x, y) => { const c = this.tol.cari(x, y, this.kr2 ||= {}); return c && c.dl < 2 && Math.abs(c.lat) < c.w; });
    const ga = J.zona.arena.geser, ar = new THREE.Group(); ar.position.set(ga[0], 0, ga[1]); this.arena = buildWorld(ar, null, T, true); Object.assign(this.arena, { akar: ar, geser: ga, batas: [ga[0] - 122, ga[1] - 80, ga[0] + 122, ga[1] + 80] }); for (const z of this.zona) scene.add(z.akar); scene.add(ar);
    this.langit = buatLangit(T.n); scene.add(this.langit); this.hemi = new THREE.HemisphereLight(0xffffff, 0x3a3230, 2.1); this.sun = new THREE.DirectionalLight(0xffe2c0, 1.2); scene.add(this.hemi, this.sun, this.sun.target);
    this.fr = new THREE.Frustum(); this.pv = new THREE.Matrix4(); this.basah = true; this.hm = false; this.o = { r: 0, g: 0, b: 0, s: 1, l: 1 }; this.gelap = 0; this.di = { nama: 'shibuya', zona: null, tol: null, dalam: 0 }; this.cH = new THREE.Color(); this.tr = 0; this.S = new THREE.Vector3(); this.kr = {}; this.redup = 1;
    // tiang & kotak dunia, disaring yang dekat saja untuk fisika
    this.semuaTiang = [...this.zona.flatMap(z => z.posts), ...this.arena.colliders.posts.map(p => ({ x: p.x + ga[0], z: p.z + ga[1], r: p.r }))]; this.semuaKotak = this.arena.colliders.boxes.map(b => ({ ...b, x: b.x + ga[0], z: b.z + ga[1] })); this.colliders = { boxes: [], posts: [], sdf: (x, z) => this.sdf(x, z) }; this.saring = 0;
    this.versi = 0; this.buatJalur();
  }
  zonaDi(x, z) { for (const q of this.zona) if (q.kena(x, z)) return q; return null; }
  diArena(x, z) { const b = this.arena.batas; return x > b[0] && x < b[2] && z > b[1] && z < b[3]; }
  sdf(x, z) { if (this.diArena(x, z)) { const b = this.arena.batas; return Math.max(Math.min(x - b[0], b[2] - x, z - b[1], b[3] - z), this.tol.sdf(x, z)); } const q = this.zonaDi(x, z); return Math.max(q ? q.sdf(x, z) : -8, this.tol.sdf(x, z)); }
  tinggi(x, z, o) { const q = this.zonaDi(x, z); const t = this.tol.tinggi(x, z, o); if (t) { if (q && o.h < .02 && o.h > -.02 && Math.abs(t.lat) > t.w - .4) q.tinggi(x, z, o); return; } if (q) return q.tinggi(x, z, o); o.h = 0; o.nx = o.nz = 0; o.ny = 1; }
  /** gesekan permukaan: aspal 1, trotoar & marka sedikit lebih licin */
  gesek(x, z) { const q = this.zonaDi(x, z); return q && q.jalan(x, z) < -.2 ? .9 : 1; }
  /** kasar jalan: gelombang halus aspal + sambungan dek jembatan, beberapa milimeter, dirasakan pegas */
  kasar(x, z) { let h = Math.sin(x * 1.13 + z * .47) * .0016 + Math.sin(z * 1.71 - x * .83) * .0014 + Math.sin((x + z) * 4.3) * .0006; const c = this.tol.cari(x, z, this.kr); if (c && c.y > 3 && Math.abs(c.lat) < c.w) { const s = Math.abs((c.s % 24) - 12); if (s < .35) h -= .010 * (1 - s / .35); } return h; }
  cahaya(x, z, o) { const q = this.zonaDi(x, z), t = this.tol.cari(x, z, this.kr); if (t && t.dl < .5 && Math.abs(t.lat) < t.w + 1 && !(q && t.s < 12)) { const d = this.tol.atap(t), g = halus(0, 25, d), p = .62 + .38 * Math.cos(t.s / 12 * 6.2832), w = t.t.id === 'roppongi'; o.r = g * p * (w ? 2.3 : 1.7) + (1 - g) * .5; o.g = g * p * (w ? 1.25 : 1.9) + (1 - g) * .46; o.b = g * p * (w ? .5 : 2.05) + (1 - g) * .44; o.s = 1 - g; o.l = 1 - g; return; }
    if (q) return q.cahaya(x, z, o); o.r = o.g = o.b = .55; o.s = o.l = 1; }
  terang(x, z) { this.cahaya(x, z, this.o); return this.o.s; }
  // ---------- jalur lalu lintas gabungan ----------
  buatJalur() {
    const L = []; for (const z of this.zona) { const J = z.H.jalur; z.jl0 = L.length; if (!J) continue; J.l.forEach(([s, n, v, nx, sp, fs], i) => { const p = new Float32Array(n * 3); for (let k = 0; k < n; k++) { p[k * 3] = J.t[(s + k) * 2] / 100 + z.geser[0]; p[k * 3 + 2] = J.t[(s + k) * 2 + 1] / 100 + z.geser[1]; } rapikan(p, n, (x, y) => z.kena(x, y) ? z.sdf(x, y) : 9); L.push({ id: z.zona + i, p, n, v, next: nx.map(a => a + z.jl0), simpang: sp < 0 ? null : z.zona + sp, fase: fs, zona: z.zona }); }); }
    const cari = (zn, pintu, k) => { const z = this.zona.find(q => q.zona === zn); return z?.H.jalur ? (z.H.jalur[k]?.[pintu] || []).map(i => i + z.jl0) : []; };
    for (const t of this.tol.T) { const P = t.P, buat = (arah, lat, v) => { const a = cari(...(arah > 0 ? t.dari : t.ke), 'keluar'), b = cari(...(arah > 0 ? t.ke : t.dari), 'masuk'), N = t.n, p = new Float32Array(N * 3), id = L.length, sisi = (k) => { const i = arah > 0 ? k : N - 1 - k, j = Math.min(N - 2, i), dx = P[j * 4 + 4] - P[j * 4], dz = P[j * 4 + 6] - P[j * 4 + 2], l = Math.hypot(dx, dz); return [P[i * 4], P[i * 4 + 1], P[i * 4 + 2], dz / l * arah, -dx / l * arah]; };
        const ujung = (idx, akhir) => { let best = null, bd = 1e9; const [x, , z, nx, nz] = sisi(akhir ? N - 1 : 0); for (const i of idx) { const q = L[i], k = akhir ? 0 : (q.n - 1) * 3, l = (q.p[k] - x) * nx + (q.p[k + 2] - z) * nz; if (Math.abs(l - lat) < bd) { bd = Math.abs(l - lat); best = [i, l]; } } return best; }, A = ujung(a, false), B = ujung(b, true);
        for (let k = 0; k < N; k++) { const [x, y, z, nx, nz] = sisi(k), s = k * t.ds, l = lat + (A ? (A[1] - lat) * (1 - halus(0, 40, s)) : 0) + (B ? (B[1] - lat) * (1 - halus(0, 40, t.L - s)) : 0); p[k * 3] = x + nx * l; p[k * 3 + 1] = y; p[k * 3 + 2] = z + nz * l; } L.push({ id: t.id + arah + lat, p, n: N, v, next: B ? [B[0]] : [], simpang: null, fase: 0, zona: t.id }); if (A) L[A[0]].next.push(id); return [id, a, b, lat, arah]; };
      const v = { roppongi: 15.5, pelangi: 20, wangan: 22, arena: 9 }[t.id] || 16, J = t.id === 'arena' ? [buat(1, 2.15, v), buat(-1, 2.15, v)] : [buat(1, 2.0, v), buat(1, 5.85, v * .88), buat(-1, 2.0, v), buat(-1, 5.85, v * .88)];
      // lajur pintu yang belum punya sambungan menuju lajur tol terdekat
      for (const [id, a, b, , arah] of J) { for (const i of a) if (!L[i].next.length) L[i].next.push(id); if (!L[id].next.length && b.length) L[id].next.push(b[0]); }
      if (t.id === 'arena') { const p = L[J[0][0]], q = L[J[1][0]], n = 9, u = new Float32Array(n * 3), e = (p.n - 1) * 3; for (let k = 0; k < n; k++) { const f = k / (n - 1), x0 = p.p[e], z0 = p.p[e + 2], x1 = q.p[0], z1 = q.p[2], dx = p.p[e] - p.p[e - 3], dz = p.p[e + 2] - p.p[e - 1], l = Math.hypot(dx, dz) || 1, h = Math.sin(f * Math.PI) * 5, c = (1 - Math.cos(f * Math.PI)) / 2; u[k * 3] = x0 + (x1 - x0) * c + dx / l * h; u[k * 3 + 2] = z0 + (z1 - z0) * c + dz / l * h; } p.next.push(L.length); L.push({ id: 'putar', p: u, n, v: 4, next: [J[1][0]], simpang: null, fase: 0, zona: 'arena' }); } }
    this.jalur = { versi: ++this.versi, L };
  }
  /** titik jalan terdekat dan arahnya, untuk tombol Ulang */
  jalanTerdekat(x, z, yaw) { let b = null, bd = 1e12; const hx = Math.sin(yaw), hz = Math.cos(yaw); for (const l of this.jalur.L) for (let i = 0; i < l.n - 1; i++) { const a = i * 3, dx = l.p[a + 3] - l.p[a], dz = l.p[a + 5] - l.p[a + 2], n = Math.hypot(dx, dz) || 1, d = (l.p[a] - x) ** 2 + (l.p[a + 2] - z) ** 2 - (dx * hx + dz * hz) / n * 60; if (d < bd && !l.simpang) { bd = d; b = { x: l.p[a], z: l.p[a + 2], yaw: Math.atan2(dx, dz) }; } } return b; }
  mulai(n) { if (n === 'arena') { const s = this.arena.start; return { x: s.x + this.arena.geser[0], z: s.z + this.arena.geser[1], yaw: s.yaw }; } return (this.zona.find(z => z.zona === n) || this.zona[0]).start; }
  waktu() { const e = this.env[WAKTU.nama] || this.env.malam; LANGIT.value = e.kubus; this.scene.environment = e.env; for (const z of this.zona) z.waktu(); this.arena.waktu(); this.hemi.groundColor.set(WAKTU.senja.value ? 0x5a3a34 : 0x3a3230); this.scene.background = KABUT.warna.clone(); return e.env; }
  setWet(w) { this.basah = w; for (const z of this.zona) z.setWet(w); this.arena.setWet(w); this.tol.setWet(w); }
  hemat(v, polos) { this.hm = v; for (const z of this.zona) z.hemat(v, polos); }
  coneStep(car, dt) { if (!this.arena.akar.visible) return 0; const p = car.pos, g = this.arena.geser; this.palsu ||= { pos: [0, 0, 0] }; const c = this.palsu; c.pos[0] = p[0] - g[0]; c.pos[1] = p[1]; c.pos[2] = p[2] - g[1]; c.vel = car.vel; c.R = car.R; c.speed = car.speed; return this.arena.coneStep(c, dt); }
  coneReset() { this.arena.coneReset(); }
  ruang(x, z) { if (this.di.dalam > 4) return 1; const q = this.zonaDi(x, z); return q ? q.ruang(x, z) : 0; }
  get mirror() { return this.kotaAktif?.mirror || null; }
  update(cam, dt, wet, mobil) {
    const p = cam.position, x = mobil ? mobil[0] : p.x, z = mobil ? mobil[2] : p.z, D = this.di; cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const t = this.tol.cari(x, z, this.kr), q = this.zonaDi(x, z), ar = this.diArena(x, z), diTol = t && t.dl < 1 && Math.abs(t.lat) < t.w + 2 && !ar && !(q && t.s < 14 && t.y < .1), lubang = diTol ? this.tol.atap(t) : -1; D.zona = q && !diTol ? q : null; D.tol = diTol ? t.t.id : null; D.dalam = lubang; D.nama = diTol ? t.t.id === 'arena' ? 'arena' : t.t.id : ar ? 'arena' : q ? q.zona : D.nama;
    const dalam = lubang > 150, tinggiJ = diTol && lubang < 0, jauh = tinggiJ ? 560 : diTol ? 170 : ar ? 260 : 60; this.gelap += ((lubang > 0 ? halus(0, 30, lubang) : 0) - this.gelap) * (dt ? 1 - Math.exp(-dt * 5) : 1);
    // arah matahari tiap zona sedikit berbeda (bayangannya dipanggang); pindahnya pelan di jalan penghubung
    let zS = D.zona; if (!zS) { let bd = 1e9; for (const k of this.zona) { const d = jarak(k.batas, x, z); if (d < bd) { bd = d; zS = k; } } } this.S.set(...zS.matahari); WAKTU.S.value.lerp(this.S, dt ? 1 - Math.exp(-dt * .8) : 1).normalize();
    KABUT.fd.value += ((D.zona && !ar ? D.zona.kabut : .0019) - KABUT.fd.value) * (dt ? 1 - Math.exp(-dt * .9) : 1);
    this.langit.visible = !dalam; this.tol.darat.visible = this.tol.laut.visible = !dalam; // digambar setelah gedung, jadi yang tertutup gedung tidak makan biaya; dari terowongan pun terlihat lewat mulutnya this.kotaAktif = null;
    for (const k of this.zona) { const d = jarak(k.batas, p.x, p.z), v = !dalam && d < jauh; k.akar.visible = v; if (v) { const w = wet && k === D.zona && Math.abs(p.y) < 12; k.update(cam, this.fr, dt, w); if (w) this.kotaAktif = k; } } const a = this.arena, da = jarak(a.batas, p.x, p.z); a.akar.visible = !dalam && da < 420; a.mirror.visible = wet && ar;
    this.tol.update(cam, this.fr, dt, dalam ? 330 : tinggiJ ? 620 : diTol ? 420 : 170);
    // cahaya untuk mobil pemain: satu lampu langit + satu matahari, warnanya mengikuti tempat
    const o = this.o; this.cahaya(x, z, o); const sj = WAKTU.senja.value, e = dt ? 1 - Math.exp(-dt * (lubang > 0 ? 22 : 7)) : 1, c = this.cH; c.setRGB(o.r + .16, o.g + .16, o.b + .19); if (sj) { const l = o.l; c.multiplyScalar(1 - .65 * l); c.r += .42 * l; c.g += .40 * l; c.b += .58 * l; } this.hemi.color.lerp(c, e);
    if (sj) { this.tr += (o.s - this.tr) * (dt ? 1 - Math.exp(-dt * 16) : 1); this.sun.color.setRGB(1, .55, .27); this.sun.intensity = (1.0 + this.tr * 7) * (1 - this.gelap * .8); this.sun.position.copy(WAKTU.S.value).multiplyScalar(60); } else { this.sun.color.copy(this.hemi.color); this.sun.intensity = 1.5; this.sun.position.set(-20, 60, 25); } this.redup = 1 - .72 * this.gelap;
    if ((this.saring -= dt) <= 0 || dt === 0) { this.saring = .15; const B = this.colliders; B.posts.length = 0; for (const s of this.semuaTiang) if (Math.abs(s.x - x) < 26 && Math.abs(s.z - z) < 26) B.posts.push(s); B.boxes = da < 200 ? this.semuaKotak : KOSONG; }
  }
  hangat() { for (const z of this.zona) { z.akar.visible = true; z.hangat(); } this.arena.akar.visible = this.arena.mirror.visible = this.langit.visible = true; this.tol.hangat(); }
}
const KOSONG = [];
