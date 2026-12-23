// The municipal cemetery on the Day of the Dead: thousands of graves drawn as instances, flowers, families and candles that light what is around them.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { U, groundAt, patch, VELA, FLOR } from './city.js';

const paint = (g, x, y, z, c) => { g = (g.index ? g.toNonIndexed() : g).translate(x, y, z); g.deleteAttribute('uv'); const a = new Float32Array(g.attributes.position.count * 3), k = new THREE.Color(c); for (let i = 0; i < a.length; i += 3) k.toArray(a, i); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const box = (w, h, d, x, y, z, c = 0xffffff) => paint(new THREE.BoxGeometry(w, h, d), x, y + h / 2, z, c), cyl = (a, b, h, n, x, y, z, c = 0xffffff, open = false) => paint(new THREE.CylinderGeometry(a, b, h, n, 1, open), x, y + h / 2, z, c), blob = (r, x, y, z, c, s = 1) => paint(new THREE.IcosahedronGeometry(r, 0).scale(1, s, 1), x, y, z, c);
const cross = (h, x, y, z, c, t = .11) => [box(t, h, t, x, y, z, c), box(h * .56, t, t, x, y + h * .62, z, c)];
const roof = (w, h, d, x, y, z, c) => { const a = w / 2, b = d / 2, v = [[-a, 0, b], [a, 0, b], [0, h, b], [-a, 0, -b], [a, 0, -b], [0, h, -b]], f = [0, 1, 2, 4, 3, 5, 1, 4, 5, 1, 5, 2, 3, 0, 2, 3, 2, 5], g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(f.flatMap(i => v[i]), 3)); g.computeVertexNormals(); return paint(g, x, y, z, c); };
const DK = 0x26221f, GR = 0x9a958c, OR = 0xff7a08, YE = 0xffb014, RD = 0x8c0f2c, WX = 0xf6ecd4;
// the head of a grave points to -z, the visitor stands at +z
const top = new THREE.CylinderGeometry(.4, .4, .14, 12, 1, false, -Math.PI / 2, Math.PI).rotateX(-Math.PI / 2);
const TOMB = [
  [box(1, .22, 2.1, 0, 0, 0), box(.8, .72, .14, 0, .2, -.93), paint(top.clone(), 0, .92, -.93, 0xffffff), box(.5, .34, .02, 0, .45, -.85, GR)],
  [box(1, .22, 2.1, 0, 0, 0), box(.55, .3, .4, 0, .2, -.8), ...cross(1.15, 0, .5, -.8, 0xffffff)],
  [box(1.1, .3, 2.2, 0, 0, 0), box(.92, .28, 1.95, 0, .3, 0), box(1, .06, 2.05, 0, .58, 0, 0xe4e0d8), box(.8, .5, .3, 0, .6, -.82), ...cross(.85, 0, 1.1, -.82, GR, .09), cyl(.12, .08, .28, 6, .36, .64, .75, GR), cyl(.12, .08, .28, 6, -.36, .64, .75, GR)],
  [box(1.1, .2, 2.1, 0, 0, 0), box(1.05, .4, .5, 0, .2, -.75), box(.8, 1.35, .28, 0, .6, -.75), box(.98, .12, .4, 0, 1.95, -.75), box(.5, .8, .02, 0, .9, -.6, DK), ...cross(.5, 0, 2.07, -.75, 0xffffff, .08)],
  [box(1.5, .2, 2.1, 0, 0, 0, GR), box(1.3, 1.65, 1.7, 0, .2, -.1), roof(1.6, .55, 2, 0, 1.85, -.1, 0xb8aca0), box(.7, 1.2, .03, 0, .3, .75, DK), ...cross(.5, 0, 2.38, .6, 0xffffff, .07)],
  [box(2.7, .25, 3.2, 0, 0, 0, GR), box(2.3, 2.55, 2.4, 0, .25, -.3), box(2.6, .2, 3, 0, 2.8, -.05), roof(2.6, .8, 3, 0, 3, -.05, 0xd8d2c8), cyl(.12, .14, 2.55, 7, 1.05, .25, 1.25), cyl(.12, .14, 2.55, 7, -1.05, .25, 1.25), box(1, 1.9, .03, 0, .3, .91, DK), box(.4, .6, .03, .75, 1.1, .91, DK), box(.4, .6, .03, -.75, 1.1, .91, DK), ...cross(.8, 0, 3.75, 1.2, 0xffffff, .1)],
  [paint(new THREE.SphereGeometry(1, 8, 4, 0, 6.3, 0, 1.57).scale(.5, .3, 1.05), 0, 0, 0, 0x8a6a4c), ...cross(.95, 0, 0, -1, 0xd8d4cc, .07)],
  [box(1.4, .25, 1.4, 0, 0, 0), box(.95, .9, .95, 0, .25, 0), box(1.1, .12, 1.1, 0, 1.15, 0), paint(new THREE.CylinderGeometry(.24, .42, 1.9, 4, 1).rotateY(Math.PI / 4), 0, 2.2, 0, 0xffffff), paint(new THREE.ConeGeometry(.24, .28, 4).rotateY(Math.PI / 4), 0, 3.29, 0, 0xffffff), box(.5, .5, .02, 0, .4, .48, GR)],
  [box(1.5, .2, 2, 0, 0, 0), box(.95, 1, .9, 0, .2, -.3), box(1.1, .12, 1.05, 0, 1.2, -.3), cyl(.13, .3, 1, 8, 0, 1.32, -.3), cyl(.2, .14, .28, 8, 0, 2.2, -.3), paint(new THREE.SphereGeometry(.13, 7, 5), 0, 2.62, -.26, 0xffffff), paint(new THREE.CylinderGeometry(.05, .3, 1.05, 3, 1).scale(1, 1, .22).rotateZ(.42).rotateY(.35), .3, 2.28, -.46, 0xffffff), paint(new THREE.CylinderGeometry(.05, .3, 1.05, 3, 1).scale(1, 1, .22).rotateZ(-.42).rotateY(-.35), -.3, 2.28, -.46, 0xffffff), box(.14, .14, .4, 0, 2.05, -.1), box(.5, .5, .02, 0, .5, .16, GR)],
].map(L => mergeGeometries(L));
const LOW = [mergeGeometries([box(1, .24, 2.1, 0, 0, 0), box(.7, .95, .16, 0, .2, -.88)]), mergeGeometries([box(1.35, 1.75, 1.8, 0, 0, -.1), roof(1.55, .5, 1.95, 0, 1.75, -.1, 0xc8beb2)]), mergeGeometries([box(2.4, 2.9, 2.7, 0, 0, -.1), roof(2.6, .85, 2.9, 0, 2.9, -.1, 0xd8d2c8)]), mergeGeometries([box(.95, 1.25, .95, 0, 0, -.1), box(.4, 1.6, .4, 0, 1.25, -.1)])], LK = [0, 0, 0, 0, 1, 2, 0, 3, 3];
// flowers: 1 carpet and bunches, 2 the same under an arch, 3 cross of petals. Each has its candles: x, height, z
const pot = (x, y, z, c, r = .21) => [cyl(.1, .07, .2, 6, x, y, z, 0x6e4a34, true), blob(r, x, y + .32, z, c, .85), blob(r * .7, x + .13, y + .42, z + .06, c === RD ? OR : YE)], candle = ([x, y, z, h]) => cyl(.035, .035, h, 5, x, y, z, WX, true);
const CN = [[], [[.38, 0, .62, .2], [-.38, 0, .6, .26], [.4, 0, -.1, .17], [-.4, 0, -.2, .22], [0, .05, .95, .28]], [[.4, 0, .75, .24], [-.4, 0, .72, .2], [.42, 0, .1, .2], [-.42, 0, .05, .26], [.15, .05, .98, .2], [-.18, .05, .97, .27]], [[.38, 0, .85, .24], [-.38, 0, .85, .2], [.38, 0, -.3, .22], [-.38, 0, -.3, .26]]];
const DECO = [null,
  mergeGeometries([box(.86, .06, 1.35, 0, 0, .12, OR), box(.5, .09, .9, 0, 0, .15, YE), ...pot(.3, 0, -.5, OR), ...pot(-.3, 0, -.5, RD), ...CN[1].map(candle)]),
  mergeGeometries([box(.9, .06, 1.6, 0, 0, .1, OR), ...pot(.33, 0, .4, RD, .18), ...pot(-.33, 0, .38, YE, .18), paint(new THREE.TorusGeometry(.62, .13, 5, 12, Math.PI), 0, .95, -.6, OR), cyl(.13, .15, .98, 5, .62, 0, -.6, OR, true), cyl(.13, .15, .98, 5, -.62, 0, -.6, OR, true), blob(.2, 0, 1.6, -.56, RD), blob(.16, .45, 1.38, -.54, YE), blob(.16, -.45, 1.38, -.54, YE), ...CN[2].map(candle)]),
  mergeGeometries([box(.26, .08, 1.7, 0, 0, .1, OR), box(.82, .08, .26, 0, .01, -.2, OR), box(.96, .03, 1.9, 0, 0, .05, 0xb8480c), ...pot(0, 0, .85, RD, .2), ...CN[3].map(candle)])];
