// Simulasi mobil 3D: benda tegar 6 derajat bebas, 4 suspensi, ban gabungan, kopling, gearbox, LSD, aero.
// Sumbu badan: x = kiri, y = atas, z = depan. Setir positif = belok kiri. Tidak bergantung pada three.js.
const G = 9.81, RPM = 60 / (2 * Math.PI);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const smooth = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };

/** suhu ban -> cengkeraman: dingin sedikit licin, 65-105 C terbaik, di atas itu meleleh */
export const panas = T => T < 65 ? .94 + .06 * smooth(20, 65, T) : 1 - .13 * smooth(105, 180, T);
/** setelan suspensi: k pegas, c peredam, a batang anti-guling */
export const SUSP = { empuk: { k: .72, c: .82, a: .55 }, standar: { k: 1, c: 1, a: 1 }, balap: { k: 1.35, c: 1.25, a: 1.3 } };

export const flatGround = { sample(x, z, out) { out.h = 0; out.nx = 0; out.ny = 1; out.nz = 0; out.mu = 1; } };

export const defaultAssist = () => ({ abs: true, tc: true, esc: true, counter: 0.9, auto: true, speedSteer: true, spin: 0 });   // spin: penahan putar 0..1

export class Car {
  constructor(spec, setup, ground = flatGround) {
    this.ground = ground;
    this.assist = defaultAssist();
    this.pos = [0, 0, 0]; this.vel = [0, 0, 0]; this.q = [0, 0, 0, 1]; this.w = [0, 0, 0];
    this.R = new Float64Array(9);          // kolom: x,y,z badan di dunia
    this.g = { h: 0, nx: 0, ny: 1, nz: 0, mu: 1 };
    this.colliders = null;
    this.configure(spec, setup);
    this.reset(0, 0, 0);
  }

  configure(spec, setup, grip = { f: 1, r: 1 }) {
    this.s = spec; this.setup = setup;
    const b = spec.wheelbase * spec.frontWeight, a = spec.wheelbase - b; // a: CG ke as depan
    this.a = a; this.b = b;
    const m = spec.mass, B = Math.tan(Math.PI / (2 * spec.tyre.C));
    this.B = B;
    this.finalDrive = spec.final * setup.final;
    const old = this.wheels;
    this.wheels = [0, 1, 2, 3].map(i => {
      const front = i < 2, left = i % 2 === 0, S = spec.susp, r = front ? spec.tyre.rF : spec.tyre.rR;
      const ks = setup.susp || SUSP.standar, k = (front ? S.kF : S.kR) * ks.k, Fz0 = m * G * (front ? b : a) / spec.wheelbase / 2;
      const w = {
        front, left, r, k, Fz0,
        c: (front ? S.cF : S.cR) * ks.c, arb: (front ? S.arbF : S.arbR) * ks.a,
        x: (left ? 1 : -1) * (front ? spec.trackF : spec.trackR) / 2, z: front ? a : -b,
        mount: r - spec.cgH + 0.3, rest: 0.3 + Fz0 / k, // panjang pegas bebas
        mu: (front ? spec.tyre.muF : spec.tyre.muR) * (front ? setup.muF * grip.f : setup.muR * grip.r),
        om: 0, zx: 0, zy: 0, comp: Fz0 / k, len: 0.3, Fz: Fz0, Fx: 0, Fy: 0, kappa: 0, alpha: 0, slip: 0, slipV: 0,
        spin: 0, steer: 0, abs: 1, ground: true, cx: 0, cy: 0, cz: 0, mug: 1, T: 75,
      };
      if (old) { w.om = old[i].om; w.spin = old[i].spin; w.T = old[i].T; }
      return w;
    });
  }

