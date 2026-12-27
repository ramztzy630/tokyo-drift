import * as THREE from '../vendor/three.module.js';
import { Car, defaultAssist, SUSP } from './physics.js'; import { CARS, SETUPS, GRIPS } from './cars.js';
import { setWaktu, WAKTU } from './kota.js'; import { Dunia, NAMA } from './dunia.js'; import { siapkanAset, kemajuan } from './aset.js'; import { Lapis, TINGKAT } from './lapis.js'; import { PetaMini } from './petamini.js'; import { Lalin } from './lalin.js'; import { buka } from './kota.js'; import { loadCar, drawGauge } from './carmesh.js';
import { Controls } from './controls.js'; import { Skids, Smoke, Sound, Api } from './fx.js'; import { siapkanJam, perbaruiJam, setirSvg, perbaruiBan } from './hud.js'; import { STAGES, stats } from './bench.js'; import { Catat } from './catat.js';

const $ = i => document.getElementById(i), stage = $('stage'), cl = (v, a, b) => Math.max(a, Math.min(b, v)), VER = 'fase 5.4';
const KEY = 'td-setelan-1', saved = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })();
const opt = { mobil: 'gt3rs', msaa: false, susp: 'standar', bloom: true, lalin: 'sedang', setir: 'bulat', waktu: 'senja', peta: 'shibuya', grip: 'sedang', spin: true, spion: true, detail: 'tinggi', setup: 'drift', wet: true, auto: true, abs: true, tc: false, esc: false, counter: 90, sens: 100, res: 'auto', sound: true, cam: 0, best: 0, fps: matchMedia('(pointer:coarse)').matches ? 'stabil' : 'bebas', ...saved };
if (!CARS[opt.mobil]) opt.mobil = 'gt3rs'; if (opt.res !== 'auto' && !(+opt.res >= 50)) opt.res = 'auto';
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(opt)); } catch {} };

let rot = false, W = 1, H = 1;
const toLocal = e => rot ? [e.clientY, innerWidth - e.clientX] : [e.clientX, e.clientY];
let renderer; try { renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: false, stencil: false, depth: false, alpha: false, powerPreference: 'high-performance' }); } catch (e) { $('load').textContent = 'WebGL tidak bisa dibuka di browser ini.'; throw e; }
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .92; renderer.info.autoReset = true; siapkanAset(renderer); const lapis = new Lapis(renderer);
try { await Promise.race([Promise.all([document.fonts.load('800 40px "M PLUS 1p"', '湾岸ドリフト駐車場深夜営業東京港珈琲'), document.fonts.load('700 40px Overpass')]), new Promise(r => setTimeout(r, 2500))]); } catch {}

