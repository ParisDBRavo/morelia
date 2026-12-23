// Geometry and materials for the city: terrain, buildings, streets, trees.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const U = { night: { value: 0 }, time: { value: 0 }, show: { value: 0 }, vela: { value: (() => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; })() }, vbox: { value: new THREE.Vector4(0, 0, 1, 1) } }; // shared shader uniforms
// Degenerate slivers can yield NaN normals; one such pixel would be spread over the screen by the bloom pass.
THREE.ShaderChunk.opaque_fragment += '\ngl_FragColor=vec4(min(max(gl_FragColor.rgb,vec3(0.)),vec3(60.)),clamp(gl_FragColor.a,0.,1.));';
const X0 = -7200, X1 = 6600, Y0 = -5400, Y1 = 4800, S = 30, NX = 461, NY = 341;
let G; // city terrain heights, decimetres. City coordinates: x east, y north; three.js z = -y.

export function groundAt(x, y) {
  const u = Math.min(Math.max((x - X0) / S, 0), NX - 1.001), v = Math.min(Math.max((y - Y0) / S, 0), NY - 1.001);
  const i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * NX + i, a = G[k], d = G[k + NX + 1];
  return (f > g ? a + f * (G[k + 1] - a) + g * (d - G[k + 1]) : a + g * (G[k + NX] - a) + f * (d - G[k + NX])) / 10;
}

const NOISE = `
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float box1(float x,float a,float b,float w){return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x));}`;

// Adds world position and custom colour code to a standard material.
// haze: clear nearby, fully closed at fogFar, except that the ground and the hills keep a faint outline beyond it
THREE.ShaderChunk.fog_vertex = '#ifdef USE_FOG\nvFogDepth=length(mvPosition.xyz);\n#endif';
THREE.ShaderChunk.fog_fragment = `#ifdef USE_FOG
float fogFactor=smoothstep(fogNear,fogFar,vFogDepth);
#ifdef FARLAND
fogFactor*=1.-.16*smoothstep(fogFar,fogFar*2.5,vFogDepth);
#endif
gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,fogFactor);
#endif`;
// candlelight of the cemetery, 0 to 1, at a place on the ground
export const VELA = '\nuniform sampler2D uVela;uniform vec4 uVbox;float vela(vec2 p){vec2 q=(p-uVbox.xy)/(uVbox.zw-uVbox.xy);if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)return 0.;return texture2D(uVela,q).r*(.93+.07*sin(uTime*5.+p.x*.7+p.y*.5));}\n';
// flower heads: round, each with its own shade, dark in the gaps between them; blends to an even colour far away
export const FLOR = '\nfloat flor(vec3 p,float d){vec3 c=floor(p),f=fract(p)-.5,j=vec3(h21(c.xy+c.z*3.1),h21(c.yz+c.x*2.3),h21(c.zx+c.y*1.7))-.5;float r=length(f-j*.45);return mix((1.12-.62*smoothstep(.15,.8,r))*(.78+.44*h21(c.xz+c.y*5.)),.92,smoothstep(10.,40.,d));}\n';
export function patch(mat, key, { vert = '', vmain = '', frag = '', color = '', rough = '', emis = '', norm = '' }, uniforms = {}) {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uNight: U.night, uTime: U.time, uShow: U.show, uVela: U.vela, uVbox: U.vbox }, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;' + vert)
      .replace('#include <project_vertex>', `#include <project_vertex>
      {vec4 w_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      w_=instanceMatrix*w_;
      #endif
      vW=(modelMatrix*w_).xyz;}` + vmain);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;uniform float uNight,uTime,uShow;float rgh=1.;vec3 emi=vec3(0.);' + NOISE + frag)
      .replace('#include <color_fragment>', '#include <color_fragment>\n{' + color + '}')
      .replace('#include <normal_fragment_begin>', norm || '#include <normal_fragment_begin>')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + rough)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=emi;' + emis);
  };
  mat.customProgramCacheKey = () => key;
  return mat;
}

