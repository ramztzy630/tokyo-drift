// Jam 911 Turbo S (992): tacho bundar di tengah dengan cincin terang, dua layar bundar di tiap sisi (kecepatan & turbo, info mobil). Kanvas 768x288.
const F = n => `700 ${n}px Overpass,sans-serif`, CX = 384, CY = 146, R = 126, A = v => Math.PI * (.76 + Math.min(Math.max(v, 0), 8000) / 8000 * 1.36);
const bundar = (g, x, r) => { g.fillStyle = '#07090c'; g.beginPath(); g.arc(x, CY, r, 0, 7); g.fill(); g.strokeStyle = '#3b4148'; g.lineWidth = 2; g.stroke(); };
export function latar(g) {
  g.fillStyle = '#030405'; g.fillRect(0, 0, 768, 288); bundar(g, 134, 108); bundar(g, 634, 108); bundar(g, CX, R + 10); g.textAlign = 'center'; g.textBaseline = 'middle';
  g.strokeStyle = '#d9dde0'; g.lineWidth = 5; g.beginPath(); g.arc(CX, CY, R + 7, 0, 7); g.stroke();
  g.strokeStyle = '#d8231c'; g.lineWidth = 9; g.beginPath(); g.arc(CX, CY, R - 6, A(7200), A(8000)); g.stroke();
  for (let i = 0; i <= 40; i++) { const a = A(i * 200), b = i % 5 === 0, k = R - (b ? 20 : 11), c = Math.cos(a), s = Math.sin(a); g.strokeStyle = i >= 36 ? '#ff4a3a' : '#eef1f3'; g.lineWidth = b ? 4 : 1.6; g.beginPath(); g.moveTo(CX + c * (R - 2), CY + s * (R - 2)); g.lineTo(CX + c * k, CY + s * k); g.stroke(); }
  g.font = F(25); for (let i = 0; i <= 8; i++) { g.fillStyle = i === 8 ? '#ff4a3a' : '#f4f6f7'; g.fillText(i, CX + Math.cos(A(i * 1000)) * 90, CY + Math.sin(A(i * 1000)) * 90); }
  g.fillStyle = '#d9cdb2'; g.font = F(17); g.fillText('turbo S', CX, CY - 44); g.fillStyle = '#9aa3ab'; g.font = F(16); g.fillText('km/jam', 134, CY + 30); g.fillText('BAR', 134, CY + 84); g.fillText('AWD', 634, CY - 74);
  g.strokeStyle = '#2a3037'; g.lineWidth = 8; g.beginPath(); g.arc(134, CY, 94, Math.PI * .72, Math.PI * .28, true); g.stroke();
}
// d: rpm, gear ('R','N','1'..), kph, lamps [[nama, nyala]], limit, boost, thr
export function hidup(g, d) {
  const L = d.limit || 7200, m = d.rpm > L - 350, kedip = m && (performance.now() / 70 | 0) % 2, a = A(d.rpm), c = Math.cos(a), s = Math.sin(a), b = Math.min(1, Math.max(0, d.boost || 0)); g.lineCap = 'butt'; g.textAlign = 'center';
  g.strokeStyle = '#e8372b'; g.lineWidth = 5; g.beginPath(); g.moveTo(CX + c * 46, CY + s * 46); g.lineTo(CX + c * (R - 6), CY + s * (R - 6)); g.stroke();
  g.fillStyle = kedip ? '#ff3a22' : '#ffffff'; g.font = F(66); g.fillText(d.gear, CX, CY + 6);
  g.fillStyle = '#ffffff'; g.font = F(72); g.fillText(Math.round(d.kph), 134, CY - 10);
  g.strokeStyle = '#d9cdb2'; g.lineWidth = 8; g.beginPath(); g.arc(134, CY, 94, Math.PI * .72, Math.PI * (.72 - .44 * b), true); g.stroke(); g.fillStyle = '#d9cdb2'; g.font = F(22); g.fillText((b * 1.6).toFixed(1).replace('.', ','), 134, CY + 60);
  // denah AWD: aliran tenaga ke empat roda mengikuti gas
  const t = Math.max(0, d.thr || 0); g.strokeStyle = '#59626b'; g.lineWidth = 3; g.beginPath(); g.moveTo(610, CY - 46); g.lineTo(658, CY - 46); g.moveTo(634, CY - 46); g.lineTo(634, CY + 14); g.moveTo(610, CY + 14); g.lineTo(658, CY + 14); g.stroke();
  for (const [x, y, k] of [[600, -46, .45], [668, -46, .45], [600, 14, 1], [668, 14, 1]]) { g.fillStyle = '#20262c'; g.fillRect(x - 6, CY + y - 15, 12, 30); const h = 30 * t * k; g.fillStyle = '#d9cdb2'; g.fillRect(x - 6, CY + y + 15 - h, 12, h); }
  g.font = F(14); (d.lamps || []).slice(0, 4).forEach(([n, on], i) => { const x = 602 + (i % 2) * 64, y = CY + 50 + (i >> 1) * 23; g.fillStyle = on ? '#e8b23a' : '#14181d'; g.fillRect(x - 28, y - 10, 56, 20); g.fillStyle = on ? '#140d00' : '#6d7885'; g.fillText(n, x, y + 1); });
}
