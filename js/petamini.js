// Peta mini: seluruh jalan digambar sekali ke satu kanvas kecil, lalu hanya digeser & diputar lewat transform CSS.
import { NAMA } from './dunia.js';
export class PetaMini {
  constructor(el, dunia) {
    this.el = el; const L = dunia.jalur.L, s = this.s = .42; let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; const semua = [...dunia.zona.map(z => z.batas), dunia.arena.batas]; for (const l of L) for (let i = 0; i < l.n; i++) { x0 = Math.min(x0, l.p[i * 3]); x1 = Math.max(x1, l.p[i * 3]); z0 = Math.min(z0, l.p[i * 3 + 2]); z1 = Math.max(z1, l.p[i * 3 + 2]); } for (const b of semua) { x0 = Math.min(x0, b[0]); z0 = Math.min(z0, b[1]); x1 = Math.max(x1, b[2]); z1 = Math.max(z1, b[3]); }
    x0 -= 40; z0 -= 40; x1 += 40; z1 += 40; this.x0 = x0; this.z0 = z0; const c = this.c = document.createElement('canvas'); c.width = Math.ceil((x1 - x0) * s); c.height = Math.ceil((z1 - z0) * s); const g = c.getContext('2d'), X = x => (x - x0) * s, Z = z => (z - z0) * s; g.lineCap = g.lineJoin = 'round';
    g.fillStyle = '#1d4a5e'; for (const p of dunia.tol.H.laut) { g.beginPath(); for (const r of [p.l, ...p.h]) { r.forEach(([x, z], i) => g[i ? 'lineTo' : 'moveTo'](X(x), Z(z))); g.closePath(); } g.fill('evenodd'); }
    g.fillStyle = '#24343c'; for (const b of semua) g.fillRect(X(b[0]), Z(b[1]), (b[2] - b[0]) * s, (b[3] - b[1]) * s);
    const garis = (P, k, w, d = 3) => { g.strokeStyle = k; g.lineWidth = w; g.beginPath(); for (let i = 0; i < P.length / d; i++) g[i ? 'lineTo' : 'moveTo'](X(P[i * d]), Z(P[i * d + 2])); g.stroke(); };
    // jalan kota langsung dari ruang bebas peta jarak supaya jalan kecil ikut tampak
    g.fillStyle = '#9fb0b6'; for (const z of dunia.zona) { const b = z.batas; for (let x = b[0]; x < b[2]; x += 2.4) for (let y = b[1]; y < b[3]; y += 2.4) if (z.jalan(x, y) > .4) g.fillRect(X(x), Z(y), 1.15, 1.15); }
    for (const t of dunia.tol.T) { garis(t.P, '#0d1a22', 7.5, 4); garis(t.P, t.id === 'roppongi' ? '#7fb3a0' : '#4fd0a0', 4.6, 4); } { const b = dunia.arena.batas; g.strokeStyle = '#ffd23e'; g.lineWidth = 3; g.strokeRect(X(b[0] + 18), Z(b[1] + 14), (b[2] - b[0] - 36) * s, (b[3] - b[1] - 28) * s); }
    c.style.cssText = 'position:absolute;left:50%;top:62%;width:auto;height:auto;max-width:none;transform-origin:0 0;will-change:transform'; el.prepend(c); this.lx = 1e9;
  }
  gambar(x, z, yaw) { if (Math.abs(x - this.lx) + Math.abs(z - this.lz) < .4 && Math.abs(yaw - this.la) < .01) return; this.lx = x; this.lz = z; this.la = yaw; this.c.style.transform = `rotate(${(yaw + Math.PI).toFixed(3)}rad) translate(${(-(x - this.x0) * this.s).toFixed(1)}px,${(-(z - this.z0) * this.s).toFixed(1)}px)`; }
}
