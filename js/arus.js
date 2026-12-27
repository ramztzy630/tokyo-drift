// Lalu lintas AI: logika saja (tanpa gambar), jadi bisa diuji di Node. Graf lajur dari blender/kota/jalur.py.
const cl = (v, a, b) => v < a ? a : v > b ? b : v, putar = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
export const JENIS = { // m massa, a tenaga gas, k pengali laju, w bobot kemunculan
  taksi: { m: 1400, a: 1.7, k: 1.04, w: 5 }, sedan: { m: 1350, a: 1.8, k: 1.06, w: 4 }, hatch: { m: 1050, a: 1.7, k: 1, w: 4 }, suv: { m: 1500, a: 1.6, k: 1, w: 2.5 }, kei: { m: 850, a: 1.5, k: .96, w: 4 }, keitruk: { m: 800, a: 1.4, k: .92, w: 2 }, truk: { m: 3600, a: 1.1, k: .9, w: 1.6 }, bus: { m: 9500, a: .95, k: .86, w: 1.1 } };
const CAT = { umum: [[.78, .78, .76], [.78, .78, .76], [.62, .63, .64], [.36, .37, .39], [.10, .105, .115], [.05, .052, .058], [.05, .052, .058], [.05, .08, .17], [.36, .035, .035], [.10, .16, .28], [.30, .26, .20]], taksi: [[.018, .026, .075], [.018, .026, .075], [.018, .026, .075], [.72, .50, .04], [.03, .20, .10], [.02, .02, .022]], keitruk: [[.78, .78, .76]], truk: [[.78, .78, .76], [.06, .16, .42], [.05, .30, .22]], bus: [[.10, .36, .16], [.55, .10, .08], [.12, .25, .52]] };
const SIKLUS = 27, HIJAU = 10.5, KUNING = 2.2; export const SIKLUS_LAMPU = { siklus: SIKLUS, hijau: HIJAU, kuning: KUNING }; export const faseLampu = (kunci, fase) => { let h = 0; for (let i = 0; i < kunci.length; i++) h = (h * 31 + kunci.charCodeAt(i)) % 997; return h % 27 + fase * SIKLUS / 2; };       // detik; dua fase bergantian, ada jeda merah semua

/** H.jalur satu zona -> daftar lajur dunia. geser [x,z], kunci = nama zona (unik) */
export function jalurZona(H, geser = [0, 0], kunci = '') {
  const J = H.jalur; if (!J) return []; return J.l.map(([o, n, v, next, s, f], i) => { const p = new Float32Array(n * 3); for (let k = 0; k < n; k++) { p[k * 3] = J.t[(o + k) * 2] / 100 + geser[0]; p[k * 3 + 2] = J.t[(o + k) * 2 + 1] / 100 + geser[1]; } return { id: kunci + i, p, n, v, next: [...next], simpang: s < 0 ? null : kunci + s, fase: f }; });
}
let bibit = 7; const acak = () => (bibit = (bibit * 16807) % 2147483647) / 2147483647; export const setBibit = b => { bibit = b; };

