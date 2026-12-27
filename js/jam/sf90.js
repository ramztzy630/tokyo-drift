// Jam SF90 Stradale: takometer bulat kuning di tengah, tulisan & baterai di kiri, siluet & energi di kanan. Kanvas 768x288.
const F = (n, s = '') => `${s} 700 ${n}px Overpass,sans-serif`, CX = 384, CY = 138, A = v => Math.PI * (.70 + v / 1000 * .148);
const kotak = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
export function latar(g) {
  const T = Math.PI * 2; g.fillStyle = '#040406'; g.fillRect(0, 0, 768, 288); g.textAlign = 'center'; g.textBaseline = 'middle';
  let q = g.createRadialGradient(200, 150, 10, 200, 150, 190); q.addColorStop(0, '#0d1422'); q.addColorStop(1, 'rgba(4,4,6,0)'); g.fillStyle = q; g.fillRect(0, 0, 384, 288); q = g.createRadialGradient(568, 150, 10, 568, 150, 190); q.addColorStop(0, '#0d1422'); q.addColorStop(1, 'rgba(4,4,6,0)'); g.fillStyle = q; g.fillRect(384, 0, 384, 288);
  // muka kuning
  g.fillStyle = '#2a2b2e'; g.beginPath(); g.arc(CX, CY, 122, 0, T); g.fill(); q = g.createRadialGradient(CX - 20, CY - 30, 30, CX, CY, 120); q.addColorStop(0, '#ffe03a'); q.addColorStop(.7, '#fccb12'); q.addColorStop(1, '#e6a904'); g.fillStyle = q; g.beginPath(); g.arc(CX, CY, 118, 0, T); g.fill();
  g.strokeStyle = '#dc1c18'; g.lineWidth = 19; g.beginPath(); g.arc(CX, CY, 104, A(8000), A(10000)); g.stroke();
  for (let i = 0; i <= 50; i++) { const a = A(i * 200), b = i % 5 === 0, k = b ? 94 : 103; g.strokeStyle = '#101012'; g.lineWidth = b ? 4 : 1.7; g.beginPath(); g.moveTo(CX + Math.cos(a) * 113, CY + Math.sin(a) * 113); g.lineTo(CX + Math.cos(a) * k, CY + Math.sin(a) * k); g.stroke(); }
  g.font = F(23); for (let i = 0; i <= 10; i++) { g.fillStyle = i >= 8 ? '#c01410' : '#101012'; g.fillText(i, CX + Math.cos(A(i * 1000)) * 76, CY + Math.sin(A(i * 1000)) * 76); }
  q = g.createRadialGradient(CX, CY, 8, CX, CY, 47); q.addColorStop(0, '#26272a'); q.addColorStop(1, '#08080a'); g.fillStyle = q; g.beginPath(); g.arc(CX, CY, 46, 0, T); g.fill();
  // kiri
  g.fillStyle = '#f2f4f6'; g.font = F(39, 'italic'); g.fillText('SF90', 200, 116); g.fillStyle = '#e4221c'; g.font = F(21, 'italic'); g.fillText('STRADALE', 200, 146);
  g.strokeStyle = '#dfe5ea'; g.lineWidth = 2; kotak(g, 158, 197, 28, 14, 3); g.stroke(); g.fillStyle = '#dfe5ea'; g.fillRect(187, 201, 3, 6); g.fillStyle = '#58d47c'; g.fillRect(161, 200, 15, 8);
  // kanan: siluet mobil
  g.strokeStyle = '#aeb9c6'; g.lineWidth = 2.4; g.lineJoin = 'round'; g.beginPath(); g.moveTo(510, 142); g.quadraticCurveTo(514, 130, 536, 124); g.quadraticCurveTo(556, 108, 580, 108); g.quadraticCurveTo(602, 112, 612, 124); g.quadraticCurveTo(630, 126, 632, 144); g.lineTo(510, 144); g.stroke(); g.beginPath(); g.moveTo(544, 124); g.quadraticCurveTo(560, 113, 580, 113); g.quadraticCurveTo(594, 116, 602, 124); g.closePath(); g.stroke(); g.fillStyle = '#040406'; for (const x of [532, 610]) { g.beginPath(); g.arc(x, 144, 9, 0, T); g.fill(); g.stroke(); }
  g.fillStyle = '#e8edf0'; g.font = F(18); g.fillText('498 km', 575, 205);
}
// d: rpm, gear ('R','N','1'..), kph, lamps [[nama, nyala]], limit, boost 0..1, thr 0..1
export function hidup(g, { rpm, gear, kph, lamps, boost = 0, thr = 0 }) {
  const a = A(Math.max(0, Math.min(10000, rpm))), merah = rpm > 7700;
  g.strokeStyle = '#c81410'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(CX - Math.cos(a) * 14, CY - Math.sin(a) * 14); g.lineTo(CX + Math.cos(a) * 106, CY + Math.sin(a) * 106); g.stroke(); g.lineCap = 'butt'; g.fillStyle = '#1a1b1d'; g.beginPath(); g.arc(CX, CY, 13, 0, 7); g.fill();
  // kotak kecepatan & gigi di kanan bawah
  kotak(g, CX + 8, CY + 20, 106, 98, 10); g.fillStyle = '#070709'; g.fill(); g.strokeStyle = merah ? '#ff3a2c' : '#55585d'; g.lineWidth = merah ? 4 : 1.6; g.stroke();
  g.fillStyle = '#fff'; g.font = F(35); g.fillText(Math.round(kph), CX + 61, CY + 43); g.fillStyle = '#a8b0b8'; g.font = F(12); g.fillText('km/jam', CX + 61, CY + 65); g.fillStyle = merah ? '#ff4a3a' : '#fff'; g.font = F(36); g.fillText(gear, CX + 61, CY + 94);
  g.fillStyle = '#dfe5ea'; g.font = F(18); g.fillText(`${64 - Math.round(thr * 2)} %`, 219, 205);
  // batang energi listrik & turbo
  for (const [y, v, c, n] of [[168, thr, '#3fa9ff', 'eD'], [184, boost, '#f6c818', 'TURBO']]) { g.fillStyle = '#1c232c'; g.fillRect(540, y - 3, 92, 6); g.fillStyle = c; g.fillRect(540, y - 3, 92 * Math.max(0, Math.min(1, v)), 6); g.fillStyle = '#8f9aa5'; g.font = F(11); g.fillText(n, 518, y); }
  g.font = F(16); lamps.forEach(([n, on], i) => { g.fillStyle = on ? '#ffd91c' : '#3a444e'; g.fillText(n, 200 + (i - (lamps.length - 1) / 2) * 42, 176); });
  if (merah) { g.strokeStyle = '#ff3b2c'; g.lineWidth = 6; g.beginPath(); g.arc(CX, CY, 121, 0, 7); g.stroke(); }
}