export function buildTerrain(buf, tex, texC, ct, texZ, zt, texU, ut, texP, pt) {
  const all = new Int16Array(buf); G = all.subarray(0, NX * NY); const F = all.subarray(NX * NY);
  const P = new Float32Array(NX * NY * 3), uv = new Float32Array(NX * NY * 2), I = [];
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
    const k = j * NX + i; P[k * 3] = X0 + i * S; P[k * 3 + 1] = G[k] / 10; P[k * 3 + 2] = -(Y0 + j * S);
    uv[k * 2] = i / (NX - 1); uv[k * 2 + 1] = j / (NY - 1);
    if (i < NX - 1 && j < NY - 1) I.push(k, k + 1, k + NX + 1, k, k + NX + 1, k + NX);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(I); g.computeVertexNormals();
  const m = patch(new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }), 'terrain', {
    frag: '\n#define FARLAND\nuniform sampler2D tC,tZ,tU,tP;uniform vec4 uC,uZ,uU,uP;' + VELA,
    color: `vec2 q=vec2((vW.x-uC.x)/(uC.y-uC.x),(-vW.z-uC.z)/(uC.w-uC.z));
      vec2 e=min(q,1.-q);float k=smoothstep(0.,.02,min(e.x,e.y));
      if(k>0.)diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(tC,q).rgb,k);
      q=vec2((vW.x-uZ.x)/(uZ.y-uZ.x),(-vW.z-uZ.z)/(uZ.w-uZ.z));e=min(q,1.-q);k=smoothstep(0.,.03,min(e.x,e.y));if(k>0.)diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(tZ,q).rgb,k);
      q=vec2((vW.x-uU.x)/(uU.y-uU.x),(-vW.z-uU.z)/(uU.w-uU.z));e=min(q,1.-q);k=smoothstep(0.,.012,min(e.x,e.y));if(k>0.)diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(tU,q).rgb,k);
      q=vec2((vW.x-uP.x)/(uP.y-uP.x),(-vW.z-uP.z)/(uP.w-uP.z));e=min(q,1.-q);k=smoothstep(0.,.012,min(e.x,e.y));if(k>0.)diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(tP,q).rgb,k);
      float n=vn(vW.xz*1.7)*.5+vn(vW.xz*7.)*.5;float d=1.-smoothstep(60.,400.,length(vViewPosition));
      diffuseColor.rgb*=1.+(n-.5)*.34*d;
      vec2 lp=(fract(vW.xz/24.)-.5)*24.;emi=uNight*diffuseColor.rgb*vec3(1.,.60,.30)*mix(.24,.10+.75*exp(-dot(lp,lp)/34.),1.-smoothstep(90.,320.,length(vViewPosition)))*exp(-dot(vW.xz,vW.xz)/2.6e6)+uNight*diffuseColor.rgb*vec3(1.,.50,.17)*vela(vW.xz)*2.2;`,
  }, { tC: { value: texC }, uC: { value: new THREE.Vector4(...ct) }, tZ: { value: texZ }, uZ: { value: new THREE.Vector4(...zt) }, tU: { value: texU }, uU: { value: new THREE.Vector4(...ut) }, tP: { value: texP }, uP: { value: new THREE.Vector4(...pt) } });
  const near = new THREE.Mesh(g, m); near.receiveShadow = true;
  // mountains around the city
  const fx = 175, fy = 147, s = 150, x0 = -13200, y0 = -11100, fp = new Float32Array(fx * fy * 3), fi = [], fc = new Float32Array(fx * fy * 3), c = new THREE.Color(), a = new THREE.Color(0x59683a), b = new THREE.Color(0x8c7f55), w = new THREE.Color(0x35472a);
  for (let j = 0; j < fy; j++) for (let i = 0; i < fx; i++) {
    const k = j * fx + i, x = x0 + i * s, y = y0 + j * s, h = F[k] / 10; fp.set([x, h, -y], k * 3);
    c.copy(b).lerp(a, Math.min(1, Math.max(0, h / 160 + .3 + Math.sin(i * 1.7 + j * .9) * .2))).lerp(w, Math.min(1, Math.max(0, (h - 130) / 260))).toArray(fc, k * 3);
    if (i < fx - 1 && j < fy - 1 && !(x >= X0 && x < X1 && y >= Y0 && y < Y1)) fi.push(k, k + 1, k + fx + 1, k, k + fx + 1, k + fx);
  }
  const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(fp, 3)); fg.setAttribute('color', new THREE.BufferAttribute(fc, 3)); fg.setIndex(fi); fg.computeVertexNormals();
  const far = new THREE.Mesh(fg, patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }), 'far', { frag: '\n#define FARLAND\n', color: 'float n=vn(vW.xz*.012)*.5+vn(vW.xz*.05)*.3+vn(vW.xz*.2)*.2;diffuseColor.rgb*=.72+n*.56;' }));
  // skirt hides hairline gaps between the two grids
  const ring = []; for (let i = 0; i < NX; i++) ring.push(i); for (let j = 1; j < NY; j++) ring.push(j * NX + NX - 1); for (let i = NX - 2; i >= 0; i--) ring.push((NY - 1) * NX + i); for (let j = NY - 2; j >= 0; j--) ring.push(j * NX);
  const sp = [], si = []; ring.forEach((k, n) => { sp.push(P[k * 3], P[k * 3 + 1], P[k * 3 + 2], P[k * 3], P[k * 3 + 1] - 25, P[k * 3 + 2]); if (n) { const o = n * 2; si.push(o - 2, o - 1, o, o, o - 1, o + 1); } });
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); sg.setIndex(si); sg.computeVertexNormals();
  const grp = new THREE.Group(); grp.add(near, far, new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: 0x7c7252, roughness: 1, side: THREE.DoubleSide }))); return grp;
}