  reset(x, z, yaw, speed = 0) {
    const g = this.g; this.ground.sample(x, z, g);
    this.pos = [x, g.h + this.s.cgH, z];
    this.q = [0, Math.sin(yaw / 2), 0, Math.cos(yaw / 2)];
    this.vel = [Math.sin(yaw) * speed, 0, Math.cos(yaw) * speed];
    this.w = [0, 0, 0];
    this.gear = 1; this.shiftT = 0; this.autoWait = 0; this.steer = 0; this.tcCut = 1; this.reverse = false;
    this.we = Math.max(this.s.engine.idle, 0) / RPM; this.thr = 0; this.beta = 0; this.speed = speed; this.kph = speed * 3.6;
    this.ax = 0; this.ay = 0; this.hit = 0; this.limiter = 0; this.clutchTorque = 0; this.boost = 0;
    for (const w of this.wheels) { w.om = speed / w.r; w.zx = w.zy = 0; w.abs = 1; w.T = 75; }
    if (speed > 0) while (this.gear < this.s.gears.length && this.rpmAt(this.gear, speed) > this.s.engine.limit * .845) this.gear++;
    if (speed > 0) this.we = Math.max(this.we, this.rpmAt(this.gear, speed) / RPM);
    this.updateR();
  }

  get rpm() { return this.we * RPM; }
  rpmAt(gear, v) { return v / this.s.tyre.rR * this.s.gears[gear - 1] * this.finalDrive * RPM; }
  ratio() { return this.gear === 0 ? 0 : this.gear < 0 ? -this.s.reverse * this.finalDrive : this.s.gears[this.gear - 1] * this.finalDrive; }

  torqueAt(rpm) {
    const c = this.s.engine.curve;
    for (let i = 1; i < c.length; i++) if (rpm < c[i][0]) {
      const t = (rpm - c[i - 1][0]) / (c[i][0] - c[i - 1][0]);
      return c[i - 1][1] + (c[i][1] - c[i - 1][1]) * t;
    }
    return c[c.length - 1][1];
  }

  shift(d) {
    if (this.shiftT > 0) return false;
    const n = clamp(this.gear + d, -1, this.s.gears.length);
    if (n === this.gear) return false;
    if (d < 0 && n > 0 && this.rpmAt(n, Math.abs(this.vz || 0)) > this.s.engine.limit + 150) return false; // lindungi mesin
    if (n < 0 && this.speed > 3) return false;
    this.gear = n; this.shiftT = this.s.shiftTime; return true;
  }

  updateR() {
    const [x, y, z, w] = this.q, R = this.R;
    R[0] = 1 - 2 * (y * y + z * z); R[1] = 2 * (x * y + w * z); R[2] = 2 * (x * z - w * y);
    R[3] = 2 * (x * y - w * z); R[4] = 1 - 2 * (x * x + z * z); R[5] = 2 * (y * z + w * x);
    R[6] = 2 * (x * z + w * y); R[7] = 2 * (y * z - w * x); R[8] = 1 - 2 * (x * x + y * y);
  }