const TOP = [.22, .22, .64, .2, 0, 0, .2, 0, 0], FRONT = [0, 0, 0, 0, 1.75, 2.15, 0, 1.45, 1.65];
const CIRIO = mergeGeometries([cyl(.055, .05, .3, 6, 0, 0, 0, WX, true), cyl(.16, .2, .05, 7, 0, 0, 0, OR)]);
const MUJER = mergeGeometries([cyl(.15, .33, .95, 9, 0, 0, 0), cyl(.13, .17, .5, 8, 0, .93, 0, 0xe8e0d0), paint(new THREE.SphereGeometry(.11, 8, 6), .02, 1.56, 0, 0x8a5a40), paint(new THREE.SphereGeometry(.135, 8, 6, 0, 6.3, 0, 1.8), -.02, 1.58, 0, 0x17100d), cyl(.15, .27, .42, 8, -.02, 1.06, 0, 0x2a2440, true)]);
const HINCADO = mergeGeometries([paint(new THREE.SphereGeometry(.3, 8, 5).scale(1.25, .75, .95), -.05, .22, 0, 0xffffff), cyl(.14, .2, .5, 8, .02, .35, 0), paint(new THREE.SphereGeometry(.115, 8, 6), .1, .98, 0, 0x8a5a40), paint(new THREE.SphereGeometry(.135, 8, 6, 0, 6.3, 0, 1.8), .06, 1.0, 0, 0x17100d)]);
const STONE = [0xf2f0ea, 0xb4b0a8, 0xe2d4ba, 0xcfccc6, 0x8fb2cc, 0xdca8a4, 0xb86a50, 0xe9e6e0], CLOTH = [0x8c2f3a, 0xe8e2d4, 0x31486b, 0x2d2f36, 0xc98a34, 0x4c7550, 0xa85068, 0x6a5a8c];
const lit = (k, h) => `emi=uNight*diffuseColor.rgb*vec3(1.,.50,.17)*vela(vW.xz)*exp(-max(vH,0.)*${h})*${k};`, HV = { vert: 'varying float vH;', vmain: 'vH=vW.y-(modelMatrix*instanceMatrix[3]).y;' };
const stoneM = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92 }), 'tumba', { ...HV, frag: 'varying float vH;' + VELA, color: 'float g=vn(vW.xz*2.3+vW.y)*.5+vn(vec2((vW.x+vW.z)*5.,vW.y*1.3))*.5;diffuseColor.rgb*=.66+.46*g;' + lit('2.1', '.55') });
const flowM = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }), 'flor', { ...HV, frag: 'varying float vH;' + VELA + FLOR, color: 'if(diffuseColor.r>2.2*diffuseColor.b)diffuseColor.rgb*=flor(vW*11.,length(vViewPosition));' + lit('2.6', '.5') });
const folkM = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9 }), 'gente', { ...HV, frag: 'varying float vH;' + VELA, color: lit('2.2', '.45') });