// ---------- buildings
// kind: 0 houses, 1 historic centre, 2 large sheds and shops, 3 tall, 4 arcaded fronts on the main plaza
const wallMat = patch(new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true }), 'bld', {
  vert: 'attribute vec4 a;attribute vec2 w;varying vec4 vA;varying vec2 vL;', vmain: 'vA=a;vL=w*.125;',
  frag: `varying vec4 vA;varying vec2 vL;
  vec3 pick(float s){ // painted house fronts
    if(s<.20)return vec3(.80,.77,.71);if(s<.34)return vec3(.74,.62,.44);if(s<.44)return vec3(.62,.36,.25);if(s<.52)return vec3(.70,.47,.38);
    if(s<.58)return vec3(.47,.58,.50);if(s<.63)return vec3(.38,.49,.62);if(s<.70)return vec3(.78,.62,.27);if(s<.86)return vec3(.52,.50,.47);return vec3(.55,.33,.25);}`,
  color: `vec3 n=cross(dFdx(vW),dFdy(vW));n/=max(length(n),1e-12);float seed=floor(vA.x+.5)/256.,kd=floor(vA.y+.5),H=floor(vA.z+.5)*.25,y=vA.w*H;
    bool para=kd>7.5;if(para)kd-=8.;float s2=fract(seed*17.31+.13),s3=fract(seed*41.7+.37);float dist=length(vViewPosition);vec3 col;
    if(n.y>.5){
      vec3 r=s2<.36?vec3(.47,.22,.16):s2<.62?vec3(.60,.58,.55):s2<.8?vec3(.74,.72,.68):vec3(.40,.38,.36);
      if(kd==1.||kd==4.)r=s2<.5?vec3(.46,.27,.21):s2<.8?vec3(.52,.44,.38):vec3(.60,.56,.51);
      if(kd==2.)r=s2<.7?vec3(.70,.71,.72):vec3(.50,.55,.60);
      float d=vn(vW.xz*.35)*.6+vn(vW.xz*1.6)*.4;col=r*(.78+.4*d);
      if(kd==2.&&dist<900.)col*=.93+.07*step(.12,fract(vW.x*.8));rgh=.95;emi=uNight*col*vec3(.9,.65,.5)*.035;
    }else if(para){col=mix(vec3(.62,.56,.50),pick(s2),.35)*(.82+.25*vn(vW.xz*2.+vW.y));}else{
      float u=vL.x,L=vL.y,fw=max(fwidth(u),fwidth(y));bool cen=kd==1.||kd==4.;
      float stone=0.;
      if(cen){stone=step(s2,.62);col=stone>.5?mix(vec3(.60,.40,.33),vec3(.70,.51,.42),s3):(s2<.76?vec3(.80,.74,.64):s2<.88?vec3(.72,.55,.34):vec3(.60,.33,.25));}
      else if(kd==2.)col=s2<.6?vec3(.70,.69,.66):pick(s3);
      else if(kd==3.)col=s2<.5?vec3(.68,.66,.62):vec3(.62,.52,.45);
      else col=pick(s2);
      col*=.9+.2*vn(vec2(u*.5,y*.3)+seed*50.);
      if(stone>.5&&fw<.3){float row=floor(y/.42),b=fract(u/.85+mod(row,2.)*.5);float j=min(1.-step(b,.025),step(.05,fract(y/.42)));col*=mix(1.,mix(.80,1.,j)*(.92+.16*h21(vec2(floor(u/.85+mod(row,2.)*.5),row))),1.-smoothstep(.05,.3,fw));}
      float fh=cen?4.7:kd==2.?6.:3.05;float nf=max(1.,floor((H+.61)/fh));fh=H/nf;
      float fl=floor(y/fh),yy=y-fl*fh;float cw=cen?3.5+s3:kd==2.?5.5:kd==3.?2.7:2.9+s3*1.4;
      float nc=floor(L/cw+.25);float has=step(.5,nc);nc=max(1.,nc);cw=L/nc;float cx=u/cw,ci=floor(cx),fx=(fract(cx)-.5)*cw;float r=h21(vec2(ci+seed*91.,fl+seed*37.));
      float ww,y0,y1;
      if(cen){ww=fl<.5?.72:.66;y0=fl<.5?.05:.35;y1=fl<.5?3.25:3.2;}
      else if(kd==2.){ww=1.7;y0=2.6;y1=3.9;}
      else if(kd==3.){ww=.95;y0=.85;y1=2.35;}
      else{ww=.55+.4*r;y0=.95;y1=2.15;if(fl<.5&&r>.62){ww=1.25;y0=0.;y1=2.35;}}
      y1=min(y1,fh-.55);ww=min(ww,cw*.4);
      float on=has*(kd<.5?step(.22,r):1.);float aa=max(fw*.6,.012);
      float win=box1(fx,-ww,ww,aa)*box1(yy,y0,y1,aa)*on;
      float frame=cen?box1(fx,-ww-.24,ww+.24,aa)*box1(yy,y0-.05,y1+.34,aa)*(1.-win):0.;
      float far=smoothstep(cw*.22,cw*.55,fw);float avg=2.*ww*(y1-y0)/(cw*fh)*(kd<.5?.7:1.)*has;
      bool door=(kd<.5||cen)&&fl<.5&&y0<.2;
      if(kd==4.&&yy>=0.&&fl<.5){ // portales
        float aw=min(1.45,cw*.4),sp=fh*.52;float ay=y<sp?abs(fx)-aw:length(vec2(fx,(y-sp)))-aw;ay=has>.5?ay:9.;win=1.-smoothstep(-aa,aa,ay);frame=(1.-smoothstep(.22-aa,.22+aa,ay))*(1.-win);door=false;avg=.5;}
      vec3 glass=door?(r<.5?vec3(.13,.07,.04):vec3(.20,.21,.20)):vec3(.045,.055,.065)*(.7+r);
      if(kd==4.&&fl<.5)glass=vec3(.09,.055,.045)*(1.6-y/fh);
      col=mix(col,vec3(.76,.60,.52)*1.05,frame*(1.-far));
      if(cen){float bal=fl>.5?box1(fx,-ww-.35,ww+.35,aa)*box1(yy,.1,1.05,aa)*(fw<.09?step(.62,fract(fx*7.))+box1(yy,.98,1.05,.01):.35):0.;
        col=mix(col,glass,win*(1.-far));col=mix(col,vec3(.03),min(1.,bal)*.85*(1.-far));
        float cor=smoothstep(H-.62,H-.55,y)+box1(y,fh-.22,fh-.02,aa)*step(fh+1.,H);col=mix(col,vec3(.74,.57,.49),min(1.,cor)*.8);col*=1.-.22*box1(y,H-.75,H-.6,aa);
        col*=mix(.78,1.,smoothstep(.75,.85,y));}
      else col=mix(col,glass,win*(1.-far));
      col=mix(col,mix(col,vec3(.07),.75),avg*far);
      rgh=mix(.92,door?.7:.14,win*(1.-far));
      float lit=step(cen?.45:.52,h21(vec2(ci*1.7+seed*11.,fl*3.1+seed*7.)));vec3 lc=mix(vec3(1.,.62,.28),vec3(.95,.85,.66),step(.75,r));
      if(!door)emi+=uNight*lc*lit*mix(win*(.35+.5*r),avg*.45,far);
      if(kd==4.&&fl<.5)emi+=uNight*vec3(1.,.55,.22)*(win*.55+frame*.25);
      if(cen)emi+=uNight*col*vec3(1.,.62,.34)*.42*(1.-smoothstep(0.,7.,y));
      else emi+=uNight*col*vec3(1.,.70,.45)*.13*(1.-smoothstep(0.,5.,y));
      col*=mix(.62,1.,smoothstep(0.,3.2,y));
    }
    diffuseColor.rgb=col;`,
  rough: 'roughnessFactor=rgh;',
});

