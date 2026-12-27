// Input: sentuh, keyboard, gamepad. Keluaran sudah dihaluskan untuk fisika.
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
export class Controls {
  constructor(stage, toLocal, onAction) {
    this.toLocal = toLocal; this.on = onAction; this.keys = {}; this.t = { steer: 0, gas: 0, brake: 0, hand: 0, clutch: 0 }; this.out = { steer: 0, throttle: 0, brake: 0, hand: 0, clutch: 0 };
    this.ptr = new Map(); this.touch = matchMedia('(pointer:coarse)').matches; this.padBtn = []; this.rev = 0; this.sens = 1;
    const $ = i => document.getElementById(i), pad = $('pad'), knob = $('knob');
    const bind = (el, f) => { const end = e => { if (!this.ptr.has(e.pointerId) || this.ptr.get(e.pointerId).el !== el) return; f(e, 'up', this.ptr.get(e.pointerId)); this.ptr.delete(e.pointerId); el.classList.remove('on'); };
      el.addEventListener('pointerdown', e => { e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch {} const s = { el, p: this.toLocal(e) }; this.ptr.set(e.pointerId, s); el.classList.add('on'); f(e, 'down', s); });
      el.addEventListener('pointermove', e => { const s = this.ptr.get(e.pointerId); if (s && s.el === el) f(e, 'move', s); }); el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end); el.addEventListener('lostpointercapture', end); };
    bind(pad, (e, k, s) => { if (k === 'up') { this.t.steer = 0; knob.style.transform = ''; return; } const p = this.toLocal(e), R = 92 / this.sens, d = p[0] - s.p[0]; if (Math.abs(d) > R) s.p[0] = p[0] - Math.sign(d) * R; const v = cl(d / R, -1, 1); this.t.steer = -Math.sign(v) * Math.pow(Math.abs(v), 1.25); knob.style.transform = `translateX(${v * 64}px)`; });
    const pedal = (id, key) => { const el = $(id), fill = el.querySelector('i'); bind(el, (e, k) => { let v = 0; if (k !== 'up') { const p = this.toLocal(e), r = this.rect(el); v = cl(.35 + (r.b - p[1]) / (r.b - r.t) * .95, .3, 1); } this.t[key] = v; fill.style.transform = `scaleY(${v})`; }); };
    pedal('gas', 'gas'); pedal('rem', 'brake');
    for (const [id, key] of [['hand', 'hand'], ['kick', 'clutch']]) bind($(id), (e, k) => { this.t[key] = k === 'up' ? 0 : 1; });
    addEventListener('keydown', e => { if (e.target.closest?.('input,select')) return; if (/^(Arrow|Space)/.test(e.code)) e.preventDefault(); if (e.repeat) return; this.keys[e.code] = 1; const a = { KeyC: 'cam', KeyR: 'reset', KeyE: 'up', KeyQ: 'down', Escape: 'menu', KeyP: 'menu' }[e.code]; if (a) this.on(a); });
    addEventListener('keyup', e => { this.keys[e.code] = 0; }); addEventListener('blur', () => { this.keys = {}; });
  }
  // kotak elemen dalam koordinat panggung (panggung bisa diputar 90 derajat di HP tegak)
  rect(el) { const r = el.getBoundingClientRect(), a = this.toLocal({ clientX: r.left, clientY: r.top }), b = this.toLocal({ clientX: r.right, clientY: r.bottom }); return { t: Math.min(a[1], b[1]), b: Math.max(a[1], b[1]) }; }
  release() { this.keys = {}; for (const s of this.ptr.values()) s.el.classList.remove('on'); this.ptr.clear(); for (const k in this.t) this.t[k] = 0; for (const e of document.querySelectorAll('.ped i')) e.style.transform = 'scaleY(0)'; document.getElementById('knob').style.transform = ''; }
  update(dt, car) {
    const k = this.keys, t = this.t; let steer = t.steer, gas = t.gas, brake = t.brake, hand = t.hand, clutch = t.clutch, digital = false;
    const kl = (k.ArrowLeft || k.KeyA ? 1 : 0) - (k.ArrowRight || k.KeyD ? 1 : 0); if (kl) { steer = kl; digital = true; }
    if (k.ArrowUp || k.KeyW) gas = 1; if (k.ArrowDown || k.KeyS) brake = 1; if (k.Space) hand = 1; if (k.ShiftLeft || k.ShiftRight) clutch = 1;
    let gp = null; try { gp = [...(navigator.getGamepads?.() || [])].find(Boolean); } catch {}
    if (gp) { const x = gp.axes[0] || 0; if (Math.abs(x) > .06) { steer = -Math.sign(x) * Math.pow((Math.abs(x) - .06) / .94, 1.4); digital = false; } const b = i => gp.buttons[i]?.value || 0; gas = Math.max(gas, b(7)); brake = Math.max(brake, b(6)); hand = Math.max(hand, b(0)); clutch = Math.max(clutch, b(1)); [[3, 'cam'], [5, 'up'], [4, 'down'], [9, 'menu'], [8, 'reset']].forEach(([i, a]) => { const p = b(i) > .5; if (p && !this.padBtn[i]) this.on(a); this.padBtn[i] = p; }); }
    const o = this.out, back = Math.sign(steer) !== Math.sign(o.steer) || Math.abs(steer) < Math.abs(o.steer), rate = digital ? (back ? 5.5 : 2.6) : 12;
    o.steer += cl(steer - o.steer, -rate * dt, rate * dt);
    // tahan rem saat berhenti = mundur
    if (car.assist.auto) { if (car.gear > 0 && brake > .3 && gas < .1 && Math.abs(car.vz) < .6) { this.rev += dt; if (this.rev > .25) { car.gear = -1; this.rev = 0; } } else this.rev = 0; if (car.gear < 0 && gas > .1 && car.vz > -1.2) car.gear = 1; if (car.gear < 0) [gas, brake] = [brake * .6, gas]; }
    o.throttle += cl(gas - o.throttle, -14 * dt, (digital || k.ArrowUp || k.KeyW ? 5 : 11) * dt); o.brake += cl(brake - o.brake, -16 * dt, 9 * dt); o.hand = hand; o.clutch = clutch; return o;
  }
}
