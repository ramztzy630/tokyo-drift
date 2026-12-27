// Lalu lintas AI: gambar. Logikanya di js/arus.js. Satu draw call per jenis x detail, semua gerak di vertex shader.
import * as THREE from '../vendor/three.module.js'; import { WAKTU, KABUT, LAMPU } from './kota.js'; import { Arus, jalurZona } from './arus.js'; export { jalurZona };
const MAKS = 24, N1 = 16; // angka per mobil: posisi+yaw, tukik/guling/putaran/belok, cat+lampu, cahaya+matahari
const uk = () => ({ fc: { value: KABUT.warna }, fd: KABUT.fd || { value: .0042 }, S: WAKTU.S, sc: WAKTU.sc, kz: WAKTU.kz, kh: WAKTU.kh, nl: WAKTU.nl, ne: WAKTU.ne, senja: WAKTU.senja });
const UM = `precision highp float;uniform vec3 fc,S,sc,kz,kh;uniform float fd,nl,ne,senja;
vec3 kabut(vec3 c,float d,vec3 V){float f=1.-exp(-d*d*fd*fd);float g=pow(max(0.,dot(V,S)),7.);return mix(c,fc+sc*g*.34,f*mix(1.,.62,senja));}
vec4 akhir(vec3 c,float a){
#ifdef TONE_MAPPING
 c=toneMapping(c);
#endif
 return linearToOutputTexel(vec4(c,a));}
`;
const PUTAR = `mat3 arah(vec4 a,vec4 b){float s=sin(a.w),c=cos(a.w),p=b.x,g=b.y;return mat3(c,g,-s,-g*c-p*s,1.,g*s-p*c,s,p,c);}
`; // sudut tukik & guling kecil, jadi cukup pendekatan linear
function matMobil(U, dekat) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { ...uk(), rd: { value: new THREE.Vector4(U.r, U.zf, U.zr, U.l - .11) }, sk: { value: 1 } }, defines: dekat ? { DEKAT: 1 } : {},
    vertexShader: `uniform vec4 rd;uniform float sk;in vec3 n;in vec4 c;in vec4 i0,i1,i2,i3;out vec3 vC,vN,vP;out vec4 vL;out vec2 vY;flat out float vK;
${PUTAR}void main(){vec3 p=position*sk,m=n;float k=c.a*255.;vK=k;vec3 a=c.rgb*c.rgb;
 if(k>10.&&k<35.){float z0=abs(p.z-rd.y)<abs(p.z-rd.z)?rd.y:rd.z;vec3 q=p-vec3(0.,rd.x,z0);float s=sin(i1.z),e=cos(i1.z);q.yz=mat2(e,s,-s,e)*q.yz;m.yz=mat2(e,s,-s,e)*m.yz;
  if(z0>0.){float x0=sign(p.x)*rd.w;s=sin(i1.w);e=cos(i1.w);q.x-=x0;q.xz=mat2(e,-s,s,e)*q.xz;m.xz=mat2(e,-s,s,e)*m.xz;q.x+=x0;}p=q+vec3(0.,rd.x,z0);}
 float lp=floor(i2.w+.5),on=0.;if(k>35.&&k<70.)a*=i2.rgb;if(k>185.&&k<212.)on=mod(lp,2.);if(k>212.&&k<237.)on=p.x>0.?mod(floor(lp/2.),2.):floor(lp/4.);
 mat3 R=arah(i0,i1);vec4 w=modelMatrix*vec4(R*p+i0.xyz,1.);vN=mat3(modelMatrix)*(R*m);vP=w.xyz;vC=a;vL=i3;vY=vec2(p.y,on);gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: UM + `in vec3 vC,vN,vP;in vec4 vL;in vec2 vY;flat in float vK;out vec4 o;