export class Buildings {
  constructor(buf, meta) {
    const { n, rings, pts } = meta; let o = 0; const take = (T, k) => { const a = new T(buf, o, k); o += a.byteLength; return a; };
    this.z = take(Int16Array, n); this.p = take(Int16Array, pts * 2); this.kind = take(Uint8Array, n); this.h = take(Uint8Array, n); this.nr = take(Uint8Array, n); this.rl = take(Uint8Array, rings);
    this.r0 = new Uint32Array(n + 1); this.p0 = new Uint32Array(rings + 1);
    for (let i = 0; i < n; i++) this.r0[i + 1] = this.r0[i] + this.nr[i]; for (let i = 0; i < rings; i++) this.p0[i + 1] = this.p0[i] + this.rl[i];
    this.group = new THREE.Group(); this.meta = meta; this.by = new Map(); this.tanks = new Map();
    for (const c of meta.chunks) this.by.set(c[0] + ',' + c[1], c);
  }
  // one 500 m tile of the city as a single mesh
  build([cx, cy, start, count]) {
    const { C, x0, y0 } = this.meta, ox = x0 + (cx + .5) * C, oy = y0 + (cy + .5) * C, { p, p0, r0, rl } = this, par = Math.hypot(ox, oy) < 3400; let nv = 0;
    const has = i => par && this.kind[i] !== 2 && this.h[i] > 14;
    for (let i = start; i < start + count; i++) nv += (p0[r0[i + 1]] - p0[r0[i]]) * (has(i) ? 6 : 5);
    const P = new Int16Array(nv * 4), A = new Uint8Array(nv * 4), L_ = new Uint16Array(nv * 2), I = []; let v = 0, lo = 1e9, hi = -1e9;
    for (let i = start; i < start + count; i++) {
      const seed = (Math.imul(i + 1, 2654435761) >>> 24), kd = this.kind[i], h = this.h[i], zb = this.z[i], zt = zb + h * 2.5, pp = has(i), zr = pp ? zt - 7 : zt, shp = [], tops = []; lo = Math.min(lo, zb); hi = Math.max(hi, zt);
      const put = (X, Y, Z, u, L, k, t) => { P[v * 4] = X; P[v * 4 + 1] = Y; P[v * 4 + 2] = Z; A[v * 4] = seed; A[v * 4 + 1] = k; A[v * 4 + 2] = h; A[v * 4 + 3] = t; L_[v * 2] = u; L_[v * 2 + 1] = L; return v++; };
      for (let r = r0[i]; r < r0[i + 1]; r++) {
        const n = rl[r], s = p0[r]; let ar = 0; const ring = [], px = k => p[(s + k % n) * 2] - ox * 4, pz = k => -(p[(s + k % n) * 2 + 1] - oy * 4);
        for (let k = 0; k < n; k++) { ar += px(k) * -pz(k + 1) + px(k + 1) * pz(k); ring.push(new THREE.Vector2(px(k), -pz(k))); }
        const flip = (r === r0[i]) !== (ar > 0);
        for (let k = 0; k < n; k++) {
          const e = flip ? k + 1 : k, f = flip ? k : k + 1, L = Math.min(60000, Math.hypot(px(e) - px(f), pz(e) - pz(f)) * 2), a = put(px(e), zb - 12, pz(e), 0, L, kd, 0); put(px(f), zb - 12, pz(f), L, L, kd, 0); put(px(f), zt, pz(f), L, L, kd, 1); put(px(e), zt, pz(e), 0, L, kd, 1); I.push(a, a + 1, a + 2, a, a + 2, a + 3);
        }
        const t0 = v; for (let k = 0; k < n; k++) { tops.push(v); put(px(k), zr, pz(k), 0, 0, pp ? kd + 8 : kd, 1); }
        if (pp) { const t1 = v; for (let k = 0; k < n; k++) put(px(k), zt, pz(k), 0, 0, kd + 8, 1); for (let k = 0; k < n; k++) { const a = flip ? (k + 1) % n : k, b = flip ? k : (k + 1) % n; I.push(t0 + b, t0 + a, t1 + a, t0 + b, t1 + a, t1 + b); } }
        shp.push(ring);
      }
      const flat = shp.flat();
      for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(shp[0], shp.slice(1))) { const q = flat[a], w = flat[b], e = flat[c]; (w.x - q.x) * (e.y - q.y) - (e.x - q.x) * (w.y - q.y) > 0 ? I.push(tops[a], tops[b], tops[c]) : I.push(tops[a], tops[c], tops[b]); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 4)); g.setAttribute('a', new THREE.BufferAttribute(A, 4)); g.setAttribute('w', new THREE.BufferAttribute(L_, 2)); g.setIndex(new THREE.BufferAttribute(nv > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1));
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, (lo + hi) / 2, 0), C * 4 * .85 + (hi - lo) / 2);
    const m = new THREE.Mesh(g, wallMat); m.scale.set(.25, .1, .25); m.position.set(ox, 0, -oy); m.castShadow = m.receiveShadow = true; m.updateMatrixWorld(); m.matrixAutoUpdate = false; this.group.add(m); return { o: m, x: ox, z: -oy, r: C * .75 };
  }
  // water tanks on the roofs, only near the viewer
  updateTanks(x, y, on) {
    const { C, x0, y0 } = this.meta, i0 = Math.floor((x - x0) / C), j0 = Math.floor((y - y0) / C), want = new Set();
    if (on) for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const k = (i0 + i) + ',' + (j0 + j); if (this.by.has(k)) want.add(k); }
    for (const [k, m] of this.tanks) if (!want.has(k)) { this.group.remove(m); m.dispose(); this.tanks.delete(k); }
    for (const k of want) if (!this.tanks.has(k)) {
      const [, , s, n] = this.by.get(k), M = new THREE.Matrix4(), L = [];
      for (let i = s; i < s + n; i++) { const r = Math.imul(i + 7, 1597334677) >>> 24; if (this.kind[i] === 2 || r > 150) continue; let a = 0, b = 0; const q0 = this.p0[this.r0[i]], q1 = q0 + this.rl[this.r0[i]]; for (let q = q0; q < q1; q++) { a += this.p[q * 2]; b += this.p[q * 2 + 1]; } a /= 4 * (q1 - q0); b /= 4 * (q1 - q0); if (this.inside(a, b, i)) L.push([a, this.z[i] / 10 + this.h[i] / 4 - (this.kind[i] !== 2 && this.h[i] > 14 && Math.hypot(a, b) < 3000 ? .7 : 0), -b, .8 + r / 500]); }
      const m = new THREE.InstancedMesh(tankG, tankM, L.length); L.forEach((q, i) => m.setMatrixAt(i, M.makeScale(q[3], q[3], q[3]).setPosition(q[0], q[1], q[2]))); m.castShadow = true; m.computeBoundingSphere(); this.tanks.set(k, m); this.group.add(m);
    }
  }
  inside(x, y, i) { const X = x * 4, Y = y * 4, { p } = this; const s = this.p0[this.r0[i]], n = this.rl[this.r0[i]]; let c = false; for (let k = 0, j = n - 1; k < n; j = k++) { const a = (s + k) * 2, b = (s + j) * 2; if ((p[a + 1] > Y) !== (p[b + 1] > Y) && X < (p[b] - p[a]) * (Y - p[a + 1]) / (p[b + 1] - p[a + 1]) + p[a]) c = !c; } return c; }
  hit(x, y) { // top of the building covering this point, or null
    const { C, x0, y0 } = this.meta, i0 = Math.floor((x - x0) / C), j0 = Math.floor((y - y0) / C);
    for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const c = this.by.get((i0 + i) + ',' + (j0 + j)); if (c) for (let k = c[2]; k < c[2] + c[3]; k++) { const q = this.p0[this.r0[k]] * 2; if (Math.abs(this.p[q] / 4 - x) < 160 && Math.abs(this.p[q + 1] / 4 - y) < 160 && this.inside(x, y, k)) return this.z[k] / 10 + this.h[k] / 4; } }
    return null;
  }
}
const tankG = mergeGeometries([new THREE.CylinderGeometry(.62, .62, 1.25, 10).translate(0, 1.05, 0), new THREE.ConeGeometry(.62, .3, 10).translate(0, 1.82, 0), new THREE.BoxGeometry(1.3, .45, 1.3).translate(0, .2, 0)]);
const tankM = new THREE.MeshStandardMaterial({ color: 0x25211f, roughness: .6 });

