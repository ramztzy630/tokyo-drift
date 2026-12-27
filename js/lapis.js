// Lapisan gambar akhir. Adegan digambar HDR ke layar bayangan dengan ukuran bertingkat yang SUDAH disiapkan, jadi resolusi otomatis berganti tanpa membuat ulang kanvas (dulu ini penyebab tersendat saat ngebut).
// Lalu: UnrealBloomPass resolusi rendah -> ACES Filmic -> warna senja/malam. Tepi dihaluskan di lapisan akhir (FXAA + penajam);
// MSAA 4x jadi pilihan, karena menyimpan 4 warna + 4 kedalaman per piksel memakan jalur memori HP.
import * as THREE from '../vendor/three.module.js'; import { UnrealBloomPass } from '../vendor/UnrealBloomPass.js'; import { FullScreenQuad } from '../vendor/Pass.js';
export const TINGKAT = [1, .86, .74, .62, .5];
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Lapis {
  constructor(renderer) {
    this.r = renderer; this.W = this.H = 0; this.rt = []; this.i = 0; this.bloom = true; this.msaa = false; const gl = renderer.getContext(); this.fmt = gl.getExtension('EXT_color_buffer_float') ? { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat } : { type: THREE.HalfFloatType, format: THREE.RGBAFormat };
    this.kecil = new THREE.WebGLRenderTarget(4, 4, { ...this.fmt, depthBuffer: false, generateMipmaps: false }); this.ub = new UnrealBloomPass(new THREE.Vector2(256, 128), 1, .55, .95); this.ub.highPassUniforms.smoothWidth.value = .9;
    this.turun = new FullScreenQuad(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { A: { value: null }, p: { value: new THREE.Vector2() } }, vertexShader: VS, fragmentShader: 'uniform sampler2D A;uniform vec2 p;varying vec2 v;vec3 s(vec2 o){vec3 c=min(texture2D(A,v+o*p).rgb,vec3(14.));return c/(1.+max(c.r,max(c.g,c.b))*.25);}void main(){vec3 c=(s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)))*.25;gl_FragColor=vec4(c/(1.-min(.96,max(c.r,max(c.g,c.b))*.25)),1.);}' }));
    this.m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, defines: { BLOOM: 1, HALUS: 1 }, uniforms: { A: { value: null }, B: { value: null }, p: { value: new THREE.Vector2() }, k: { value: .5 }, tj: { value: 0 }, sj: { value: 1 }, mt: { value: 0 } }, vertexShader: VS, fragmentShader: `uniform sampler2D A,B;uniform vec2 p;uniform float k,tj,sj,mt;varying vec2 v;
// ruang terang-mampat: tepi lampu HDR ikut halus
vec3 m(vec2 q){vec3 c=texture2D(A,q).rgb;return c/(1.+max(c.r,max(c.g,c.b)));}float y(vec3 c){return sqrt(dot(c,vec3(.299,.587,.114)));}
void main(){
#ifdef HALUS
 vec3 c=m(v),a=m(v+vec2(-p.x,-p.y)),b=m(v+vec2(p.x,-p.y)),d=m(v+vec2(-p.x,p.y)),e=m(v+p);float ya=y(a),yb=y(b),yd=y(d),ye=y(e),yc=y(c),lo=min(yc,min(min(ya,yb),min(yd,ye))),hi=max(yc,max(max(ya,yb),max(yd,ye))),bd=hi-lo;
 if(bd>max(.035,hi*.13)){vec2 r=vec2(-((ya+yb)-(yd+ye)),(ya+yd)-(yb+ye));r=clamp(r/(min(abs(r.x),abs(r.y))+max((ya+yb+yd+ye)*.03125,.0078)),-7.,7.)*p;vec3 s=.5*(m(v-r*.1667)+m(v+r*.1667)),t=s*.5+.25*(m(v-r*.5)+m(v+r*.5));float yt=y(t);c=yt<lo||yt>hi?s:t;}
 else c=max(vec3(0.),c+clamp((c-(a+b+d+e)*.25)*tj*5.5,-.04,.04));
 c=c/max(.02,1.-max(c.r,max(c.g,c.b)));
#else
 vec3 c=texture2D(A,v).rgb;
#endif
#ifdef BLOOM
 c+=texture2D(B,v).rgb*k;
#endif
 vec2 q=v-.5;c*=1.-dot(q,q)*.42;
 c=toneMapping(c);
 float l=dot(c,vec3(.2126,.7152,.0722));c=max(vec3(0.),mix(vec3(l),c,mix(1.20,1.26,sj)));float g=1.-smoothstep(0.,.22,l),h=smoothstep(.25,.95,l);c=mix(c,c*vec3(.88,1.,1.13)+vec3(.0015,.004,.0095),g*.8);c=mix(c,c*vec3(1.05,1.,.90)+vec3(.006,0.,0.),h*.8*sj);
 gl_FragColor=linearToOutputTexel(vec4(clamp(c,0.,1.),1.));gl_FragColor.rgb+=(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.;}` }); this.akhir = new FullScreenQuad(this.m);
  }
  /** Ukuran dasar = kanvas (sudah dibatasi 1,5 piksel per titik layar). Semua tingkat dialokasikan di sini, bukan saat menyetir */
  ukuran(w, h) {
    if (w === this.W && h === this.H) return; this.W = w; this.H = h; this.rt.forEach(t => t.dispose()); const c = v => Math.max(8, Math.round(v / 2) * 2);
    this.rt = TINGKAT.map(s => new THREE.WebGLRenderTarget(c(w * s), c(h * s), { ...this.fmt, samples: this.msaa ? 4 : 0, stencilBuffer: false, generateMipmaps: false })); this.kecil.setSize(c(w / 4), c(h / 4)); this.ub.setSize(c(w / 2), c(h / 2));
    const lama = this.r.getRenderTarget(); for (const t of this.rt) { this.r.setRenderTarget(t); this.r.clear(); } this.r.setRenderTarget(lama);
  }
  get skala() { return TINGKAT[this.i]; }
  get target() { return this.rt[this.i]; }
  setBloom(v) { if (this.bloom === v) return; this.bloom = v; if (v) this.m.defines.BLOOM = 1; else delete this.m.defines.BLOOM; this.m.needsUpdate = true; }
  /** MSAA 4x (dari pengaturan) atau penghalus tepi di lapisan akhir */
  setMsaa(v) { v = !!v; if (this.msaa === v) return; this.msaa = v; if (v) delete this.m.defines.HALUS; else this.m.defines.HALUS = 1; this.m.needsUpdate = true; const w = this.W, h = this.H; if (w) { this.W = 0; this.ukuran(w, h); } }
  /** satu gambar mungil dari seluruh dunia: kompilasi shader & unggah data tanpa menghabiskan pengisian piksel */
  panaskan(scene, cam, senja) { const t = this.target, v = t.viewport.clone(); t.viewport.set(0, 0, 64, 32); this.gambar(scene, cam, senja); t.viewport.copy(v); }
  gambar(scene, cam, senja) {
    const r = this.r, t = this.target, u = this.m.uniforms; r.setRenderTarget(t); r.render(scene, cam); const gl = r.getContext(); gl.invalidateFramebuffer(gl.DRAW_FRAMEBUFFER, [gl.DEPTH_ATTACHMENT]); // kedalaman tidak dipakai lagi: jangan ditulis ke memori
    this.info = { calls: r.info.render.calls, tris: r.info.render.triangles };
    if (this.bloom) { const d = this.turun.material.uniforms; d.A.value = t.texture; d.p.value.set(1 / t.width, 1 / t.height); r.setRenderTarget(this.kecil); this.turun.render(r); this.ub.render(r, null, this.kecil, 0, false); u.B.value = this.ub.renderTargetsHorizontal[0].texture; }
    u.A.value = t.texture; u.p.value.set(1 / t.width, 1 / t.height); u.tj.value = .10 + this.i * .03; u.sj.value = senja; u.k.value = senja ? .34 : .52; r.setRenderTarget(null); this.akhir.render(r);
  }
}
