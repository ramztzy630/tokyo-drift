// Mobil sementara (Fase 1): bodi dibentuk dari siluet foto samping GT3 RS. Diganti model Blender di Fase 2.
import * as THREE from '../vendor/three.module.js';

const lerp = (a, b, t) => a + (b - a) * t;
// z (dari tengah wheelbase), bawah, bahu, atap, setengah lebar bahu, setengah lebar atap
const ST = [
  [-2.16, .34, .60, .62, .74, .60], [-2.10, .27, .66, .78, .84, .66], [-1.98, .22, .74, .94, .90, .68], [-1.76, .20, .84, .975, .945, .66],
  [-1.48, .20, .90, 1.04, .95, .60], [-1.17, .20, .92, 1.15, .95, .57], [-.88, .16, .92, 1.235, .93, .56], [-.51, .14, .90, 1.297, .90, .56],
  [-.25, .14, .89, 1.32, .885, .56], [.12, .14, .885, 1.27, .885, .57], [.49, .14, .88, 1.09, .885, .63], [.80, .15, .87, .935, .90, .70],
  [1.06, .18, .87, .925, .925, .62], [1.36, .20, .85, .885, .93, .56], [1.62, .20, .77, .80, .91, .52], [1.86, .17, .63, .67, .85, .48], [2.04, .13, .50, .54, .72, .42], [2.14, .12, .36, .40, .56, .36],
];

