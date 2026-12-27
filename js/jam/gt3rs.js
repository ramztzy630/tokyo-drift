// Jam 911 GT3 RS. Kanvas 768x288.
export function latar(g) {
  const F = n => `700 ${n}px Overpass,sans-serif`, T = Math.PI * 2, cy = 144; g.fillStyle = '#050608'; g.fillRect(0, 0, 768, 288); g.textAlign = 'center'; g.textBaseline = 'middle';
  const cx = 384, A = v => Math.PI * .75 + v / 10000 * Math.PI * 1.5; let q = g.createRadialGradient(cx, cy, 60, cx, cy, 124); q.addColorStop(0, '#101214'); q.addColorStop(.62, '#191c1f'); q.addColorStop(.66, '#3b4045'); q.addColorStop(1, '#4b5157'); g.fillStyle = q; g.beginPath(); g.arc(cx, cy, 122, 0, T); g.fill(); g.fillStyle = '#0b0c0e'; g.beginPath(); g.arc(cx, cy, 66, 0, T); g.fill();
  g.strokeStyle = '#d8251c'; g.lineWidth = 9; g.beginPath(); g.arc(cx, cy, 113, A(9000), A(10000)); g.stroke();
  for (let i = 0; i <= 50; i++) { const a = A(i * 200), b = i % 5 === 0, k = b ? 98 : 107; g.strokeStyle = i >= 45 ? '#ff5a4a' : '#f3d01a'; g.lineWidth = b ? 4.5 : 1.8; g.beginPath(); g.moveTo(cx + Math.cos(a) * 118, cy + Math.sin(a) * 118); g.lineTo(cx + Math.cos(a) * k, cy + Math.sin(a) * k); g.stroke(); }
  g.fillStyle = '#f4f6f7'; g.font = F(23); for (let i = 0; i <= 10; i++) g.fillText(i, cx + Math.cos(A(i * 1000)) * 82, cy + Math.sin(A(i * 1000)) * 82); g.font = 'italic 700 15px Overpass,sans-serif'; g.fillStyle = '#c9ced2'; g.fillText('GT3 RS', cx, cy - 42);
  for (const x of [121, 647]) { g.strokeStyle = '#2b4f96'; g.lineWidth = 3; g.beginPath(); g.arc(x, cy, 104, 0, T); g.stroke(); q = g.createRadialGradient(x, cy, 20, x, cy, 104); q.addColorStop(0, '#0d1219'); q.addColorStop(1, '#060709'); g.fillStyle = q; g.beginPath(); g.arc(x, cy, 102, 0, T); g.fill(); }
  g.strokeStyle = '#dfe5ea'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(52, 116); g.quadraticCurveTo(70, 103, 92, 101); g.quadraticCurveTo(120, 82, 148, 92); g.quadraticCurveTo(170, 98, 188, 108); g.moveTo(176, 88); g.lineTo(192, 88); g.moveTo(180, 88); g.lineTo(178, 101); g.stroke(); g.fillStyle = '#f2f4f5'; g.font = 'italic 700 27px Overpass,sans-serif'; g.fillText('GT3 RS', 121, 146);
  g.font = F(17); g.fillText('Kendaraan', 647, 66); g.font = F(15); [['Air', '90°C'], ['Oli', '102°C']].forEach(([a, b], i) => { g.textAlign = 'left'; g.fillStyle = '#9fabb5'; g.fillText(a, 578, 94 + i * 22); g.fillStyle = '#22303f'; g.fillRect(612, 90 + i * 22, 52, 6); g.fillStyle = '#e8edf0'; g.fillRect(612, 90 + i * 22, 30 + i * 4, 6); g.textAlign = 'right'; g.fillText(b, 722, 94 + i * 22); });
}
// d: rpm, gear ('R','N','1'..), kph, lamps [[nama, nyala]], limit, boost 0..1, thr 0..1
export function hidup(g, { rpm, gear, kph, lamps }) {
  const cx = 384, cy = 144, F = n => `700 ${n}px Overpass,sans-serif`; const a = Math.PI * .75 + rpm / 10000 * Math.PI * 1.5;
  g.fillStyle = '#050607'; g.fillRect(cx - 40, cy + 22, 80, 40); g.fillStyle = '#fff'; g.font = F(36); g.fillText(Math.round(kph), cx, cy + 40); g.fillStyle = '#9fb2bd'; g.font = F(13); g.fillText('km/jam', cx, cy + 66);
  g.strokeStyle = '#ffd91c'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx - Math.cos(a) * 16, cy - Math.sin(a) * 16); g.lineTo(cx + Math.cos(a) * 104, cy + Math.sin(a) * 104); g.stroke(); g.fillStyle = '#22262a'; g.beginPath(); g.arc(cx, cy, 13, 0, 7); g.fill();
  g.fillStyle = rpm > 8300 ? '#ff4a3c' : '#fff'; g.font = F(58); g.fillText(gear, 121, 200); g.font = F(19); lamps.forEach(([n, on], i) => { g.fillStyle = on ? '#ffd91c' : '#43525e'; g.fillText(n, 600 + i * 47, 158); }); if (rpm > 8300) { g.strokeStyle = '#ff3b2c'; g.lineWidth = 7; g.beginPath(); g.arc(cx, cy, 124, 0, 7); g.stroke(); }
}
