// Kota (Shibuya, Ginza): gedung dari OpenStreetMap/Overture (blender/kota/bangun.py), fasad modul Blender (warna, nyala, relief) dalam texture array, cahaya & bayangan matahari dipanggang.
import { faseLampu, SIKLUS_LAMPU } from './arus.js';
import * as THREE from '../vendor/three.module.js'; import { medan } from './medan.js'; import { ktx2, hitung } from './aset.js';
const url = f => new URL('../model/' + f, import.meta.url);
export const buka = f => hitung(baca(f)); async function baca(f) { // [u32 panjang json][json][data], deflate
  const r = await fetch(url(f)); if (!r.ok) throw new Error(f + ' tidak ditemukan'); const d = await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(), L = new DataView(d).getUint32(0, true);
  return { h: JSON.parse(new TextDecoder().decode(new Uint8Array(d, 4, L))), d, o: 4 + L };
}
const TIPE = { int16: Int16Array, uint16: Uint16Array, int8: Int8Array, uint8: Uint8Array, uint32: Uint32Array };
const gambar = f => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(f + ' gagal dimuat')); i.src = url(f); });
const piksel = (im, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data; c.width = 0; return d; };
let bersama = null; // tekstur dipakai semua peta, cukup dimuat sekali
export function muatFasad() { const D = { ulang: true }, N = { ulang: true, srgb: false, aniso: 2 }; return bersama ||= Promise.all([ktx2('fasad-dasar', D), ktx2('fasad-nyala', N), ktx2('toko-dasar', D), ktx2('toko-nyala', { ...N, aniso: 4 }), ktx2('fasad-relief', N), ktx2('toko-relief', N), ktx2('papan')]).then(([a, b, c, d, e, f, p]) => ({ a, b, c, d, e, f, p, n: texNoda() })).catch(e => { bersama = null; throw e; }); }

// ---------- shader ----------
export const RELIEF = { value: 90 }; // jarak relief dinding memudar habis; petak yang lebih jauh digambar dengan bahan ringan
export const KABUT = { warna: new THREE.Color(.040, .036, .056), fd: { value: .0042 } };
// Bahan kota menulis cahaya HDR mentah; ACES, bloom, dan warna akhir ada di lapis.js
export const LANGIT = { value: null };                 // kubus kecil dari HDRI: pantulan kaca, genangan, air
const V3 = (x, y, z) => ({ value: new THREE.Vector3(x, y, z) });
/** Waktu: satu set uniform dipakai bersama semua bahan. S arah matahari, sc warnanya, kz/kh langit atas/cakrawala, nl lampu jalan, ne nyala jendela & papan, lt ambang jendela menyala */
export const WAKTU = { S: V3(-.94, .26, .2), sc: V3(0, 0, 0), kz: V3(0, 0, 0), kh: V3(0, 0, 0), nl: { value: 1 }, ne: { value: 1 }, lt: { value: .40 }, senja: { value: 0 }, nama: 'malam' };
export function setWaktu(n) { const W = WAKTU, s = n === 'senja'; W.nama = n; W.senja.value = +s;
  if (s) { W.sc.value.set(3.1, 1.52, .66); W.kz.value.set(.215, .235, .40); W.kh.value.set(.62, .34, .27); W.nl.value = .50; W.ne.value = .72; W.lt.value = .52; KABUT.warna.setRGB(.50, .27, .235); }
  else { W.sc.value.set(0, 0, 0); W.kz.value.set(.010, .011, .020); W.kh.value.set(.045, .032, .036); W.nl.value = 1; W.ne.value = 1; W.lt.value = .40; KABUT.warna.setRGB(.052, .040, .066); } }
