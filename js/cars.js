// Data mobil. "sumber" menandai angka yang resmi / hasil tes; sisanya perkiraan yang dituning.
const deg = Math.PI / 180;

export const GT3RS = {
  nama: '911 GT3 RS',
  mass: 1450 + 75,                 // DIN + pengemudi
  wheelbase: 2.457, trackF: 1.630, trackR: 1.582,
  frontWeight: 0.40, cgH: 0.455,
  inertia: [1950, 2100, 480],      // pitch, yaw, roll (kg m2)
  half: [0.95, 0.60, 2.286],       // setengah lebar, tinggi, panjang
  tyre: { rF: 0.350, rR: 0.367, muF: 1.46, muR: 1.56, lat: 0.9, load: 0.055, C: 1.45, Lx: 0.28, Ly: 0.38, iW: 1.6 },
  susp: { kF: 82e3, kR: 122e3, cF: 6.6e3, cR: 9.4e3, arbF: 34e3, arbR: 16e3, travel: 0.09 },
  aero: { cda: 0.98, clF: 0.68, clR: 1.53 },   // downforce 860 kg @285 km/j (resmi)
  engine: {
    idle: 950, limit: 9000, inertia: 0.13,
    curve: [[0, 150], [1000, 250], [2000, 330], [3000, 378], [4000, 408], [5000, 432], [6300, 465], [7000, 457], [8000, 446], [8500, 434], [9000, 402], [9400, 300]],
  },
  gears: [3.75, 2.38, 1.72, 1.34, 1.11, 0.96, 0.84], final: 4.54, reverse: 3.42,
  eff: 0.92, shiftTime: 0.09, clutchCap: 950,
  brake: { f: 4700, r: 2900, hand: 3600 },
  drive: { rear: 1 },
};

// Dua setelan. Drift = sudut setir lebih besar, ban belakang lebih licin, diff hampir terkunci.
// Tingkat cengkeraman pilihan pemain: pengali ban depan/belakang, dan cengkeraman aspal basah.
export const GRIPS = {
  licin:   { f: 1, r: 1, wet: 0.80 },          // simulasi apa adanya
  sedang:  { f: 1.06, r: 1.15, wet: 0.90 },
  lengket: { f: 1.12, r: 1.28, wet: 0.97 },
};
export const SETUPS = {
  grip:  { lock: 38 * deg, muF: 1, muR: 1, slipX: 0.105, slipY: 0.125, preload: 90, lockPct: 0.38, final: 1 },
  drift: { lock: 56 * deg, muF: 0.93, muR: 0.76, slipX: 0.15, slipY: 0.17, preload: 1400, lockPct: 0.8, final: 1.08 },
};