const scene = new THREE.Scene(), envKini = () => world?.env[opt.waktu]?.env || null, cam = new THREE.PerspectiveCamera(62, 1, .3, 900);
const ground = { sample(x, z, o) { world.tinggi(x, z, o); o.h += world.kasar(x, z); o.mu = (opt.wet && world.di.dalam < 20 ? GRIPS[opt.grip].wet : 1) * world.gesek(x, z); } }; let world = null;
const glow = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,.9)'); q.addColorStop(.2, 'rgba(255,255,255,.32)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
// ---------- dunia: semua zona dimuat sekali di awal ----------
{ const L = $('load'); L.hidden = false; setWaktu(opt.waktu); const teks = () => { L.textContent = `Memuat Tokyo ${Math.round(Math.min(.99, kemajuan.n / Math.max(24, kemajuan.dari)) * 100)}%`; }; kemajuan.kabar = teks; teks(); world = await Dunia.muat(scene, t => { L.textContent = t; }).catch(e => { L.textContent = 'Gagal memuat dunia: ' + e.message; throw e; }); kemajuan.kabar = null; }
const cermin = new THREE.Group(); cermin.scale.y = -1; scene.add(cermin); // salinan mobil terbalik untuk pantulan aspal
const lalin = new Lalin(scene, world, await buka('npc.bin')); lalin.setCermin(cermin); const JML = { mati: 0, sepi: 8, sedang: 14, ramai: 22 };
// ---------- mobil: yang lama dibuang dari memori setelah yang baru siap ----------
let spec = CARS[opt.mobil], setelan = () => ({ ...SETUPS[opt.setup], susp: SUSP[opt.susp] || SUSP.standar }), car = new Car(spec, setelan(), ground), vis = null, ref, refW, api; const sound = new Sound();
async function muatMobil(id) {
  const L = $('load'), S = CARS[id]; L.hidden = false; L.classList.toggle('tipis', !!vis); L.textContent = `Memuat ${S.nama}`; const v = await loadCar(envKini(), S, p => { L.textContent = `Memuat ${S.nama} ${Math.round(p * 100)}%`; });
  if (vis) { scene.remove(vis.car); cermin.remove(ref); vis.buang(); } vis = v; v.car.traverse(o => { if (o.isMesh && !o.material.transparent) o.renderOrder = -1; }); spec = S; ref = v.ref.car; refW = v.ref.wheels; scene.add(v.car); cermin.add(ref); api = new Api(v.car); api.pasang(S.knalpot, S.cgH, S.wheelbase * (.5 - S.frontWeight));
  car = new Car(S, setelan(), ground); car.colliders = world.colliders; sound.mobil(S); siapkanJam(S); ctl?.gambarSetir(setirSvg(id)); camera.in = undefined; brakeOn = null; L.hidden = true; L.classList.remove('tipis');
}
let ctl = null, brakeOn = null; await muatMobil(opt.mobil).catch(e => { $('load').textContent = 'Gagal memuat mobil: ' + e.message; throw e; }); sound.onLetup = v => api?.nyala(v);
// bayangan palsu: satu noda gelap di kolong + satu bayangan matahari yang memanjang, tanpa shadow map
const lembut = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'), im = g.createImageData(64, 128); for (let y = 0; y < 128; y++) for (let x = 0; x < 64; x++) { const u = Math.max(0, Math.abs(x - 31.5) / 32 - .52) / .48, v = Math.max(0, Math.abs(y - 63.5) / 64 - .72) / .28, d = Math.min(1, Math.hypot(u, v)), a = 1 - d * d * (3 - 2 * d); im.data[(y * 64 + x) * 4 + 3] = 255 * a; } g.putImageData(im, 0, 0); return new THREE.CanvasTexture(c); })();
const noda = (w, l, o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, l).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: lembut, color: 0, transparent: true, opacity: o, depthWrite: false, toneMapped: false, fog: false, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -8 })); m.renderOrder = 3; scene.add(m); return m; }, blob = noda(2.3, 5.0, .9), siluet = noda(1, 1, 0); siluet.matrixAutoUpdate = false; let terangKini = 0;
const beamTex = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d'); g.filter = 'blur(7px)'; for (const x of [44, 84]) { const q = g.createLinearGradient(0, 256, 0, 0); q.addColorStop(0, 'rgba(226,238,255,.0)'); q.addColorStop(.1, 'rgba(226,238,255,.75)'); q.addColorStop(1, 'rgba(226,238,255,0)'); g.fillStyle = q; g.beginPath(); g.moveTo(x - 7, 246); g.lineTo(x + 7, 246); g.lineTo(x + 36, 12); g.lineTo(x - 36, 12); g.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const beam = new THREE.Mesh(new THREE.PlaneGeometry(9, 19).rotateX(-Math.PI / 2).rotateY(Math.PI).translate(0, 0, 11.2), new THREE.MeshBasicMaterial({ map: beamTex, transparent: true, opacity: .95, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -8 })); beam.renderOrder = 3; scene.add(beam);
const skids = new Skids(scene), smoke = new Smoke(scene, glow);

let state = 'menu', tingkat = 0, bench = null, msg = 0; const CAMS = ['Kejar dekat', 'Cockpit', 'Kap mesin', 'Kejar jauh'];
const act = a => { if (a === 'menu') return state === 'main' ? show('menu') : state === 'menu' ? play() : 0; if (state !== 'main') return; if (a === 'cam') { opt.cam = (opt.cam + 1) % 4; save(); note(CAMS[opt.cam]); camInit = true; } if (a === 'reset') reset(); if (a === 'up') car.shift(1); if (a === 'down') car.shift(-1); };
ctl = new Controls(stage, toLocal, act); ctl.gambarSetir(setirSvg(spec.id));
function resize() { const w = innerWidth, h = innerHeight; rot = ctl.touch && h > w; W = rot ? h : w; H = rot ? w : h; stage.classList.toggle('rot', rot); stage.style.width = W + 'px'; stage.style.height = H + 'px'; applyScale(); }
// kepadatan piksel dikunci maks 1,5; tingkat resolusi berganti tanpa membuat ulang kanvas
function applyScale() { renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.5)); renderer.setSize(W, H, false); lapis.ukuran(renderer.domElement.width, renderer.domElement.height); cam.aspect = W / H; cam.updateProjectionMatrix(); setTingkat(tingkat); }
function setTingkat(i) { tingkat = lapis.i = cl(i, 0, TINGKAT.length - 1); smoke.mat.uniforms.h.value = lapis.target.height; }
addEventListener('resize', resize);
const desktop = !ctl.touch; const dasarTingkat = () => opt.res === 'auto' ? (desktop ? 0 : 2) : TINGKAT.reduce((b, v, i) => Math.abs(v - opt.res / 100) < Math.abs(TINGKAT[b] - opt.res / 100) ? i : b, 0);