// ---------- streets
const roadMat = (key, side) => patch(new THREE.MeshStandardMaterial({ roughness: 1, polygonOffset: true, polygonOffsetFactor: side ? -2 : -4, polygonOffsetUnits: side ? -4 : -10 }), key, {
  vert: 'attribute vec4 b;varying vec4 vB;', vmain: 'vB=b;', frag: 'varying vec4 vB;',
  color: side ? `float n=vn(vW.xz*3.);vec2 t=fract(vW.xz*.8);float g=step(.04,t.x)*step(.04,t.y);diffuseColor.rgb=vec3(.50,.45,.41)*(.85+.25*n)*mix(1.,.86+.14*g,1.-smoothstep(20.,90.,length(vViewPosition)));emi=uNight*vec3(1.,.62,.32)*.07;`
    : `float w=vB.z,k=vB.w,x=vB.x*w,s=vB.y,fw=fwidth(x),n=vn(vW.xz*2.5)*.6+vn(vW.xz*11.)*.4;
    vec3 c=vec3(.135,.13,.13)*(.8+.45*n);
    if(abs(vW.x)<900.&&abs(vW.z)<700.&&k>2.5){vec2 q=vW.xz*2.2;float r=floor(q.y);c=vec3(.27,.235,.215)*(.75+.5*h21(vec2(floor(q.x+mod(r,2.)*.5),r)));c=mix(c,vec3(.235,.205,.19),smoothstep(.1,.4,fw));}
    if(k>4.5&&k<5.5)c=vec3(.26,.25,.24)*(.8+.4*n);
    if(k>5.5&&k<7.5)c=vec3(.52,.42,.36)*(.85+.3*n);
    if(k>7.5)c=vec3(.42,.34,.24)*(.8+.4*n);
    if(k<2.5){float lanes=max(2.,floor(w/3.1+.3)),lw=w/lanes,l=(x+w*.5)/lw,d=abs(fract(l+.5)-.5)*lw;float inn=step(.6,l)*step(l,lanes-.6);
      float mark=(1.-smoothstep(.06,.06+fw,d))*inn*step(.45,fract(s/7.));float edge=1.-smoothstep(.05,.05+fw,abs(abs(x)-w*.5+.3));
      c=mix(c,vec3(.72,.70,.64),(mark+edge*.7)*(1.-smoothstep(.15,.8,fw))*.85);}
    float L=abs(fract(s/30.)-.5)*30.;float pool=exp(-(L*L)/70.);
    emi=uNight*vec3(1.,.60,.28)*(k<2.5?.16*pool+.03:k<4.5?.10*pool+.012:.02);
    diffuseColor.rgb=c;`,
});
export class Roads {
  constructor(buf, [n, pts], names) {
    this.m = new Int16Array(buf, 0, n * 5); this.p = new Int16Array(buf, n * 10, pts * 2); this.o = new Uint32Array(n + 1); this.n = n; this.names = names;
    for (let i = 0; i < n; i++) this.o[i + 1] = this.o[i] + this.m[i * 5];
    this.group = new THREE.Group(); this.tiles = []; this.len = new Float32Array(n); this.ends = new Map(); this.cells = new Map();
    for (let i = 0; i < n; i++) {
      let L = 0; for (let k = this.o[i]; k < this.o[i + 1]; k++) { const x = this.p[k * 2], y = this.p[k * 2 + 1]; if (k > this.o[i]) L += Math.hypot(x - this.p[k * 2 - 2], y - this.p[k * 2 - 1]) / 4; const c = (x >> 9) + ',' + (y >> 9); (this.cells.get(c) || this.cells.set(c, []).get(c)).push(i); }
      this.len[i] = L; for (const e of [0, 1]) { const k = e ? this.o[i + 1] - 1 : this.o[i], q = this.p[k * 2] + ',' + this.p[k * 2 + 1]; (this.ends.get(q) || this.ends.set(q, []).get(q)).push([i, e]); }
    }
  }
  kind(i) { return this.m[i * 5 + 1]; } width(i) { return this.m[i * 5 + 2] / 10; }
  name(x, y) { let best = 28, nm = ''; const cx = (x * 4) >> 9, cy = (y * 4) >> 9; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const i of new Set(this.cells.get((cx + a) + ',' + (cy + b)) || [])) { const q = this.m[i * 5 + 4]; if (q < 0) continue; for (let k = this.o[i]; k < this.o[i + 1] - 1; k++) { const x0 = this.p[k * 2] / 4, y0 = this.p[k * 2 + 1] / 4, dx = this.p[k * 2 + 2] / 4 - x0, dy = this.p[k * 2 + 3] / 4 - y0, t = Math.max(0, Math.min(1, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy || 1))), d = Math.hypot(x - x0 - t * dx, y - y0 - t * dy); if (d < best) { best = d; nm = this.names[q]; } } } return nm; }
  at(i, s, out) { let k = this.o[i]; const e = this.o[i + 1] - 1, p = this.p; for (; k < e; k++) { const dx = (p[k * 2 + 2] - p[k * 2]) / 4, dy = (p[k * 2 + 3] - p[k * 2 + 1]) / 4, L = Math.hypot(dx, dy); if (s <= L || k === e - 1) { const t = L ? s / L : 0; out.x = p[k * 2] / 4 + dx * t; out.y = p[k * 2 + 1] / 4 + dy * t; out.dx = L ? dx / L : 1; out.dy = L ? dy / L : 0; return out; } s -= L; } return out; }
  build() {
    const T = new Map(), road = roadMat('road', false), side = roadMat('side', true);
    const strip = (i, w, lift, layer) => {
      const pts = []; const q = {}; const p = this.p; let run = 0;
      for (let k = this.o[i]; k < this.o[i + 1]; k++) { const x = p[k * 2] / 4, y = p[k * 2 + 1] / 4; if (pts.length) { const l = pts[pts.length - 1], L = Math.hypot(x - l[0], y - l[1]), m = Math.ceil(L / 12); for (let j = 1; j < m; j++) pts.push([l[0] + (x - l[0]) * j / m, l[1] + (y - l[1]) * j / m]); } pts.push([x, y]); }
      const key = layer + ((pts[0][0] + 7200) / 1200 | 0) + ',' + ((pts[0][1] + 5400) / 1200 | 0), t = T.get(key) || T.set(key, { P: [], B: [], I: [], layer }).get(key), kd = this.kind(i);
      pts.forEach((a, k) => {
        const b = pts[Math.max(0, k - 1)], c = pts[Math.min(pts.length - 1, k + 1)]; let d1x = a[0] - b[0], d1y = a[1] - b[1], d2x = c[0] - a[0], d2y = c[1] - a[1]; const l1 = Math.hypot(d1x, d1y), l2 = Math.hypot(d2x, d2y); if (k) run += l1;
        if (l1) { d1x /= l1; d1y /= l1; } else { d1x = d2x / l2; d1y = d2y / l2; } if (l2) { d2x /= l2; d2y /= l2; } else { d2x = d1x; d2y = d1y; }
        let nx = -(d1y + d2y), ny = d1x + d2x; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l; const mt = Math.min(1.6, 1 / Math.max(.5, nx * -d1y + ny * d1x)), hw = w / 2 * mt, v = t.P.length / 3;
        for (const s of [1, -1]) { const X = a[0] + nx * hw * s, Y = a[1] + ny * hw * s; t.P.push(X, groundAt(X, Y) + lift, -Y); t.B.push(s * .5, run, w, kd); }
        if (k) t.I.push(v - 2, v - 1, v, v, v - 1, v + 1);
      });
    };
    for (let i = 0; i < this.n; i++) { const k = this.kind(i), w = this.width(i); if (k <= 4) strip(i, w + 3.6, .10, 's'); strip(i, w, k <= 4 ? .20 - k * .012 : .07 + (8 - k) * .01, 'r'); }
    for (const t of T.values()) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(t.P, 3)); g.setAttribute('b', new THREE.Float32BufferAttribute(t.B, 4)); const nn = new Int8Array(t.P.length); for (let i = 1; i < nn.length; i += 3) nn[i] = 127; g.setAttribute('normal', new THREE.BufferAttribute(nn, 3, true)); g.setIndex(t.I); const m = new THREE.Mesh(g, t.layer === 's' ? side : road); m.receiveShadow = true; m.renderOrder = t.layer === 's' ? 1 : 2; m.matrixAutoUpdate = false; g.computeBoundingSphere(); const s = g.boundingSphere; this.tiles.push({ o: m, x: s.center.x, z: s.center.z, r: s.radius }); this.group.add(m); }
  }
}

