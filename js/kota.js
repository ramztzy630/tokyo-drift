// Shibuya: gedung dari OpenStreetMap/Overture (blender/kota/bangun.py), fasad modul Blender dalam texture array, cahaya jalan dipanggang.
import * as THREE from '../vendor/three.module.js'; import { medan } from './medan.js';
const url = f => new URL('../model/' + f, import.meta.url);
export async function buka(f) { // [u32 panjang json][json][data], deflate
  const r = await fetch(url(f)); if (!r.ok) throw new Error(f + ' tidak ditemukan'); const d = await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(), L = new DataView(d).getUint32(0, true);
  return { h: JSON.parse(new TextDecoder().decode(new Uint8Array(d, 4, L))), d, o: 4 + L };
}
const TIPE = { int16: Int16Array, uint16: Uint16Array, int8: Int8Array, uint8: Uint8Array, uint32: Uint32Array };
const gambar = f => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(f + ' gagal dimuat')); i.src = url(f); });
const piksel = (im, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data; c.width = 0; return d; };
async function larik(dasar, topeng, W, H, an) { // gambar bertumpuk -> texture array; topeng kaca masuk kanal alfa
  const im = await gambar(dasar), n = Math.round(im.height / im.width * W / H), px = piksel(im, W, H * n);
  if (topeng) { const t = piksel(await gambar(topeng), W, H * n); for (let i = 0; i < px.length; i += 4) px[i + 3] = t[i]; }
  const t = new THREE.DataArrayTexture(new Uint8Array(px.buffer), W, H, n); t.colorSpace = THREE.SRGBColorSpace; t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = an; t.onUpdate = () => { t.image.data = null; }; t.needsUpdate = true; return t;
}
let bersama = null; // tekstur dipakai dua peta, cukup dimuat sekali
export function muatFasad() { return bersama ||= Promise.all([larik('fasad-dasar.webp', 'fasad-kaca.webp', 512, 512, 4), larik('fasad-nyala.webp', null, 512, 512, 2), larik('toko-dasar.webp', 'toko-kaca.webp', 1024, 512, 4), larik('toko-nyala.webp', null, 1024, 512, 4)]).then(([a, b, c, d]) => ({ a, b, c, d })).catch(e => { bersama = null; throw e; }); }