let waktuPeta = null, hematOtomatis = false, sesak = false; const catat = new Catat(); const hemat = () => opt.detail === 'hemat' || hematOtomatis;
function applyOpt() {
  car.configure(spec, setelan(), GRIPS[opt.grip]); Object.assign(car.assist, defaultAssist(), { abs: opt.abs, tc: opt.tc, esc: opt.esc, auto: opt.auto, counter: opt.counter / 100, spin: opt.spin ? 1 : 0 });
  if (WAKTU.nama !== opt.waktu || waktuPeta !== world) { setWaktu(opt.waktu); waktuPeta = world; vis.setEnv(world.waktu()); beam.material.opacity = opt.waktu === 'senja' ? .30 : .55; } world.setWet(opt.wet); world.hemat(hemat(), opt.detail === 'hemat'); lapis.setBloom(opt.bloom); lapis.setMsaa(opt.msaa); lalin.setJumlah(Math.min(JML[opt.lalin] ?? 14, sesak ? 8 : 99)); lalin.hemat(hemat()); ctl.sens = opt.sens / 100; ctl.bulat = opt.setir !== 'geser'; stage.classList.toggle('geser', !ctl.bulat); setTingkat(dasarTingkat()); stage.classList.toggle('manual', !opt.auto);
  for (const b of document.querySelectorAll('[data-o]')) { const [k, v] = b.dataset.o.split(':'); b.setAttribute('aria-pressed', String(String(opt[k]) === v)); }
  for (const i of ['abs', 'tc', 'esc', 'spin', 'spion', 'sound', 'bloom', 'msaa']) $(i).checked = opt[i]; for (const i of ['counter', 'sens']) { $(i).value = opt[i]; $(i + 'v').textContent = opt[i] + '%'; } $('best').textContent = Math.round(opt.best).toLocaleString('id-ID');
}
function show(s) { state = s; stage.dataset.s = s; ctl.release(); $('go').replaceChildren(ikon('bendera'), started ? 'Lanjut menyetir' : 'Mulai menyetir'); }
async function gantiMobil(id) { if (sibuk) return; sibuk = true; const p = [...car.pos], y = Math.atan2(car.R[6], car.R[8]); try { await muatMobil(id); applyOpt(); car.reset(p[0], p[2], y); camInit = true; } catch (e) { $('load').hidden = true; note(e.message, 'bad', 'awas'); opt.mobil = spec.id; save(); applyOpt(); } sibuk = false; if (opt.mobil !== spec.id) gantiMobil(opt.mobil); }
let sibuk = false; function gantiPeta(n) { const m = world.mulai(n); taruh(m.x, m.z, m.yaw); world.coneReset(); }
let started = false; function play() { if (sibuk) return; started = true; if (opt.sound) sound.start(); show('main'); last = 0; }
function taruh(x, z, yaw) { car.reset(x, z, yaw); skids.clear(); score.cur = 0; score.mul = 1; camInit = true; world.saring = 0; }
function reset() { const p = world.jalanTerdekat(car.pos[0], car.pos[2], Math.atan2(car.R[6], car.R[8])) || world.mulai(opt.peta); taruh(p.x, p.z, p.yaw); if (world.di.nama === 'arena') world.coneReset(); }
const ikon = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); s.setAttribute('class', 'ic'); u.setAttribute('href', '#i-' + n); s.append(u); return s; };
function note(t, k, i) { $('note').replaceChildren(...(i ? [ikon(i)] : []), t); $('note').className = 'show ' + (k || ''); msg = 1.5; }

$('go').onclick = play; $('bmenu').onclick = () => act('menu'); $('bcam').onclick = () => act('cam'); $('breset').onclick = () => act('reset'); $('up').onclick = () => act('up'); $('dn').onclick = () => act('down');
$('bfull').onclick = async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else { await document.documentElement.requestFullscreen(); await screen.orientation?.lock?.('landscape'); } } catch {} };
$('mobil').replaceChildren(...Object.values(CARS).map(c => { const b = document.createElement('button'), n = document.createElement('small'), m = document.createElement('small'); b.dataset.o = 'mobil:' + c.id; m.textContent = c.merek; n.textContent = c.info; b.append(m, c.nama, n); return b; }));
for (const b of document.querySelectorAll('[data-o]')) b.onclick = () => { let [k, v] = b.dataset.o.split(':'); if (v === 'true' || v === 'false') v = v === 'true'; opt[k] = v; if (k === 'detail' || k === 'lalin') hematOtomatis = sesak = false; if (k === 'setup') { opt.tc = opt.esc = v === 'grip'; } save(); applyOpt(); if (k === 'peta' && !bench) gantiPeta(v); if (k === 'mobil' && v !== spec.id && !bench) gantiMobil(v); };
for (const i of ['abs', 'tc', 'esc', 'spin', 'spion', 'sound', 'bloom', 'msaa']) $(i).onchange = e => { opt[i] = e.target.checked; save(); applyOpt(); }; for (const i of ['counter', 'sens']) $(i).oninput = e => { opt[i] = +e.target.value; save(); applyOpt(); };
document.addEventListener('visibilitychange', () => { if (document.hidden) { if (state === 'main') show('menu'); if (bench) endBench(true); sound.ctx?.suspend?.(); } else if (opt.sound) sound.ctx?.resume?.(); });
stage.addEventListener('contextmenu', e => e.preventDefault());