void main(){vec3 V=vP-cameraPosition;float d=length(V);V/=d;vec3 N=normalize(vN);float nv=max(0.,-dot(N,V));
 float bw=mix(.42,1.,smoothstep(-.1,.75,vY.x+.55*max(0.,N.y)));vec3 sek=vL.rgb*(.74+.42*N.y)*bw;vec3 k=vC*(sek+sc*max(0.,dot(N,S))*vL.w*.9);
 float kc=step(70.,vK)*step(vK,110.),bd=step(35.,vK)*step(vK,70.),kr=step(110.,vK)*step(vK,150.),lm=step(150.,vK);
 vec3 r=reflect(V,N);float fr=pow(1.-nv,5.);float F=(kc*(.07+.75*fr)+bd*(.05+.62*fr)+kr*(.55+.4*fr)+lm*.08);
 vec3 lg=mix(kh,kz,smoothstep(-.02,.55,r.y))*1.3;
#ifdef DEKAT
 float bl=fract(sin(floor(atan(r.x,r.z)*5.)*12.9)*43758.5);
#else
 float bl=.5;
#endif
 vec3 kt=mix(vec3(.30,.18,.13)*nl,kh*.42,senja)*(.55+.8*bl);vec3 ev=r.y<0.?sek*.16:mix(kt,lg+vL.rgb*.22*smoothstep(.55,.95,r.y),smoothstep(.05,.42,r.y));
 k=k*(1.-F*.8)+ev*F;float h=max(0.,dot(r,S));k+=sc*vL.w*(kc+bd+kr+lm*.5)*(pow(h,240.)*3.2+pow(h,18.)*.07);
 if(vK>150.&&vK<185.)k+=vec3(1.,.93,.80)*mix(3.4,1.5,senja)*(.35+.65*nv);
 if(vK>185.&&vK<212.)k+=vec3(1.,.012,.008)*mix(mix(.40,.22,senja),2.6,vY.y);
 if(vK>212.&&vK<237.)k+=vec3(1.,.36,.03)*3.4*vY.y;
 if(vK>237.)k+=vC*mix(1.5,.75,senja);
 o=akhir(kabut(k,d,V),1.);}` });
}
// noda bayangan + sorot lampu depan + pendar lampu belakang, satu kotak per mobil (premultiplied)
const matNoda = () => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, uniforms: uk(),
  vertexShader: `uniform float senja;in vec4 i0,i1,i2,i3;out vec2 vQ;out vec4 vI;out vec3 vP;
${PUTAR}void main(){float a=1.-senja;vec2 h=i2.xy;float mu=h.y+mix(1.,10.5,a),bl=h.y+mix(1.,2.6,a);vec3 p=vec3(position.x*(h.x+mix(1.,mix(1.1,2.4,step(0.,position.z)),a)),.03,position.z>0.?mu:-bl);vQ=p.xz;vI=vec4(h,i2.z,i2.w);vec4 w=modelMatrix*vec4(arah(i0,vec4(i3.x,0.,0.,0.))*p+i0.xyz,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: UM + `in vec2 vQ;in vec4 vI;in vec3 vP;out vec4 o;void main(){vec2 h=vI.xy-vec2(.12,.18),q=abs(vQ)-h;float e=length(max(q,0.))+min(max(q.x,q.y),0.);float a=.80*(1.-smoothstep(-.55,.85,e));a=max(a,0.);
 float d=length(vP-cameraPosition);float kb=exp(-d*d*fd*fd);vec3 k=vec3(0.);if(senja<.5){float z=vQ.y-h.y;if(z>0.){float x=abs(vQ.x)-h.x*.72;float s=.55+z*.17;k+=vec3(1.,.90,.72)*.15*exp(-x*x/(s*s))*smoothstep(0.,1.6,z)*exp(-z*.26)*(1.-smoothstep(8.2,10.4,z));}
  float b=-vQ.y-h.y;if(b>0.)k+=vec3(1.,.05,.03)*mix(.035,.15,vI.w)*exp(-b*1.25)*smoothstep(h.x+1.,h.x*.3,abs(vQ.x))*(1.-smoothstep(1.8,2.6,b));}
 k*=kb;if(linearToOutputTexel(vec4(.2,.2,.2,1.)).r<.3)k*=k*1.4;o=vec4(k,a*mix(kb,1.,.2));}` });

