// Jam McLaren Senna: panel hitam ramping, busur tacho 1-9 berujung merah, kecepatan besar, gigi oranye. Kanvas 768x288.
const F = n => `700 ${n}px Overpass,sans-serif`, CX = 384, CY = 196, R = 150, A = v => Math.PI * (1.04 + (Math.min(Math.max(v, 700), 9300) - 1000) / 8000 * .90);
export function latar(g) {
  g.fillStyle = '#04060a'; g.fillRect(0, 0, 768, 288); let q = g.createRadialGradient(CX, 150, 10, CX, 150, 330); q.addColorStop(0, '#101a2b'); q.addColorStop(1, '#04060a00'); g.fillStyle = q; g.fillRect(0, 0, 768, 288);
  g.strokeStyle = '#5d6875'; g.lineWidth = 2; g.beginPath(); g.arc(CX, CY, R, A(700), A(8000)); g.stroke(); g.strokeStyle = '#e2402a'; g.lineWidth = 5; g.beginPath(); g.arc(CX, CY, R - 1, A(8000), A(9300)); g.stroke();
  for (let i = 5; i <= 45; i++) { const v = i * 200, a = A(v), b = i % 5 === 0, k = R - (b ? 16 : 8); if (v < 1000) continue; g.strokeStyle = v >= 8000 ? '#ff5a3c' : '#e9eef2'; g.lineWidth = b ? 4 : 1.6; g.beginPath(); g.moveTo(CX + Math.cos(a) * R, CY + Math.sin(a) * R); g.lineTo(CX + Math.cos(a) * k, CY + Math.sin(a) * k); g.stroke(); }
  g.font = F(24); for (let i = 1; i <= 9; i++) { g.fillStyle = i >= 8 ? '#ff5a3c' : '#f2f5f7'; g.fillText(i, CX + Math.cos(A(i * 1000)) * 116, CY + Math.sin(A(i * 1000)) * 116 + 2); }
  g.strokeStyle = '#f2f5f7'; g.lineWidth = 4; g.lineJoin = 'round'; for (const o of [0, 6]) { g.beginPath(); g.moveTo(62 + o, 50 + o * .9); g.lineTo(42 + o, 50 + o * .9); g.lineTo(34 + o * .7, 58 + o * .7); g.lineTo(42 + o, 65 + o * .5); g.lineTo(55 - o * .2, 65 + o * .5); g.lineTo(60 - o * .3, 72); g.lineTo(53 - o, 79 - o * .3); g.lineTo(30, 79 - o * .3); g.stroke(); }
  g.fillStyle = '#f2f5f7'; g.textAlign = 'left'; g.font = F(34); g.fillText('SENNA', 80, 67); g.font = F(25); g.fillText('21°C', 34, 242); g.textAlign = 'right'; g.fillText('343 km', 734, 242); g.font = F(30); g.fillText('ROAD', 734, 67);
  g.strokeStyle = '#f2f5f7'; g.lineWidth = 3; g.strokeRect(612, 229, 13, 20); g.beginPath(); g.moveTo(608, 251); g.lineTo(629, 251); g.moveTo(625, 233); g.lineTo(633, 240); g.lineTo(633, 248); g.stroke(); g.fillStyle = '#f2f5f7'; g.fillRect(615, 232, 7, 6); g.textAlign = 'center';
}
// d: rpm, gear ('R','N','1'..), kph, lamps [[nama, nyala]], limit, boost, thr
export function hidup(g, d) {
  const L = d.limit || 8300, m = d.rpm > L - 350, kedip = m && (performance.now() / 70 | 0) % 2;
  g.lineCap = 'butt'; g.strokeStyle = d.rpm > 7600 ? '#ff4a2c' : '#ff8a1e'; g.lineWidth = 13; g.beginPath(); g.arc(CX, CY, R + 11, A(700), A(d.rpm)); g.stroke(); const a = A(d.rpm); g.strokeStyle = '#ffffff'; g.lineWidth = 4; g.beginPath(); g.moveTo(CX + Math.cos(a) * (R - 18), CY + Math.sin(a) * (R - 18)); g.lineTo(CX + Math.cos(a) * (R + 19), CY + Math.sin(a) * (R + 19)); g.stroke();
  g.fillStyle = '#ffffff'; g.font = F(92); g.fillText(Math.round(d.kph), CX, 172); g.fillStyle = '#aeb8c2'; g.font = F(21); g.fillText('km/jam', CX, 226);
  g.fillStyle = kedip ? '#ff3a22' : '#ff8a1e'; g.font = F(72); g.fillText(d.gear, 566, 222);
  g.textAlign = 'left'; g.font = F(17); (d.lamps || []).slice(0, 4).forEach(([n, on], i) => { const x = 34 + (i % 2) * 74, y = 112 + (i >> 1) * 32; g.fillStyle = on ? '#ff8a1e' : '#141b26'; g.fillRect(x, y - 13, 64, 25); g.fillStyle = on ? '#120800' : '#6d7885'; g.textAlign = 'center'; g.fillText(n, x + 32, y + 1); g.textAlign = 'left'; });
  // tekanan turbo
  g.fillStyle = '#aeb8c2'; g.font = F(17); g.textAlign = 'right'; g.fillText('TURBO', 734, 112); g.fillStyle = '#141b26'; g.fillRect(622, 128, 112, 8); g.fillStyle = '#ff8a1e'; g.fillRect(622, 128, 112 * Math.min(1, Math.max(0, d.boost || 0)), 8);
  if (m) { g.fillStyle = kedip ? '#ff3a22' : '#ff8a1e'; for (let i = 0; i < 5; i++) g.fillRect(254 + i * 54, 8, 44, 10); }
}
