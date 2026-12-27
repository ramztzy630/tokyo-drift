// Data mobil. "sumber" menandai angka yang resmi / hasil tes; sisanya perkiraan yang dituning.
const deg = Math.PI / 180;

export const GT3RS = {
  id: 'gt3rs', hud: { aksen: '#ffd91c' }, nama: '911 GT3 RS', merek: 'Porsche', info: '525 PS · RWD · 1.450 kg',
  look: { cat: { color: [.215, .305, .405], metalness: .42, roughness: .24, envMapIntensity: 1.25 } },
  cockpit: { setir: [.36, .808, .185, .36], mata: [.36, 1.088, -.40], putar: 4.2 },
  suara: { garang: .55, gir: .25 }, knalpot: [[.06, .24, -2.26]],
  acuan: { t100: 3.2, qm: 10.9, vqm: 204, top: 296, rem: [112.65, 40.5], g: 1.16, df: [285, 860] },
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

// SF90: V8 4.0 twin-turbo + 3 motor listrik. motor.depan = dua motor as roda depan (AWD), motor.belakang = MGUK di gearbox.
export const SF90 = {
  id: 'sf90', hud: { aksen: '#ff4a34' }, nama: 'SF90 Stradale', merek: 'Ferrari', info: '1.000 PS · AWD hybrid · 1.570 kg',
  look: { cat: { color: [.025, .0255, .027], metalness: .35, roughness: .43, envMapIntensity: 1.05 } },
  cockpit: { setir: [.37, .728, .30, .36], mata: [.37, .990, -.30], putar: 4.0 },
  suara: { garang: .45, turbo: .8, listrik: 1 }, knalpot: [[.30, .575, -2.25]],
  acuan: { t100: 2.5, t200: 6.7, top: 340, rem: [100, 29.5], df: [250, 390] },
  mass: 1670 + 75, wheelbase: 2.650, trackF: 1.679, trackR: 1.652, frontWeight: 0.45, cgH: 0.42,
  inertia: [2150, 2350, 520], half: [0.985, 0.59, 2.355],
  tyre: { rF: 0.343, rR: 0.349, muF: 1.50, muR: 1.56, lat: 0.9, load: 0.055, C: 1.45, Lx: 0.28, Ly: 0.38, iW: 1.7 },
  susp: { kF: 98e3, kR: 122e3, cF: 7.8e3, cR: 9.6e3, arbF: 36e3, arbR: 20e3, travel: 0.09 },
  aero: { cda: 0.99, clF: 0.55, clR: 0.77 },
  engine: { idle: 950, limit: 8000, inertia: 0.14, turbo: 1.45, curve: [[0, 170], [1000, 300], [2000, 540], [3000, 700], [4000, 760], [5000, 790], [6000, 800], [7000, 765], [7500, 730], [8000, 640], [8400, 420]] },
  motor: { depan: { nm: 62, rasio: 9.9, kw: 72 }, belakang: { nm: 150, kw: 88 } },
  gears: [3.13, 2.19, 1.63, 1.29, 1.03, 0.84, 0.69, 0.56], final: 5.15, reverse: 3.2,
  eff: 0.86, shiftTime: 0.07, clutchCap: 1500, brake: { f: 5700, r: 3500, hand: 4000 }, drive: { rear: 1 },
};
export const SENNA = {
  id: 'senna', hud: { aksen: '#7fe3bd' }, nama: 'Senna', merek: 'McLaren', info: '800 PS · RWD · 1.198 kg',
  look: { cat: { color: [.27, .47, .365], metalness: .10, roughness: .24, envMapIntensity: .95 } },
  cockpit: { setir: [.37, .745, .270, .34], mata: [.37, 1.010, -.330], putar: 4.0 },
  suara: { garang: .85, turbo: 1, gir: .3 }, knalpot: [[0, .780, -2.03], [.0545, .690, -2.03]],
  acuan: { t100: 2.8, t200: 6.8, qm: 9.9, top: 335, rem: [200, 100], df: [250, 800] },
  mass: 1309 + 75, wheelbase: 2.670, trackF: 1.658, trackR: 1.604, frontWeight: 0.425, cgH: 0.41,
  inertia: [1750, 1950, 440], half: [0.98, 0.615, 2.372],
  tyre: { rF: 0.327, rR: 0.349, muF: 1.60, muR: 1.62, lat: 0.9, load: 0.055, C: 1.45, Lx: 0.27, Ly: 0.36, iW: 1.5 },
  susp: { kF: 105e3, kR: 128e3, cF: 7.4e3, cR: 9.2e3, arbF: 40e3, arbR: 20e3, travel: 0.085 },
  aero: { cda: 0.92, clF: 1.02, clR: 1.68 },
  engine: { idle: 1000, limit: 8300, inertia: 0.115, turbo: 1.5, curve: [[0, 160], [1000, 290], [2000, 480], [3000, 660], [4000, 740], [5500, 800], [6700, 800], [7250, 775], [8000, 670], [8500, 480]] },
  gears: [3.98, 2.61, 1.91, 1.48, 1.16, 0.91, 0.69], final: 3.42, reverse: 3.5,
  eff: 0.93, shiftTime: 0.06, clutchCap: 1500, brake: { f: 5200, r: 3300, hand: 3700 }, drive: { rear: 1 },
};
// Zonda R: mobil balap, ban slick, V12 6.0 tanpa turbo, gearbox sekuensial 6 gigi
export const ZONDA = {
  id: 'zonda', hud: { aksen: '#ff8a2c' }, nama: 'Zonda R', merek: 'Pagani', info: '750 PS · RWD · 1.070 kg',
  look: { cat: { color: [.02, .02, .022], metalness: .3, roughness: .2, envMapIntensity: 1.3 }, karbon: { roughness: .20, metalness: .35, envMapIntensity: 1.65 } },
  cockpit: { setir: [.34, .722, .285, .30], mata: [.34, .935, -.20], putar: 3.4 },
  suara: { garang: .75, gir: 1 }, knalpot: [[.049, .517, -2.36], [.049, .419, -2.36]],
  acuan: { t100: 2.7, top: 350, df: [300, 1500] },
  mass: 1070 + 110, wheelbase: 2.785, trackF: 1.700, trackR: 1.650, frontWeight: 0.45, cgH: 0.38,
  inertia: [1650, 1850, 400], half: [1.007, 0.57, 2.443],
  tyre: { rF: 0.345, rR: 0.355, muF: 1.68, muR: 1.67, lat: 0.9, load: 0.06, C: 1.5, Lx: 0.24, Ly: 0.32, iW: 1.5 },
  susp: { kF: 135e3, kR: 150e3, cF: 8.4e3, cR: 9.6e3, arbF: 48e3, arbR: 26e3, travel: 0.075 },
  aero: { cda: 0.90, clF: 1.45, clR: 2.08 },
  engine: { idle: 1150, limit: 8000, inertia: 0.10, curve: [[0, 200], [1000, 330], [2000, 480], [3000, 580], [4000, 650], [5000, 695], [5700, 710], [6500, 705], [7500, 700], [8000, 640], [8400, 430]] },
  gears: [2.92, 2.12, 1.66, 1.35, 1.13, 0.96], final: 3.12, reverse: 3.0,
  eff: 0.94, shiftTime: 0.035, clutchCap: 1300, brake: { f: 5400, r: 3500, hand: 3600 }, drive: { rear: 1 },
};
// 911 Turbo S (992): flat-6 3.745 cc twin-turbo, 650 PS @6.750, 800 Nm @2.500-4.000, AWD mekanis (PTM).
// motor.depan di sini BUKAN motor listrik: bagian tenaga mesin yang disalurkan ke as depan. "curve" adalah sisanya ke as belakang; di 6.750 putaran jumlahnya 385 + 95 kW = 650 PS.
export const TURBOS = {
  id: 'turbos', hud: { aksen: '#e9dfc8' }, nama: '911 Turbo S', merek: 'Porsche', info: '650 PS · AWD · 1.640 kg',
  look: { cat: { color: [.275, .250, .205], metalness: .02, roughness: .24, envMapIntensity: 1.0 } },
  cockpit: { setir: [.36, .808, .185, .36], mata: [.36, 1.088, -.40], putar: 4.2 },
  suara: { garang: .5, turbo: 1.25 }, knalpot: [[.415, .272, -2.27], [.532, .272, -2.27]],
  acuan: { t100: 2.7, t200: 8.9, qm: 10.5, top: 330, rem: [100, 31.5], df: [280, 170] },
  mass: 1640 + 75, wheelbase: 2.450, trackF: 1.583, trackR: 1.600, frontWeight: 0.39, cgH: 0.455,
  inertia: [2080, 2070, 520], half: [0.95, 0.655, 2.268],
  tyre: { rF: 0.343, rR: 0.361, muF: 1.46, muR: 1.46, lat: 0.9, load: 0.055, C: 1.45, Lx: 0.268, Ly: 0.38, iW: 1.7 },
  susp: { kF: 80e3, kR: 130e3, cF: 6.8e3, cR: 9.8e3, arbF: 31e3, arbR: 22e3, travel: 0.095 },
  aero: { cda: 1.02, clF: 0.16, clR: 0.29 },
  engine: { idle: 800, limit: 7200, inertia: 0.15, turbo: 1.45, curve: [[0, 140], [1000, 260], [1500, 390], [2000, 540], [2500, 640], [4000, 640], [4500, 632], [5000, 612], [6000, 580], [6750, 545], [7200, 480], [7500, 330]] },
  motor: { depan: { nm: 150, rasio: 9.6, kw: 80 } },
  gears: [4.89, 3.17, 2.15, 1.56, 1.18, 0.94, 0.76, 0.61], final: 3.02, reverse: 5.2,
  eff: 0.845, shiftTime: 0.06, clutchCap: 1500, brake: { f: 5700, r: 3200, hand: 3900 }, drive: { rear: 1 },
};
// P1: V8 3.8 twin-turbo 737 PS @7.500 & 720 Nm @4.000 + motor listrik 179 PS/260 Nm lewat gearbox = 916 PS ke roda belakang; bobot isi 1.490 kg; gaya tekan 600 kg @257 km/j (mode Race)
export const P1 = {
  id: 'p1', hud: { aksen: '#ff8a1e' }, nama: 'P1', merek: 'McLaren', info: '916 PS · RWD hybrid · 1.490 kg',
  look: { cat: { color: [.74, .185, .008], metalness: .08, roughness: .22, envMapIntensity: 1.0 } },
  cockpit: { setir: [.37, .735, .285, .34], mata: [.37, .975, -.17], putar: 4.0 },
  suara: { garang: .65, turbo: 1.35, listrik: .8 }, knalpot: [[0, .548, -2.08]],
  acuan: { t100: 2.8, t200: 6.8, qm: 9.8, top: 350, rem: [200, 116], df: [257, 600] },
  mass: 1490 + 75, wheelbase: 2.670, trackF: 1.658, trackR: 1.604, frontWeight: 0.42, cgH: 0.42,
  inertia: [1950, 2150, 480], half: [0.973, 0.594, 2.294],
  tyre: { rF: 0.327, rR: 0.3485, muF: 1.52, muR: 1.63, lat: 0.9, load: 0.055, C: 1.45, Lx: 0.27, Ly: 0.37, iW: 1.6 },
  susp: { kF: 100e3, kR: 126e3, cF: 7.5e3, cR: 9.5e3, arbF: 38e3, arbR: 20e3, travel: 0.085 },
  aero: { cda: 1.05, clF: 0.74, clR: 1.18 },
  engine: { idle: 950, limit: 8300, inertia: 0.12, turbo: 1.6, curve: [[0, 150], [1000, 280], [2000, 450], [3000, 640], [4000, 720], [5500, 715], [6500, 705], [7500, 690], [8000, 610], [8500, 430]] },
  motor: { belakang: { nm: 260, kw: 132 } },
  gears: [3.98, 2.61, 1.91, 1.48, 1.16, 0.91, 0.69], final: 3.31, reverse: 3.5,
  eff: 0.90, shiftTime: 0.06, clutchCap: 1700, brake: { f: 2250, r: 1400, hand: 3900 }, drive: { rear: 1 },
};
export const CARS = { gt3rs: GT3RS, sf90: SF90, senna: SENNA, zonda: ZONDA, turbos: TURBOS, p1: P1 };

// Dua setelan. Drift = sudut setir lebih besar, ban belakang lebih licin, diff hampir terkunci.
// Tingkat cengkeraman pilihan pemain: pengali ban depan/belakang, dan cengkeraman aspal basah.
export const GRIPS = {
  licin:   { f: 1, r: 1, wet: 0.80 },          // simulasi apa adanya
  sedang:  { f: 1.06, r: 1.15, wet: 0.90 },
  lengket: { f: 1.12, r: 1.28, wet: 0.97 },
};
export const SETUPS = {
  grip:  { lock: 38 * deg, muF: 1, muR: 1, slipX: 0.105, slipY: 0.125, preload: 90, lockPct: 0.38, final: 1, awd: 1 },
  drift: { lock: 56 * deg, muF: 0.93, muR: 0.76, slipX: 0.15, slipY: 0.17, preload: 1400, lockPct: 0.8, final: 1.08, awd: 0.22 },   // awd kecil = tenaga motor depan dipotong supaya ekor tetap bisa lepas
};
