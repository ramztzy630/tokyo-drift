// Medan kota dari dua peta jarak bertanda (1/16 m per langkah): batas yang boleh dilewati & tepi jalan (trotoar naik 10 cm)
export function medan(batas, [gw, gh, rs], SM, SJ) {
  const baca = (S, x, z) => { let u = (x - batas[0]) / rs - .5, v = (z - batas[1]) / rs - .5; u = Math.max(0, Math.min(gw - 1.001, u)); v = Math.max(0, Math.min(gh - 1.001, v)); const i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * gw + i; return ((S[k] * (1 - f) + S[k + 1] * f) * (1 - g) + (S[k + gw] * (1 - f) + S[k + gw + 1] * f) * g - 128) / 16; };
  const tinggi = (x, z, o) => {
    const d = baca(SJ, x, z); o.nx = o.nz = 0; o.ny = 1; if (d > .05) { o.h = 0; return; } if (d < -.35) { o.h = .1; return; }
    const t = (.05 - d) / .4, s = .1 * 6 * t * (1 - t) / .4; o.h = .1 * t * t * (3 - 2 * t);
    o.nx = (baca(SJ, x + .3, z) - baca(SJ, x - .3, z)) / .6 * s; o.nz = (baca(SJ, x, z + .3) - baca(SJ, x, z - .3)) / .6 * s; const l = Math.hypot(o.nx, 1, o.nz); o.nx /= l; o.ny = 1 / l; o.nz /= l;
  };
  return { sdf: (x, z) => baca(SM, x, z), jalan: (x, z) => baca(SJ, x, z), tinggi };
}

/** Geser titik lajur (x,y,z,...) yang terlalu mepet tembok ke arah ruang bebas, lalu haluskan. sela = jarak minimum pusat mobil ke tembok */
export function rapikan(p, n, sdf, sela = 1.25) {
  let ada = false; const geser = new Float32Array(n * 2); for (let k = 0; k < n; k++) { let x = p[k * 3], z = p[k * 3 + 2]; if (!(sdf(x, z) < sela)) continue; ada = true; for (let i = 0; i < 14; i++) { const d = sdf(x, z); if (d >= sela) break; const gx = sdf(x + .6, z) - sdf(x - .6, z), gz = sdf(x, z + .6) - sdf(x, z - .6), l = Math.hypot(gx, gz); if (l < 1e-3) break; const s = Math.min(.5, sela - d + .05); x += gx / l * s; z += gz / l * s; } geser[k * 2] = x - p[k * 3]; geser[k * 2 + 1] = z - p[k * 3 + 2]; }
  if (!ada) return false; const a = geser, u0 = a[0] || a[1], u1 = a[n * 2 - 2] || a[n * 2 - 1], b = new Float32Array(n * 2); for (let it = 0; it < 18; it++) { for (let k = 0; k < n; k++) for (let c = 0; c < 2; c++) { const m = (a[Math.max(0, k - 1) * 2 + c] + a[k * 2 + c] * 2 + a[Math.min(n - 1, k + 1) * 2 + c]) / 4; b[k * 2 + c] = Math.abs(m) > Math.abs(a[k * 2 + c]) ? m : a[k * 2 + c]; } a.set(b); } if (!u0) a[0] = a[1] = 0; if (!u1) a[n * 2 - 2] = a[n * 2 - 1] = 0; for (let k = 0; k < n; k++) { p[k * 3] += a[k * 2]; p[k * 3 + 2] += a[k * 2 + 1]; } return true;
}