// ---------- trees
const rnd = (s => () => (s = Math.imul(s ^ s >>> 15, 2246822507) + 1831565813 | 0, (s >>> 0) / 4294967296))(9);
function tint(g, a, b) { const p = g.attributes.position, c = new Float32Array(p.count * 3); g.computeBoundingBox(); const { min, max } = g.boundingBox; for (let i = 0; i < p.count; i++) { const t = (p.getY(i) - min.y) / (max.y - min.y || 1), f = a + (b - a) * t; c.set([f, f, f], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.deleteAttribute('uv'); return g.index ? g.toNonIndexed() : g; }
function blob(r, x, y, z, det = 1, sq = .82) { const g = new THREE.IcosahedronGeometry(r, det), p = g.attributes.position, m = new Map(); for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(2)).join(); if (!m.has(k)) m.set(k, .8 + rnd() * .42); const f = m.get(k); p.setXYZ(i, p.getX(i) * f + x, p.getY(i) * f * sq + y, p.getZ(i) * f + z); } g.computeVertexNormals(); return tint(g, .5, 1.12); }
const trunk = (h, r) => { const g = tint(new THREE.CylinderGeometry(r * .6, r, h, 6, 1, true).translate(0, h / 2, 0), 1, 1), c = g.attributes.color; for (let i = 0; i < c.count; i++) c.setXYZ(i, -1, 0, 0); return g; };
function radial(g, y, k = .8) { const p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(), w = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.set(p.getX(i), (p.getY(i) - y) * 1.1, p.getZ(i)).normalize(); w.fromBufferAttribute(n, i).lerp(v, k).normalize(); n.setXYZ(i, w.x, w.y, w.z); } return g; }
function crown(S, n, size) { // leaf clusters scattered over a few overlapping balls, around a dark core
  const pos = [], nor = [], col = [], o = new THREE.Vector3(), d = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), q = new THREE.Vector3(), W = S.reduce((t, s) => t + s[3] * s[3], 0);
  for (const s of S) for (let i = 0, m = Math.round(n * s[3] * s[3] / W); i < m; i++) {
    const u = rnd() * 2 - 1, t = rnd() * 6.283, r = Math.sqrt(1 - u * u); d.set(r * Math.cos(t), u, r * Math.sin(t)); if (d.y < -.55) d.y *= -.6; const f = .82 + rnd() * .28; o.set(s[0], s[1], s[2]).addScaledVector(d, s[3] * f); q.set(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(1.5).add(d).normalize(); a.set(rnd() - .5, rnd() - .5, rnd() - .5).cross(q).normalize(); b.crossVectors(q, a); const z = size * (.65 + rnd() * .7), c = (.62 + .42 * (d.y * .5 + .5)) * (.72 + rnd() * .5) * (.7 + (f - .82) * 1.4);
    for (const [x, y] of [[-1, 0], [.1, -.62], [1, .1], [-1, 0], [1, .1], [-.1, .66]]) { pos.push(o.x + (a.x * x + b.x * y) * z, o.y + (a.y * x + b.y * y) * z, o.z + (a.z * x + b.z * y) * z); nor.push(d.x, d.y, d.z); col.push(c, c, c); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  return mergeGeometries([g, ...S.map(s => { const k = blob(s[3] * .84, s[0], s[1], s[2]); const c = k.attributes.color; for (let i = 0; i < c.count; i++) c.setXYZ(i, c.getX(i) * .5, c.getX(i) * .5, c.getX(i) * .5); return radial(k, s[1]); })]);
}
const RB = [[0, 5, 0, 2.2], [1.6, 4.4, .5, 1.6], [-1.3, 4.5, 1, 1.6], [.1, 4.6, -1.6, 1.6], [.3, 6.4, .3, 1.4]], TB = [[.2, 8.4, 0, 1.7], [-.6, 10.2, .5, 1.7], [.6, 11.8, -.4, 1.4], [0, 13.4, .1, 1.2], [-.8, 6.9, -.5, 1.1]];
const round = mergeGeometries([trunk(3.6, .24), crown(RB, 380, .46)]), tall = mergeGeometries([trunk(12, .3), crown(TB, 340, .44)]);
const mid = (S, h, r, y) => mergeGeometries([trunk(h, r), ...S.map(s => radial(blob(s[3] * 1.06, s[0], s[1], s[2]), y))]);
const palm = (() => { const L = [trunk(8.5, .24)]; for (let i = 0; i < 11; i++) { const g = new THREE.PlaneGeometry(.75, 3.4, 1, 4).translate(0, 1.7, 0), p = g.attributes.position; for (let k = 0; k < p.count; k++) { const t = p.getY(k) / 3.4; p.setXYZ(k, p.getX(k) * (1.1 - t), Math.sin(t * 2.3) * 1 - t * t * 1.5, p.getY(k) * .95); } g.rotateY(i * 2.399).translate(0, 8.4, 0); g.computeVertexNormals(); L.push(tint(g, .7, 1)); } return mergeGeometries(L); })();
const lowG = (h, y, r) => radial(tint(new THREE.IcosahedronGeometry(r, 0).scale(1, h, 1).translate(0, y, 0), .55, 1.05), y, 1);
const rl_ = lowG(.95, 4.8, 3), GEO = [[round, mid(RB, 3.6, .24, 4.6), rl_], [tall, mid(TB, 12, .3, 9.8), lowG(2.2, 9.6, 2.1)], [palm, palm, lowG(.3, 8.6, 2.2)]], KIND = [0, 0, 0, 1, 2];
const treeMat = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, side: THREE.DoubleSide }), 'tree', {
  norm: 'float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;',
  vert: 'varying float vT,vH;', vmain: `vT=color.r<0.?1.:0.;vH=vW.y-(modelMatrix*instanceMatrix[3]).y;`,
  frag: 'varying float vT,vH;' + VELA, color: `if(vT>.5)diffuseColor.rgb=vec3(.17,.12,.085);else{float n=vn(vW.xz*3.1+vW.y*2.3)*.55+vn(vW.zy*7.+vW.x)*.45;diffuseColor.rgb*=.68+.64*n;}emi=uNight*diffuseColor.rgb*(vec3(1.,.7,.4)*.05+vec3(1.,.50,.17)*vela(vW.xz)*exp(-vH*.2)*1.7);`,
});
export class Trees {
  constructor(buf, n) {
    const a = new Int16Array(buf), T = new Map(), blocks = new Map(), S = 1000; this.group = new THREE.Group(); this.blocks = [];
    for (let i = 0; i < n; i++) { const x = a[i * 4] / 4, y = a[i * 4 + 1] / 4, t = a[i * 4 + 2] === 1 && i % 5 > 1 ? 0 : a[i * 4 + 2], k = (x + 7200) / 250 | 0, l = (y + 5400) / 250 | 0, q = t + ',' + k + ',' + l; (T.get(q) || T.set(q, []).get(q)).push([x, y, a[i * 4 + 3] / 100]); }
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color(), base = [0x5a7a30, 0x9a82bd, 0x73883a, 0x5c7348, 0x66803a];
    for (const [q, L] of T) {
      const t = +q[0], G = GEO[KIND[t]], near = new THREE.InstancedMesh(G[0], treeMat, L.length); let mx = 0, my = 0;
      L.forEach(([x, y, s], i) => { mx += x; my += y; M.compose(new THREE.Vector3(x, groundAt(x, y) - .1, -y), Q.setFromAxisAngle(up, rnd() * 6.28), new THREE.Vector3(s, s * (.85 + rnd() * .3), s)); near.setMatrixAt(i, M); c.setHex(base[t]).offsetHSL((rnd() - .5) * .035, 0, (rnd() - .5) * .08); near.setColorAt(i, c); });
      near.computeBoundingSphere(); const x = mx / L.length, z = -my / L.length, bx = Math.floor(x / S), bz = Math.floor(z / S), k = bx + ',' + bz;
      if (!blocks.has(k)) blocks.set(k, { x: (bx + .5) * S, z: (bz + .5) * S, near: new THREE.Group(), far: new THREE.Group(), cells: [], kinds: new Map() });
      const b = blocks.get(k), cell = { m: near, G, x, z }; b.near.add(near); b.cells.push(cell); (b.kinds.get(G) || b.kinds.set(G, []).get(G)).push(near);
    }
    // a distant block is drawn as one mesh per kind of tree instead of one per small cell
    for (const b of blocks.values()) {
      for (const [G, L] of b.kinds) {
        const m = new THREE.InstancedMesh(G[2], treeMat, L.reduce((s, q) => s + q.count, 0)); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(m.count * 3), 3); m.boundingSphere = L[0].boundingSphere.clone(); let o = 0;
        for (const q of L) { m.instanceMatrix.array.set(q.instanceMatrix.array, o * 16); m.instanceColor.array.set(q.instanceColor.array, o * 3); o += q.count; m.boundingSphere.union(q.boundingSphere); } b.far.add(m);
      }
      delete b.kinds; b.near.visible = false; this.group.add(b.near, b.far); this.blocks.push(b);
    }
  }
  lod(p, R, D) { for (const b of this.blocks) {
      const far = Math.hypot(b.x - p.x, b.z - p.z, p.y * .7) - 710 > R * 3; b.far.visible = far && Math.hypot(b.x - p.x, b.z - p.z) - 710 < D; b.near.visible = !far; if (far) continue;
      for (const t of b.cells) { const d = Math.hypot(t.x - p.x, t.z - p.z, p.y * .7), k = d < R ? 0 : d < R * 3 ? 1 : 2; t.m.geometry = t.G[k]; t.m.castShadow = t.m.receiveShadow = k < 2; }
    }
  }
}