export const UM = `precision highp float;uniform vec3 fc,S,sc,kz,kh;uniform float fd,nl,ne,senja;
vec3 kabut(vec3 c,float d,vec3 V){float f=1.-exp(-d*d*fd*fd);float g=pow(max(0.,dot(V,S)),7.);return mix(c,fc+sc*g*.34,f*mix(1.,.62,senja));}
vec3 udara(vec3 r){return mix(kh,kz,smoothstep(-.02,.55,r.y))*1.25;}
vec4 akhir(vec3 c,float a){return vec4(c*(1.+(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)*.03),a);}
`;
/** jam lampu lalu lintas (detik dalam satu siklus), diisi js/lalin.js supaya warna tiang = yang dipatuhi NPC */
export const LAMPU = { value: 0 }; const fasaSinyal = (H, zona, x, z, a) => { const sx = Math.sin(a), cz = Math.cos(a); let f = 0, bd = 65; H.jalur?.l.forEach(([o, n, , , s, fs]) => { if (s < 0 || n < 2) return; const t = H.jalur.t, X = t[o * 2] / 100, Z = t[o * 2 + 1] / 100, dx = t[o * 2 + 2] / 100 - X, dz = t[o * 2 + 3] / 100 - Z, d = Math.hypot(X - x, Z - z); if (d < bd && dx * sx + dz * cz > .7 * Math.hypot(dx, dz)) { bd = d; f = faseLampu(zona + s, fs); } }); return f; };
export const uk = () => ({ fc: { value: KABUT.warna }, fd: KABUT.fd, S: WAKTU.S, sc: WAKTU.sc, kz: WAKTU.kz, kh: WAKTU.kh, nl: WAKTU.nl, ne: WAKTU.ne, senja: WAKTU.senja });
const titik1 = (r, g, b) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, 255]), 1, 1); t.needsUpdate = true; return t; };
const petaKosong = () => ({ L: titik1(84, 84, 84), M: titik1(0, 255, 255), b: [-1000, -1000, 1000, 1000] }), uPeta = p => ({ L: { value: p.L }, M: { value: p.M }, b: { value: new THREE.Vector4(p.b[0], p.b[1], p.b[2] - p.b[0], p.b[3] - p.b[1]) } });
// cahaya malam di dinding: dari peta cahaya jalan, meredup ke atas
const CAHAYA = `uniform sampler2D L,M;uniform vec4 b;vec3 jalanan(vec2 q,float y){vec3 l=textureLod(L,q,2.).rgb;l*=l*4.;return (l*.62/(1.+pow(y/7.5,1.6))+vec3(.075,.070,.095)*(1.-.45*min(1.,y/60.))+vec3(.10,.055,.05)*exp(-y/26.))*.6*nl;}
`;
/** Fasad. cermin = versi buram & murah untuk pantulan aspal; toko = lantai dasar; peta = {L: cahaya, M: bayangan, b: batas} */
export function matFasad(T, { toko = false, cermin = false, jauh = false, peta = petaKosong() } = {}) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { ...uk(), ...uPeta(peta), lt: WAKTU.lt, rj: RELIEF, A: { value: toko ? T.c : T.a }, N: { value: toko ? T.d : T.b }, R: { value: toko ? T.f : T.e }, D: { value: T.n }, EQ: LANGIT }, defines: { ...(toko && { TOKO: 1 }), ...(cermin ? { CERMIN: 1 } : jauh ? {} : { RELIEF: 1 }), UK: toko ? 'vec2(9.6,4.2)' : 'vec2(12.8,13.6)' },
    vertexShader: `uniform float nl;` + CAHAYA + `in vec2 u;in vec4 n;in vec4 c;out vec2 vU;flat out float vL;flat out float vS;out vec3 vC;out vec3 vP;flat out vec3 vN;out vec4 vJ;
void main(){vU=u/128.;vL=n.w;vS=floor(c.w*255.+.5);vC=c.rgb*c.rgb*1.6;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=n.xyz/127.;float y=abs(w.y);vec2 q=(w.xz+vN.xz*1.7-b.xy)/b.zw;vJ=vec4(jalanan(q,y),mix(textureLod(M,q,2.).b,1.,smoothstep(3.,34.,y)));gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: UM + `precision highp sampler2DArray;uniform sampler2DArray A,N,R;uniform sampler2D D,M;uniform samplerCube EQ;uniform vec4 b;uniform float lt,rj;in vec2 vU;flat in float vL;flat in float vS;in vec3 vC;in vec3 vP;flat in vec3 vN;in vec4 vJ;out vec4 o;
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.13);}
// matahari: tinggi bayangan dipanggang per titik tanah, jadi dinding dapat garis bayangan tanpa shadow map
float sinar(){vec2 q=(vP.xz+vN.xz*1.3-b.xy)/b.zw;float h=textureLod(M,q,0.).r;h*=h*130.;float y=abs(vP.y);vec2 e=abs(q-.5);h=mix(h,14.,step(.497,max(e.x,e.y)));return smoothstep(-1.3,1.3,y-h);}
void main(){vec3 V=vP-cameraPosition;float d=length(V);V/=d;vec3 k,Nw=vN,T=vec3(vN.z,0.,-vN.x);float y=abs(vP.y),dn=max(.24,-dot(V,vN)),ao=1.;bool polos=
#ifdef TOKO
 false;vec3 q=vec3(vU,vL);
#else
 vL>13.5&&vL<14.5;vec3 q=vec3(vU*.25,vL>14.5?vL-1.:vL);
#endif
 vec2 gs=vec2(dot(V,T),V.y)/(UK*dn);
#ifdef RELIEF
 float dekat=1.-smoothstep(rj*.5,rj,d);vec4 no=texture(D,vec2(dot(vP,T),y)*.085);
 if(!polos){float h=clamp(.75-texture(R,q,2.5).b,-.2,.5)*.95;q.xy+=gs*h*dekat;vec3 rl=texture(R,q).rgb;vec2 e=(rl.xy*2.-1.)*1.15*dekat;Nw=normalize(T*e.x+vec3(0.,e.y,0.)+vN*sqrt(max(.05,1.-dot(e,e))));ao=1.-.42*dekat*clamp((.75-rl.b)*1.5,0.,1.);}
 else{vec2 e=(texture(D,vec2(dot(vP,T),y)*.45).rg-.5)*.35*dekat;Nw=normalize(vN+T*e.x+vec3(0.,e.y,0.));}
#endif
 vec4 a=polos?vec4(.42,.42,.42,0.):
#ifdef CERMIN
 texture(A,q,4.5);
#else
 texture(A,q);
#endif
#ifdef RELIEF
 a.rgb*=mix(1.,mix(.86,(.70+.36*no.g)*(.80+.34*no.b),dekat),(1.-a.a)*(polos?1.:.75));
#else
 a.rgb*=mix(1.,.86,(1.-a.a)*(polos?1.:.75));
#endif
 vec3 cahaya=vJ.rgb*(.42+.82*max(0.,dot(Nw,normalize(vN+vec3(0.,y<4.6?.55:-.65,0.)))));
 float mt=0.;if(senja>.5){cahaya+=mix(kh,kz,Nw.y*.5+.5)*vJ.w*ao;if(dot(vN,S)>0.){mt=sinar();cahaya+=sc*max(0.,dot(Nw,S))*mt*mix(1.,ao,.5);}}
 k=a.rgb*vC*cahaya;
 if(!polos){
#ifdef TOKO
 #ifdef CERMIN
 vec3 g=texture(N,q,4.5).rgb;k+=g*g*1.9*ne;
 #else
 vec3 g=texture(N,q+vec3(gs*a.a*min(1.,1.5*dn+.35)*.9*(1.-smoothstep(30.,60.,d)),0.)).rgb;k+=g*g*1.15*ne;
 #endif
#else
 #ifdef CERMIN
 vec3 g=texture(N,q,4.2).rgb;
 #else
 vec3 g=texture(N,q+vec3(gs*a.a*a.a*.42*(1.-smoothstep(40.,80.,d)),0.)).rgb;
 #endif
 g*=g;
 // jendela dihidupkan acak per petak & per gedung; layer bermotif cahaya tetap utuh
 vec2 s=floor(vU);float hh=h2(s+vS*vec2(1.7,3.1)),fl=h2(vec2(s.y*3.7,vS*5.3));float on=smoothstep(lt,lt+.04,hh*.62+fl*.5);vec3 wr=mix(vec3(1.12,.94,.74),vec3(.86,1.,1.2),step(.62,fract(hh*7.3+fl)));
 float tetap=(vL>5.5&&vL<7.5)||(vL>11.5&&vL<13.5)||(vL>15.5&&vL<18.5)?1.:0.;float jauh=smoothstep(140.,320.,d);on=mix(on,.55,jauh);
 #ifdef CERMIN
 on=mix(on,.5,.75);
 #endif
 k+=g*ne*mix((on*(.75+1.3*fract(hh*13.7))+.03)*wr,vec3(1.),tetap)*(tetap>.5?.62:.95);
#endif
#ifndef CERMIN
 if(a.a>.03||senja>.5&&mt>.02){vec3 r=reflect(V,Nw);float f=.06+.6*pow(1.-abs(dot(V,Nw)),4.);float bl=fract(sin(floor(r.x*9.+vS)*12.9+floor(r.z*9.)*78.2)*43758.5);vec3 kota=mix(vec3(.30,.17,.12)*nl,kh*.45,senja)*(.65+.7*bl);if(a.a>.03){vec3 lg=textureLod(EQ,r,1.5).rgb;k+=a.a*f*mix(kota,lg*mix(1.6,1.25,senja),smoothstep(-.05,.34,r.y));}
 if(senja>.5){float ks=pow(max(0.,dot(r,S)),90.);k+=sc*ks*a.a*(.35+1.8*mt)+sc*.05*(1.-a.a)*pow(max(0.,dot(r,S)),8.)*mt;}}
#endif
 }
#ifdef CERMIN
 k=mix(fc,k,exp(vP.y*.050)); // makin tinggi makin larut ke warna langit: pantulan aspal basah tidak bertepi tajam
#endif
 o=akhir(kabut(k,d,V),1.);}` });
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
 k*=vC.rgb*vC.a*(255./80.)*1.25*mix(1.,.80,senja);k+=vec3(.02,.018,.022)*senja;o=akhir(kabut(k,d*.8,(vP-cameraPosition)/d),1.);}` });
}
/** Benda padat (tiang, mobil parkir, pohon): warna titik ber-AO, cahaya & bayangan matahari diambil dari peta tanah */
export function matBenda(peta, dua = false, fd, sinyal) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, defines: sinyal ? { SINYAL: sinyal.toFixed(9), HIJAU: SIKLUS_LAMPU.hijau.toFixed(2), KUNING: SIKLUS_LAMPU.kuning.toFixed(2), SIKLUS: SIKLUS_LAMPU.siklus.toFixed(2) } : {}, side: dua ? THREE.DoubleSide : THREE.FrontSide, uniforms: { ...uk(), ...uPeta(peta), ...(fd && { fd: { value: fd } }), tL: LAMPU },
    vertexShader: `uniform float tL;uniform vec3 S,sc,kz,kh;uniform float nl,ne,senja;uniform sampler2D L,M;uniform vec4 b;in vec3 n;in vec4 c;out vec3 vC;out vec3 vP;void main(){mat4 M4=modelMatrix;
#ifdef USE_INSTANCING
 mat4 I=instanceMatrix;float fs=I[0][3];I[0][3]=0.;M4=M4*I;
#endif
 vec4 w=M4*vec4(position,1.);vec3 N=normalize(mat3(M4)*n);vP=w.xyz;vec2 q=(w.xz+N.xz*1.2-b.xy)/b.zw;vec3 l=textureLod(L,q,1.5).rgb;l=l*l*1.8;float y=max(0.,abs(w.y));vec3 a=c.rgb*c.rgb;
 vec3 V=normalize(cameraPosition-w.xyz);float f=pow(1.-max(0.,dot(V,N)),3.);vec3 t=l*(.75+.45*N.y*step(0.,N.y)+.25*max(0.,-N.y))/(1.+y*y*.012)*nl+vec3(.05,.05,.07)*nl;
 if(senja>.5){vec4 m=textureLod(M,q,1.);float h=m.r*m.r*130.,sh=max(m.g*(1.-smoothstep(1.5,5.,y)),smoothstep(-1.,1.,y-h));t+=mix(kh,kz,N.y*.5+.5)*mix(m.b,1.,smoothstep(3.,30.,y))+sc*max(0.,dot(N,S))*sh+f*kh*.35;}
 vC=mix(a*t+f*vec3(.05,.045,.055)*nl,a*2.4*ne,c.a);
#if defined(SINYAL) && defined(USE_INSTANCING)
 {vec3 p=position*SINYAL;float t=mod(tL+fs,SIKLUS);int st=t<HIJAU?0:t<HIJAU+KUNING?1:2;if(p.x<-2.5&&p.z<-.195&&abs(p.y-5.65)<.147){int i=2-int((p.x+3.73)/.42);vec3 k=i==0?vec3(.02,.85,.42):i==1?vec3(1.,.50,.02):vec3(1.,.02,.012);vC=i==st?k*2.0*mix(1.,ne,.5):k*.035;}else if(p.z<-.139&&p.x>.11&&p.x<.33&&p.y<3.12){bool h=p.y<2.83;vC=(h?vec3(.02,.8,.4):vec3(1.,.04,.02))*((h?st==0:st!=0)?1.8*mix(1.,ne,.5):.03);}}
#endif
 gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: UM + `in vec3 vC;in vec3 vP;out vec4 o;void main(){vec3 V=vP-cameraPosition;float d=length(V);o=akhir(kabut(vC,d,V/d),1.);}` });
}
export const matTanah = (peta, o) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: !!o.tembus, depthWrite: !o.tembus || !!o.tulis, polygonOffset: !!o.geser, polygonOffsetFactor: o.geser || 0, polygonOffsetUnits: o.geser || 0,
  uniforms: { ...uk(), ...uPeta(peta), EQ: LANGIT, T: { value: o.tex || null }, w: { value: new THREE.Color(...(o.warna || [1, 1, 1])) }, basah: { value: 1 } }, defines: { [o.jenis]: 1, SK: (1 / (o.sk || 6)).toFixed(5) },
  vertexShader: `out vec3 vP;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: UM + `uniform sampler2D L,M,T;uniform samplerCube EQ;uniform vec3 w;uniform vec4 b;uniform float basah;in vec3 vP;out vec4 o;
void main(){vec3 V=vP-cameraPosition;float d=length(V);vec2 q=(vP.xz-b.xy)/b.zw;vec3 l=textureLod(L,q,0.).rgb;l=l*l*1.55*nl;float a=1.,mt=0.;vec3 k;if(senja>.5){vec4 m=textureLod(M,q,0.);mt=m.g;l+=mix(kz,kh,.35)*m.b*1.15+sc*S.y*2.1*mt;}
#ifdef ASPAL
 vec4 t=texture(T,vP.xz*SK);float tm=textureLod(T,vP.zx*SK*.113+.3,2.).a;float air=basah*smoothstep(.62,1.05,1.-min(t.a,1.)+(1.-tm)*.75);float c=max(.0,-V.y/d);float F=pow(1.-c,4.);
 k=t.rgb*t.rgb*mix(2.6,2.0,basah)*l;a=mix(1.,mix(.94,.66,air)-F*mix(.16,.40,air),basah);k+=basah*(1.-t.a)*.02*l;if(basah>.5){vec3 r=vec3(V.x,-V.y,V.z)/d;k+=textureLod(EQ,r,2.).rgb*F*mix(.10,.42,air)*smoothstep(.0,.35,r.y+.12)*mix(.55,.75,senja);}if(senja>.5){vec3 r=vec3(V.x,-V.y,V.z)/d;float g=max(0.,dot(r,S));k+=sc*(pow(g,36.)*.55*(.3+t.r)+pow(g,260.)*2.2*air)*mt*(.25+.75*basah);}
#endif
#ifdef UBIN
 k=texture(T,vP.xz*SK).rgb;k=k*k*w*l;
#endif
#ifdef CAT
 float s=texture(T,vP.xz*.21).r;k=w*l*(.55+.7*s);a=.55+.75*s;a=min(a,.94);
#endif
 o=akhir(kabut(k,d,V/d),a);}` });