  // input: { steer -1..1, throttle 0..1, brake 0..1, hand 0..1, clutch 0..1 (1 = diinjak) }
  step(dt, inp) {
    const S = this.s, R = this.R, W = this.wheels, V = this.vel, P = this.pos, A = this.assist, set = this.setup;
    const wx = R[0] * this.w[0] + R[3] * this.w[1] + R[6] * this.w[2];   // kecepatan sudut di dunia
    const wy = R[1] * this.w[0] + R[4] * this.w[1] + R[7] * this.w[2];
    const wz = R[2] * this.w[0] + R[5] * this.w[1] + R[8] * this.w[2];
    const vx = V[0] * R[0] + V[1] * R[1] + V[2] * R[2];                  // kecepatan di badan
    const vz = V[0] * R[6] + V[1] * R[7] + V[2] * R[8];
    this.vx = vx; this.vz = vz;
    this.speed = Math.hypot(V[0], V[1], V[2]); this.kph = this.speed * 3.6;
    this.beta = this.speed > 1.5 ? Math.atan2(vx, Math.abs(vz)) : 0;     // positif = badan hanyut ke kiri

    // ---------- setir ----------
    const yawR = this.w[1], u = Math.max(Math.abs(vz), 0.5);
    let range = set.lock;
    if (A.speedSteer) range = Math.min(set.lock, Math.atan(S.wheelbase * 13.5 / (u * u)) + set.slipY * 1.25);
    let target = clamp(inp.steer, -1, 1) * range;
    if (A.counter > 0 && vz > 3) {           // efek caster: roda depan ikut arah laju saat belakang lepas
      const rear = Math.atan2(vx - this.b * yawR, u), front = Math.atan2(vx + this.a * yawR, u);
      target += front * A.counter * smooth(0.07, 0.22, Math.abs(rear));
    }
    target = clamp(target, -set.lock, set.lock);
    this.steer += clamp(target - this.steer, -7.5 * dt, 7.5 * dt);

    // ---------- transmisi ----------
    const thrIn = clamp(inp.throttle, 0, 1), brk = clamp(inp.brake, 0, 1), hand = clamp(inp.hand || 0, 0, 1);
    const wl = W[2], wr = W[3];
    if (this.shiftT > 0) this.shiftT -= dt;
    if (A.auto && this.gear > 0 && this.shiftT <= 0) {
      this.autoWait -= dt;
      const rGround = this.rpmAt(this.gear, u), sliding = Math.abs(this.beta) > 0.2;
      const kL = S.engine.limit / 9000, up = kL * (sliding ? 8850 : 5200 + 3650 * smooth(0.25, 0.9, thrIn)), down = kL * (sliding ? 2600 : 2000 + 3000 * smooth(0.3, 1, Math.max(thrIn, brk)));
      this.limT = this.limiter > 0 ? (this.limT || 0) + dt : Math.max(0, (this.limT || 0) - dt);
      if (this.gear === 1 && this.limT > 0.3 && !inp.clutch && hand < 0.1) { this.shift(1); this.autoWait = 0.6; this.limT = 0; }  // jangan mentok di gigi 1
      if (this.autoWait <= 0) {
        if (this.rpm > up && rGround > up * (sliding ? 0.5 : 0.86) && this.gear < S.gears.length && !inp.clutch && hand < 0.1) { this.shift(1); this.autoWait = 0.35; }
        else if (this.gear > 1 && rGround < down && this.rpmAt(this.gear - 1, u) < 7900 * kL) { this.shift(-1); this.autoWait = 0.22; }
      }
    }
    const N = this.ratio(), rpm = this.rpm, E = S.engine;
    const wd = (wl.om + wr.om) / 2, wg = wd * N;
    // traction control
    const kr = Math.max(wl.kappa, wr.kappa) * Math.sign(N || 1), tcOn = A.tc && Math.abs(vz) < 90;
    if (tcOn) this.tcCut = clamp(this.tcCut + (set.slipX * 0.95 - kr) * 60 * dt, 0.04, 1); else this.tcCut = 1;
    let thr = thrIn * this.tcCut * (this.escCut || 1);
    if (this.shiftT > 0) thr *= 0.35;
    if (rpm > E.limit) this.limiter = 0.035; else if (this.limiter > 0) this.limiter -= dt;
    if (this.limiter > 0) thr = 0;
    if (rpm < E.idle) thr = Math.max(thr, clamp((E.idle - rpm) / 250, 0, 0.5));
    this.thr = thr;
    // turbo: torsi di atas tekanan atmosfer datang terlambat; motor listrik mengisi celahnya
    let puncak = this.torqueAt(rpm); if (E.turbo) { const t = thr * smooth(1200, 3400, rpm); this.boost += (t - this.boost) * Math.min(1, dt * (t > this.boost ? 5.5 : 9)); puncak *= 1 / E.turbo + (1 - 1 / E.turbo) * this.boost; }
    const Mo = S.motor; if (Mo?.belakang && rpm < E.limit) puncak += Math.min(Mo.belakang.nm, Mo.belakang.kw * 1000 / Math.max(50, this.we)) * (this.shiftT > 0 ? .5 : 1);
    const drag = 22 + rpm * 0.0072, Te = thr * (puncak + drag) - drag;
    // kopling: torsi pas untuk menyamakan putaran, dibatasi kapasitas gesek
    let cap = 0;
    if (N !== 0) {
      const eng = 1500 + 4300 * thrIn;                     // putaran saat kopling menggigit waktu start
      const wgA = wg * RPM;
      cap = wgA > eng * 0.8 ? 1 : clamp((rpm - E.idle * 1.08) / (eng - E.idle * 1.08), 0, 1);
      if (thrIn < 0.02 && wgA < 1100) cap = 0;
      cap *= S.clutchCap * (1 - clamp(inp.clutch || 0, 0, 1)) * (hand > 0.15 ? 0 : 1) * (this.shiftT > 0 ? 0.55 : 1);
    }
    const Id = N !== 0 ? 2 * S.tyre.iW / (N * N) : 1;
    const Tc = clamp((this.we + Te / E.inertia * dt - wg) / (dt * (1 / E.inertia + 1 / Id)), -cap, cap);
    this.we = Math.max(this.we + (Te - Tc) / E.inertia * dt, 30);
    this.clutchTorque = Tc;
    const Ta = Tc * N * S.eff;
    const lockT = clamp((wl.om - wr.om) * S.tyre.iW / (2 * dt), -(set.preload + set.lockPct * Math.abs(Ta)), set.preload + set.lockPct * Math.abs(Ta));

    let Td = 0; if (Mo?.depan && this.gear > 0 && thrIn > 0 && !inp.clutch) { const om = Math.max(5, (W[0].om + W[1].om) / 2); Td = Math.min(Mo.depan.nm * Mo.depan.rasio, Mo.depan.kw * 1000 / om) * thrIn * (this.escCut || 1) * (set.awd ?? 1) * clamp(1.6 - Math.max(W[0].kappa, W[1].kappa) / set.slipX, 0, 1); }

    // ---------- stabilitas (ESC) ----------
    let escBrakeL = 0, escBrakeR = 0; this.escCut = 1;
    if (A.esc && vz > 8) {
      const over = Math.abs(this.beta) - 0.09;
      if (over > 0) { const f = clamp(over * 9, 0, 1); this.escCut = 1 - 0.9 * f; if (this.beta > 0) escBrakeL = f * 2400; else escBrakeR = f * 2400; }
    }

    // ---------- penahan putar: drift tetap bisa lebar, tapi tidak sampai berbalik ----------
    let spinT = 0;
    if (A.spin > 0 && vz > 2.5) {
      const s = Math.sign(this.beta), open = -yawR * s, near = smooth(0.55, 1.15, Math.abs(this.beta) + Math.max(0, open) * 0.20);
      if (near > 0) { spinT = s * A.spin * near * (1800 + 9500 * Math.max(0, open) + 12000 * Math.max(0, Math.abs(this.beta) - 0.8)); this.escCut = 1 - 0.55 * A.spin * smooth(0.7, 1.15, Math.abs(this.beta)); }
    }

    // ---------- gaya ----------
    let Fx = 0, Fy = -S.mass * G, Fz = 0, Tx = R[3] * spinT, Ty = R[4] * spinT, Tz = R[5] * spinT;
    const q = 0.6 * this.speed * this.speed;
    if (this.speed > 0.1) { const d = q * S.aero.cda / this.speed; Fx -= d * V[0]; Fy -= d * V[1]; Fz -= d * V[2]; }
    const qz = 0.6 * vz * vz, df = qz * S.aero.clF, dr = qz * S.aero.clR;
    Fx -= R[3] * (df + dr); Fy -= R[4] * (df + dr); Fz -= R[5] * (df + dr);
    const pitchAero = df * this.a - dr * this.b;                       // torsi badan sumbu x
    Tx += R[0] * pitchAero; Ty += R[1] * pitchAero; Tz += R[2] * pitchAero;

    const arbF = (W[0].comp - W[1].comp), arbR = (W[2].comp - W[3].comp), g = this.g;
    for (let i = 0; i < 4; i++) {
      const w = W[i], T = S.tyre;
      const mx = P[0] + R[0] * w.x + R[3] * w.mount + R[6] * w.z;
      const my = P[1] + R[1] * w.x + R[4] * w.mount + R[7] * w.z;
      const mz = P[2] + R[2] * w.x + R[5] * w.mount + R[8] * w.z;
      this.ground.sample(mx, mz, g);
      const cosn = Math.max(0.2, R[3] * g.nx + R[4] * g.ny + R[5] * g.nz);
      const d = (my - g.h) * g.ny / cosn, len = d - w.r;
      const comp = w.rest - len;
      w.len = Math.max(Math.min(len, w.rest), 0.12); w.mug = g.mu;
      const sa = w.front ? this.steer : 0;
      w.steer = sa;
      let Fn = 0;
      // torsi roda
      let drive = w.front ? Td : Ta / 2 + (w.left ? -lockT : lockT);
      let Tb = (w.front ? S.brake.f : S.brake.r) * brk * (A.abs ? w.abs : 1) + (w.front ? 0 : S.brake.hand * hand);
      if (w.front) Tb += w.left ? escBrakeL : escBrakeR;
      if (comp <= 0) { w.ground = false; w.comp = 0; w.Fz = w.Fx = w.Fy = 0; w.zx = w.zy = 0; w.kappa = w.alpha = w.slip = w.slipV = 0; }
      else {
        w.ground = true;
        const cx = mx - R[3] * d, cy = my - R[4] * d, cz = mz - R[5] * d;
        w.cx = cx; w.cy = cy; w.cz = cz;
        const rx = cx - P[0], ry = cy - P[1], rz = cz - P[2];
        const pvx = V[0] + wy * rz - wz * ry, pvy = V[1] + wz * rx - wx * rz, pvz = V[2] + wx * ry - wy * rx;
        const vn = pvx * g.nx + pvy * g.ny + pvz * g.nz;
        Fn = w.k * comp - w.c * vn * (vn > 0 ? 1.25 : 0.85) + w.arb * (w.front ? arbF : arbR) * (w.left ? 1 : -1);
        const bump = comp - (w.rest - 0.3 + S.susp.travel); if (bump > 0) Fn += bump * w.k * 5;
        Fn = clamp(Fn, 0, 30000);
        w.comp = comp; w.Fz = Fn;
        // arah roda di bidang tanah
        const cs = Math.cos(sa), sn = Math.sin(sa);
        let fx = R[6] * cs + R[0] * sn, fy = R[7] * cs + R[1] * sn, fz = R[8] * cs + R[2] * sn;
        const fn = fx * g.nx + fy * g.ny + fz * g.nz; fx -= fn * g.nx; fy -= fn * g.ny; fz -= fn * g.nz;
        const il = 1 / Math.hypot(fx, fy, fz); fx *= il; fy *= il; fz *= il;
        const sx = g.ny * fz - g.nz * fy, sy = g.nz * fx - g.nx * fz, sz = g.nx * fy - g.ny * fx;
        const Vx = pvx * fx + pvy * fy + pvz * fz, Vy = pvx * sx + pvy * sy + pvz * sz;
        const Vsx = w.om * w.r - Vx, Vsy = -Vy, Vr = Math.max(Math.abs(Vx), Math.abs(w.om * w.r));
        // slip dengan panjang relaksasi: stabil sampai kecepatan nol
        w.zx = (w.zx + dt * Vsx) / (1 + dt * Vr / T.Lx);
        w.zy = (w.zy + dt * Vsy) / (1 + dt * Vr / T.Ly);
        let nx = w.zx / T.Lx / set.slipX, ny = w.zy / T.Ly / set.slipY, n = Math.hypot(nx, ny);
        const lim = 9; if (n > lim) { const f = lim / n; w.zx *= f; w.zy *= f; nx *= f; ny *= f; n = lim; }
        const mu = w.mu * g.mu * panas(w.T) * (1 - T.load * (Fn / w.Fz0 - 1));
        const Fm = Math.max(mu, 0.3) * Fn;
        const mag = n > 1e-6 ? Fm * Math.sin(T.C * Math.atan(this.B * n)) / n : 0;
        let Fl = mag * nx, Fs = mag * ny * T.lat;
        const low = Math.exp(-Vr * 1.2);                               // peredam saat hampir berhenti
        if (low > 0.01) { Fl += 2200 * low * Vsx; Fs += 5200 * low * Vsy; const f = Math.hypot(Fl, Fs); if (f > Fm && f > 0) { Fl *= Fm / f; Fs *= Fm / f; } }
        w.Fx = Fl; w.Fy = Fs; w.kappa = w.zx / T.Lx; w.alpha = w.zy / T.Ly; w.slip = n; w.slipV = Math.hypot(Vsx, Vsy);
        // suhu ban: naik karena gesekan & gulir, turun karena angin; aspal basah mendinginkan
        w.T = clamp(w.T + dt * (Math.hypot(Fl, Fs) * w.slipV * 1.9e-4 + Fn * Math.abs(Vx) * 1.1e-5 - (w.T - 28) * (.012 + Math.abs(Vx) * (g.mu < .97 ? .0009 : .0006))), 20, 190);
        const roll = 0.012 * Fn * clamp(Vx, -1, 1);
        const ax = fx * (Fl - roll) + sx * Fs + g.nx * Fn, ay = fy * (Fl - roll) + sy * Fs + g.ny * Fn, az = fz * (Fl - roll) + sz * Fs + g.nz * Fn;
        Fx += ax; Fy += ay; Fz += az;
        Tx += ry * az - rz * ay; Ty += rz * ax - rx * az; Tz += rx * ay - ry * ax;
        // ABS per roda
        if (A.abs && brk > 0 && this.speed > 2.5) { const over = -w.kappa * Math.sign(Vx || 1) - set.slipX * 0.95; w.abs = clamp(w.abs - over * 90 * dt, 0.08, 1); } else w.abs = 1;
      }
      w.om += (drive - w.Fx * w.r) / T.iW * dt;
      const db = Tb / T.iW * dt; w.om = Math.abs(w.om) <= db ? 0 : w.om - Math.sign(w.om) * db;
      w.spin = (w.spin + w.om * dt) % (Math.PI * 2);
    }

    // ---------- integrasi ----------
    const im = 1 / S.mass;
    const f = 1 - Math.exp(-dt * 12);
    this.ax += ((Fx * R[6] + (Fy + S.mass * G) * R[7] + Fz * R[8]) * im - this.ax) * f;  // maju
    this.ay += ((Fx * R[0] + (Fy + S.mass * G) * R[1] + Fz * R[2]) * im - this.ay) * f;  // kiri
    V[0] += Fx * im * dt; V[1] += Fy * im * dt; V[2] += Fz * im * dt;
    const bx = Tx * R[0] + Ty * R[1] + Tz * R[2], by = Tx * R[3] + Ty * R[4] + Tz * R[5], bz = Tx * R[6] + Ty * R[7] + Tz * R[8];
    const I = S.inertia, o = this.w;
    const o0 = o[0] + (bx - (I[2] - I[1]) * o[1] * o[2]) / I[0] * dt;
    const o1 = o[1] + (by - (I[0] - I[2]) * o[2] * o[0]) / I[1] * dt;
    const o2 = o[2] + (bz - (I[1] - I[0]) * o[0] * o[1]) / I[2] * dt;
    o[0] = o0; o[1] = o1; o[2] = o2;
    P[0] += V[0] * dt; P[1] += V[1] * dt; P[2] += V[2] * dt;
    const Q = this.q, h = dt / 2, [x, y, z, w] = Q;
    Q[0] = x + h * (w * o0 + y * o2 - z * o1); Q[1] = y + h * (w * o1 + z * o0 - x * o2);
    Q[2] = z + h * (w * o2 + x * o1 - y * o0); Q[3] = w - h * (x * o0 + y * o1 + z * o2);
    const iq = 1 / Math.hypot(Q[0], Q[1], Q[2], Q[3]); Q[0] *= iq; Q[1] *= iq; Q[2] *= iq; Q[3] *= iq;
    this.updateR();
    if (this.colliders) this.collide();
  }