// ---------- skor drift ----------
const score = { cur: 0, mul: 1, idle: 0, time: 0 };
function scoring(dt) {
  const b = Math.abs(car.beta) * 57.3, on = b > 12 && b < 100 && car.speed > 6 && car.vz > 0;
  if (car.hit > 2 && score.cur > 0) { note('Nabrak, poin hangus', 'bad', 'tabrak'); score.cur = 0; score.mul = 1; score.time = 0; }
  if (on) { score.time += dt; score.idle = 0; score.mul = Math.min(5, 1 + score.time / 3); score.cur += b * car.speed * dt * .22 * score.mul; }
  else if (score.cur > 0) { score.idle += dt; if (score.idle > 1.1) { const v = Math.round(score.cur); if (v > 60) { const rec = v > opt.best; if (rec) { opt.best = v; save(); $('best').textContent = v.toLocaleString('id-ID'); } note((rec ? 'Rekor baru ' : 'Drift ') + v.toLocaleString('id-ID'), rec ? 'good' : '', rec ? 'piala' : 'api'); } score.cur = 0; score.mul = 1; score.time = 0; } }
}

// ---------- kamera ----------
let camInit = true; const cp = new THREE.Vector3(), look = new THREE.Vector3(), cy = { a: 0, d: 0, ax: 0, ay: 0, y: 0 }, gc = {}, tv = new THREE.Vector3(), tq = new THREE.Quaternion(), flip = new THREE.Quaternion(0, 1, 0, 0), eu = new THREE.Euler();
function camera(dt) {
  const m = opt.cam, inside = m === 1, near = inside ? .06 : .25; if (cam.near !== near) { cam.near = near; cam.updateProjectionMatrix(); }
  if (camera.in !== inside) { vis.view(camera.in = inside); stage.classList.toggle('dalam', inside); }
  const e = k => camInit ? 1 : 1 - Math.exp(-dt * k); cy.ax += (car.ax - cy.ax) * e(7); cy.ay += (car.ay - cy.ay) * e(7);
  let fov; tv.set(car.pos[0], car.pos[1], car.pos[2]); const ty = car.pos[1] - spec.cgH; cy.y = camInit || Math.abs(ty - cy.y) > 3 ? ty : cy.y + (ty - cy.y) * e(14);
  if (inside || m === 2) {
    // mata pengemudi: ikut mobil, menoleh ke arah laju saat drift, kepala terdorong gaya G
    const yaw = cl(car.beta * .62 + car.steer * .16, -.75, .75); cy.d += (yaw - cy.d) * e(6);
    const p = inside ? vis.cockpit.eye.clone() : new THREE.Vector3(0, .62, .75); if (inside) { p.x -= cl(cy.ay * .0032, -.05, .05); p.z -= cl(cy.ax * .003, -.04, .05); }
    cam.position.copy(p.applyQuaternion(vis.car.quaternion).add(tv)); cam.quaternion.copy(vis.car.quaternion).multiply(flip).multiply(tq.setFromEuler(eu.set(-.085 - cl(cy.ax * .0022, -.03, .03), cy.d, cl(cy.ay * .0025, -.035, .035), 'YXZ'))); fov = inside ? 60 : 70; camInit = false;
  } else {
    const far = m === 3, yaw = Math.atan2(car.R[6], car.R[8]), dir = car.speed > 3 && car.vz > 0 ? yaw + car.beta * .62 : yaw; let dd = dir - cy.a; dd = Math.atan2(Math.sin(dd), Math.cos(dd)); cy.a += dd * e(5.2);
    let D = (far ? 8.6 : 5.5) + cl(cy.ax * .07, -.5, .7); const h = far ? 3.0 : 1.75, sd = car.colliders?.sdf; if (sd) { let k = 1.2; while (k < D && sd(tv.x - Math.sin(cy.a) * k, tv.z - Math.cos(cy.a) * k) > .35) k += .35; cy.D = cy.D === undefined || k < cy.D ? k : cy.D + (k - cy.D) * e(4); D = Math.min(D, cy.D); } world.tinggi(tv.x - Math.sin(cy.a) * D, tv.z - Math.cos(cy.a) * D, gc); const kj = Math.abs(gc.h - cy.y) < 2.5 ? gc.h - cy.y : 0; cp.set(tv.x - Math.sin(cy.a) * D, cy.y + h + kj, tv.z - Math.cos(cy.a) * D); cam.position.copy(cp); look.set(tv.x + Math.sin(cy.a) * 3, cy.y + .85, tv.z + Math.cos(cy.a) * 3); cam.lookAt(look); fov = 58 + cl(car.speed * .22, 0, 14); camInit = false;
  }
  fov *= W / H < 1.4 ? 1.15 : 1; if (Math.abs(cam.fov - fov) > .05) { cam.fov = fov; cam.updateProjectionMatrix(); }
}

