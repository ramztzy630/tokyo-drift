// Layar balap Zonda R. Kanvas 768x288: deret LED di atas, bilah rpm, gigi besar di tengah.
const F = n => `700 ${n}px Overpass,sans-serif`, SKALA = 9000, X0 = 26, LB = 716;
const HIJAU = '#35d07a', KUNING = '#f2c230', MERAH = '#ff4030';
export function latar(g) {
  g.fillStyle = '#05070a'; g.fillRect(0, 0, 768, 288); g.textAlign = 'center'; g.textBaseline = 'middle';
  g.strokeStyle = '#2a3138'; g.lineWidth = 2; g.strokeRect(X0, 50, LB, 40);
  g.font = F(17); for (let i = 0; i <= 9; i++) { const x = X0 + LB * i / 9; g.fillStyle = i >= 8 ? MERAH : '#93a0ab'; g.fillText(i, Math.min(738, Math.max(32, x)), 105); }
  g.fillStyle = '#1d242b'; g.fillRect(286, 122, 2, 150); g.fillRect(480, 122, 2, 150); g.fillRect(500, 196, 242, 2);
  g.fillStyle = '#7f8c97'; g.font = F(18); g.fillText('KM/JAM', 156, 214); g.fillText('GIGI', 384, 130); g.textAlign = 'left'; g.fillText('AIR', 504, 140); g.fillText('OLI', 504, 176); g.textAlign = 'center';
}
let air = 82, oli = 92;
export function hidup(g, { rpm, gear, kph, lamps, limit, thr = 0 }) {
  const f = rpm / limit, ganti = f > .965;
  for (let i = 0; i < 10; i++) { const on = f > .60 + i * .036, c = ganti ? '#4aa0ff' : i < 4 ? HIJAU : i < 7 ? KUNING : MERAH; g.fillStyle = on ? c : '#1a1f24'; g.beginPath(); g.arc(384 + (i - 4.5) * 52, 25, 13, 0, 7); g.fill(); }
  const w = (LB - 6) * Math.min(1, rpm / SKALA), n = 45, s = (LB - 6) / n;
  for (let i = 0; i < n; i++) { const r = (i + .5) / n * SKALA; g.fillStyle = i * s < w ? (r > limit * .965 ? MERAH : r > limit * .84 ? KUNING : HIJAU) : '#10151a'; g.fillRect(X0 + 3 + i * s, 53, s - 3, 34); }
  g.fillStyle = ganti ? MERAH : '#fff'; g.font = F(136); g.fillText(gear, 384, 212);
  g.fillStyle = '#fff'; g.font = F(76); g.fillText(Math.round(kph), 156, 166); g.fillStyle = '#c3ccd4'; g.font = F(26); g.fillText(Math.round(rpm / 10) * 10, 156, 250);
  // suhu naik perlahan mengikuti beban
  air += (82 + 14 * f * (.4 + .6 * thr) - air) * .004; oli += (92 + 26 * f * (.4 + .6 * thr) - oli) * .003;
  g.textAlign = 'right'; g.font = F(30); g.fillStyle = air > 94 ? KUNING : '#bfe6ff'; g.fillText(air.toFixed(0) + '°C', 740, 141); g.fillStyle = oli > 114 ? KUNING : '#bfe6ff'; g.fillText(oli.toFixed(0) + '°C', 740, 177);
  g.textAlign = 'center'; g.font = F(20); const m = lamps.length, lw = 242 / m; lamps.forEach(([t, on], i) => { const x = 500 + lw * (i + .5); g.fillStyle = on ? KUNING : '#151b21'; g.fillRect(x - lw / 2 + 3, 216, lw - 6, 44); g.fillStyle = on ? '#141002' : '#56636e'; g.fillText(t, x, 239); });
}