export class Arus {
  /** dunia: lihat KONTRAK (jalur, tinggi, sdf); ukuran: {jenis: {l setengah lebar, p setengah panjang, r, zf, zr}} */
  constructor(dunia, ukuran, maks = 24) {
    this.d = dunia; this.U = ukuran; this.maks = maks; this.jumlah = 18; this.t = 0; this.versi = -1; this.L = []; this.mobil = []; this.peristiwa = []; this.dekat = new Int32Array(4096); this.nDekat = 0; this.tDekat = 0; this.nama = Object.keys(JENIS).filter(k => ukuran[k]); this.bobot = this.nama.reduce((s, k) => s + JENIS[k].w, 0); this.g = { h: 0, nx: 0, ny: 1, nz: 0 }; this.awal = true; this.radius = 200;
    for (let i = 0; i < maks; i++) this.mobil.push({ i, aktif: false, jenis: 'sedan', U: ukuran.sedan, J: JENIS.sedan, r: .7, g: .7, b: .7, lj: 0, id: '', lama: -1, dn: -1, s: 0, v: 0, a: 0, izin: false, tolak: false, geser: 0, gs: 0, suasana: 1, x: 0, y: 0, z: 0, yaw: 0, tukik: 0, guling: 0, putaran: 0, belok: 0, rem: false, sein: 0, bebas: 0, vx: 0, vz: 0, wy: 0, ex: 0, ez: 0, ey: 0, diam: 0, hal: 0, bel: 0, tk: 0, jarak: 0, tunggu: 0, h0: 0, h1: 0 });
    this.pool = Array.from({ length: 8 }, () => ({ jenis: '', x: 0, z: 0, kuat: 0, i: 0 })); this.o1 = [0, 0, 0]; this.o2 = [0, 0, 0]; this.pm = { x: 0, z: 0, yaw: 0, vx: 0, vz: 0, hw: 1, hl: 2.3 }; this.hal = [];
  }
  // ---------- graf ----------
  muatGraf() {
    const J = this.d.jalur; this.versi = J.versi; const L = this.L = J.L, peta = this.peta = new Map(); L.forEach((l, i) => { peta.set(l.id, i); if (l.S) { l.konflik = null; return; } const S = l.S = new Float32Array(l.n); for (let k = 1; k < l.n; k++) S[k] = S[k - 1] + Math.hypot(l.p[k * 3] - l.p[k * 3 - 3], l.p[k * 3 + 1] - l.p[k * 3 - 2], l.p[k * 3 + 2] - l.p[k * 3 - 1]); l.len = S[l.n - 1]; l.k = 0;
      const a = Math.atan2(l.p[3] - l.p[0], l.p[5] - l.p[2]), e = (l.n - 1) * 3, b = Math.atan2(l.p[e] - l.p[e - 3], l.p[e + 2] - l.p[e - 1]); l.belok = l.simpang !== null ? putar(b - a) : 0; l.rad = 0; l.cx = l.p[(l.n >> 1) * 3]; l.cz = l.p[(l.n >> 1) * 3 + 2]; for (let k = 0; k < l.n; k++) l.rad = Math.max(l.rad, Math.hypot(l.p[k * 3] - l.cx, l.p[k * 3 + 2] - l.cz)); });
    // lajur di persimpangan yang sama yang saling memotong atau menyatu
    const G = new Map(); L.forEach((l, i) => { l.konflik = []; if (l.simpang !== null) (G.get(l.simpang) || G.set(l.simpang, []).get(l.simpang)).push(i); });
    for (const g of G.values()) for (let a = 0; a < g.length; a++) for (let b = a + 1; b < g.length; b++) { const A = L[g[a]], B = L[g[b]]; if (Math.hypot(A.p[0] - B.p[0], A.p[2] - B.p[2]) < .8) continue; let k = false; for (let i = 0; i < A.n && !k; i++) for (let j = 0; j < B.n; j++) if (Math.hypot(A.p[i * 3] - B.p[j * 3], A.p[i * 3 + 2] - B.p[j * 3 + 2]) < 2.7) { k = true; break; } if (k) { A.konflik.push(g[b]); B.konflik.push(g[a]); } }
    for (const m of this.mobil) if (m.aktif) { const i = peta.get(m.id); if (i === undefined) { m.aktif = false; continue; } m.lj = i; m.lama = -1; m.dn = -1; m.izin = false; this.pilih(m); }
    this.tDekat = 0;
  }
  titik(l, s, o) { const S = l.S, n = l.n; let k = l.k; if (k > n - 2) k = 0; while (k > 0 && S[k] > s) k--; while (k < n - 2 && S[k + 1] < s) k++; l.k = k; const f = (s - S[k]) / (S[k + 1] - S[k] || 1), p = l.p, i = k * 3; o[0] = p[i] + (p[i + 3] - p[i]) * f; o[1] = p[i + 1] + (p[i + 4] - p[i + 1]) * f; o[2] = p[i + 2] + (p[i + 5] - p[i + 2]) * f; return o; }
  /** titik di jalur mobil m, d meter dari pusatnya (boleh ke lajur sebelum/sesudah) */
  dari(m, d, o) { let s = m.s + d, l = this.L[m.lj]; if (s < 0 && m.lama >= 0) { l = this.L[m.lama]; s = l.len + s; } else if (s > l.len && m.dn >= 0) { s -= l.len; l = this.L[m.dn]; } return this.titik(l, s, o); }
  /** 2 hijau, 1 kuning, 0 merah */
  lampu(kunci, fase) { if (kunci === null) return 2; const t = (this.t + faseLampu(kunci, fase)) % SIKLUS; return t < HIJAU ? 2 : t < HIJAU + KUNING ? 1 : 0; }
  pilih(m) { const n = this.L[m.lj].next; if (!n.length) { m.dn = -1; return; } let w = 0; for (const j of n) w += this.bobotBelok(j, m); let r = acak() * w; m.dn = n[n.length - 1]; for (const j of n) if ((r -= this.bobotBelok(j, m)) <= 0) { m.dn = j; break; } }
  bobotBelok(j, m) { const u = this.L[j].next[0]; if (u === undefined || !this.L[u].next.length) return .001;      // jangan ke pintu yang belum tersambung
    const b = Math.abs(this.L[j].belok); return b < .5 ? 3 : m.J.m > 3000 ? .4 : 1; }
  // ---------- muncul & hilang ----------
  daftarDekat(x, z) { let n = 0; const R = this.radius; for (let i = 0; i < this.L.length && n < this.dekat.length; i++) { const l = this.L[i]; if (l.simpang === null && l.len > 12 && l.next.length && Math.hypot(l.cx - x, l.cz - z) < R + l.rad) this.dekat[n++] = i; } this.nDekat = n; }
  terlihat(x, z, cam) { const dx = x - cam.x, dz = z - cam.z, d = Math.hypot(dx, dz); if (dx * cam.fx + dz * cam.fz < d * .42) return false; for (let s = 10; s < d - 6; s += 7) if (this.d.sdf(cam.x + dx * s / d, cam.z + dz * s / d) < -2.5) return false; return true; }
  muncul(m, cam, min) {
    if (!this.nDekat) return false; const li = this.dekat[acak() * this.nDekat | 0], l = this.L[li], s = 5 + acak() * (l.len - 10), o = this.titik(l, s, this.o1), P = this.pm, d = Math.hypot(o[0] - P.x, o[2] - P.z); if (d < min || d > this.radius) return false;
    if (!this.awal && d < 165 && this.terlihat(o[0], o[2], cam)) return false; for (const q of this.mobil) if (q.aktif && q !== m && Math.hypot(q.x - o[0], q.z - o[2]) < 11 + q.U.p) return false;
    let r = acak() * this.bobot, nm = this.nama[0]; for (const k of this.nama) if ((r -= JENIS[k].w) <= 0) { nm = k; break; } if (nm === 'bus') { for (const q of this.mobil) if (q.aktif && q.jenis === 'bus' && q !== m) { nm = 'taksi'; break; } if (l.v < 9.5) nm = 'kei'; }
    // paling banyak 7 jenis sekaligus, supaya draw call terbatas
    { let ada = false, n = 0, lain = null; for (const k of this.nama) for (const q of this.mobil) if (q.aktif && q !== m && q.jenis === k) { n++; lain = k; if (k === nm) ada = true; break; } if (!ada && n >= 7) nm = lain; }
    const c = CAT[nm] || CAT.umum, w = c[acak() * c.length | 0]; Object.assign(m, { aktif: true, jenis: nm, U: this.U[nm], J: JENIS[nm], r: w[0], g: w[1], b: w[2], lj: li, id: l.id, lama: -1, s, v: Math.min(l.v * .75, Math.sqrt(Math.max(0, 4 * (l.len - s - this.U[nm].p - 2)))), a: 0, izin: false, tolak: false, geser: 0, gs: 0, suasana: .9 + acak() * .22, bebas: 0, ex: 0, ez: 0, ey: 0, diam: 0, hal: 0, bel: 0, tk: 0, tunggu: 0, vx: 0, vz: 0, wy: 0, tukik: 0, guling: 0, belok: 0, rem: false, sein: 0 }); this.pilih(m); this.pose(m, 0); return true;
  }
  // ---------- langkah ----------
  /** cam {x,z,fx,fz}; mobil = Car pemain (js/physics.js) atau null. Kembalian: daftar peristiwa {jenis:'klakson'|'tabrak', x, z, kuat, i} (dipakai ulang) */
  update(dt, cam, mobil) {
    const E = this.peristiwa; E.length = 0; if (this.d.jalur.versi !== this.versi) this.muatGraf(); if (!this.L.length || dt <= 0) return E; dt = Math.min(dt, .05); this.t += dt; const P = this.pm;
    if (mobil) { P.x = mobil.pos[0]; P.z = mobil.pos[2]; P.yaw = Math.atan2(mobil.R[6], mobil.R[8]); P.vx = mobil.vel[0]; P.vz = mobil.vel[2]; P.hw = mobil.s.half[0]; P.hl = mobil.s.half[2]; } else { P.x = cam.x; P.z = cam.z; P.vx = P.vz = 0; P.hw = 0; }
    if ((this.tDekat -= dt) <= 0) { this.tDekat = .5; this.daftarDekat(P.x, P.z); }
    let n = 0; const H = this.hal; H.length = 0; if (mobil) H.push(P);
    for (const m of this.mobil) if (m.aktif) { n++; m.jarak = Math.hypot(m.x - P.x, m.z - P.z); if (n > this.jumlah || m.jarak > this.radius + 45 && (m.jarak > this.radius + 140 || !this.terlihat(m.x, m.z, cam))) { m.aktif = false; n--; } else if (m.bebas) H.push(m); }
    for (let k = 0; n < this.jumlah && k < (this.awal ? 400 : 5); k++) { const m = this.mobil.find(kosong); if (!m) break; if (this.muncul(m, cam, this.awal ? 32 : 48)) n++; } this.awal = false;
    for (const m of this.mobil) if (m.aktif) { if (m.bebas) this.lepas(m, dt, cam); else this.nyetir(m, dt, cam); this.pose(m, dt); }
    if (mobil) for (const m of this.mobil) if (m.aktif && m.jarak < 14) this.tumbuk(m, mobil);
    for (const m of this.mobil) if (m.aktif && m.bebas && Math.hypot(m.vx, m.vz) > .6) for (const q of this.mobil) if (q.aktif && q !== m && Math.hypot(q.x - m.x, q.z - m.z) < q.U.p + m.U.p + 1) this.tumbukNpc(m, q);
    return E;
  }
  catat(jenis, m, kuat) { if (this.peristiwa.length >= this.pool.length) return; const e = this.pool[this.peristiwa.length]; e.jenis = jenis; e.x = m.x; e.z = m.z; e.kuat = kuat; e.i = m.i; this.peristiwa.push(e); }
  /** ada mobil lain yang memakai / berhak atas lajur persimpangan c? */
  terhalang(m, c) {
    const C = this.L[c], kanan = C.belok < -.6;       // yaw bertambah ke kiri: belok kanan = negatif
    for (const q of this.mobil) { if (!q.aktif || q === m || q.bebas) continue; for (const k of C.konflik) {
      if (q.lj === k || q.lama === k && q.s < q.U.p + 1.5) return true; if (q.dn === k) { if (q.izin || q.tunggu > 35 && q.tunggu > m.tunggu && this.lampu(this.L[k].simpang, this.L[k].fase) === 2) return true;      // yang sudah lama menunggu didahulukan
        const K = this.L[k], sisa = this.L[q.lj].len - q.s; if (kanan && m.tunggu < 30 && !(K.belok < -.6) && this.lampu(K.simpang, K.fase) > 0 && q.v > 2 && sisa / q.v < 4.2 && sisa < 45) return true; } } }
    // jangan masuk kalau ujungnya penuh
    const keluar = C.next[0]; if (keluar !== undefined) for (const q of this.mobil) if (q.aktif && q !== m && !q.bebas && q.lj === keluar && q.s - q.U.p < m.U.p * 2 + 3 && q.v < 2.5) return true;
    // ruas pendek antar persimpangan: hitung juga yang sedang menuju ke sana, supaya ekornya tidak menutup persimpangan
    if (keluar !== undefined && this.L[keluar].len < 32) { let isi = m.U.p * 2 + 2.2; for (const q of this.mobil) if (q.aktif && q !== m && !q.bebas && (q.lj === keluar || q.dn === keluar || q.izin && q.dn >= 0 && this.L[q.dn].next[0] === keluar && this.L[q.dn].simpang !== null)) isi += q.U.p * 2 + 2.2; if (isi > this.L[keluar].len - 1.5 && isi > m.U.p * 2 + 2.3) return true; } return false;
  }
  nyetir(m, dt, cam) {
    const L = this.L, J = m.J, l = L[m.lj]; let vt = l.v * J.k * m.suasana, jarak = 1e3, vd = 99, henti = 1e3, pertama = true; const pandang = 14 + m.v * 3.4;
    // batas laju lajur berikut + tikungan di depan
    { let d = l.len - m.s, k = m.dn; for (let i = 0; i < 3 && k >= 0 && d < pandang; i++) { const q = L[k]; vt = Math.min(vt, Math.sqrt(q.v * q.v + 2 * 1.5 * Math.max(0, d - 1))); d += q.len; k = q.next.length === 1 ? q.next[0] : -1; } }
    // mobil di depan pada jalur yang sama
    for (const q of this.mobil) { if (!q.aktif || q === m || q.bebas) continue; let d = -1; if (q.lj === m.lj) { if (q.s > m.s) { d = q.s - m.s; pertama = false; } } else { let a = l.len - m.s, k = m.dn; for (let i = 0; i < 4 && k >= 0 && a < pandang; i++) { if (q.lj === k) { d = a + q.s; break; } if (q.lama === k && q.s < q.U.p + 2 && q.lj !== L[k].next[0]) { d = a + L[k].len + q.s; break; } a += L[k].len; k = L[k].next.length === 1 ? L[k].next[0] : -1; } } if (d >= 0) { d -= q.U.p + m.U.p; if (d < jarak) { jarak = d; vd = q.v; } } }
    // lampu & persimpangan
    const c = m.dn >= 0 ? L[m.dn] : null, sisa = l.len - m.s - m.U.p; if (c && c.simpang !== null && l.simpang === null) {
      const lp = this.lampu(c.simpang, c.fase), rem = m.v * m.v / (2 * 2.4); if (m.izin && lp < 2 && sisa > .3 && (m.v < .4 || m.v * m.v / (2 * sisa) < 2.8)) { m.izin = false; m.tolak = true; } if (lp === 2) m.tolak = false;      // lampu berubah dan masih sempat berhenti
      if (!m.izin && pertama && sisa < rem + 7) { const bisa = lp === 2 || lp === 1 && !m.tolak && (m.v * m.v / (2 * Math.max(.5, sisa)) > 3.6 || m.tunggu > 9 && sisa < 1.4); if (bisa && !this.terhalang(m, m.dn)) m.izin = true; }
      if (!m.izin) { henti = Math.max(0, sisa - .6); if (m.v < .3 && sisa < 4) m.tunggu += dt; } else m.tunggu = 0;
    }
    // pemain & mobil yang terhenti melintang: contoh titik di jalur sendiri
    let terhadang = false, dorong = 0; for (const h of this.hal) { const dx = h.x - m.x, dz = h.z - m.z; if (dx * dx + dz * dz > (pandang + 6) ** 2) continue; const hw = h.U ? h.U.l : h.hw, hl = h.U ? h.U.p : h.hl, sn = Math.sin(h.yaw), cs = Math.cos(h.yaw); let kena = false;
      for (let d = m.U.p * .4; d < pandang && !kena; d += 2.2) { const o = this.dari(m, d, this.o1), ax = o[0] - h.x, az = o[2] - h.z, u = Math.abs(ax * cs - az * sn), w = Math.abs(ax * sn + az * cs), lu = u - hw, lw = w - hl, ls = Math.hypot(Math.max(0, lu), Math.max(0, lw)); if (ls < m.U.l + .55) {
        const o2 = this.dari(m, d + 1, this.o2), tx = o2[0] - o[0], tz = o2[2] - o[2], sisi = (h.x - o[0]) * tz - (h.z - o[2]) * tx, lepas = m.U.l + .55 - ls; if (ls > .55) dorong = Math.sign(sisi) * -Math.min(1.1, lepas + .15);      // cukup minggir sedikit
        if (ls < m.U.l + .12) { kena = true; const vh = Math.max(0, (h.vx * tx + h.vz * tz) / (Math.hypot(tx, tz) || 1)), jj = Math.max(0, d - m.U.p - 1.4); if (jj < jarak) { jarak = jj; vd = vh; terhadang = true; } } } } }
    m.gs = dorong; const batas = 1.1 * dt; m.geser += cl(m.gs - m.geser, -batas, batas);
    // IDM
    const T = 1.15, s0 = 2.1, B = 2.3; let a = J.a * (1 - (m.v / Math.max(.5, vt)) ** 4); if (vt < m.v) a = Math.max(a, -2.6); if (jarak < 900) { const ss = s0 + Math.max(0, m.v * T + m.v * (m.v - vd) / (2 * Math.sqrt(J.a * B))); a = Math.min(a, J.a * (1 - (ss / Math.max(.25, jarak)) ** 2)); } if (henti < 900) { const ss = .4 + m.v * .5 + m.v * m.v / (2 * Math.sqrt(J.a * B)); a = Math.min(a, henti < .5 ? -4 : J.a * (1 - (ss / henti) ** 2)); }
    a = cl(a, -8.5, J.a); m.a += (a - m.a) * Math.min(1, dt * 9); m.v = Math.max(0, m.v + m.a * dt); if (m.v < .05 && a <= 0) m.v = 0; if (jarak < .3) m.v = Math.min(m.v, vd);
    m.rem = m.a < -.55 || m.v < .15; m.sein = c && l.len - m.s < 32 ? (c.belok > .5 ? 1 : c.belok < -.5 ? -1 : 0) : l.simpang !== null ? (l.belok > .5 ? 1 : l.belok < -.5 ? -1 : 0) : 0;
    if (terhadang && (m.v < .6 && jarak < 7 || m.a < -5)) m.hal += m.v < .6 ? dt : dt * 6; else m.hal = Math.max(0, m.hal - dt); m.bel -= dt; if (m.hal > 1.5 && m.bel <= 0) { m.bel = 3.5 + acak() * 5; this.catat('klakson', m, .6 + acak() * .4); }
    if (m.v < .2 && henti > 900) { m.diam += dt; if (m.diam > 22 && m.jarak > 40 && !this.terlihat(m.x, m.z, cam)) m.aktif = false; } else m.diam = 0;
    m.s += m.v * dt; const maju = m.v * dt; if (m.ex || m.ez || m.ey) { const q = Math.exp(-maju / 4.5); m.ex *= q; m.ez *= q; m.ey *= q; if (Math.abs(m.ex) + Math.abs(m.ez) + Math.abs(m.ey) < .01) m.ex = m.ez = m.ey = 0; }
    while (m.s > L[m.lj].len) { if (m.dn < 0) { m.aktif = false; return; } m.s -= L[m.lj].len; m.lama = m.lj; m.lj = m.dn; m.id = L[m.lj].id; if (L[m.lj].simpang === null) m.izin = false; this.pilih(m); }
  }
  pose(m, dt) {
    if (!m.bebas) { const f = this.dari(m, m.U.zf, this.o1), r = this.dari(m, m.U.zr, this.o2), dx = f[0] - r[0], dz = f[2] - r[2], q = -m.U.zr / (m.U.zf - m.U.zr), yaw = Math.atan2(dx, dz) + m.ey, d = Math.hypot(dx, dz) || 1, x = r[0] + dx * q + m.ex + dz / d * m.geser, z = r[2] + dz * q + m.ez - dx / d * m.geser;
      if (dt > 0) { const w = putar(yaw - m.yaw) / dt; m.wy = cl(w, -2, 2); m.belok += (cl(Math.atan(m.wy * (m.U.zf - m.U.zr) / Math.max(2, m.v)), -.6, .6) - m.belok) * Math.min(1, dt * 8); } m.x = x; m.z = z; m.yaw = yaw; m.vx = Math.sin(yaw) * m.v; m.vz = Math.cos(yaw) * m.v; }
    const s = Math.sin(m.yaw), c = Math.cos(m.yaw), g = this.g; if (m.jarak < 90 || dt === 0) { this.d.tinggi(m.x + s * m.U.zf, m.z + c * m.U.zf, g); m.h0 = g.h; this.d.tinggi(m.x + s * m.U.zr, m.z + c * m.U.zr, g); m.h1 = g.h; } else { this.d.tinggi(m.x, m.z, g); m.h0 = m.h1 = g.h; } const e = dt > 0 ? Math.min(1, dt * 12) : 1, hy = (m.h0 + m.h1) / 2; m.y = Math.abs(hy - m.y) > 1 ? hy : m.y + (hy - m.y) * e;
    const berat = m.J.m > 3000 ? .7 : 1; m.tukik += (Math.atan2(m.h0 - m.h1, m.U.zf - m.U.zr) + cl(m.a * .0075, -.035, .02) * berat - m.tukik) * (dt > 0 ? Math.min(1, dt * 7) : 1); m.guling += (cl(m.wy * m.v * .009, -.05, .05) - m.guling) * Math.min(1, dt * 5); m.putaran = (m.putaran + (m.bebas ? 0 : m.v * dt / m.U.r)) % 6.283185;
  }
  // ---------- tabrakan ----------
  lepas(m, dt, cam) { // meluncur dengan roda terkunci, lalu pulih
    const s = Math.sin(m.yaw), c = Math.cos(m.yaw), vl = m.vx * s + m.vz * c, vs = m.vx * c - m.vz * s, r1 = Math.max(0, 1 - 5.5 * dt / (Math.abs(vl) + .01)), r2 = Math.max(0, 1 - 8.5 * dt / (Math.abs(vs) + .01)), a = vl * r1, b = vs * r2; m.vx = s * a + c * b; m.vz = c * a - s * b; m.wy *= Math.exp(-dt * 2.2); m.wy -= Math.sign(m.wy) * Math.min(Math.abs(m.wy), dt * 1.6); m.x += m.vx * dt; m.z += m.vz * dt; m.yaw = putar(m.yaw + m.wy * dt); m.a = 0; m.rem = true; m.sein = 2; m.tk += dt;
    const D = this.d, d = D.sdf(m.x, m.z); if (d < 1.1) { let nx = D.sdf(m.x + .5, m.z) - D.sdf(m.x - .5, m.z), nz = D.sdf(m.x, m.z + .5) - D.sdf(m.x, m.z - .5); const q = Math.hypot(nx, nz) || 1; nx /= q; nz /= q; m.x += nx * (1.1 - d) * .5; m.z += nz * (1.1 - d) * .5; const vn = m.vx * nx + m.vz * nz; if (vn < 0) { m.vx -= nx * vn * 1.25; m.vz -= nz * vn * 1.25; m.wy *= .6; } }
    if (Math.hypot(m.vx, m.vz) > .35 || Math.abs(m.wy) > .15) { m.tk = Math.min(m.tk, 1); return; } if (m.tk < 3.2 || (m.tk * 3 | 0) === ((m.tk - dt) * 3 | 0)) return;      // cari jalan pulang 3x per detik saja
    // kembali ke lajur terdekat yang searah
    const lama = m.tk > 6, sm = lama ? 3.2 : 1.25; let ti = -1, ts = 0, td = lama ? 10 : 7.5;      // kalau lama tak dapat, boleh putar arah
    for (let i = 0; i < this.L.length; i++) { const l = this.L[i]; if (l.simpang !== null || Math.hypot(l.cx - m.x, l.cz - m.z) > l.rad + 8) continue; for (let k = 1; k < l.n - 1; k++) { const dx = l.p[k * 3] - m.x, dz = l.p[k * 3 + 2] - m.z, q = Math.hypot(dx, dz); if (q > td) continue; const y = Math.atan2(l.p[k * 3 + 3] - l.p[k * 3], l.p[k * 3 + 5] - l.p[k * 3 + 2]); if (Math.abs(putar(m.yaw - y)) > sm) continue; td = q; ti = i; ts = l.S[k]; } }
    if (ti >= 0) { for (const q of this.mobil) if (q.aktif && q !== m && !q.bebas && q.lj === ti && Math.abs(q.s - ts) < q.U.p + m.U.p + .4 + q.v) return; const x = m.x, z = m.z, y = m.yaw; Object.assign(m, { bebas: 0, lj: ti, id: this.L[ti].id, lama: -1, s: ts, v: 0, izin: false, ex: 0, ez: 0, ey: 0, geser: 0, tk: 0 }); this.pilih(m); this.pose(m, 0); m.ex = x - m.x; m.ez = z - m.z; m.ey = putar(y - m.yaw); return; }
    if (m.jarak > 45 && !this.terlihat(m.x, m.z, cam) || m.tk > 40) m.aktif = false;
  }
  /** kotak lawan kotak; hasil di this.kn {nx,nz (dari A ke B), pen, x, z} */
  sentuh(ax, az, ay, aw, al, bx, bz, by, bw, bl) {
    const K = this.kn ||= { nx: 0, nz: 0, pen: 0, x: 0, z: 0 }, as = Math.sin(ay), ac = Math.cos(ay), bs = Math.sin(by), bc = Math.cos(by), dx = bx - ax, dz = bz - az, cc = Math.abs(ac * bc + as * bs), ss = Math.abs(as * bc - ac * bs); let best = 1e9;
    for (let i = 0; i < 4; i++) { const ux = i === 0 ? ac : i === 1 ? as : i === 2 ? bc : bs, uz = i === 0 ? -as : i === 1 ? ac : i === 2 ? -bs : bc, ra = i === 0 ? aw : i === 1 ? al : i === 2 ? aw * cc + al * ss : aw * ss + al * cc, rb = i === 2 ? bw : i === 3 ? bl : i === 0 ? bw * cc + bl * ss : bw * ss + bl * cc, d = dx * ux + dz * uz, p = ra + rb - Math.abs(d); if (p <= 0) return null; if (p < best) { best = p; K.nx = d < 0 ? -ux : ux; K.nz = d < 0 ? -uz : uz; } }
    let n = 0, x = 0, z = 0; for (let i = 0; i < 4; i++) { const u = i & 1 ? 1 : -1, w = i & 2 ? 1 : -1; let px = ax + ac * aw * u + as * al * w, pz = az - as * aw * u + ac * al * w, ex = px - bx, ez = pz - bz; if (Math.abs(ex * bc - ez * bs) < bw + .05 && Math.abs(ex * bs + ez * bc) < bl + .05) { x += px; z += pz; n++; } px = bx + bc * bw * u + bs * bl * w; pz = bz - bs * bw * u + bc * bl * w; ex = px - ax; ez = pz - az; if (Math.abs(ex * ac - ez * as) < aw + .05 && Math.abs(ex * as + ez * ac) < al + .05) { x += px; z += pz; n++; } }
    K.pen = best; K.x = n ? x / n : (ax + bx) / 2; K.z = n ? z / n : (az + bz) / 2; return K;
  }
  tumbuk(m, car) {
    const P = this.pm, k = this.sentuh(car.pos[0], car.pos[2], P.yaw, P.hw, P.hl, m.x, m.z, m.yaw, m.U.l, m.U.p); if (!k || Math.abs(car.pos[1] - m.y) > 2.6) return; const M = car.s.mass, I = car.s.inertia[1], m2 = m.J.m, i2 = m2 * (m.U.p * m.U.p + m.U.l * m.U.l) / 3, bagi = m2 / (M + m2); car.pos[0] -= k.nx * k.pen * bagi; car.pos[2] -= k.nz * k.pen * bagi;
    const V = car.vel, r1x = k.x - car.pos[0], r1z = k.z - car.pos[2], r2x = k.x - m.x, r2z = k.z - m.z, vx = m.vx + m.wy * r2z - V[0] - car.w[1] * r1z, vz = m.vz - m.wy * r2x - V[2] + car.w[1] * r1x, vn = vx * k.nx + vz * k.nz; if (m.bebas) { m.x += k.nx * k.pen * (1 - bagi); m.z += k.nz * k.pen * (1 - bagi); } if (vn >= 0) return;
    const c1 = r1z * k.nx - r1x * k.nz, c2 = r2z * k.nx - r2x * k.nz, j = -1.22 * vn / (1 / M + 1 / m2 + c1 * c1 / I + c2 * c2 / i2), tx = -k.nz, tz = k.nx, vt = vx * tx + vz * tz, d1 = r1z * tx - r1x * tz, d2 = r2z * tx - r2x * tz, jt = cl(-vt / (1 / M + 1 / m2 + d1 * d1 / I + d2 * d2 / i2), -.35 * j, .35 * j), jx = k.nx * j + tx * jt, jz = k.nz * j + tz * jt;
    V[0] -= jx / M; V[2] -= jz / M; car.w[1] -= (c1 * j + d1 * jt) / I; car.hit = Math.max(car.hit, -vn * bagi * 1.4); this.dorong(m, jx, jz, (c2 * j + d2 * jt) / i2, m2); if (-vn > .8) this.catat('tabrak', m, -vn);
  }
  dorong(m, jx, jz, dw, m2) { const dv = Math.hypot(jx, jz) / m2; if (!m.bebas) { if (dv < .45) { m.v = Math.max(0, m.v + (jx * Math.sin(m.yaw) + jz * Math.cos(m.yaw)) / m2); m.hal = 2; return; } m.bebas = 1; m.wy = 0; m.izin = false; m.tk = 0; } m.vx += jx / m2; m.vz += jz / m2; m.wy = cl(m.wy + dw, -5, 5); }
  tumbukNpc(a, b) {
    const k = this.sentuh(a.x, a.z, a.yaw, a.U.l, a.U.p, b.x, b.z, b.yaw, b.U.l, b.U.p); if (!k) return; const ma = a.J.m, mb = b.J.m, q = mb / (ma + mb); a.x -= k.nx * k.pen * q; a.z -= k.nz * k.pen * q; if (b.bebas) { b.x += k.nx * k.pen * (1 - q); b.z += k.nz * k.pen * (1 - q); } const vn = (b.vx - a.vx) * k.nx + (b.vz - a.vz) * k.nz; if (vn >= 0) return; const ia = ma * a.U.p * a.U.p / 2.6, ib = mb * b.U.p * b.U.p / 2.6, ca = (k.z - a.z) * k.nx - (k.x - a.x) * k.nz, cb = (k.z - b.z) * k.nx - (k.x - b.x) * k.nz, j = -1.2 * vn / (1 / ma + 1 / mb + ca * ca / ia + cb * cb / ib); this.dorong(a, -k.nx * j, -k.nz * j, -ca * j / ia, ma); this.dorong(b, k.nx * j, k.nz * j, cb * j / ib, mb); if (-vn > 2) this.catat('tabrak', b, -vn * .6);
  }
}
const kosong = m => !m.aktif;