const gh = {}, ng = new THREE.Vector3(), atasY = new THREE.Vector3(0, 1, 0), qy = new THREE.Quaternion(); // ---------- spion tengah: gambar kecil dari belakang, tiap 3 bingkai, hanya di cockpit ----------
const spT = new THREE.WebGLRenderTarget(320, 80, { type: THREE.HalfFloatType }), spC = new THREE.PerspectiveCamera(17, 4, .6, 420); let spN = 0; spT.texture.wrapS = spT.texture.wrapT = THREE.RepeatWrapping; spT.texture.repeat.set(-1, -1);
function spion() {
  const on = opt.spion && opt.cam === 1 && state !== 'menu' && !bench, M = vis.spion; if (on !== (M[0].map !== null)) { for (const m of M) { m.map = on ? spT.texture : null; m.color.set(on ? 0xffffff : 0x39424c); m.needsUpdate = true; } spN = 0; } if (!on || spN++ % 3) return;
  spC.position.set(0, .55, -.9).applyQuaternion(vis.car.quaternion).add(vis.car.position); spC.quaternion.copy(vis.car.quaternion).multiply(tq.setFromEuler(eu.set(-.03, 0, 0))); const mv = cermin.visible; vis.car.visible = beam.visible = blob.visible = cermin.visible = false; siluet.visible = false; renderer.setRenderTarget(spT); renderer.render(scene, spC); renderer.setRenderTarget(null); vis.car.visible = beam.visible = blob.visible = true; cermin.visible = mv;
}
let gaugeT = 0, hudT = 0; const lamps = [new THREE.Color(.72, .030, .016), new THREE.Color(2.6, .17, .10)];
function sync(dt) {
  vis.car.position.set(car.pos[0], car.pos[1], car.pos[2]); vis.car.quaternion.set(car.q[0], car.q[1], car.q[2], car.q[3]); ref.position.copy(vis.car.position); ref.quaternion.copy(vis.car.quaternion);
  car.wheels.forEach((w, i) => { for (const v of [vis.wheels[i], refW[i]]) { v.piv.position.y = w.mount - w.len; v.piv.rotation.y = w.steer; v.spin.rotation.x = w.spin; } });
  const yaw = Math.atan2(car.R[6], car.R[8]); if (opt.waktu === 'senja') { // proyeksikan kotak mobil ke tanah searah matahari
    const S = WAKTU.S.value, c = Math.cos(yaw), s = Math.sin(yaw), t = Math.min(1.15 / S.y * .72, 3.4), hx = -S.x * t / 2, hz = -S.z * t / 2, w = (spec.half[0] * 2.2 + Math.abs(hx * c - hz * s) * 1.5), l = (spec.half[2] * 2.1 + Math.abs(hx * s + hz * c) * 1.5); terangKini += (world.terang(car.pos[0] + hx, car.pos[2] + hz) - terangKini) * (dt ? 1 - Math.exp(-dt * 14) : 1); siluet.material.opacity = .62 * terangKini; siluet.visible = terangKini > .02; const y = (world.tinggi(car.pos[0], car.pos[2], gh), gh.h) + .016, ax = -gh.nx / gh.ny, az = -gh.nz / gh.ny; siluet.matrix.set(c * w, 0, s * l, car.pos[0] + hx, ax * c * w - az * s * w, 1, ax * s * l + az * c * l, y + ax * hx + az * hz, -s * w, 0, c * l, car.pos[2] + hz, 0, 0, 0, 1); siluet.matrixWorldNeedsUpdate = true; } else siluet.visible = false;
  world.tinggi(car.pos[0], car.pos[2], gh); const gy = gh.h; ng.set(gh.nx, gh.ny, gh.nz); blob.quaternion.setFromUnitVectors(atasY, ng).multiply(qy.setFromAxisAngle(atasY, yaw)); beam.quaternion.copy(blob.quaternion); blob.position.set(car.pos[0], gy + .018, car.pos[2]); beam.position.set(car.pos[0], gy + .02, car.pos[2]); cermin.visible = opt.wet && Math.abs(gy) < .3 && !!(world.mirror || world.di.nama === 'arena'); vis.redup(world.redup);
  const b = ctl.out.brake > .05 && car.gear > 0; if (b !== brakeOn) { brakeOn = b; vis.lampR.color.copy(lamps[+b]); }
  vis.cockpit.spin.rotation.z = -car.steer * vis.cockpit.putar;                      // setir ikut roda, termasuk countersteer
  const g = car.gear < 0 ? 'R' : String(car.gear); gaugeT += dt; hudT += dt;
  if (opt.cam === 1 && gaugeT > .066) { gaugeT = 0; drawGauge(vis.cockpit, { rpm: car.rpm, gear: g, kph: car.kph, limit: spec.engine.limit, boost: car.boost || 0, thr: car.thr, lamps: [['TC', opt.tc && car.tcCut < .9], ['ABS', opt.abs && car.wheels.some(w => w.abs < .9)], ['ESC', opt.esc && car.escCut < .95]] }); }
  if (hudT > .05) { hudT = 0; mini.gambar(car.pos[0], car.pos[2], yaw); perbaruiBan(car.wheels); if (opt.cam !== 1) perbaruiJam(stage, car.rpm, g, car.kph, car.boost); const a = Math.abs(car.beta * 57.3); $('ang').textContent = a > 4 && car.speed > 2 ? Math.round(a) + '°' : ''; $('ptsi').style.display = score.cur > 20 ? '' : 'none'; $('pts').textContent = score.cur > 20 ? Math.round(score.cur).toLocaleString('id-ID') + '  x' + score.mul.toFixed(1) : ''; }
}