  // Tabrakan datar: tepi mobil lawan kotak {x,z,hx,hz,c,s} dan tiang {x,z,r}
  collide() {
    const H = this.s.half, R = this.R, P = this.pos, sdf = this.colliders.sdf;
    // kota: peta jarak bertanda (positif = boleh dilewati); cukup diperiksa kalau dekat tembok
    if (sdf && sdf(P[0], P[2]) < 3.2) for (let k = 0; k < 24; k++) {
      // 9 titik per sisi + 3 di tiap bumper (jarak sekitar 0,5 m), supaya pilar sempit tidak lolos di antaranya
      const lx = k < 18 ? (k % 2 ? 1 : -1) * H[0] : ((k - 18) % 3 - 1) * H[0] * .5, lz = k < 18 ? H[2] * ((k >> 1) / 4 - 1) : k < 21 ? H[2] : -H[2], x = P[0] + R[0] * lx + R[6] * lz, z = P[2] + R[2] * lx + R[8] * lz, d = sdf(x, z);
      if (d < 0) this.bounce(x, z, sdf(x + 0.4, z) - sdf(x - 0.4, z), sdf(x, z + 0.4) - sdf(x, z - 0.4), Math.min(-d, 0.5));
    }
    for (const b of this.colliders.boxes) {
      const reach = Math.hypot(b.hx, b.hz) + 2.6, ddx = P[0] - b.x, ddz = P[2] - b.z;
      if (ddx * ddx + ddz * ddz > reach * reach) continue;
      for (let k = 0; k < 10; k++) {
        const lx = (k % 2 ? 1 : -1) * H[0], lz = H[2] * ((k >> 1) / 2 - 1);
        const px = P[0] + R[0] * lx + R[6] * lz, pz = P[2] + R[2] * lx + R[8] * lz;
        const dx = px - b.x, dz = pz - b.z, u = dx * b.c - dz * b.s, v = dx * b.s + dz * b.c;
        const ou = b.hx - Math.abs(u), ov = b.hz - Math.abs(v);
        if (ou <= 0 || ov <= 0) continue;
        let nu = 0, nv = 0, pen; if (ou < ov) { nu = Math.sign(u) || 1; pen = ou; } else { nv = Math.sign(v) || 1; pen = ov; }
        this.bounce(px, pz, nu * b.c + nv * b.s, -nu * b.s + nv * b.c, pen);
      }
      // sudut kotak yang masuk ke badan mobil
      for (let k = 0; k < 4; k++) {
        const u = (k & 1 ? 1 : -1) * b.hx, v = (k & 2 ? 1 : -1) * b.hz;
        this.poke(b.x + u * b.c + v * b.s, b.z - u * b.s + v * b.c, 0);
      }
    }
    for (const c of this.colliders.posts) if (Math.abs(P[0] - c.x) < 3 && Math.abs(P[2] - c.z) < 3) this.poke(c.x, c.z, c.r);
  }
  poke(x, z, r) {
    const H = this.s.half, R = this.R, dx = x - this.pos[0], dz = z - this.pos[2];
    const lx = dx * R[0] + dz * R[2], lz = dx * R[6] + dz * R[8], ox = H[0] + r - Math.abs(lx), oz = H[2] + r - Math.abs(lz);
    if (ox <= 0 || oz <= 0) return;
    let a = 0, b = 0, pen; if (ox < oz) { a = -(Math.sign(lx) || 1); pen = ox; } else { b = -(Math.sign(lz) || 1); pen = oz; }
    this.bounce(x, z, a * R[0] + b * R[6], a * R[2] + b * R[8], pen);
  }
  bounce(px, pz, nx, nz, pen) {
    const P = this.pos, V = this.vel, l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l;
    P[0] += nx * pen * 0.6; P[2] += nz * pen * 0.6;
    const rx = px - P[0], rz = pz - P[2], wy = this.w[1], im = 1 / this.s.mass, iy = 1 / this.s.inertia[1];
    const vx = V[0] + wy * rz, vz = V[2] - wy * rx, vn = vx * nx + vz * nz;
    if (vn >= 0) return;
    const rn = rz * nx - rx * nz, j = -1.18 * vn / (im + rn * rn * iy);
    const tx = -nz, tz = nx, vt = vx * tx + vz * tz, rt = rz * tx - rx * tz, jt = clamp(-vt / (im + rt * rt * iy), -0.32 * j, 0.32 * j);
    V[0] += (nx * j + tx * jt) * im; V[2] += (nz * j + tz * jt) * im;
    this.w[1] += (rn * j + rt * jt) * iy;
    this.hit = Math.max(this.hit, -vn);
  }
}
