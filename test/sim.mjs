import { Car } from '../js/physics.js'; import { GT3RS, CARS, SETUPS } from '../js/cars.js';
export const DT = 1 / 480;
export { CARS };
export const mk = (setup = 'grip', as = {}, spec = GT3RS) => { const c = new Car(spec, SETUPS[setup]); Object.assign(c.assist, as); return c; };
export function run(c, sec, f, each) { const n = Math.round(sec / DT); for (let i = 0; i < n; i++) { const t = i * DT, inp = { steer: 0, throttle: 0, brake: 0, hand: 0, clutch: 0, ...f(t, c) }; c.step(DT, inp); if (each && each(t, c) === false) return t; } return sec; }
export const deg = r => r * 180 / Math.PI;