// ---------- tes FPS ----------
let jalur = null; function rute() { const L = world.jalur.L; if (!L.length) return; const s = world.mulai(world.di.nama); let k = 0, d = 1e12; L.forEach((l, i) => { const q = (l.p[0] - s.x) ** 2 + (l.p[2] - s.z) ** 2 - l.n * 40; if (q < d) { d = q; k = i; } }); jalur = []; for (let n = 0; n < 40 && jalur.length < 900; n++) { const l = L[k]; for (let i = 0; i < l.n; i++) jalur.push(l.p[i * 3], l.p[i * 3 + 2]); if (!l.next.length) break; k = l.next[0]; } jalur.i = 0; jalur.u = 0; }
function jalanRute(dt) { if (!jalur?.length) return; let m = 44.4 * dt; const J = jalur; for (;;) { const a = J.i * 2; if (a + 3 >= J.length) { J.i = 0; J.u = 0; return; } const dx = J[a + 2] - J[a], dz = J[a + 3] - J[a + 1], l = Math.hypot(dx, dz); if (J.u + m > l) { m -= l - J.u; J.u = 0; J.i++; continue; } J.u += m; const f = l ? J.u / l : 0; car.reset(J[a] + dx * f, J[a + 1] + dz * f, Math.atan2(dx, dz), 44.4); break; } }
$('catatan').onclick = () => { $('judul').textContent = 'Catatan FPS menyetir'; $('rows').replaceChildren(); $('rtext').value = [`Catatan FPS Tokyo drift (${VER})`, identitas(), catat.teks(NAMA, TINGKAT) || 'Belum ada. Menyetir dulu beberapa menit, lalu buka lagi.'].join('\n'); $('copy').textContent = 'Salin hasil'; $('again').hidden = true; show('result'); };
function startBench() { if (sound.ctx) sound.update(car, false, false, .016); show('bench'); reset(); bench = { i: -1, t: 0, f: [], res: [] }; next(); }
function next() { const b = bench; b.i++; if (b.i >= STAGES.length) return endBench(); const s = STAGES[b.i]; b.t = 0; b.f = []; b.info = null; world.hemat(!!s.hemat); lapis.setMsaa(s.msaa ?? opt.msaa); setTingkat(s.t); if (s.laju) { rute(); camInit = true; } $('bprog').textContent = `${b.i + 1} dari ${STAGES.length}: ${s.n}`; $('bbar').style.transform = `scaleX(${b.i / STAGES.length})`; }
function identitas() {
  const gl = renderer.getContext(), x = gl.getExtension('WEBGL_debug_renderer_info'), gpu = x ? gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), astc = !!gl.getExtension('WEBGL_compressed_texture_astc'), px = Math.round(W * devicePixelRatio) + 'x' + Math.round(H * devicePixelRatio) + ', digambar ' + lapis.W + 'x' + lapis.H;
  return [`GPU: ${gpu}`, `Setelan: ${opt.waktu}, ${opt.wet ? 'basah' : 'kering'}, ${spec.id}, lalu lintas ${opt.lalin}, resolusi ${opt.res}, FPS ${opt.fps}`, `Layar: ${px}, sekitar ${Math.round(1000 / hz)} Hz, ASTC: ${astc ? 'ya' : 'tidak'}`].join('\n'); }