// ---------- stone for the Blender models
export function dressModel(root) {
  root.traverse(o => {
    if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; const n = o.material.name, m = o.material;
    if (n === 'cantera' || n === 'trim' || n === 'mamp') m.color.multiply(new THREE.Color(1.12, .97, .9)); if (n === 'piso') { patch(m, 'piso', { color: `vec2 q=vW.xz/vec2(.9,.6);float r=floor(q.y),x=q.x+mod(r,2.)*.5+.3*h21(vec2(r,3.)),fw=max(fwidth(q.x),fwidth(q.y));float j=min(step(.035,fract(x)),step(.05,fract(q.y)));diffuseColor.rgb*=mix(1.,mix(.55,1.,j)*(.72+.56*h21(vec2(floor(x),r))),1.-smoothstep(.08,.5,fw));diffuseColor.rgb*=.8+.4*(vn(vW.xz*.3)*.6+vn(vW.xz*2.3)*.4);`, emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.62,.32)*.22;' }); o.castShadow = false; }
    const stone = ['cantera', 'trim', 'plaster', 'mamp', 'gris', 'gtrim', 'relief', 'talla', 'tallac'].includes(n);
    if (stone) patch(m, 'st-' + n, {
      color: `vec3 n=cross(dFdx(vW),dFdy(vW));n/=max(length(n),1e-12);float u=abs(n.y)>.6?vW.x:dot(vW.xz,vec2(-n.z,n.x)),v=abs(n.y)>.6?vW.z:vW.y,fw=max(fwidth(u),fwidth(v));
        ${n === 'mamp' ? 'u+=.35*vn(vec2(u,v)*1.3);v+=.3*vn(vec2(v,u)*1.1);' : ''}float row=floor(v/.5),k=u/${n === 'mamp' ? '.62' : '1.05'}+mod(row,2.)*.5;float j=min(step(.02,fract(k)),step(.045,fract(v/.5)));
        ${n === 'plaster' || n === 'relief' || n.startsWith('talla') ? '' : `diffuseColor.rgb*=mix(1.,mix(.72,1.,j)*(.86+.28*h21(vec2(floor(k),row))),1.-smoothstep(.06,.3,fw));`}
        float g=vn(vec2(u,v)*.35)*.6+vn(vec2(u,v)*1.9)*.4;diffuseColor.rgb*=.80+.38*g;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.72,.66,.66),smoothstep(.55,.9,vn(vec2(u*.8,v*.12)))*.45);`,
      emis: `totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.62,.30)*(.50+.35*uShow*sin(uTime*2.+vW.y*.1))*mix(1.1,.65,smoothstep(0.,60.,vW.y));`,
    });
    else if (n === 'azul') patch(m, 'azul', { color: `vec3 n=cross(dFdx(vW),dFdy(vW));n/=max(length(n),1e-12);float r=vn(vW.xz*4.)*.3,a=atan(n.z,n.x)*7.64,fw=max(fwidth(vW.y)*1.4,.0);float t=mod(floor(a)+floor(asin(clamp(n.y,-1.,1.))*7.64),2.);t=mix(t,.5,smoothstep(.25,.8,fw));diffuseColor.rgb=mix(diffuseColor.rgb*(1.1+r),vec3(.62,.64,.64),t);`, emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*.5;' });
    else if (n === 'glass') patch(m, 'glass', { emis: 'totalEmissiveRadiance+=uNight*vec3(1.,.55,.18)*1.4;' });
    else if (n === 'jet') { m.transparent = true; m.opacity = .3; m.depthWrite = false; o.castShadow = false; }
    else if (['puerta', 'cal', 'red', 'blanco', 'cream', 'dial'].includes(n)) patch(m, 'pl', { emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.66,.36)*.4;' });
    // coats of the zoo animals, which stand still, so their markings can follow the position in the city
    else if (n === 'jirafa') patch(m, 'jirafa', { color: `vec3 g=vW*2.6,c=floor(g),f=fract(g);float a=9.,b=9.;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){vec3 o=vec3(i,j,k),r=o+vec3(h21(c.xy+o.xy+c.z+o.z),h21(c.yz+o.yz+7.+c.x+o.x),h21(c.zx+o.zx+3.+c.y+o.y))*.8+.1-f;float d=dot(r,r);if(d<a){b=a;a=d;}else if(d<b)b=d;}diffuseColor.rgb=mix(vec3(.78,.62,.40),vec3(.34,.15,.045),smoothstep(.05,.13,sqrt(b)-sqrt(a)));` });
    else if (n === 'cebra') patch(m, 'cebra', { color: `float s=sin((vW.x+vW.z)*38.+vW.y*9.+vn(vW.xz*2.+vW.y*2.)*5.);diffuseColor.rgb*=mix(.05,1.,smoothstep(-.25,.25,s+.15));` });
    else if (n === 'tigre') patch(m, 'tigre', { color: `float s=sin((vW.x+vW.z)*46.+vW.y*6.+vn(vW.xz*4.+vW.y*4.)*6.);diffuseColor.rgb*=mix(.06,1.,smoothstep(-.8,-.45,s));` });
    else if (n === 'lago') { m.envMapIntensity = .55; patch(m, 'lago', { color: 'float w=vn(vW.xz*.05+uTime*.02);diffuseColor.rgb*=.75+.5*w;', rough: 'roughnessFactor=.08+.16*vn(vW.xz*.9+uTime*.25);' }); }
    // university campus: white walls with rain marks, dark windows (some lit at night), navy railings cut out of flat panels
    else if (n === 'encal') patch(m, 'encal', { color: 'float g=vn(vW.xz*.3+vW.y*.2)*.6+vn(vec2((vW.x+vW.z)*1.7,vW.y*.25))*.4;diffuseColor.rgb*=.86+.2*g;', emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.72,.45)*.05;' });
    else if (n === 'vidrio') patch(m, 'vidrio', { emis: 'totalEmissiveRadiance+=uNight*vec3(1.,.66,.32)*step(.62,h21(floor(vW.xz/4.3)+floor(vW.y/3.7)*7.))*.75;' });
    else if (n === 'reja' || n === 'malla') { m.side = THREE.DoubleSide; o.castShadow = false; patch(m, n, { color: n === 'reja' ? 'float u=fract((abs(dFdx(vW.x))+abs(dFdy(vW.x))>abs(dFdx(vW.z))+abs(dFdy(vW.z))?vW.x:vW.z)*5.5),fw=length(vViewPosition);if(u>.3&&fw<70.||fw>=70.&&fract(dot(floor(gl_FragCoord.xy),vec2(.5,.25)))>.3)discard;' : 'vec2 u=fract(vec2(vW.x+vW.z,vW.y)*6.);float fw=length(vViewPosition);if(min(u.x,u.y)>.14&&fw<40.||fw>=40.&&fract(dot(floor(gl_FragCoord.xy),vec2(.5,.25)))>.2)discard;' }); }
    // cemetery: marigolds, cut paper with its pattern of holes, wall of burial niches with flowers in some of them
    else if (n === 'cempa' || n === 'cempb' || n === 'tercio') patch(m, n, { frag: FLOR, color: 'diffuseColor.rgb*=flor(vW*8.5,length(vViewPosition));', emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.55,.25)*.34;' });
    else if (n.startsWith('papel')) { m.side = THREE.DoubleSide; patch(m, 'papel', { color: 'float a=(abs(dFdx(vW.x))+abs(dFdy(vW.x))>abs(dFdx(vW.z))+abs(dFdy(vW.z))?vW.x:vW.z)*8.,b=vW.y*8.;vec2 f=fract(vec2(a,b))-.5;if(length(vViewPosition)<45.&&dot(f,f)<.055+.05*h21(floor(vec2(a,b))))discard;', emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.66,.4)*.22;' }); }
    else if (n === 'nicho') patch(m, 'nicho', { color: 'float a=abs(dFdx(vW.x))+abs(dFdy(vW.x))>abs(dFdx(vW.z))+abs(dFdy(vW.z))?vW.x:vW.z;vec2 g=vec2(a/.86,vW.y/.75),c=floor(g),f=fract(g);float fw=max(fwidth(g.x),fwidth(g.y)),e=step(.07,f.x)*step(.08,f.y),k=1.-smoothstep(.15,.6,fw),r=h21(c);diffuseColor.rgb*=mix(.86,mix(.42,.8+.35*h21(c+7.),e),k);if(r>.45&&f.y<.46&&f.y>.08&&abs(f.x-.5)<.3*vn(f*9.+c)+.1)diffuseColor.rgb=mix(diffuseColor.rgb,r>.8?vec3(.55,.03,.10):vec3(.9,.34,.02),k);', emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.6,.3)*.16;' });
    else if (n === 'llama') { patch(m, 'llama', { emis: 'totalEmissiveRadiance+=vec3(1.,.5,.14)*(.5+uNight*3.);' }); o.castShadow = false; }
    else if (n === 'agua') patch(m, 'agua', { rough: 'roughnessFactor=.08+.2*vn(vW.xz*2.+uTime*.6);' });
    else if (n === 'hueso' || n === 'rosam' || n === 'morado') patch(m, 'pl', { emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.66,.36)*.4;' });
    else if (n === 'letra' || n === 'lona') patch(m, 'pl', { emis: 'totalEmissiveRadiance+=uNight*diffuseColor.rgb*vec3(1.,.66,.36)*.4;' });
    else if (n === 'gold') { m.emissive.setHex(0x6a4416); m.emissiveIntensity = .5; }
    if (n === 'iron') o.receiveShadow = false; m.needsUpdate = true;
  });
  return root;
}
