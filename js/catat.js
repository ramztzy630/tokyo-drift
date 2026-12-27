// Catatan FPS selama menyetir: satu baris tiap 15 detik atau saat pindah tempat, supaya penyebab turunnya FPS bisa dibaca dari HP pemain.
export class Catat {
  constructor() { this.b = []; this.t = 0; this.kosong(); }
  kosong() { this.n = 0; this.ms = 0; this.buruk = 0; this.js = 0; }
  /** raw: jarak antar gambar (ms), js: kerja CPU (ms) */
  tambah(raw, js, tempat, tingkat, hemat, tris) {
    if (this.tempat !== undefined && this.tempat !== tempat && this.ms > 4000 || this.ms >= 15000) this.tutup(); if (!this.n) this.tempat = tempat; this.n++; this.ms += raw; this.t += raw; this.js += js; if (raw > this.buruk) this.buruk = raw; this.tingkat = tingkat; this.hemat = hemat; this.tris = tris; }
  tutup() { if (this.n < 20) return this.kosong(); this.b.push({ t: this.t, tempat: this.tempat, fps: this.n * 1000 / this.ms, buruk: this.buruk, js: this.js / this.n, tingkat: this.tingkat, hemat: this.hemat, tris: this.tris }); if (this.b.length > 80) this.b.splice(0, 1); this.kosong(); }
  get ada() { return this.b.length > 0 || this.ms > 5000; }
  teks(nama, persen) { this.tutup(); const jam = t => `${Math.floor(t / 60000)}:${String(Math.floor(t / 1000) % 60).padStart(2, '0')}`; return this.b.map(q => `${jam(q.t)} ${nama[q.tempat] || q.tempat}: ${q.fps.toFixed(0)} FPS, jeda terpanjang ${q.buruk.toFixed(0)} ms, ${Math.round(persen[q.tingkat] * 100)}%${q.hemat ? ' hemat' : ''}, CPU ${q.js.toFixed(1)} ms, ${Math.round(q.tris / 1000)}rb`).join('\n'); }
}