function endBench(stop) { const b = bench; bench = null; applyOpt(); camInit = true; if (stop) return show('menu'); $('judul').textContent = 'Hasil tes FPS'; $('again').hidden = false;
  $('rows').replaceChildren(...b.res.map(r => { const d = document.createElement('div'); d.className = 'row'; const n = document.createElement('span'), bar = document.createElement('b'), v = document.createElement('strong'); n.textContent = r.n; v.textContent = Math.round(r.fps) + ' FPS'; const i = document.createElement('i'); i.style.width = cl(r.fps / Math.max(60, ...b.res.map(q => q.fps)) * 100, 2, 100) + '%'; i.className = r.fps >= 55 ? 'ok' : r.fps >= 28 ? 'mid' : 'low'; bar.append(i); d.append(n, bar, v); return d; }));
  $('rtext').value = [`Tes FPS Tokyo drift (${VER})`, `Tempat: ${NAMA[world.di.nama]}`, identitas(), ...b.res.map(r => `${r.n}: ${r.fps.toFixed(1)} FPS, terendah ${r.low.toFixed(1)} (${r.calls} draw call, ${Math.round(r.tris / 1000)}rb segitiga)`)].join('\n'); $('copy').textContent = 'Salin hasil'; show('result'); }
$('bench').onclick = startBench; $('again').onclick = startBench; $('back').onclick = () => show('menu');
$('copy').onclick = async () => { const t = $('rtext'); try { await navigator.clipboard.writeText(t.value); $('copy').textContent = 'Tersalin'; } catch { t.focus(); t.select(); let ok = false; try { ok = document.execCommand('copy'); } catch {} $('copy').textContent = ok ? 'Tersalin' : 'Tahan teks di atas untuk menyalin'; } };