export class Panteon {
  constructor(buf, [ax, ay, th], man) {
    const a = new Int16Array(buf), n = a.length / 6, C = Math.cos(th), Sn = Math.sin(th), S = 70, cells = new Map(); this.group = new THREE.Group(); this.cells = []; this.H = new Map(); this.fr = [ax, ay, C, Sn];
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color(), F = [], put = (cell, k, m, col) => { const L = cell.k.get(k) || cell.k.set(k, []).get(k); L.push([m.clone(), col]); };
    for (let i = 0; i < n; i++) {
      const u = a[i * 6] / 100, v = a[i * 6 + 1] / 100, r = a[i * 6 + 2] / 1e4, t = a[i * 6 + 3], q = a[i * 6 + 4], s = a[i * 6 + 5] / 1000, x = ax + u * C - v * Sn, y = ay + u * Sn + v * C, z = groundAt(x, y), e = Math.floor(x / S) + ',' + Math.floor(-y / S);
      const cell = cells.get(e) || cells.set(e, { k: new Map(), x: (Math.floor(x / S) + .5) * S, z: (Math.floor(-y / S) + .5) * S }).get(e); Q.setFromAxisAngle(up, r + th);
      M.compose(new THREE.Vector3(x, z - .04, -y), Q, new THREE.Vector3(s, s, s));
      if (t < 9) {
        put(cell, 't' + t, M, STONE[q & 15]); if (t !== 6) { const k = (u >> 2) + ',' + (v >> 2); (this.H.get(k) || this.H.set(k, []).get(k)).push([u, v, Math.cos(r), Math.sin(r), t === 5 ? 1.35 : t === 4 ? .75 : t > 6 ? .7 : .5, t === 5 ? 1.6 : 1.05]); }
        const d = q >> 4; if (d) { const o = new THREE.Vector3(0, TOP[t], FRONT[t]).applyMatrix4(M); M.setPosition(o); put(cell, 'd' + d, M, 0xffffff); for (const [p, h, w, l] of CN[d]) F.push(new THREE.Vector3(p, h + l + .05, w).applyMatrix4(M)); }
      } else if (t === 9) { put(cell, 'v', M, 0xffffff); F.push(new THREE.Vector3(x, z + .34 * s, -y)); }
      else put(cell, t === 11 ? 'h' : i % 2 ? 'm' : 'w', M, CLOTH[q & 7]);
    }
    const G = { v: [CIRIO, flowM], h: [HINCADO, folkM], m: [man, folkM], w: [MUJER, folkM] }; TOMB.forEach((g, i) => G['t' + i] = [g, stoneM]); DECO.forEach((g, i) => { if (g) G['d' + i] = [g, flowM]; });
    const carpet = box(.86, .1, 1.5, 0, 0, .1, OR), inst = (g, m, L, sh) => { const o = new THREE.InstancedMesh(g, m, L.length); L.forEach(([k, col], i) => { o.setMatrixAt(i, k); o.setColorAt(i, c.setHex(col)); }); o.computeBoundingSphere(); o.castShadow = sh; o.receiveShadow = true; return o; };
    for (const e of cells.values()) {
      const near = new THREE.Group(), mid = new THREE.Group(), low = [[], [], [], []], fl = [];
      for (const [k, L] of e.k) { near.add(inst(...G[k], L, true)); if (k[0] === 't') low[LK[+k[1]]].push(...L); if (k[0] === 'd') fl.push(...L); }
      low.forEach((L, i) => { if (L.length) mid.add(inst(LOW[i], stoneM, L, false)); }); if (fl.length) mid.add(inst(carpet, flowM, fl, false)); near.visible = mid.visible = false; this.group.add(near, mid); this.cells.push({ near, mid, x: e.x, z: e.z });
    }
    this.flames(F); this.count = n;
  }
  // candle flames as points, and a map of how much light they throw on the ground around them
  flames(F) {
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of F) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); } x0 -= 8; z0 -= 8; x1 += 8; z1 += 8;
    const w = Math.ceil(x1 - x0), h = Math.ceil(z1 - z0), L = new Float32Array(w * h); for (const p of F) { const X = p.x - x0, Z = p.z - z0, i0 = X | 0, j0 = Z | 0; for (let j = j0 - 6; j < j0 + 8; j++) for (let i = i0 - 6; i < i0 + 8; i++) if (i >= 0 && j >= 0 && i < w && j < h) { const d = (i + .5 - X) ** 2 + (j + .5 - Z) ** 2; L[j * w + i] += Math.exp(-d / 2.2) * .5 + Math.exp(-d / 14) * .15; } }
    const D = new Uint8Array(w * h); for (let i = 0; i < D.length; i++) D[i] = 255 * (1 - Math.exp(-L[i] * .55)); const t = new THREE.DataTexture(D, w, h, THREE.RedFormat); t.unpackAlignment = 1; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.vela.value = t; U.vbox.value.set(x0, z0, x0 + w, z0 + h);
    const g = new THREE.BufferGeometry(), P = new Float32Array(F.length * 3), R = new Float32Array(F.length); F.forEach((p, i) => { p.toArray(P, i * 3); R[i] = (i * .61803) % 1; }); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('ph', new THREE.BufferAttribute(R, 1)); g.computeBoundingSphere();
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, uniforms: { uNight: U.night, uTime: U.time, hh: { value: 500 }, far: { value: 1500 } },
      vertexShader: 'attribute float ph;uniform float uTime,hh,far;varying float a,s;void main(){vec4 p=modelViewMatrix*vec4(position,1.);p.z+=.12;float d=-p.z,f=.82+.12*sin(uTime*(7.+ph*6.)+ph*60.)+.06*sin(uTime*23.+ph*90.);gl_Position=projectionMatrix*p;s=hh*.36*f/d;gl_PointSize=clamp(s,1.6,110.);a=f*min(1.,.35+s*.35)*(1.-smoothstep(far*.3,far,d));}',
      fragmentShader: 'uniform float uNight;varying float a,s;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;float n=smoothstep(.12,.6,uNight);q.x*=1.9;q.y=q.y*.95+.08;float c=exp(-dot(q,q)*34.),k=mix(1.,.16*pow(1.-r,2.),smoothstep(3.,12.,s));gl_FragColor=vec4((vec3(1.,.42,.10)*k+vec3(1.9,1.25,.55)*c*smoothstep(3.,12.,s))*a*n*1.35,1.);}' });
    this.fire = new THREE.Points(g, m); this.group.add(this.fire); this.nf = F.length;
  }
  lod(p, haze, q, h) {
    this.fire.visible = U.night.value > .12 && Math.hypot(p.x - this.fr[0], p.z + this.fr[1]) < haze + 350; this.fire.material.uniforms.hh.value = h; this.fire.material.uniforms.far.value = haze;
    for (const e of this.cells) { const d = Math.hypot(p.x - e.x, p.y * .8, p.z - e.z) - 50; e.near.visible = d < 85 * q; e.mid.visible = !e.near.visible && d < Math.min(haze, 900 * q); }
  }
  hit(x, y) {
    const [ax, ay, C, S] = this.fr, dx = x - ax, dy = y - ay, u = dx * C + dy * S, v = -dx * S + dy * C; if (Math.abs(u) > 290 || Math.abs(v) > 270) return false;
    for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const [a, b, c, s, w, l] of this.H.get(((u >> 2) + i) + ',' + ((v >> 2) + j)) || []) { const X = (u - a) * c + (v - b) * s, Y = -(u - a) * s + (v - b) * c; if (Math.abs(X) < w + .1 && Math.abs(Y) < l + .1) return true; }
    return false;
  }
}