export class Lalin {
  /** B = hasil buka('npc.bin') ({h, d, o}). dunia: jalur, tinggi, sdf, cahaya, mirror (grup cermin aspal basah, boleh kosong) */
  constructor(scene, dunia, B) {
    this.scene = scene; this.dunia = dunia; this.arus = new Arus(dunia, B.h.info, MAKS); this.titik = new Float32Array(MAKS * 2); this.nTitik = 0; this.hm = false; this.fr = new THREE.Frustum(); this.pv = new THREE.Matrix4(); this.bola = new THREE.Sphere(); this.cam = { x: 0, z: 0, fx: 0, fz: 1 }; this.o = { r: .5, g: .5, b: .5, s: 1 }; this.kedip = 0; this.detak = 0; this.cermin = new THREE.Group(); this.grup = new THREE.Group(); scene.add(this.grup); this.jenis = {}; this.urut = [];
    for (const n of this.arus.nama) { const U = B.h.info[n], md = matMobil(U, true), mj = matMobil(U, false), a = this.atribut(B, n, md), b = this.atribut(B, n + '_j', mj); this.jenis[n] = { d: this.jala(a, md, 4, this.grup), j: this.jala(b, mj, MAKS, this.grup), c: this.jala(b, mj, 3, this.cermin) }; }
    const g = { position: new THREE.BufferAttribute(new Float32Array([-1, 0, -1, -1, 0, 1, 1, 0, 1, 1, 0, -1]), 3), index: new THREE.BufferAttribute(new Uint16Array([0, 1, 2, 0, 2, 3]), 1) }; this.noda = this.jala(g, matNoda(), MAKS, this.grup); this.noda.m.renderOrder = 3;
    for (const m of this.arus.mobil) Object.assign(m, { lr: .5, lg: .5, lb: .5, ls: 0, baru: true, d2: 0, tampil: false, dekatL: false, lamaAktif: false }); (dunia.mirror || dunia.cermin)?.add(this.cermin);
  }
  atribut(B, n, mat) { const q = B.h[n], b = (i, T) => new T(B.d, B.o + q.b[i][0], q.b[i][1]); mat.uniforms.sk.value = q.s; return { position: new THREE.BufferAttribute(b(0, Int16Array), 3), n: new THREE.BufferAttribute(b(1, Int8Array), 3, true), c: new THREE.BufferAttribute(b(2, Uint8Array), 4, true), index: new THREE.BufferAttribute(b(3, Uint16Array), 1) }; }
  jala(a, mat, n, induk) { const g = new THREE.InstancedBufferGeometry(); for (const k in a) k === 'index' ? g.setIndex(a[k]) : g.setAttribute(k, a[k]); const A = new Float32Array(n * N1), ib = new THREE.InstancedInterleavedBuffer(A, N1, 1); ib.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 4; i++) g.setAttribute('i' + i, new THREE.InterleavedBufferAttribute(ib, 4, i * 4)); const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.visible = false; m.matrixAutoUpdate = false; induk.add(m); g.instanceCount = 0; return { m, g, A, ib, n: 0, maks: n }; }
  setJumlah(n) { this.arus.jumlah = Math.max(0, Math.min(MAKS, n | 0)); }
  hemat(v) { this.hm = !!v; }
  /** pasang ulang cermin kalau grup pantulan diganti */
  setCermin(g) { g.add(this.cermin); }
  tulis(q, m) { const A = q.A, i = q.n++ * N1, s = m.sein && this.kedip < .5; A[i] = m.x; A[i + 1] = m.y; A[i + 2] = m.z; A[i + 3] = m.yaw; A[i + 4] = m.tukik; A[i + 5] = m.guling; A[i + 6] = m.putaran; A[i + 7] = m.belok; A[i + 8] = m.r; A[i + 9] = m.g; A[i + 10] = m.b; A[i + 11] = (m.rem ? 1 : 0) + (s && m.sein !== -1 ? 2 : 0) + (s && m.sein !== 1 ? 4 : 0); A[i + 12] = m.lr; A[i + 13] = m.lg; A[i + 14] = m.lb; A[i + 15] = m.ls; }
  tutup(q) { q.m.visible = q.n > 0; q.g.instanceCount = q.n; if (q.n) { q.ib.clearUpdateRanges(); q.ib.addUpdateRange(0, q.n * N1); q.ib.needsUpdate = true; } }
  /** panggil sekali per bingkai setelah kamera & mobil pemain digerakkan; mengembalikan daftar peristiwa klakson/tabrak */
  update(dt, cam, mobil, basah) {
    const C = this.cam, e = cam.matrixWorld.elements, h = Math.hypot(e[8], e[10]) || 1, A = this.arus; C.x = cam.position.x; C.z = cam.position.z; C.fx = -e[8] / h; C.fz = -e[10] / h; const ev = A.update(dt, C, mobil); LAMPU.value = A.t % 27; this.kedip = (this.kedip + dt * 1.45) % 1; this.detak++;
    this.fr.setFromProjectionMatrix(this.pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const U = this.urut; U.length = 0; let nt = 0, B = this.bola; const J = this.jenis; for (const n in J) J[n].d.n = J[n].j.n = J[n].c.n = 0; this.noda.n = 0;
    for (const m of A.mobil) { if (!m.aktif) { m.lamaAktif = false; m.dekatL = false; continue; } this.titik[nt * 2] = m.x; this.titik[nt * 2 + 1] = m.z; nt++; B.center.set(m.x, m.y + m.U.h * .5, m.z); B.radius = m.U.p + 2.5; const dx = m.x - C.x, dz = m.z - C.z; m.d2 = dx * dx + dz * dz; m.tampil = this.fr.intersectsSphere(B); if (!m.tampil && m.d2 > 1600) continue;
      if (!m.lamaAktif || (this.detak + m.i) % 6 === 0) { const o = this.dunia.cahaya(m.x, m.z, this.o) || this.o; m.tr = o.r; m.tg = o.g; m.tb = o.b; m.ts = o.s; } const k = m.lamaAktif ? 1 - Math.exp(-dt * 9) : 1; m.lamaAktif = true; m.lr += (m.tr - m.lr) * k; m.lg += (m.tg - m.lg) * k; m.lb += (m.tb - m.lb) * k; m.ls += (m.ts - m.ls) * k; if (m.tampil) this.sisip(U, m); }
    this.nTitik = nt; let nd = 0, jd = 0, jc = 0, nj = 0; const mD = this.hm ? 2 : 4;
    for (let i = 0; i < U.length; i++) { const m = U[i], q = J[m.jenis], r = m.dekatL ? 38 : 33; let dk = nd < mD && m.d2 < r * r; if (dk && !q.d.n && jd >= (this.hm ? 2 : 4)) dk = false; m.dekatL = dk; if (dk) { if (!q.d.n) jd++; nd++; this.tulis(q.d, m); } else { if (!q.j.n && ++nj > 7) continue; this.tulis(q.j, m); }
      if (basah && !this.hm && m.d2 < 3600 && i < 5 && q.c.n < q.c.maks) { if (q.c.n || jc < 2) { if (!q.c.n) jc++; this.tulis(q.c, m); } }
      if (m.d2 < 14400) { const n = this.noda, T = n.A, k = n.n++ * N1; T[k] = m.x; T[k + 1] = m.y; T[k + 2] = m.z; T[k + 3] = m.yaw; T[k + 8] = m.U.l; T[k + 9] = m.U.p; T[k + 10] = 0; T[k + 11] = m.rem ? 1 : 0; T[k + 12] = (m.h0 - m.h1) / (m.U.zf - m.U.zr); } }
    for (const n in J) { this.tutup(J[n].d); this.tutup(J[n].j); this.tutup(J[n].c); } this.tutup(this.noda); return ev;
  }
  sisip(U, m) { let i = U.length; U.push(m); while (i > 0 && U[i - 1].d2 > m.d2) { U[i] = U[i - 1]; i--; } U[i] = m; }
  buang() { this.scene.remove(this.grup); this.cermin.removeFromParent(); for (const n in this.jenis) for (const k in this.jenis[n]) { this.jenis[n][k].g.dispose(); this.jenis[n][k].m.material.dispose(); } this.noda.g.dispose(); this.noda.m.material.dispose(); }
}