export function buildCar(env, spec) {
  const off = spec.wheelbase / 2 - spec.wheelbase * spec.frontWeight, cg = spec.cgH; // geser ke titik berat
  const car = new THREE.Group(), body = new THREE.Group(); car.add(body);
  const Y = y => y - cg, Z = z => z + off;
  const std = (c, m, r, o) => new THREE.MeshStandardMaterial({ color: c, metalness: m, roughness: r, envMap: env, ...o });
  const paint = std(0x8ba3b7, .35, .28, { envMapIntensity: 1.3 }), carbon = std(0x15181a, .3, .42), black = std(0x0c0d0e, .1, .7), glass = std(0x0a1013, .6, .08, { envMapIntensity: 1.6 });

  const buckets = { paint: [], carbon: [], glass: [] };
  const ring = s => { const [z, lo, sh, top, w, rw] = s; return [[0, top], [rw * .72, top - .012], [rw, top - (top - sh) * .16 - .012], [lerp(rw, w, .82), sh + .035], [w, sh - .05], [w * 1.005, lerp(lo, sh, .45)], [w * .97, lo], [0, lo - .02]].map(([x, y]) => [x, Y(y), Z(z)]); };
  const P = [];                                     // haluskan antar stasiun
  for (let i = 0; i < ST.length - 1; i++) for (let k = 0; k < 4; k++) P.push(ST[i].map((v, j) => lerp(v, ST[i + 1][j], k / 4)));
  P.push([...ST.at(-1)]);
  for (const s of P) { const dz = Math.abs(Math.abs(s[0]) - spec.wheelbase / 2); if (dz < .40) s[1] = Math.max(s[1], .345 + Math.sqrt(.16 - dz * dz)); } // lubang roda
  const quad = (b, a, c, d, e) => b.push(...a, ...c, ...d, ...a, ...d, ...e);
  for (let i = 0; i < P.length - 1; i++) {
    const A = ring(P[i]), B = ring(P[i + 1]), z = (P[i][0] + P[i + 1][0]) / 2;
    for (let j = 0; j < A.length - 1; j++) {
      let b = 'paint';
      if (j < 2 && z > -.66 && z < .12) b = 'carbon';
      else if (j < 2 && (z > .12 && z < .78 || z < -.66 && z > -1.46)) b = 'glass';
      else if (j === 2 && z > -1.2 && z < .55) b = 'glass';
      else if (j === 0 && z > .82 && z < 1.95) b = 'carbon';
      else if (j >= 5 && (z > 1.75 || z < -1.9)) b = 'carbon'; else if (j === 6) b = 'carbon';
      const m = p => [-p[0], p[1], p[2]];
      quad(buckets[b], A[j], B[j], B[j + 1], A[j + 1]); quad(buckets[b], m(A[j]), m(A[j + 1]), m(B[j + 1]), m(B[j]));
    }
  }
  for (const end of [0, 1]) { const A = ring(end ? P.at(-1) : P[0]); for (let j = 0; j < A.length - 1; j++) { const c = [0, (A[0][1] + A.at(-1)[1]) / 2, A[0][2]], m = p => [-p[0], p[1], p[2]]; if (end) buckets.carbon.push(...c, ...A[j + 1], ...A[j], ...c, ...m(A[j]), ...m(A[j + 1])); else buckets.paint.push(...c, ...A[j], ...A[j + 1], ...c, ...m(A[j + 1]), ...m(A[j])); } }
  const weld = arr => { // normal halus
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(arr, 3)); g.computeVertexNormals();
    const p = g.attributes.position, n = g.attributes.normal, map = new Map(), key = i => `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;
    for (let i = 0; i < p.count; i++) { const k = key(i), v = map.get(k) || map.set(k, new THREE.Vector3()).get(k); v.x += n.getX(i); v.y += n.getY(i); v.z += n.getZ(i); }
    for (let i = 0; i < p.count; i++) { const v = map.get(key(i)).clone().normalize(); n.setXYZ(i, v.x, v.y, v.z); }
    return g;
  };
  const parts = {};
  for (const [k, mat] of [['paint', paint], ['carbon', carbon], ['glass', glass]]) { parts[k] = new THREE.Mesh(weld(buckets[k]), mat); body.add(parts[k]); }

  // detail: sayap, spion, splitter, lampu
  const merge = list => { const pos = [], nor = []; for (const g0 of list) { const g = g0.index ? g0.toNonIndexed() : g0; pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); return g; };
  const box = (w, h, d, x, y, z, rx = 0, ry = 0, rz = 0) => new THREE.BoxGeometry(w, h, d).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, Y(y), Z(z)), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(1, 1, 1)));
  const wing = [box(1.72, .022, .30, 0, 1.33, -2.02, .16), box(1.72, .02, .12, 0, 1.40, -2.20, .5)];
  for (const s of [-1, 1]) wing.push(box(.02, .19, .40, s * .87, 1.33, -2.06), box(.03, .06, .42, s * .42, 1.37, -1.86, .25), box(.03, .40, .07, s * .42, 1.16, -1.68, -.35));
  wing.push(box(1.80, .025, .30, 0, .10, 2.02), box(1.5, .16, .10, 0, .19, -2.12, .3));
  for (const s of [-1, 1]) wing.push(box(.05, .06, 1.5, s * .90, .13, 0), box(.03, .30, .18, s * .92, .40, .84, 0, 0, s * .05), box(.03, .34, .18, s * .955, .40, -.85));
  body.add(new THREE.Mesh(merge(wing), carbon));
  const mir = []; for (const s of [-1, 1]) mir.push(new THREE.SphereGeometry(.13, 10, 8).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(s * 1.03, Y(.99), Z(.42)), new THREE.Quaternion(), new THREE.Vector3(1, .62, .55))), box(.16, .03, .05, s * .92, .93, .42, 0, 0, s * .3));
  body.add(new THREE.Mesh(merge(mir), carbon));
  const lampF = new THREE.MeshBasicMaterial({ color: 0xe8f3ff }), lampR = new THREE.MeshBasicMaterial({ color: 0x8c0f0a });
  const hl = []; for (const s of [-1, 1]) hl.push(new THREE.SphereGeometry(.115, 14, 10).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(s * .70, Y(.70), Z(1.70)), new THREE.Quaternion().setFromEuler(new THREE.Euler(-.7, 0, 0)), new THREE.Vector3(1, .5, 1.05))));
  body.add(new THREE.Mesh(merge(hl), lampF));
  body.add(new THREE.Mesh(merge([box(1.30, .035, .04, 0, .73, -2.13), box(.22, .07, .05, .62, .70, -2.09, 0, .35), box(.22, .07, .05, -.62, .70, -2.09, 0, -.35)]), lampR));

  // roda
  const tex = wheelTexture(), rim = new THREE.MeshStandardMaterial({ map: tex, metalness: .5, roughness: .4, envMap: env });
  const wheels = [0, 1, 2, 3].map(i => {
    const f = i < 2, r = f ? spec.tyre.rF : spec.tyre.rR, w = f ? .275 : .325, piv = new THREE.Group(), spin = new THREE.Group(), s = i % 2 ? -1 : 1;
    const tyre = new THREE.CylinderGeometry(r, r, w, 26, 1, true).rotateZ(Math.PI / 2), face = new THREE.CircleGeometry(r * .995, 26).rotateY(s * Math.PI / 2).translate(s * w / 2, 0, 0);
    spin.add(new THREE.Mesh(tyre, black), new THREE.Mesh(face, rim)); piv.add(spin); car.add(piv);
    piv.position.set((i % 2 ? -1 : 1) * (f ? spec.trackF : spec.trackR) / 2, r - cg, f ? spec.wheelbase * (1 - spec.frontWeight) : -spec.wheelbase * spec.frontWeight);
    return { piv, spin };
  });
  const cockpit = buildCockpit(env, Y, Z, std, merge, box); body.add(cockpit.group);
  return { car, body, parts, wheels, cockpit, lampR };
}

function canvas(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; }
function wheelTexture() {
  const t = new THREE.CanvasTexture(canvas(256, 256, (g, s) => {
    const c = s / 2; g.fillStyle = '#111214'; g.fillRect(0, 0, s, s); g.translate(c, c);
    g.fillStyle = '#08090a'; g.beginPath(); g.arc(0, 0, 98, 0, 7); g.fill();
    g.fillStyle = '#5a5d60'; g.beginPath(); g.arc(0, 0, 66, 0, 7); g.fill(); g.fillStyle = '#c9b400'; g.beginPath(); g.arc(0, 0, 66, -.5, .35); g.lineTo(0, 0); g.fill();
    g.strokeStyle = '#23408f'; g.lineCap = 'round'; for (let i = 0; i < 5; i++) { g.save(); g.rotate(i * Math.PI * .4); g.lineWidth = 11; for (const a of [-1, 1]) { g.beginPath(); g.moveTo(a * 5, 14); g.lineTo(a * 13, 55); g.lineTo(a * 31, 92); g.stroke(); } g.restore(); }
    g.lineWidth = 9; g.beginPath(); g.arc(0, 0, 97, 0, 7); g.stroke(); g.fillStyle = '#16181b'; g.beginPath(); g.arc(0, 0, 16, 0, 7); g.fill();
  })); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

function buildCockpit(env, Y, Z, std, merge, box) {
  const group = new THREE.Group(), X = .36;
  const suede = new THREE.MeshStandardMaterial({ color: 0x4a5056, roughness: .95, envMap: env, envMapIntensity: 1.3, emissive: 0x0c0f12 }), trim = std(0x3a4046, .5, .35, { envMapIntensity: 1.7 });
  const dash = [box(1.62, .20, .34, 0, .80, .52, .12), box(1.62, .05, .30, 0, .90, .60, .10), box(.46, .025, .20, X, .985, .42, .12), box(1.5, .5, .05, 0, .55, .60), box(.30, .22, .9, 0, .46, -.05, .10)];
  for (const s of [-1, 1]) dash.push(box(.08, .40, 1.5, s * .82, .62, -.15), box(.10, .05, 1.35, s * .80, .84, -.10), box(.055, .06, .92, s * .70, 1.095, .39, .50, s * -.10), box(.05, .07, 1.05, s * .60, 1.255, -.45));
  dash.push(box(1.20, .05, .12, 0, 1.285, -.02), box(.24, .065, .03, 0, 1.19, .06, -.1), box(.02, .07, .02, 0, 1.24, .06));
  group.add(new THREE.Mesh(merge(dash), suede));
  group.add(new THREE.Mesh(merge([box(1.60, .014, .02, 0, .735, .335), box(.02, .1, .06, -.1, .62, .1), box(.44, .02, .02, -.18, .66, .34)]), trim));
  // layar: takometer besar di tengah
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 192; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(.40, .15), new THREE.MeshBasicMaterial({ map: tex })); scr.position.set(X, Y(.892), Z(.325)); scr.rotation.set(0, Math.PI, 0); scr.rotateX(-.18); group.add(scr);
  const nav = new THREE.Mesh(new THREE.PlaneGeometry(.27, .10), new THREE.MeshBasicMaterial({ map: navTex() })); nav.position.set(-.06, Y(.80), Z(.335)); nav.rotation.y = Math.PI; group.add(nav);
  // setir: cincin alcantara, tanda kuning jam 12, tiga palang
  const wheel = new THREE.Group(); wheel.position.set(X, Y(.775), Z(.13)); wheel.rotation.set(-.32, Math.PI, 0, 'YXZ'); wheel.rotation.x = .32;
  const spin = new THREE.Group(); wheel.add(spin);
  const spoke = (w, h, d, x, y, z, r = 0) => new THREE.BoxGeometry(w, h, d).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, r)), new THREE.Vector3(1, 1, 1)));
  spin.add(new THREE.Mesh(merge([new THREE.TorusGeometry(.172, .0175, 10, 44), new THREE.CylinderGeometry(.055, .062, .045, 22).rotateX(Math.PI / 2)]), suede));
  spin.add(new THREE.Mesh(merge([spoke(.12, .032, .014, .105, .008, 0, .06), spoke(.12, .032, .014, -.105, .008, 0, -.06), spoke(.02, .125, .014, .022, -.108, 0, .1), spoke(.02, .125, .014, -.022, -.108, 0, -.1)]), trim));
  spin.add(new THREE.Mesh(new THREE.TorusGeometry(.172, .0182, 8, 4, .11).rotateZ(Math.PI / 2 - .055), new THREE.MeshBasicMaterial({ color: 0xd9bd12 })));
  spin.add(new THREE.Mesh(merge([[.082, -.062], [-.082, -.062], [.056, -.092], [-.056, -.092]].map(([x, y]) => new THREE.CylinderGeometry(.013, .013, .02, 12).rotateX(Math.PI / 2).translate(x, y, .012))), trim));
  group.add(wheel); group.visible = false;
  return { group, spin, cv, g: cv.getContext('2d'), tex, eye: new THREE.Vector3(X, Y(1.055), Z(-.33)) };
}
function navTex() {
  const t = new THREE.CanvasTexture(canvas(256, 96, (g, w, h) => { g.fillStyle = '#0a1014'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2c4450'; g.lineWidth = 3; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(i * 34 - 20, 0); g.lineTo(i * 30 + 10, h); g.stroke(); } for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(0, i * 30 + 6); g.lineTo(w, i * 26 + 16); g.stroke(); } g.strokeStyle = '#3fae7c'; g.lineWidth = 7; g.beginPath(); g.moveTo(20, h); g.lineTo(90, 48); g.lineTo(170, 58); g.lineTo(230, 0); g.stroke(); })); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function drawGauge(ck, rpm, gear, kph, lamps) {
  const g = ck.g, W = 512, H = 192, cx = 256, cy = 100, r = 84; g.fillStyle = '#07090b'; g.fillRect(0, 0, W, H);
  const A = v => Math.PI * .75 + v / 10000 * Math.PI * 1.5;
  g.lineWidth = 9; g.strokeStyle = '#6d747a'; g.beginPath(); g.arc(cx, cy, r, A(0), A(9000)); g.stroke(); g.strokeStyle = '#d8251c'; g.beginPath(); g.arc(cx, cy, r, A(9000), A(10000)); g.stroke();
  g.fillStyle = '#e8edf0'; g.font = '600 17px Overpass,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i <= 10; i++) g.fillText(i, cx + Math.cos(A(i * 1000)) * 63, cy + Math.sin(A(i * 1000)) * 63);
  g.strokeStyle = '#f0cf1c'; g.lineWidth = 6; g.beginPath(); g.moveTo(cx - Math.cos(A(rpm)) * 10, cy - Math.sin(A(rpm)) * 10); g.lineTo(cx + Math.cos(A(rpm)) * 74, cy + Math.sin(A(rpm)) * 74); g.stroke();
  g.fillStyle = '#fff'; g.font = '700 34px Overpass,sans-serif'; g.fillText(gear, cx, cy + 62);
  g.font = '700 58px Overpass,sans-serif'; g.fillText(Math.round(kph), 88, 92); g.font = '500 18px Overpass,sans-serif'; g.fillStyle = '#9fb2bd'; g.fillText('km/h', 88, 132);
  g.font = '600 20px Overpass,sans-serif'; lamps.forEach(([n, on], i) => { g.fillStyle = on ? '#f0cf1c' : '#33414a'; g.fillText(n, 424, 52 + i * 44); });
  ck.tex.needsUpdate = true;
}
