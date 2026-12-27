// Jam McLaren P1: tiga layar; tengah tacho 0-9 (melingkar 230 derajat) dengan laju & gigi, kiri baterai IPAS, kanan tekanan turbo. Kanvas 768x288.
const F = n => `700 ${n}px Overpass,sans-serif`, CX = 384, CY = 160, R = 128, O = '#ff7a1a', A = v => Math.PI * (Math.min(Math.max(v, 0), 9000) / 9000 * 1.28 - 1.14), P = (a, r) => [CX + Math.cos(a) * r, CY + Math.sin(a) * r];
export function latar(g) {
  g.fillStyle = '#050507'; g.fillRect(0, 0, 768, 288); const q = g.createRadialGradient(CX, CY, 20, CX, CY, 300); q.addColorStop(0, '#1c1511'); q.addColorStop(.5, '#0b0a0b'); q.addColorStop(1, '#05050700'); g.fillStyle = q; g.fillRect(0, 0, 768, 288);
  g.strokeStyle = '#3a3d42'; g.lineWidth = 15; g.beginPath(); g.arc(CX, CY, R, A(0), A(9000)); g.stroke(); g.strokeStyle = '#7a1a10'; g.beginPath(); g.arc(CX, CY, R, A(8200), A(9000)); g.stroke();
  for (let i = 0; i <= 36; i++) { const b = i % 4 === 0, a = A(i * 250), [x, y] = P(a, R - 9), [u, v] = P(a, R - (b ? 21 : 14)); g.strokeStyle = i * 250 >= 8200 ? '#ff4a2c' : '#e8ebee'; g.lineWidth = b ? 4 : 1.6; g.beginPath(); g.moveTo(x, y); g.lineTo(u, v); g.stroke(); }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = F(20); for (let i = 0; i <= 9; i++) { g.fillStyle = i > 8 ? '#ff4a2c' : '#f2f4f6'; const [x, y] = P(A(i * 1000), R - 35); g.fillText(i, x, y + 1); }
  g.strokeStyle = '#2b2e33'; g.lineWidth = 2; for (const x of [214, 554]) { g.beginPath(); g.moveTo(x, 70); g.lineTo(x + (x < 384 ? -14 : 14), 160); g.lineTo(x, 250); g.stroke(); }
  g.textAlign = 'left'; g.fillStyle = O; g.font = F(26); g.fillText('IPAS', 78, 92); g.fillStyle = '#9aa2aa'; g.font = F(17); g.fillText('BATERAI', 78, 122); g.textAlign = 'right'; g.fillStyle = O; g.font = F(26); g.fillText('BOOST', 690, 92); g.fillStyle = '#9aa2aa'; g.font = F(17); g.fillText('TURBO', 690, 122); g.fillText('21°C', 690, 246); g.textAlign = 'center';
}
let isi = .82;
// d: rpm, gear ('R','N','1'..), kph, lamps [[nama, nyala]], limit, boost, thr
export function hidup(g, d) {
  const L = d.limit || 8300, m = d.rpm > L - 350, kedip = m && (performance.now() / 70 | 0) % 2, a = A(d.rpm);
  g.lineCap = 'butt'; g.strokeStyle = kedip ? '#ff2d18' : O; g.lineWidth = 15; g.beginPath(); g.arc(CX, CY, R, A(0), a); g.stroke(); { const [x, y] = P(a, R + 11), [u, v] = P(a, R - 26); g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.moveTo(x, y); g.lineTo(u, v); g.stroke(); }
  g.textAlign = 'center'; g.fillStyle = '#fff'; g.font = F(74); g.fillText(Math.round(d.kph), CX, 156); g.fillStyle = '#9aa2aa'; g.font = F(17); g.fillText('km/jam', CX, 200); g.fillStyle = kedip ? '#ff2d18' : O; g.font = F(52); g.fillText(d.gear, CX, 248);
  // baterai: terpakai saat gas dalam, terisi saat lepas gas
  isi = Math.min(.96, Math.max(.22, isi + ((d.thr || 0) > .5 ? -.0004 : .0003))); for (let i = 0; i < 10; i++) { g.fillStyle = i < isi * 10 ? (i < 3 ? '#ff4a2c' : '#56d68a') : '#1c1f23'; g.fillRect(78 + i * 12, 138, 9, 22); }
  const b = Math.min(1, Math.max(0, d.boost || 0)); for (let i = 0; i < 10; i++) { g.fillStyle = i < b * 10 ? O : '#1c1f23'; g.fillRect(681 - i * 12, 138, 9, 22); }
  g.font = F(16); (d.lamps || []).slice(0, 4).forEach(([n, on], i) => { const x = 78 + (i % 2) * 64, y = 196 + (i >> 1) * 30; g.fillStyle = on ? O : '#15171a'; g.fillRect(x, y - 12, 56, 23); g.fillStyle = on ? '#120600' : '#666d74'; g.fillText(n, x + 28, y + 1); });
  if (m) { g.fillStyle = kedip ? '#ff2d18' : O; for (let i = 0; i < 3; i++) { g.fillRect(600 + i * 32, 192, 26, 9); } }
}