// ---------- shader ----------
export const KABUT = { warna: new THREE.Color(.040, .036, .056) };
const UM = `precision highp float;uniform vec3 fc;uniform float fd;vec3 kabut(vec3 c,float d){float f=1.-exp(-d*d*fd*fd);return mix(c,fc,f);}
vec4 akhir(vec3 c,float a){
#ifdef TONE_MAPPING
 c=toneMapping(c);
#endif
 return linearToOutputTexel(vec4(c,a));}
`;
const uk = () => ({ fc: { value: KABUT.warna }, fd: { value: .0042 } });
/** Fasad. cermin = versi buram & murah untuk pantulan aspal; toko = lantai dasar */
export function matFasad(T, { toko = false, cermin = false } = {}) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { ...uk(), A: { value: toko ? T.c : T.a }, N: { value: toko ? T.d : T.b } }, defines: { ...(toko && { TOKO: 1 }), ...(cermin && { CERMIN: 1 }) },
    vertexShader: `in vec2 u;in vec4 n;in vec4 c;out vec2 vU;flat out float vL;flat out float vS;out vec3 vC;out vec3 vP;flat out vec3 vN;
void main(){vU=u/128.;vL=n.w;vS=floor(c.w*255.+.5);vC=c.rgb*c.rgb*.92;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=n.xyz/127.;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: UM + `precision highp sampler2DArray;uniform sampler2DArray A,N;in vec2 vU;flat in float vL;flat in float vS;in vec3 vC;in vec3 vP;flat in vec3 vN;out vec4 o;
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.13);}
void main(){vec3 V=vP-cameraPosition;float d=length(V);vec3 k;
#ifdef TOKO
 vec3 q=vec3(vU,vL);
 #ifdef CERMIN
 k=texture(A,q,4.5).rgb*vC*.7+texture(N,q,4.5).rgb*1.9;
 #else
 vec4 a=texture(A,q);V/=d;float dn=max(.18,-dot(V,vN));vec2 gs=a.a*vec2((V.x*vN.z-V.z*vN.x)/9.6,V.y/4.2)*min(1.5/dn,4.);k=a.rgb*(vC*1.05)+texture(N,q+vec3(gs*(1.-smoothstep(30.,60.,d)),0.)).rgb*1.55;
 vec3 r=reflect(V,vN);float f=.05+.55*pow(1.-abs(dot(V,vN)),4.);k+=a.a*f*(vC*.8+vec3(.05,.04,.06));
 #endif
#else
 if(vL>13.5){k=.42*vC;
 #ifndef CERMIN
  float b=fract(sin(dot(floor(vP.xz*.7+vP.y*.3),vec2(12.9,78.2)))*43758.5);k*=.93+.07*b;
 #endif
 }else{
 vec3 q=vec3(vU*.25,vL);
 #ifdef CERMIN
 vec4 a=texture(A,q,5.);vec3 g=texture(N,q,4.2).rgb;
 #else
 vec4 a=texture(A,q);V/=d;float dn=max(.2,-dot(V,vN));vec3 g=texture(N,q+vec3(a.a*vec2((V.x*vN.z-V.z*vN.x)/12.8,V.y/13.6)*min(.8/dn,1.)*(1.-smoothstep(40.,80.,d)),0.)).rgb;
 #endif
 // jendela dihidupkan acak per petak & per gedung; layer bermotif cahaya (6,7,12) tetap utuh
 vec2 s=floor(vU);float hh=h2(s+vS*vec2(1.7,3.1)),fl=h2(vec2(s.y*3.7,vS*5.3));float on=smoothstep(.40,.44,hh*.62+fl*.5);vec3 wr=mix(vec3(1.12,.94,.74),vec3(.86,1.,1.2),step(.62,fract(hh*7.3+fl)));
 float tetap=(vL>5.5&&vL<7.5)||vL>11.5?1.:0.;float jauh=smoothstep(140.,320.,d);on=mix(on,.55,jauh);
 #ifdef CERMIN
 on=mix(on,.5,.75);
 #endif

 vec3 e=g*mix((on*(.75+1.3*fract(hh*13.7))+.03)*wr,vec3(1.),tetap)*(vL>11.5?.85:1.4);
 k=a.rgb*vC*1.1+e;
 #ifndef CERMIN
 vec3 r=reflect(V,vN);float f=.06+.6*pow(1.-abs(dot(V,vN)),4.);float bl=fract(sin(floor(r.x*9.+vS)*12.9+floor(r.z*9.)*78.2)*43758.5);vec3 lg=mix(vec3(.30,.17,.12),vec3(.045,.05,.085),smoothstep(-.05,.42,r.y));lg*=.65+.7*bl*step(r.y,.35);k+=a.a*f*lg;
 #endif
 }
#endif
 
#ifdef CERMIN
 k*=exp(vP.y*.055);
#endif
 o=akhir(kabut(k,d),1.);}` });
}
function matPapan(tex, rek, cermin) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { ...uk(), T: { value: tex }, t: { value: 0 }, rk: { value: rek } }, defines: { RN: rek.length, ...(cermin && { CERMIN: 1 }) },
    vertexShader: `in vec2 u;in vec4 n;in vec4 c;out vec2 vU;flat out float vA;out vec4 vC;out vec3 vP;void main(){vU=u;vA=n.w;vC=c;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: UM + `uniform sampler2D T;uniform float t;uniform vec4 rk[RN];in vec2 vU;flat in float vA;in vec4 vC;in vec3 vP;out vec4 o;
void main(){float d=length(vP-cameraPosition);vec3 k;
 if(vA<.5)k=texture(T,vU
#ifdef CERMIN
 ,3.
#endif
 ).rgb;else{vec2 q=(vU-rk[0].xy)/rk[0].zw;float s=t/5.5+vA*2.37,f=fract(s);int i=int(mod(floor(s)*5.+vA*3.,float(RN)));q.x+=pow(max(0.,1.-f*9.),2.)*.35*step(.5,fract(vA*.5));q=(q-.5)*(1.-.05*f)+.5;q=clamp(q,.005,.995);vec4 b=rk[i];k=texture(T,b.xy+q*b.zw
#ifdef CERMIN
 ,3.
#endif
 ).rgb;k*=smoothstep(0.,.05,f)*1.15;
#ifndef CERMIN
 vec2 g=abs(fract(q*vec2(220.,124.))-.5);float a=1.-smoothstep(12.,45.,d);k*=mix(1.,1.45*smoothstep(.5,.2,max(g.x,g.y)),a);
#endif
 }
 k*=vC.rgb*vC.a*(255./80.)*1.25;o=akhir(kabut(k,d*.8),1.);}` });
}
/** Benda padat (tiang, mobil parkir, pohon): warna titik ber-AO, cahaya diambil dari peta cahaya tanah */
export function matBenda(lm, batas, dua = false) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: dua ? THREE.DoubleSide : THREE.FrontSide, uniforms: { ...uk(), L: { value: lm }, b: { value: new THREE.Vector4(batas[0], batas[1], batas[2] - batas[0], batas[3] - batas[1]) } },
    vertexShader: `uniform sampler2D L;uniform vec4 b;in vec3 n;in vec4 c;out vec3 vC;out vec3 vP;void main(){mat4 M=modelMatrix;
#ifdef USE_INSTANCING
 M=M*instanceMatrix;
#endif
 vec4 w=M*vec4(position,1.);vec3 N=normalize(mat3(M)*n);vP=w.xyz;vec2 q=(w.xz+N.xz*1.2-b.xy)/b.zw;vec3 l=textureLod(L,q,1.5).rgb;l=l*l*1.8;float y=max(0.,w.y);vec3 a=c.rgb*c.rgb;
 vec3 V=normalize(cameraPosition-w.xyz);float f=pow(1.-max(0.,dot(V,N)),3.);
 vC=mix(a*(l*(.75+.45*N.y*step(0.,N.y)+.25*max(0.,-N.y))/(1.+y*y*.012)+vec3(.05,.05,.07))+f*vec3(.05,.045,.055),a*2.4,c.a);gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: UM + `in vec3 vC;in vec3 vP;out vec4 o;void main(){o=akhir(kabut(vC,length(vP-cameraPosition)),1.);}` });
}
const matTanah = (lm, batas, o) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: !!o.tembus, depthWrite: !o.tembus || !!o.tulis, polygonOffset: !!o.geser, polygonOffsetFactor: o.geser || 0, polygonOffsetUnits: o.geser || 0,
  uniforms: { ...uk(), L: { value: lm }, T: { value: o.tex || null }, w: { value: new THREE.Color(...(o.warna || [1, 1, 1])) }, b: { value: new THREE.Vector4(batas[0], batas[1], batas[2] - batas[0], batas[3] - batas[1]) }, basah: { value: 1 } }, defines: { [o.jenis]: 1, SK: (1 / (o.sk || 6)).toFixed(5) },
  vertexShader: `out vec3 vP;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: UM + `uniform sampler2D L,T;uniform vec3 w;uniform vec4 b;uniform float basah;in vec3 vP;out vec4 o;
void main(){vec3 V=vP-cameraPosition;float d=length(V);vec3 l=texture(L,(vP.xz-b.xy)/b.zw).rgb;l=l*l*1.55;float a=1.;vec3 k;
#ifdef ASPAL
 vec4 t=texture(T,vP.xz*SK);float tm=texture(T,vP.zx*SK*.113+.3).a;float air=basah*smoothstep(.62,1.05,1.-min(t.a,1.)+(1.-tm)*.75);float c=max(.0,-V.y/d);float F=pow(1.-c,4.);
 k=t.rgb*t.rgb*mix(2.6,2.0,basah)*l;a=mix(1.,mix(.94,.66,air)-F*mix(.16,.40,air),basah);k+=basah*(1.-t.a)*.02*l;
#endif
#ifdef UBIN
 k=texture(T,vP.xz*SK).rgb;k=k*k*w*l;
#endif
#ifdef CAT
 float s=texture(T,vP.xz*.21).r;k=w*l*(.55+.7*s);a=.55+.75*s;a=min(a,.94);
#endif
 o=akhir(kabut(k,d),a);}` });