// ---------- putaran utama ----------
let lalu = 0, hz = 16.7, jadwal = 0, hzL = []; const stabil = () => opt.fps === 'stabil';
let last = 0, spin = 0, ft = [], ftT = 0, naik = false, gagal = 24, calm = 0, batas = 0, tunda = 0, fpsT = 0, fpsN = 0; const DT = 1 / 480;
function adapt(raw) { // resolusi otomatis: hanya memilih tingkat yang sudah ada di memori GPU, tanpa alokasi dan tanpa kompilasi shader
  ft.push(raw); ftT += raw; if (ft.length < 40 && (ftT < 700 || ft.length < 6)) return; ftT = 0; const { fps } = stats(ft); ft = []; if (opt.res !== 'auto') return;
  // mode stabil: berhenti di 86% dan tiap percobaan naik yang gagal menunggu dua kali lebih lama, supaya GPU tidak terus dipacu sampai panas
  const dasar = TINGKAT.length - 1, puncak = stabil() ? 1 : 0;
  if (fps < 54) { calm = 0; if (naik) { naik = false; gagal = Math.min(gagal * 2, 400); } batas = Math.min(tingkat + 1, dasar); tunda = gagal; const parah = fps < 45;
    if (tingkat < 2) return setTingkat(tingkat + (parah ? 2 : 1)); if (!hemat()) { hematOtomatis = true; world.hemat(true); lalin.hemat(true); note('Detail jauh dikurangi'); if (!parah) return; }
    if (tingkat < dasar) return setTingkat(tingkat + (fps < 38 ? 2 : 1)); if (parah && !sesak) { sesak = true; lalin.setJumlah(Math.min(JML[opt.lalin] ?? 14, 8)); } }
  else { if (tunda > 0 && --tunda === 0) batas = 0; if (fps > 58 && ++calm > 8) { calm = 0; naik = false; if (tingkat > Math.max(batas, puncak)) { naik = true; setTingkat(tingkat - 1); } } }
}
let ruangT = 0, tempat = ''; function advance(dt) { if (sibuk) return; const inp = ctl.update(dt, car); const n = Math.max(1, Math.ceil(dt / DT)); car.hit = 0; for (let i = 0; i < n; i++) car.step(dt / n, inp); world.tinggi(car.pos[0], car.pos[2], gc); if (car.R[4] < .25 || car.pos[1] < gc.h - 2 || !isFinite(car.pos[0])) reset(); for (const e of lalin.update(dt, cam, car, opt.wet)) { const dx = e.x - car.pos[0], dz = e.z - car.pos[2], d = Math.hypot(dx, dz); if (e.jenis === 'klakson') sound.klakson(d, (dx * car.R[0] + dz * car.R[2]) / (d + 1), e.i); else if (d > 7 && d < 60) sound.bentur(e.kuat, d); } scoring(dt); const c = world.coneStep(car, dt); if (c && score.cur > 0) score.cur += c * 25; skids.update(car); smoke.update(car, dt); api.update(dt); if ((ruangT -= dt) < 0) { ruangT = .3; sound.ruang = world.ruang(car.pos[0], car.pos[2]); if (world.di.nama !== tempat) { tempat = world.di.nama; $('tempat').textContent = NAMA[tempat] || ''; } } sound.update(car, opt.sound, opt.cam === 1, dt, opt.wet); }
function frame(now) {
  requestAnimationFrame(frame); if (lalu) { const d = now - lalu; if (d > 3 && d < 40) { hzL.push(d); if (hzL.length >= 90) { const m = hzL.sort((a, b) => a - b)[18]; hz = 1000 / [60, 72, 90, 120, 144, 165].reduce((b, v) => Math.abs(1000 / v - m) < Math.abs(1000 / b - m) ? v : b, 60); hzL.length = 0; } } } lalu = now;
  // mode stabil: 60 gambar per detik (layar 144 Hz: 72), sisanya GPU istirahat. Layar 90 Hz memakai penjadwal rata-rata.
  if (stabil() && !bench && hz < 14) { const T = hz < 9 ? hz * Math.floor(17 / hz) : 16.667; if (now < jadwal - hz * .4) return; jadwal = Math.max(jadwal + T, now + T * .35); }
  const raw = last ? now - last : 16.7; last = now; const dt = Math.min(raw / 1000, .05), awal = performance.now(); vis.ringan(bench ? true : started && !(opt.cam === 1 || opt.cam === 2));
  if (state === 'main') { advance(dt); sync(dt); camera(dt); if (raw < 200) adapt(raw); if (msg > 0 && (msg -= dt) <= 0) $('note').className = ''; }
  else { lalin.update(dt, cam, null, opt.wet); if (sound.ctx) sound.update(car, false, false, .016); spin += dt * (bench ? .5 : .12); const ngebut = bench && STAGES[bench.i].laju; if (ngebut) { jalanRute(dt); sync(dt); camera(dt); } else if (!bench && started) { sync(dt); camera(dt); } else { sync(0); if (camera.in) vis.view(camera.in = false); const a = 2.35 + (bench ? spin : Math.sin(spin) * .5), r = bench ? 7 : 5.6; if (cam.near !== .25 || cam.fov !== 50) { cam.near = .25; cam.fov = 50; cam.updateProjectionMatrix(); } const yw = Math.atan2(car.R[6], car.R[8]); const y0 = car.pos[1] - spec.cgH; cam.position.set(car.pos[0] + Math.sin(yw + a - 1.75) * r, y0 + 1.35, car.pos[2] + Math.cos(yw + a - 1.75) * r); const side = bench || W < 700 ? 0 : 1.5; look.set(car.pos[0] + Math.cos(yw + a - 1.75) * -side, y0 + .62, car.pos[2] + Math.sin(yw + a - 1.75) * side); cam.lookAt(look); } }
  world.update(cam, dt, opt.wet, car.pos); spion(); lapis.gambar(scene, cam, WAKTU.senja.value); if (state === 'main' && raw < 1000) catat.tambah(raw, performance.now() - awal, world.di.nama, tingkat, hemat(), lapis.info.tris);
  if (bench) { bench.t += raw; if (bench.t > 900) { bench.f.push(raw); const q = lapis.info; bench.info = { calls: Math.max(q.calls, bench.info?.calls || 0), tris: Math.max(q.tris, bench.info?.tris || 0) }; } if (bench.t > 4900) { bench.res.push({ n: STAGES[bench.i].n, ...stats(bench.f), ...bench.info }); next(); } }
  fpsN++; if ((fpsT += raw) > 500) { $('fps').textContent = Math.round(fpsN * 1000 / fpsT) + ' FPS'; fpsT = fpsN = 0; }
}
// ---------- pemanasan: semua shader dikompilasi & semua data masuk GPU sebelum menyetir, supaya tidak tersendat saat melihat tempat baru ----------
resize(); applyOpt(); gantiPeta(opt.peta); { $('load').hidden = false; $('load').textContent = 'Menyiapkan grafis'; await new Promise(r => setTimeout(r, 30)); world.hangat(); cermin.visible = true; sync(0); cam.position.set(car.pos[0], 60, car.pos[2]); cam.lookAt(car.pos[0] + 300, 0, car.pos[2]); setTingkat(1); lapis.panaskan(scene, cam, WAKTU.senja.value); setTingkat(0); lapis.panaskan(scene, cam, WAKTU.senja.value); setTingkat(dasarTingkat()); camInit = true; }
const mini = new PetaMini($('mini'), world); show('menu'); $('load').hidden = true; requestAnimationFrame(frame);
window.__game = { get car() { return car; }, get vis() { return vis; }, get spec() { return spec; }, gantiMobil, gantiPeta, taruh, lapis, mini, lalin, ctl, opt, get world() { return world; }, sound, renderer, applyOpt, play, show, advance, sync, camera, cam, scene, score, setState: s => { state = s; } };
