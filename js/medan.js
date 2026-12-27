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