// tekstur tanah dibuat di tempat: tidak menambah unduhan
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const kanvas = (w, h, f, srgb) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; t.premultiplyAlpha = false; return t; };
export function texAspal() {
  const N = 512, G = 64, n = Array.from({ length: 3 }, () => Float32Array.from({ length: G * G }, rnd)), v = (k, x, y, g) => { x = x / N * g; y = y / N * g; const i = x | 0, j = y | 0, u = x - i, w = y - j, s = u * u * (3 - 2 * u), r = w * w * (3 - 2 * w), a = (p, q) => n[k][(p % g) + (q % g) * g]; return (a(i, j) * (1 - s) + a(i + 1, j) * s) * (1 - r) + (a(i, j + 1) * (1 - s) + a(i + 1, j + 1) * s) * r; }, px = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = (y * N + x) * 4, b = rnd(), m = v(0, x, y, 4) * .55 + v(1, x, y, 9) * .3 + v(2, x, y, 21) * .15, c = 78 + (m - .5) * 26 + (b - .5) * 34 + (b > .982 ? 46 : 0) - (b < .03 ? 24 : 0); px[i] = c; px[i + 1] = c * 1.005; px[i + 2] = c * 1.03; px[i + 3] = 255 * Math.min(1, Math.max(0, m * 1.05)); }
  const t = new THREE.DataTexture(px, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 3; t.needsUpdate = true; return t;
}
/** Riak air berubin: jumlah gelombang berarah -> kemiringan (R,G) */
export function texAir() {
  const N = 128, X = new Float32Array(N * N), Z = new Float32Array(N * N); for (let w = 0; w < 34; w++) { const k = 2 + 22 * (w / 34) ** 1.5, a = .6 + (rnd() - .5) * 2.3, u = Math.round(Math.cos(a) * k), v = Math.round(Math.sin(a) * k); if (!u && !v) continue; const m = Math.hypot(u, v), h = m ** -.35, f = rnd() * 6.283; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const s = Math.cos((u * x + v * y) / N * 6.2832 + f) * h; X[y * N + x] += s * u / m; Z[y * N + x] += s * v / m; } }
  let r = 0; for (let i = 0; i < N * N; i++) r += X[i] ** 2 + Z[i] ** 2; r = 1 / Math.sqrt(r / N / N) * 42; const px = new Uint8Array(N * N * 4); for (let i = 0; i < N * N; i++) { px[i * 4] = Math.max(0, Math.min(255, 127.5 + X[i] * r)); px[i * 4 + 1] = Math.max(0, Math.min(255, 127.5 + Z[i] * r)); px[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(px, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
// noda dinding: R butir, G belang besar, B lelehan air tegak
function texNoda() {
  const N = 256, px = new Uint8Array(N * N * 4), lat = g => { const a = Float32Array.from({ length: g * g }, rnd); return (x, y) => { x = x / N * g; y = y / N * g; const i = x | 0, j = y | 0, u = x - i, w = y - j, s = u * u * (3 - 2 * u), r = w * w * (3 - 2 * w), q = (p, z) => a[(p % g) + (z % g) * g]; return (q(i, j) * (1 - s) + q(i + 1, j) * s) * (1 - r) + (q(i, j + 1) * (1 - s) + q(i + 1, j + 1) * s) * r; }; }, a = lat(4), b = lat(11), c = lat(32), e = lat(64);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = (y * N + x) * 4, z = e(x, y * .06) * .6 + c(x, y * .09) * .4; px[i] = 255 * (rnd() * .5 + e(x, y) * .5); px[i + 1] = 255 * (a(x, y) * .5 + b(x, y) * .32 + c(x, y) * .18); px[i + 2] = 255 * Math.min(1, Math.max(0, z * 1.5 - .15)); px[i + 3] = 255 * Math.min(1, Math.max(0, (a(x, y) * .55 + b(x, y) * .28 + c(x, y) * .17 - .42) * 3.4)); }
  const t = new THREE.DataTexture(px, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 2; t.needsUpdate = true; return t;
}
/** Langit: gradasi, awan tipis yang disinari dari bawah, matahari, pendar kota */
export function buatLangit(noda) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(820, 28, 16), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.BackSide, depthWrite: false, uniforms: { ...uk(), D: { value: noda } }, vertexShader: 'out vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=vec4(p.xy,p.w*.99999,p.w);}', fragmentShader: UM + `uniform sampler2D D;in vec3 d;out vec4 o;void main(){vec3 n=normalize(d);float y=abs(n.y);vec3 k;vec2 q=n.xz/(y+.13);float aw=textureLod(D,q*.045,0.).a*.65+textureLod(D,q*.13+.37,0.).a*.45;aw=smoothstep(.30,.95,aw)*smoothstep(.02,.16,y);
 if(senja>.5){float g=max(0.,dot(vec3(n.x,y,n.z),S)),h=pow(max(0.,dot(normalize(vec3(n.x,.02,n.z)),normalize(vec3(S.x,.02,S.z))))*.5+.5,2.);k=mix(vec3(.86,.40,.24),vec3(.60,.27,.34),smoothstep(0.,.16,y));k=mix(k,vec3(.25,.21,.42),smoothstep(.08,.38,y));k=mix(k,vec3(.085,.125,.29),smoothstep(.30,.85,y));k*=mix(.62,1.18,h);k=mix(k,mix(vec3(.42,.20,.26),vec3(1.55,.62,.36),h*.8+.4*g),aw*.72);k+=vec3(1.,.50,.20)*(pow(g,9.)*.45+pow(g,90.)*1.1)+vec3(1.,.82,.55)*smoothstep(.99935,.9997,g)*9.;}
 else{k=mix(vec3(.125,.074,.088),vec3(.012,.015,.034),smoothstep(0.,.55,y));k+=vec3(.05,.03,.02)*(sin(n.x*5.+n.z*3.)*.5+.5)*exp(-y*6.);k+=vec3(.040,.026,.034)*aw*(1.-.6*y);}
 o=akhir(mix(k,fc,exp(-y*22.)*.5),1.);}` })); m.renderOrder = .5; m.frustumCulled = false; return m;
}
const texRumput = () => kanvas(256, 256, g => { g.fillStyle = '#4b5a33'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 9000; i++) { const v = rnd(), a = rnd() * 6.28, x = rnd() * 256, y = rnd() * 256; g.strokeStyle = `rgba(${40 + v * 90},${58 + v * 90},${26 + v * 46},.5)`; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 4, y + Math.sin(a) * 4); g.stroke(); } });
export const texUbin = () => kanvas(512, 512, g => { g.fillStyle = '#3c3a38'; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 16; y++) for (let x = -1; x < 8; x++) { const c = 104 + rnd() * 34 + (rnd() > .9 ? 16 : 0), o = y % 2 * 32; g.fillStyle = `rgb(${c},${c * .975},${c * .945})`; g.fillRect(x * 64 + o + 1.5, y * 32 + 1.5, 61, 29); if (x === -1 && o) g.fillRect(7 * 64 + o + 1.5, y * 32 + 1.5, 61, 29); } for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * .16})`; g.fillRect(rnd() * 512, rnd() * 512, 1 + rnd() * 3, 1 + rnd() * 3); } });

/** Banyak potongan satu buffer dalam satu panggilan gambar (WEBGL_multi_draw): dulu puluhan draw call per bahan, sekarang satu */
export class Banyak extends THREE.Mesh {
  constructor(g, m, n) { super(g, m); this.isBatchedMesh = true; this._multiDrawStarts = new Int32Array(n); this._multiDrawCounts = new Int32Array(n); this._multiDrawCount = 0; this._matricesTexture = this._indirectTexture = this._colorsTexture = null; this.frustumCulled = false; this.matrixAutoUpdate = false; }
  mulai() { this._multiDrawCount = 0; } tambah(g) { const i = this._multiDrawCount++; this._multiDrawStarts[i] = g.s * 24; this._multiDrawCounts[i] = g.n * 6; } selesai() { this.visible = this._multiDrawCount > 0; }
}
const _v = new THREE.Vector3();
/** Kotak batas tiap grup kuad [id, mulai, jumlah] */
export function kotakGrup(p, grup, sk) { return grup.map(([id, s, n]) => { const b = new THREE.Box3(); for (let i = s * 4; i < (s + n) * 4; i++) b.expandByPoint(_v.set(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]).multiplyScalar(sk)); const o = b.getBoundingSphere(new THREE.Sphere()); return { id, s, n, box: b, cx: o.center.x, cz: o.center.z, r: o.radius, d: 0 }; }); }
export const indeksKotak = n => { const ix = new Uint32Array(n * 6); for (let i = 0; i < n; i++) { const b = i * 4; ix.set([b, b + 1, b + 2, b, b + 2, b + 3], i * 6); } return new THREE.BufferAttribute(ix, 1); };
const teksturPendar = () => { const t = kanvas(64, 64, g => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,.9)'); q.addColorStop(.2, 'rgba(255,255,255,.32)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; };
let bahanBersama = null;
/** Bangun satu zona kota di dalam grupnya sendiri. geser = posisi zona di dunia; isi grup memakai koordinat lokal, bahan memakai koordinat dunia. */
export async function bangunKota(zona, geser = [0, 0]) {
  const scene = new THREE.Group(); scene.position.set(geser[0], 0, geser[1]); scene.name = zona;
  const [K, B, T, lm, sj, km] = await Promise.all([buka(zona + '.bin'), bahanBersama ||= buka('properti.bin'), muatFasad(), ktx2(zona + '-cahaya', { srgb: false }), ktx2(zona + '-senja', { srgb: false }), hitung(gambar(zona + '-kecil.webp'))]);
  const H = K.h, ambil = n => { const [o, c, t] = H.buf[n]; return new TIPE[t](K.d, K.o + o, c); }, bt = H.batas, W = bt[2] - bt[0], D = bt[3] - bt[1], peta = { L: lm, M: sj, b: [bt[0] + geser[0], bt[1] + geser[1], bt[2] + geser[0], bt[3] + geser[1]] };
  const mirror = new THREE.Group(); mirror.scale.y = -1; scene.add(mirror);
  // --- gedung, toko, papan: satu draw call per bahan ---
  const rk = Array.from({ length: 12 }, (_, i) => new THREE.Vector4(...H.rek[i])), mats = { kota: [matFasad(T, { peta }), matFasad(T, { cermin: true, peta }), matFasad(T, { jauh: true, peta })], toko: [matFasad(T, { toko: true, peta }), matFasad(T, { toko: true, cermin: true, peta }), matFasad(T, { toko: true, jauh: true, peta })], papan: [matPapan(T.p, rk), matPapan(T.p, rk, true)] }, jaring = [];
  for (const m of ['kota', 'toko', 'papan']) {
    const pos = ambil(m + '_p'), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('u', new THREE.BufferAttribute(ambil(m + '_u'), 2, m === 'papan')); g.setAttribute('n', new THREE.BufferAttribute(ambil(m + '_n'), 4)); g.setAttribute('c', new THREE.BufferAttribute(ambil(m + '_c'), 4, true)); g.setIndex(indeksKotak(H.m[m].nq));
    const grup = kotakGrup(pos, H.m[m].grup, .02), mk = i => { const o = new Banyak(g, mats[m][i], grup.length); o.scale.setScalar(.02); o.updateMatrix(); return o; }, a = mk(0), c = mk(1), f = mats[m][2] ? mk(2) : null; scene.add(a); mirror.add(c); if (f) { f.renderOrder = .1; scene.add(f); } jaring.push({ m, a, c, f, grup }); }
  // --- tanah ---
  const aspal = texAspal(), ubin = texUbin(), lantai = {}, tanah = (n, m, r) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(ambil(n + '_p'), 3)); g.setIndex(new THREE.BufferAttribute(ambil(n + '_i'), 1)); const o = new THREE.Mesh(g, m); o.scale.set(.02, .001, .02); o.renderOrder = r; o.frustumCulled = false; scene.add(o); return lantai[n] = o; };
  const mAsp = matTanah(peta, { jenis: 'ASPAL', tex: aspal, sk: 5.2, tembus: true, tulis: true }), mUbin = (tex, sk, warna) => matTanah(peta, { jenis: 'UBIN', tex, sk, warna });
  if (H.buf.darat_p) { tanah('darat', mAsp, 1); tanah('rumput', mUbin(texRumput(), 4.2, [1.1, 1.1, 1.1]), 0); tanah('pasir', mUbin(aspal, 3.1, [3.9, 3.2, 2.35]), 0); tanah('tembok', mUbin(aspal, 2.4, [2.6, 2.5, 2.4]), 0); } else { const o = new THREE.Mesh(new THREE.PlaneGeometry(W, D).rotateX(-Math.PI / 2).translate((bt[0] + bt[2]) / 2, 0, (bt[1] + bt[3]) / 2), mAsp); o.renderOrder = 1; scene.add(o); }
  tanah('trotoar', matTanah(peta, { jenis: 'UBIN', tex: ubin, sk: 2.4, warna: [1.5, 1.45, 1.4] }), 0); tanah('kerb', matTanah(peta, { jenis: 'UBIN', tex: ubin, sk: 9, warna: [1.9, 1.88, 1.82] }), 0); tanah('ubin', matTanah(peta, { jenis: 'CAT', tex: aspal, warna: [.55, .36, .03] }), 0);
  tanah('cat', matTanah(peta, { jenis: 'CAT', tex: aspal, warna: [.95, .95, .92], tembus: true, geser: -2 }), 2); tanah('kuning', matTanah(peta, { jenis: 'CAT', tex: aspal, warna: [.85, .52, .06], tembus: true, geser: -2 }), 2);
  // --- perabot: satu InstancedMesh per jenis, isinya hanya yang dekat ---
  const mL = matBenda(peta, false, undefined, B.h.sinyal.s), mB = matBenda(peta), mD = matBenda(peta, true), mJ = matBenda(peta, false, .0013), geo = n => { const q = B.h[n], b = (i, T) => new T(B.d, B.o + q.b[i][0], q.b[i][1]), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(b(0, Int16Array), 3)); g.setAttribute('n', new THREE.BufferAttribute(b(1, Int8Array), 3, true)); g.setAttribute('c', new THREE.BufferAttribute(b(2, Uint8Array), 4, true)); g.setIndex(new THREE.BufferAttribute(b(3, Uint16Array), 1)); return [g, q.s]; };
  const m4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), perabot = [], posts = [];
  for (const [n, L] of Object.entries(H.props)) {
    if (!JARAK[n] || !B.h[n] || !L.length) continue; const [g, s] = geo(n), jauh = JARAK[n] >= 400, mt = n === 'sinyal' ? mL : jauh ? mJ : DUA.has(n) ? mD : mB, im = new THREE.InstancedMesh(g, mt, L.length), M = new Float32Array(L.length * 16); im.name = n; im.frustumCulled = false; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    L.forEach(([x, y, z, a, k], i) => m4.compose(v1.set(x, y, z), qt.setFromAxisAngle(Y, a), v2.setScalar(s * k)).toArray(M, i * 16)); if (n === 'sinyal') L.forEach(([x, , z, a], i) => { M[i * 16 + 3] = fasaSinyal(H, zona, x, z, a); }); scene.add(im); let c = null; if (PANTUL.has(n)) { c = new THREE.InstancedMesh(g, n === 'sinyal' ? mL : jauh ? mJ : mB, L.length); c.instanceMatrix = im.instanceMatrix; c.name = n + ' pantul'; c.frustumCulled = false; mirror.add(c); }
    perabot.push({ n, s, L, M, im, c, d2: JARAK[n] ** 2, jauh, r: BESAR[n] || 4, lama: -1 }); const rr = TIANG[n]; if (rr) for (const [x, , z] of L) posts.push({ x: x + geser[0], z: z + geser[1], r: rr });
  }
  // --- pendar lampu ---
  let pendar; { const p = [], c = []; for (const [x, , z, a] of H.props.lampu || []) { p.push(x + Math.sin(a) * 1.9, 7.55, z + Math.cos(a) * 1.9); c.push(...((x + z) % 90 < 55 ? [.75, .52, .30] : [.5, .56, .66])); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const pt = new THREE.Points(g, new THREE.PointsMaterial({ map: teksturPendar(), size: 5.5, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); pendar = pt.material; pt.renderOrder = 4; pt.frustumCulled = false; scene.add(pt); const m = pt.clone(); m.renderOrder = 0; mirror.add(m); }
  // --- kereta di jembatan ---
  const [kg, ks] = geo('kereta'), rel = H.kereta || [], NG = 8, kr = new THREE.InstancedMesh(kg, mB, NG); kr.frustumCulled = false; kr.visible = rel.length > 1; scene.add(kr); let kt = 30; const tinggiRel = H.keretay || 6.1, titikRel = d => { const i = Math.max(0, Math.min(rel.length - 2, Math.floor(d / 8))), f = d / 8 - i, a = rel[i], b = rel[i + 1]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }, PR = (rel.length - 1) * 8;
  const kereta = dt => { if (rel.length < 2) return; kt += dt * 17; if (kt > PR + NG * 20 + 260) kt = 0; let n = 0; for (let i = 0; i < NG; i++) { const d = kt - i * 20; if (d < 10 || d > PR - 10) continue; const [ax, az] = titikRel(d - 7), [bx, bz] = titikRel(d + 7); kr.setMatrixAt(n++, m4.compose(v1.set((ax + bx) / 2, tinggiRel, (az + bz) / 2), qt.setFromAxisAngle(Y, Math.atan2(bx - ax, bz - az)), v2.setScalar(ks))); } kr.count = n; kr.instanceMatrix.needsUpdate = true; };
  const roda = perabot.find(o => o.n === 'bianglala'), mS = new THREE.Matrix4(); let sudut = 0; // bianglala Odaiba berputar pelan
  // --- tabrakan & tinggi tanah dari peta jarak ---
  const M0 = medan(bt, H.grid, ambil('sdm'), ambil('sdj'));
  // --- yang digambar: daftar tampak dari jalan (dipanggang) lalu kerucut kamera ---
  const LH = H.lihat, dl = new Float32Array(LH.length), tampak = new Uint8Array(4096), bola = new THREE.Sphere(), kotak = new THREE.Box3(), gz = new THREE.Vector3(geser[0], 0, geser[1]); let tl = 0, lx = 1e9, lz = 0, hm = false, urut = 0;
  const kc = piksel(km, 512, 1024); // atas: cahaya jalan, bawah: kena matahari (merah) & langit terbuka (hijau)
  const iu = (x, z) => (Math.max(0, Math.min(511, (z - bt[1]) / D * 512 | 0)) * 512 + Math.max(0, Math.min(511, (x - bt[0]) / W * 512 | 0))) * 4;
  /** cam: kamera dunia; fr: kerucut dunia; wet: pantulan aspal aktif di zona ini */
  const update = (cam, fr, dt, wet) => {
    const px = cam.position.x - gz.x, pz = cam.position.z - gz.z; mats.papan[0].uniforms.t.value = mats.papan[1].uniforms.t.value = (mats.papan[0].uniforms.t.value + dt) % 990; kereta(dt); mirror.visible = wet; if (roda) { sudut += dt * .06; roda.L.forEach((q, i) => m4.makeRotationZ(sudut).multiply(mS.makeScale(roda.s, roda.s, roda.s)).setPosition(q[0], q[1], q[2]).toArray(roda.M, i * 16)); }
    if (Math.hypot(px - lx, pz - lz) > 3) { lx = px; lz = pz; tampak.fill(0); for (let i = 0; i < LH.length; i++) dl[i] = (LH[i][0] - px) ** 2 + (LH[i][1] - pz) ** 2; let awal = 1; for (let k = 0; k < (hm ? 3 : 5); k++) { let b = -1, bd = 1e12; for (let i = 0; i < dl.length; i++) if (dl[i] < bd) { bd = dl[i]; b = i; } if (b < 0) break; if (k < 2) awal = bd; else if (bd > 480 && bd > awal * 1.6) break; dl[b] = 1e13; for (const g of LH[b][2]) tampak[g] = 1; } for (const j of jaring) j.grup.sort((a, b) => a.d - b.d); } // depan dulu: yang tertutup tidak ikut dihitung GPU
    for (const j of jaring) { const jauh = j.m === 'kota' ? 1e9 : j.m === 'toko' ? 260 : 420; j.a.mulai(); j.c.mulai(); j.f?.mulai(); for (const g of j.grup) { g.d = Math.hypot(g.cx - px, g.cz - pz) - g.r; if (!tampak[g.id] || g.d > jauh) continue; kotak.copy(g.box).translate(gz); if (fr.intersectsBox(kotak)) (j.f && g.d > RELIEF.value ? j.f : j.a).tambah(g); if (wet && g.id !== 0 && g.d < (hm ? 45 : 75) && (!hm || j.m === 'papan')) { kotak.min.y = -kotak.max.y; kotak.max.y = 0; if (fr.intersectsBox(kotak)) j.c.tambah(g); } } j.a.selesai(); j.c.selesai(); j.f?.selesai(); }
    // perabot bergiliran: sepertiga jenis per bingkai, jadi kerjanya rata
    const semua = dt === 0; urut = (urut + 1) % 3; for (let q = 0; q < perabot.length; q++) { if (!semua && q % 3 !== urut) continue; const o = perabot[q]; let n = 0; const A = o.im.instanceMatrix.array, L = o.L, lim = hm && !o.jauh ? o.d2 * .3 : o.d2; for (let i = 0; i < L.length; i++) { const e = L[i], dx = e[0] - px, dz = e[2] - pz; if (dx * dx + dz * dz > lim) continue; bola.center.set(e[0] + gz.x, e[1] + 2, e[2] + gz.z); bola.radius = o.r + 4; if (!fr.intersectsSphere(bola)) continue; const k = i * 16, h = n++ * 16; for (let t = 0; t < 16; t++) A[h + t] = o.M[k + t]; } o.im.count = n; o.im.visible = n > 0; if (o.c) { o.c.count = n; o.c.visible = wet && n > 0 && !hm; } if (n) { const at = o.im.instanceMatrix; at.clearUpdateRanges(); at.addUpdateRange(0, n * 16); at.needsUpdate = true; } }
  };
  const ruang = (x, z) => H.tiang.some(t => Math.hypot(t[0] - x + gz.x, t[1] - z + gz.z) < 17) || rel.some(t => Math.hypot(t[0] - x + gz.x, t[1] - z + gz.z) < 11) ? 1 : 0, [sx, sz, sa] = H.mulai, lok = (x, z) => x > gz.x + bt[0] && x < gz.x + bt[2] && z > gz.z + bt[1] && z < gz.z + bt[3];
  return { zona, H, akar: scene, geser, batas: peta.b, matahari: H.matahari, kabut: H.kabut || .0042, posts, mirror, kena: lok, sdf: (x, z) => lok(x, z) ? M0.sdf(x - gz.x, z - gz.z) : -8, jalan: (x, z) => lok(x, z) ? M0.jalan(x - gz.x, z - gz.z) : -8, tinggi: (x, z, o) => M0.tinggi(x - gz.x, z - gz.z, o),
    cahaya: (x, z, o) => { const i = iu(x - gz.x, z - gz.z), j = i + 512 * 512 * 4; o.r = (kc[i] / 255) ** 2 * 4; o.g = (kc[i + 1] / 255) ** 2 * 4; o.b = (kc[i + 2] / 255) ** 2 * 4; o.s = kc[j] / 255; o.l = kc[j + 1] / 255; }, setWet: w => { mAsp.uniforms.basah.value = +w; mAsp.transparent = w; } /* kering: aspal padat, tanpa pencampuran */, waktu: () => { pendar.opacity = WAKTU.senja.value ? .5 : 1; }, start: { x: sx + gz.x, z: sz + gz.z, yaw: sa }, update, ruang,
    /** kerb & garis yang menutup ujung jalan kota dibuang di tempat tol menyambung. diTol(x, z): di atas aspal tol */
    bukaGerbang: diTol => { for (const n of ['kerb', 'cat', 'kuning', 'trotoar']) { const o = lantai[n]; if (!o) continue; const g = o.geometry, p = g.attributes.position.array, a = g.index.array; let k = 0; for (let i = 0; i < a.length; i += 3) { const x = [0, 1, 2].map(j => p[a[i + j] * 3] * .02), z = [0, 1, 2].map(j => p[a[i + j] * 3 + 2] * .02), tepi = [0, 1, 2].every(j => Math.min(x[j] - bt[0], bt[2] - x[j], z[j] - bt[1], bt[3] - z[j]) < 1.2); if (tepi && diTol((x[0] + x[1] + x[2]) / 3 + geser[0], (z[0] + z[1] + z[2]) / 3 + geser[1])) continue; a[k++] = a[i]; a[k++] = a[i + 1]; a[k++] = a[i + 2]; } g.setDrawRange(0, k); o.userData.buang = a.length - k; g.index.needsUpdate = true; } },
    /** relief shader hanya dimatikan dari menu (perlu kompilasi ulang); penghematan otomatis saat menyetir cukup memperpendek jarak */
    hemat: (v, polos) => { hm = v; lx = 1e9; RELIEF.value = v ? 45 : 90; if (polos !== undefined) for (const m of [mats.kota[0], mats.toko[0]]) if (!!m.defines.RELIEF === polos) { if (polos) delete m.defines.RELIEF; else m.defines.RELIEF = 1; m.needsUpdate = true; } },
    /** semua dipaksa tampil sekali saat memuat: shader terkompilasi & data terunggah sebelum mobil jalan */
    hangat: () => { mirror.visible = true; for (const j of jaring) for (const o of [j.a, j.c, j.f]) if (o) { o.mulai(); for (const g of j.grup) o.tambah(g); o.selesai(); } for (const o of perabot) { o.im.instanceMatrix.array.set(o.M); o.im.instanceMatrix.needsUpdate = true; o.im.count = 1; o.im.visible = true; if (o.c) { o.c.count = 1; o.c.visible = true; } } lx = 1e9; } };
}
const JARAK = { lampu: 175, tianglistrik: 150, lampurendah: 130, sinyal: 170, beton: 240, pagar: 95, pohon: 125, vending: 72, kotak: 80, ac: 70, tandon: 140, antena: 170, ruangatap: 170, rangka: 170, taksi: 130, van: 130, yanagi: 110, nobori: 80, papana: 55, sepeda: 40, pot: 52, sampah: 45, tangga: 72, tenda: 95, tendahijau: 95, jamkota: 500, menara: 4000, palem: 130, bianglala: 900, bianglalakaki: 900, bolatv: 900, perahu: 420 }, PANTUL = new Set(['menara', 'bianglala', 'bolatv', 'nobori', 'lampu', 'sinyal', 'vending', 'taksi', 'van', 'lampurendah']), DUA = new Set(['pohon', 'yanagi', 'palem']), BESAR = { menara: 400, bianglala: 70, bianglalakaki: 70, bolatv: 50, palem: 8, tangga: 16, lampu: 8, yanagi: 8, pohon: 8, rangka: 8, tianglistrik: 8 }, TIANG = { lampu: .14, lampurendah: .14, sinyal: .14, tianglistrik: .18, pohon: .2, yanagi: .2, palem: .22 };
function campur(a) { // warna 0..1, kanal keempat = benih mentah 0..255: pakai atribut ternormalisasi lalu dikali di shader
  return new THREE.BufferAttribute(a, 4, true);
}
/** Gedung sederhana berfasad Blender untuk arena: daftar {x,z,w,d,h,a,lapis} */
export function gedungArena(list, T) {
  const P = [], U = [], N = [], C = [], q = (p, n, uv, l, c, s) => { p.forEach((v, i) => { P.push(...v); U.push(uv[i][0] * 128, uv[i][1] * 128); N.push(n[0] * 127, n[1] * 127, n[2] * 127, l); C.push(...c[i], s); }); };
  for (const { x, z, w, d, h, a, l, s } of list) { const c = Math.cos(a), k = Math.sin(a), W = (u, y, v) => [x + u * c + v * k, y, z - u * k + v * c], nf = Math.round(h / 3.4), top = nf * 3.4, cc = [[190, 186, 180], [190, 186, 180], [190, 186, 180], [190, 186, 180]];
    for (const [ax, az, bx, bz, L, nx, nz] of [[-w, d, w, d, w * 2, 0, 1], [w, d, w, -d, d * 2, 1, 0], [w, -d, -w, -d, w * 2, 0, -1], [-w, -d, -w, d, d * 2, -1, 0]]) { const n = [nx * c + nz * k, 0, -nx * k + nz * c], b = Math.round(L / 3.2), A = W(ax, 0, az), B = W(bx, 0, bz), t = y => [[A[0], y, A[2]], [B[0], y, B[2]]]; const [a0, b0] = t(0), [a1, b1] = t(top), [a2, b2] = t(top + 1.3); q([a0, b0, b1, a1], n, [[0, 0], [b, 0], [b, nf], [0, nf]], l, cc, s); q([a1, b1, b2, a2], n, [[0, 0], [b, 0], [b, .4], [0, .4]], 14, cc.map(() => [150, 148, 150]), s); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('u', new THREE.BufferAttribute(Int16Array.from(U), 2)); g.setAttribute('n', new THREE.BufferAttribute(Int8Array.from(N), 4)); g.setAttribute('c', new THREE.BufferAttribute(Uint8Array.from(C), 4, true)); g.setIndex(indeksKotak(P.length / 12));
  return [new THREE.Mesh(g, matFasad(T)), new THREE.Mesh(g, matFasad(T, { cermin: true }))];
}