// tekstur tanah dibuat di tempat: tidak menambah unduhan
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const kanvas = (w, h, f, srgb) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.premultiplyAlpha = false; return t; };
function texAspal() {
  const N = 512, G = 64, n = Array.from({ length: 3 }, () => Float32Array.from({ length: G * G }, rnd)), v = (k, x, y, g) => { x = x / N * g; y = y / N * g; const i = x | 0, j = y | 0, u = x - i, w = y - j, s = u * u * (3 - 2 * u), r = w * w * (3 - 2 * w), a = (p, q) => n[k][(p % g) + (q % g) * g]; return (a(i, j) * (1 - s) + a(i + 1, j) * s) * (1 - r) + (a(i, j + 1) * (1 - s) + a(i + 1, j + 1) * s) * r; }, px = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = (y * N + x) * 4, b = rnd(), m = v(0, x, y, 4) * .55 + v(1, x, y, 9) * .3 + v(2, x, y, 21) * .15, c = 78 + (m - .5) * 26 + (b - .5) * 34 + (b > .982 ? 46 : 0) - (b < .03 ? 24 : 0); px[i] = c; px[i + 1] = c * 1.005; px[i + 2] = c * 1.03; px[i + 3] = 255 * Math.min(1, Math.max(0, m * 1.05)); }
  const t = new THREE.DataTexture(px, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
const texUbin = () => kanvas(512, 512, g => { g.fillStyle = '#3c3a38'; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 16; y++) for (let x = -1; x < 8; x++) { const c = 104 + rnd() * 34 + (rnd() > .9 ? 16 : 0), o = y % 2 * 32; g.fillStyle = `rgb(${c},${c * .975},${c * .945})`; g.fillRect(x * 64 + o + 1.5, y * 32 + 1.5, 61, 29); if (x === -1 && o) g.fillRect(7 * 64 + o + 1.5, y * 32 + 1.5, 61, 29); } for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * .16})`; g.fillRect(rnd() * 512, rnd() * 512, 1 + rnd() * 3, 1 + rnd() * 3); } });

/** Potongan jaring yang berbagi satu buffer: tiap grup = satu rentang indeks */
function jaringGrup(attrs, ix, grup, mats, sk) {
  const V = new THREE.Vector3(); return grup.map(([id, s, n]) => { const g = new THREE.BufferGeometry(); for (const k in attrs) g.setAttribute(k, attrs[k]); g.setIndex(ix); g.setDrawRange(s * 6, n * 6);
    const b = new THREE.Box3(), p = attrs.position.array; for (let i = s * 4; i < (s + n) * 4; i++) b.expandByPoint(V.set(p[i * 3], p[i * 3 + 1], p[i * 3 + 2])); g.boundingBox = b; g.boundingSphere = b.getBoundingSphere(new THREE.Sphere());
    const mk = m => { const o = new THREE.Mesh(g, m); o.scale.setScalar(sk); o.matrixAutoUpdate = false; o.updateMatrix(); return o; }; return { id, m: mk(mats[0]), c: mats[1] && mk(mats[1]), pusat: g.boundingSphere.center.clone().multiplyScalar(sk), r: g.boundingSphere.radius * sk }; });
}
const indeksKotak = n => { const ix = new Uint32Array(n * 6); for (let i = 0; i < n; i++) { const b = i * 4; ix.set([b, b + 1, b + 2, b, b + 2, b + 3], i * 6); } return new THREE.BufferAttribute(ix, 1); };

/** Bangun Shibuya. Bentuk hasilnya sama dengan arena (world.js). */
export async function bangunShibuya(scene, info = () => {}) {
  info('Memuat Shibuya'); const [K, B, T, lim, pim] = await Promise.all([buka('shibuya.bin'), buka('properti.bin'), muatFasad(), gambar('shibuya-cahaya.webp'), gambar('papan.webp')]);
  const H = K.h, ambil = n => { const [o, c, t] = H.buf[n]; return new TIPE[t](K.d, K.o + o, c); }, bt = H.batas;
  const tx = (im, srgb) => { const t = new THREE.Texture(im); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; return t; }, lm = tx(lim), papan = tx(pim, true); lm.generateMipmaps = true;
  const mirror = new THREE.Group(); mirror.scale.y = -1; scene.add(mirror); scene.background = KABUT.warna.clone(); scene.fog = null;
  const hemi = new THREE.HemisphereLight(0xffffff, 0x3a3230, 1.5), sun = new THREE.DirectionalLight(0xffe2c0, 1.2); sun.position.set(-20, 60, 25); scene.add(hemi, sun);
  // --- langit: pendar kota di cakrawala ---
  const langit = new THREE.Mesh(new THREE.SphereGeometry(820, 24, 12), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.BackSide, depthWrite: false, uniforms: uk(), vertexShader: 'out vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=vec4(p.xy,p.w*.99999,p.w);}', fragmentShader: UM + 'in vec3 d;out vec4 o;void main(){vec3 n=normalize(d);float y=abs(n.y);vec3 k=mix(vec3(.115,.070,.075),vec3(.012,.014,.030),smoothstep(0.,.55,y));k+=vec3(.05,.03,.02)*(sin(n.x*5.+n.z*3.)*.5+.5)*exp(-y*6.);o=akhir(mix(k,fc,exp(-y*22.)*.6),1.);}' })); langit.renderOrder = .5; langit.frustumCulled = false; scene.add(langit);
  // --- gedung, toko, papan ---
  const rk = Array.from({ length: 12 }, (_, i) => i).map(i => new THREE.Vector4(...H.rek[i])), mats = { kota: [matFasad(T), matFasad(T, { cermin: true })], toko: [matFasad(T, { toko: true }), matFasad(T, { toko: true, cermin: true })], papan: [matPapan(papan, rk), matPapan(papan, rk, true)] }, grup = [];
  for (const m of ['kota', 'toko', 'papan']) { const a = { position: new THREE.BufferAttribute(ambil(m + '_p'), 3), u: new THREE.BufferAttribute(ambil(m + '_u'), 2, m === 'papan'), n: new THREE.BufferAttribute(ambil(m + '_n'), 4), c: new THREE.BufferAttribute(ambil(m + '_c'), 4, m === 'papan') }; a.c.normalized = true; if (m !== 'papan') { a.c = campur(ambil(m + '_c')); } for (const g of jaringGrup(a, indeksKotak(H.m[m].nq), H.m[m].grup, mats[m], .02)) { g.jenis = m; scene.add(g.m); mirror.add(g.c); grup.push(g); } }
  // --- tanah ---
  const aspal = texAspal(), ubin = texUbin(), sk = [.02, .001, .02], tanah = (n, m, r) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(ambil(n + '_p'), 3)); g.setIndex(new THREE.BufferAttribute(ambil(n + '_i'), 1)); const o = new THREE.Mesh(g, m); o.scale.set(...sk); o.renderOrder = r; scene.add(o); return o; };
  const mAsp = matTanah(lm, bt, { jenis: 'ASPAL', tex: aspal, sk: 5.2, tembus: true, tulis: true }), W = bt[2] - bt[0], D = bt[3] - bt[1], dasar = new THREE.Mesh(new THREE.PlaneGeometry(W, D).rotateX(-Math.PI / 2).translate((bt[0] + bt[2]) / 2, 0, (bt[1] + bt[3]) / 2), mAsp); dasar.renderOrder = 1; scene.add(dasar);
  tanah('trotoar', matTanah(lm, bt, { jenis: 'UBIN', tex: ubin, sk: 2.4, warna: [1.5, 1.45, 1.4] }), 0); tanah('kerb', matTanah(lm, bt, { jenis: 'UBIN', tex: ubin, sk: 9, warna: [1.9, 1.88, 1.82] }), 0); tanah('ubin', matTanah(lm, bt, { jenis: 'CAT', tex: aspal, warna: [.55, .36, .03] }), 0);
  tanah('cat', matTanah(lm, bt, { jenis: 'CAT', tex: aspal, warna: [.95, .95, .92], tembus: true, geser: -2 }), 2); tanah('kuning', matTanah(lm, bt, { jenis: 'CAT', tex: aspal, warna: [.85, .52, .06], tembus: true, geser: -2 }), 2);
  // --- perabot: satu InstancedMesh per jenis, isinya hanya yang dekat ---
  const mB = matBenda(lm, bt), mD = matBenda(lm, bt, true), JARAK = { lampu: 210, tianglistrik: 150, lampurendah: 130, sinyal: 170, beton: 240, pagar: 95, pohon: 150, vending: 95, kotak: 80, ac: 70, tandon: 230, antena: 260, ruangatap: 230, rangka: 170, taksi: 130, van: 130 }, PANTUL = new Set(['lampu', 'sinyal', 'vending', 'taksi', 'van', 'lampurendah']), geo = n => { const q = B.h[n], b = (i, T) => new T(B.d, B.o + q.b[i][0], q.b[i][1]), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(b(0, Int16Array), 3)); g.setAttribute('n', new THREE.BufferAttribute(b(1, Int8Array), 3, true)); g.setAttribute('c', new THREE.BufferAttribute(b(2, Uint8Array), 4, true)); g.setIndex(new THREE.BufferAttribute(b(3, Uint16Array), 1)); return [g, q.s]; };
  const m4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), perabot = [], posts = [];
  for (const [n, L] of Object.entries(H.props)) {
    if (!JARAK[n]) continue; const [g, s] = geo(n), im = new THREE.InstancedMesh(g, n === 'pohon' ? mD : mB, L.length), M = new Float32Array(L.length * 16); im.frustumCulled = false; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    L.forEach(([x, y, z, a, k], i) => m4.compose(v1.set(x, y, z), qt.setFromAxisAngle(Y, a), v2.setScalar(s * k)).toArray(M, i * 16)); scene.add(im); let c = null; if (PANTUL.has(n)) { c = new THREE.InstancedMesh(g, mB, L.length); c.instanceMatrix = im.instanceMatrix; c.frustumCulled = false; mirror.add(c); }
    perabot.push({ L, M, im, c, d2: JARAK[n] ** 2, r: n === 'lampu' || n === 'pohon' || n === 'rangka' || n === 'tianglistrik' ? 8 : 4 }); const rr = { lampu: .14, lampurendah: .14, sinyal: .14, tianglistrik: .18, pohon: .2 }[n]; if (rr) for (const [x, , z] of L) posts.push({ x, z, r: rr });
  }
  // --- pendar lampu ---
  const glow = kanvas(64, 64, g => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,.9)'); q.addColorStop(.2, 'rgba(255,255,255,.32)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }); glow.wrapS = glow.wrapT = THREE.ClampToEdgeWrapping; glow.colorSpace = THREE.SRGBColorSpace;
  { const p = [], c = []; for (const [x, , z, a] of H.props.lampu || []) { p.push(x + Math.sin(a) * 1.9, 7.55, z + Math.cos(a) * 1.9); c.push(...((x + z) % 90 < 55 ? [.75, .52, .30] : [.5, .56, .66])); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const pt = new THREE.Points(g, new THREE.PointsMaterial({ map: glow, size: 5.5, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); pt.renderOrder = 4; pt.frustumCulled = false; scene.add(pt); const m = pt.clone(); m.renderOrder = 0; mirror.add(m); }
  // --- kereta di jembatan ---
  const [kg, ks] = geo('kereta'), rel = H.kereta, NG = 8, kr = new THREE.InstancedMesh(kg, mB, NG); kr.frustumCulled = false; scene.add(kr); let kt = 30; const titikRel = d => { const i = Math.max(0, Math.min(rel.length - 2, Math.floor(d / 8))), f = d / 8 - i, a = rel[i], b = rel[i + 1]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }, PR = (rel.length - 1) * 8;
  const kereta = dt => { kt += dt * 17; if (kt > PR + NG * 20 + 260) kt = 0; let n = 0; for (let i = 0; i < NG; i++) { const d = kt - i * 20; if (d < 10 || d > PR - 10) continue; const [ax, az] = titikRel(d - 7), [bx, bz] = titikRel(d + 7); kr.setMatrixAt(n++, m4.compose(v1.set((ax + bx) / 2, 6.1, (az + bz) / 2), qt.setFromAxisAngle(Y, Math.atan2(bx - ax, bz - az)), v2.setScalar(ks))); } kr.count = n; kr.instanceMatrix.needsUpdate = true; };
  // --- tabrakan & tinggi tanah dari peta jarak ---
  const { sdf, tinggi } = medan(bt, H.grid, ambil('sdm'), ambil('sdj'));
  // --- yang digambar: daftar tampak dari jalan (dipanggang) lalu kerucut kamera ---
  const LH = H.lihat, fr = new THREE.Frustum(), pv = new THREE.Matrix4(), bola = new THREE.Sphere(); let tl = 0, lama = null, hm = false; const tampak = new Set();
  const lc = document.createElement('canvas'); lc.width = lc.height = 256; const lg = lc.getContext('2d', { willReadFrequently: true }); lg.drawImage(lim, 0, 0, 256, 256); const LP = lg.getImageData(0, 0, 256, 256).data; lc.width = 0; const cL = new THREE.Color(1, 1, 1), cT = new THREE.Color();
  const update = (cam, dt, wet, mobil) => {
    const p = cam.position; langit.position.set(0, 0, 0); mats.papan[0].uniforms.t.value = mats.papan[1].uniforms.t.value += dt; kereta(dt);
    if (!lama || Math.hypot(p.x - lama.x, p.z - lama.z) > 3) { lama = p.clone(); tampak.clear(); const d = LH.map((q, i) => [(q[0] - p.x) ** 2 + (q[1] - p.z) ** 2, i]).sort((a, b) => a[0] - b[0]); for (let k = 0; k < (hm ? 3 : 5); k++) if (k < 2 || d[k][0] < 480) for (const g of LH[d[k][1]][2]) tampak.add(g); }
    for (const g of grup) { const dx = g.pusat.x - p.x, dz = g.pusat.z - p.z, d = Math.hypot(dx, dz) - g.r; g.m.visible = tampak.has(g.id) && (g.jenis === 'kota' || d < (g.jenis === 'toko' ? 260 : 420)); g.c.visible = wet && g.m.visible && d < (hm ? 45 : 75) && g.id !== 0 && (!hm || g.jenis === 'papan'); }
    if ((tl -= dt) <= 0 || dt === 0) { tl = .09; cam.updateMatrixWorld(); fr.setFromProjectionMatrix(pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const o of perabot) { let n = 0; const A = o.im.instanceMatrix.array; for (let i = 0; i < o.L.length; i++) { const q = o.L[i], dx = q[0] - p.x, dz = q[2] - p.z; if (dx * dx + dz * dz > (hm ? o.d2 * .3 : o.d2)) continue; bola.center.set(q[0], q[1] + 2, q[2]); bola.radius = o.r + 3; if (!fr.intersectsSphere(bola)) continue; A.set(o.M.subarray(i * 16, i * 16 + 16), n++ * 16); } o.im.count = n; o.im.visible = n > 0; if (o.c) { o.c.count = n; o.c.visible = wet && n > 0 && !hm; } o.im.instanceMatrix.needsUpdate = true; } }
    if (mobil) { const u = Math.max(0, Math.min(255, (mobil[0] - bt[0]) / W * 256 | 0)), v = Math.max(0, Math.min(255, (mobil[2] - bt[1]) / D * 256 | 0)), i = (v * 256 + u) * 4, f = q => (LP[i + q] / 255) ** 2 * 4; cT.setRGB(f(0) + .16, f(1) + .16, f(2) + .19); cL.lerp(cT, dt ? 1 - Math.exp(-dt * 7) : 1); hemi.color.copy(cL); hemi.intensity = 2.1; sun.color.copy(cL); sun.intensity = 1.5; }
  };
  const ruang = (x, z) => H.tiang.some(t => Math.hypot(t[0] - x, t[1] - z) < 17) || rel.some(t => Math.hypot(t[0] - x, t[1] - z) < 11) ? 1 : 0;
  const [sx, sz, sa] = H.mulai;
  return { colliders: { boxes: [], posts, sdf }, mirror, glow, coneStep: () => 0, coneReset: () => {}, setWet: w => { mAsp.uniforms.basah.value = +w; mirror.visible = w; }, start: { x: sx, z: sz, yaw: sa }, tinggi, update, ruang, hemat: v => { if (hm !== v) { hm = v; lama = null; } } };
}
function campur(a) { // warna 0..1, kanal keempat = benih mentah 0..255: pakai atribut ternormalisasi lalu dikali di shader
  return new THREE.BufferAttribute(a, 4, true);
}
/** Gedung sederhana berfasad Blender untuk arena: daftar {x,z,w,d,h,a,lapis} */
export function gedungArena(list, T) {
  const P = [], U = [], N = [], C = [], q = (p, n, uv, l, c, s) => { p.forEach((v, i) => { P.push(...v); U.push(uv[i][0] * 128, uv[i][1] * 128); N.push(n[0] * 127, n[1] * 127, n[2] * 127, l); C.push(...c[i], s); }); };
  for (const { x, z, w, d, h, a, l, s } of list) { const c = Math.cos(a), k = Math.sin(a), W = (u, y, v) => [x + u * c + v * k, y, z - u * k + v * c], nf = Math.round(h / 3.4), top = nf * 3.4, cc = [[120, 104, 96], [120, 104, 96], [62, 62, 74], [62, 62, 74]];
    for (const [ax, az, bx, bz, L, nx, nz] of [[-w, d, w, d, w * 2, 0, 1], [w, d, w, -d, d * 2, 1, 0], [w, -d, -w, -d, w * 2, 0, -1], [-w, -d, -w, d, d * 2, -1, 0]]) { const n = [nx * c + nz * k, 0, -nx * k + nz * c], b = Math.round(L / 3.2), A = W(ax, 0, az), B = W(bx, 0, bz), t = y => [[A[0], y, A[2]], [B[0], y, B[2]]]; const [a0, b0] = t(0), [a1, b1] = t(top), [a2, b2] = t(top + 1.3); q([a0, b0, b1, a1], n, [[0, 0], [b, 0], [b, nf], [0, nf]], l, cc, s); q([a1, b1, b2, a2], n, [[0, 0], [b, 0], [b, .4], [0, .4]], 14, cc.map(() => [70, 68, 76]), s); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('u', new THREE.BufferAttribute(Int16Array.from(U), 2)); g.setAttribute('n', new THREE.BufferAttribute(Int8Array.from(N), 4)); g.setAttribute('c', new THREE.BufferAttribute(Uint8Array.from(C), 4, true)); g.setIndex(indeksKotak(P.length / 12));
  return [new THREE.Mesh(g, matFasad(T)), new THREE.Mesh(g, matFasad(T, { cermin: true }))];
}
