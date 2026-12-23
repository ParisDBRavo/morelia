import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MapControls } from 'three/addons/controls/MapControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { U, groundAt, buildTerrain, Buildings, Roads, Trees, dressModel } from './city.js';
import { Panteon } from './panteon.js';

const $ = id => document.getElementById(id), V = (x, y, z) => new THREE.Vector3(x, y, z);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, coarse = matchMedia('(pointer: coarse)').matches;

// Places: city metres from the cathedral (x east, y north). cam = where to look from, look = where to look at.
const PLACES = [
  { id: 'catedral', n: 'Catedral', x: 0, y: 0, top: 70, cam: [105, 62, 205], look: [0, 24, 0], t: 'Cantera rosa, 1660 a 1744. Sus torres llegan a 66.8 m con la cruz.' },
  { id: 'portada', n: 'Portada de la Catedral', x: 0, y: 34, top: 0, cam: [5, 11, 70], look: [0, 12.5, 34], t: 'La Transfiguración al centro, con las adoraciones de los pastores y de los reyes a los lados.' },
  { id: 'acueducto', n: 'Acueducto', x: 1290, y: -178, top: 12, cam: [1240, 52, -30], look: [1300, 3, -190], t: '253 arcos en unos 1.8 km. Aquí está cada uno, sobre su trazo real.' },
  { id: 'tarascas', n: 'Las Tarascas', x: 1034, y: 60.5, top: 9, cam: [1021, 6, 82], look: [1034, 3.5, 60], t: 'Tres mujeres purépechas sostienen una batea con frutos de Michoacán.' },
  { id: 'plaza', n: 'Plaza de Armas', x: -144, y: 5, top: 12, cam: [-196, 34, -78], look: [-120, 6, 12], t: 'El kiosco, los laureles y los portales, junto a la catedral.' },
  { id: 'gobierno', n: 'Palacio de Gobierno', x: 24, y: 90, top: 20, cam: [-14, 13, 40], look: [22, 6, 82], t: 'Antiguo Seminario Tridentino, frente a la catedral, con sus remates y torrecillas.' },
  { id: 'clavijero', n: 'Palacio Clavijero', x: -300, y: 150, top: 32, cam: [-262, 40, 172], look: [-300, 4, 144], t: 'El colegio de los jesuitas y, junto a él, el templo de la Compañía, hoy biblioteca.' },
  { id: 'rosas', n: 'Las Rosas', x: -283, y: 285, top: 28, cam: [-205, 40, 205], look: [-287, 6, 272], t: 'El templo de Santa Rosa y el jardín frente al conservatorio.' },
  { id: 'sanjose', n: 'San José', x: 385, y: 340, top: 42, cam: [285, 42, 400], look: [385, 14, 338], t: 'Templo de dos torres, sobre una de las partes altas del centro.' },
  { id: 'sanfrancisco', n: 'San Francisco', x: 385, y: -65, top: 40, cam: [272, 17, -92], look: [350, 5, -61], t: 'El templo franciscano y su convento, hoy Casa de las Artesanías, frente a la Plaza Valladolid y su fuente.' },
  { id: 'monjas', n: 'Las Monjas', x: 420, y: 72, top: 40, cam: [474, 20, 26], look: [412, 11, 70], t: 'Dos portadas gemelas sobre la avenida Madero, junto al Palacio Federal.' },
  { id: 'guadalupe', n: 'Santuario de Guadalupe', x: 1552, y: -159, top: 38, cam: [1445, 40, -95], look: [1545, 11, -160], t: 'Remata la Calzada de San Diego, al final del acueducto.' },
  { id: 'bosque', n: 'Bosque Cuauhtémoc', x: 1240, y: -430, top: 20, cam: [1010, 95, -640], look: [1270, 0, -400], t: 'El parque arbolado junto al acueducto.' },
  { id: 'zoologico', n: 'Zoológico de Morelia', x: -170, y: -1840, top: 26, cam: [-395, 95, -2215], look: [-190, 0, -2030], t: 'Parque Benito Juárez, abierto en 1970: el lago con su tren, el bosque y los recintos de los animales.' },
  { id: 'cu', n: 'Ciudad Universitaria', x: -1150, y: -1480, top: 24, cam: [-985, 62, -1215], look: [-1120, -14, -1420], t: 'Campus principal de la Universidad Michoacana (UMSNH): facultades de muros blancos y techos rojos, arcos y andadores entre árboles.' },
  { id: 'estadiocu', n: 'Estadio Universitario', x: -2098, y: -1503, top: 32, cam: [-1890, 75, -1690], look: [-2075, -12, -1490], t: 'La pista y las gradas de la Universidad Michoacana. Al noreste quedan la nueva Rectoría y el centro cultural CIAC.' },
  { id: 'panteon', n: 'Panteón Municipal', x: -1744, y: -905, top: 26, cam: [-1800, 62, -1235], look: [-1757, -14, -1000], t: 'El cementerio civil de 1895, frente a Ciudad Universitaria, vestido para el Día de Muertos con cempasúchil, papel picado y ofrendas.' },
  { id: 'noche', n: 'Noche de Muertos', x: -1760, y: -1020, top: 0, h: 20.6, cam: [-1762.5, 7, -1040], look: [-1752, 1, -958], t: 'Velas y flores guían a las ánimas. Las familias acompañan a sus difuntos entre las tumbas. Pulsa Caminar para recorrerlo.' },
  { id: 'planetario', n: 'Planetario', x: 945, y: -1932, top: 26, cam: [830, 55, -1810], look: [945, 6, -1932], t: 'El domo blanco del centro de convenciones, al sur.' },
  { id: 'estadio', n: 'Estadio Morelos', x: -4325, y: 1826, top: 45, cam: [-4080, 120, 1590], look: [-4325, 5, 1826], t: 'La casa del fútbol, al poniente de la ciudad.' },
];
const MODELS = [['catedral', 0, 0], ['acueducto', 0, 0, 0, true], ['tarascas', 1034, 60.5], ['villalongin', 1002, 103], ['kiosco', -142.5, 12], ['plazasf', 320, -68], ['sanagustin', -107.5, -167], ['sanjose', 384, 340], ['compania', -328, 108.5],
  ['sanfrancisco', 387.5, -59], ['monjas', 410.8, 67], ['guadalupe', 1552, -159], ['santarosa', -283.7, 279.4], ['estadio_vc', 2541, -225, 54.6], ['estadio_morelos', -4325, 1826, 79], ['planetario', 945, -1932], ['zoo', -160, -1830], ['campus', -1200, -1520], ['deportivo', -1850, -1420], ['panteon', -1744, -891.3, -7.3],
  ['gobierno', 24.3, 77.9], ['virrey', -218, 64.6], ['museo', -215.8, -48.8], ['justicia', -177.3, -47.5], ['nicolas', -262, 82], ['federal', 480, 67], ['artesanias', 361.9, -83.5], ['clavijero', -290.6, 157]];

// ---------- renderer
const canvas = $('c'), R = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
let q = coarse ? .75 : 1; const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1, 1, 42000);
R.shadowMap.enabled = true; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping;
const soft = (() => { const g = R.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); return /swiftshader|basic render|llvmpipe|software/i.test(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER)); })();
const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .22, .6, .92); comp.addPass(new RenderPass(scene, cam)); comp.addPass(bloom); comp.addPass(new OutputPass());
function size() { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio, 1.5) * q; R.setPixelRatio(d); R.setSize(w, h, false); comp.setPixelRatio(d); comp.setSize(w, h); cam.aspect = w / h; cam.fov = w < h ? 64 : 50; cam.updateProjectionMatrix(); }
addEventListener('resize', size);

// ---------- sky and light
const sky = new THREE.Mesh(new THREE.SphereGeometry(30000, 48, 24), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunC: { value: new THREE.Color() }, sun: { value: V(0, 1, 0) }, night: U.night, t: U.time },
  vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform vec3 top,hor,sunC,sun;uniform float night,t;
  float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
  void main(){vec3 v=normalize(d);float y=max(v.y,0.),s=max(dot(v,sun),0.);vec3 c=mix(hor,top,pow(y,.48));
    c+=sunC*(pow(s,6.)*.16+pow(s,60.)*.35)*(1.-night);c+=sunC*smoothstep(.99955,.9998,s)*14.*(1.-night);
    if(v.y>.015){vec2 p=v.xz/(v.y+.12)*1.15+t*.0025;float f=smoothstep(.50,.82,fb(p*vec2(1.,1.7)))*smoothstep(.015,.2,v.y);vec3 cl=mix(hor*.75+vec3(.12),hor*.9+sunC*.75,.35+.65*pow(s,2.)+.2*fb(p*3.));c=mix(c,mix(cl,hor*.8,night),f*mix(.78,.4,night));
      vec2 g=v.xz/(1.+v.y)*420.;float st=step(.9955,h(floor(g)))*smoothstep(.3,0.,length(fract(g)-.5));c+=st*night*(1.-f)*smoothstep(.03,.3,v.y)*1.1;}
    gl_FragColor=vec4(clamp(c,0.,60.),1.);}`,
})); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
const sun = new THREE.DirectionalLight(0xffffff, 3), hemi = new THREE.HemisphereLight(0xffffff, 0x806858, 1); sun.castShadow = true; sun.shadow.mapSize.set(coarse ? 2048 : 4096, coarse ? 2048 : 4096); sun.shadow.normalBias = .6; sun.shadow.bias = -.0002; scene.add(sun, sun.target, hemi);
scene.fog = new THREE.Fog(0xffffff, 800, 3000);
const pm = new THREE.PMREMGenerator(R), envS = new THREE.Scene(), gnd = new THREE.Mesh(new THREE.CircleGeometry(25000, 48).rotateX(-Math.PI / 2).translate(0, -200, 0), new THREE.MeshBasicMaterial({ fog: false, toneMapped: false })); envS.add(gnd); let envT = null, hour = 17.7, envHour = -9; const sunDir = V(0, 1, 0);
const KEY = [ // sun height (deg), zenith, horizon, sun colour, sun power, ambient, night, exposure
  [-14, 0x0a1130, 0x2a2f52, 0x9fb4ea, .55, .85, 1, 1.0], [-5, 0x1a2c5e, 0x8e6c80, 0xb49ab4, .4, .85, .85, 1.0], [0, 0x3a5a9c, 0xf29a62, 0xff9550, 1.3, 1.05, .38, 1.0], [7, 0x4a7cc4, 0xf5c79a, 0xffbe84, 3.4, 1.15, .04, .95], [22, 0x3a76c8, 0xc6d8e4, 0xffe2be, 4.1, 1.2, 0, .86], [90, 0x2a68c0, 0xb4d0e6, 0xfff4e2, 4.3, 1.2, 0, .80]];
const ca = new THREE.Color(), cb = new THREE.Color();
function setHour(h) {
  hour = h; const D = Math.PI / 180, H = (h - 12.75) * 15 * D, la = 19.7 * D, de = 23 * D, el = Math.asin(Math.sin(la) * Math.sin(de) + Math.cos(la) * Math.cos(de) * Math.cos(H)), az = Math.atan2(-Math.cos(de) * Math.sin(H), Math.sin(de) * Math.cos(la) - Math.cos(de) * Math.cos(H) * Math.sin(la));
  const e = el / D; let i = 0; while (i < KEY.length - 2 && e > KEY[i + 1][0]) i++; const a = KEY[i], b = KEY[i + 1], k = Math.min(1, Math.max(0, (e - a[0]) / (b[0] - a[0]))), mix = j => a[j] + (b[j] - a[j]) * k, col = j => ca.setHex(a[j]).lerp(cb.setHex(b[j]), k);
  const u = sky.material.uniforms; u.top.value.copy(col(1)); u.hor.value.copy(col(2)); u.sunC.value.copy(col(3)); u.sun.value.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
  sunDir.copy(u.sun.value); if (e < 1) { if (e < -4) sunDir.set(-.45, .75, -.5); else sunDir.y = Math.max(sunDir.y, .05); sunDir.normalize(); }
  sun.color.copy(u.sunC.value); sun.intensity = mix(4); hemi.intensity = mix(5) * .75; hemi.color.copy(u.top.value).lerp(u.hor.value, .6); { const l = hemi.color.r * .3 + hemi.color.g * .59 + hemi.color.b * .11; hemi.color.lerp(ca.setRGB(l * 1.12, l, l * .86), .6); const g = u.hor.value, m = g.r * .3 + g.g * .59 + g.b * .11; gnd.material.color.setRGB(m * .78, m * .6, m * .48); } hemi.groundColor.setHex(0x8a6a58).multiplyScalar(.75); U.night.value = mix(6); R.toneMappingExposure = mix(7);
  scene.fog.color.copy(u.hor.value).lerp(u.top.value, .06); bloom.strength = .16 + U.night.value * .38; bloom.threshold = .95 - U.night.value * .3;
  if (Math.abs(h - envHour) > .24) { envHour = h; envS.add(sky); const o = envT; envT = pm.fromScene(envS, 0, 1, 40000); scene.add(sky); scene.environment = envT.texture; scene.environmentIntensity = .38; o?.dispose(); }
  const m = Math.round(h * 60); $('hl').textContent = String(m / 60 | 0).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); $('hour').value = h; $('hour').setAttribute('aria-valuetext', $('hl').textContent);
}

// ---------- loading
// Binary files travel as base64 text in pack/*.json, because the host serves .bin and .glb only to signed-in viewers.
const FILES = ['pack/terrain.json', 'pack/buildings.json', 'pack/roads.json', 'pack/trees.json', 'data/city.json', 'data/ground.jpg', 'data/centro.jpg', 'data/zoo.jpg', 'data/campus.jpg', 'data/panteon.jpg'], TOTAL = 22863103;
const unpack = buf => { const L = JSON.parse(new TextDecoder().decode(buf)).map(b => Uint8Array.from(atob(b), c => c.charCodeAt(0))); return new Response(new Blob(L).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); }; let got = 0; const say = t => $('msg').textContent = t;
async function grab(f) { const r = await fetch(f); if (!r.ok) throw Error(f + ' ' + r.status); const rd = r.body.getReader(), L = []; let n = 0; for (; ;) { const { done, value } = await rd.read(); if (done) break; L.push(value); n += value.length; got += value.length; const b = $('bar'); if (b) b.style.width = Math.min(70, got / TOTAL * 70) + '%'; } const o = new Uint8Array(n); let k = 0; for (const a of L) { o.set(a, k); k += a.length; } return f.startsWith('pack/') ? unpack(o.buffer) : o.buffer; }
const tex = async b => { const t = new THREE.Texture(await createImageBitmap(new Blob([b], { type: 'image/jpeg' }), { imageOrientation: 'flipY' })); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; return t; };
const rest = () => new Promise(r => setTimeout(r)); let B, W, T, traffic, walkers, tumbas;

// ---------- cars and people
const boxG = (w, h, d, x, y, z, c) => { const g = new THREE.BoxGeometry(w, h, d).translate(x, y, z).toNonIndexed(), a = new Float32Array(g.attributes.position.count * 3); const k = new THREE.Color(c); for (let i = 0; i < a.length; i += 3) k.toArray(a, i); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
const wheels = (l, w) => [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => boxG(.62, .62, .22, a * l, .32, b * w, 0x0c0c0c));
const CAR = mergeGeometries([boxG(4.2, .62, 1.75, 0, .68, 0, 0xffffff), boxG(2.2, .55, 1.5, -.15, 1.24, 0, 0x15181c), boxG(2, .08, 1.45, -.15, 1.53, 0, 0xffffff), ...wheels(1.3, .8)]);
const VAN = mergeGeometries([boxG(4.9, 1.5, 1.9, 0, 1.2, 0, 0xf2f0ea), boxG(4.94, .26, 1.94, 0, 1.0, 0, 0xa01828), boxG(4.4, .5, 1.93, .1, 1.62, 0, 0x15181c), boxG(4.8, .1, 1.8, 0, 2.0, 0, 0xf2f0ea), ...wheels(1.6, .88)]);
const LITE = mergeGeometries([boxG(.06, .2, .4, 2.12, .75, .6, 0xfff0d0), boxG(.06, .2, .4, 2.12, .75, -.6, 0xfff0d0), boxG(.06, .2, .4, -2.12, .8, .6, 0xff2010), boxG(.06, .2, .4, -2.12, .8, -.6, 0xff2010)]);
const part = (g, x, y, z, c) => { g = g.translate(x, y, z).toNonIndexed(); g.deleteAttribute('uv'); const a = new Float32Array(g.attributes.position.count * 3), k = new THREE.Color(c); for (let i = 0; i < a.length; i += 3) k.toArray(a, i); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const MAN = mergeGeometries([part(new THREE.CylinderGeometry(.085, .065, .82, 7), .07, .42, .09, 0x2b2d3a), part(new THREE.CylinderGeometry(.085, .065, .82, 7), -.09, .42, -.09, 0x2b2d3a), part(new THREE.CylinderGeometry(.2, .16, .58, 9).scale(.68, 1, 1), 0, 1.1, 0, 0xffffff), part(new THREE.SphereGeometry(.2, 9, 5, 0, 6.3, 0, 1.57).scale(.68, .45, 1), 0, 1.39, 0, 0xffffff), part(new THREE.CylinderGeometry(.05, .045, .56, 6), .05, 1.1, .235, 0xffffff), part(new THREE.CylinderGeometry(.05, .045, .56, 6), -.05, 1.1, -.235, 0xffffff), part(new THREE.CylinderGeometry(.05, .06, .12, 6), 0, 1.49, 0, 0x8a5a40), part(new THREE.SphereGeometry(.115, 9, 7).scale(1, 1.15, .92), .01, 1.62, 0, 0x8a5a40), part(new THREE.SphereGeometry(.125, 9, 5, 0, 6.3, 0, 1.5).scale(1, 1.1, .95), -.015, 1.64, 0, 0x17100d)]);
const Hi = new THREE.Object3D(), P = { x: 0, y: 0, dx: 0, dy: 0 };
class Movers { // agents that follow the real street network near the viewer
  constructor(geos, n, kinds, speed, side, cols, light) {
    this.n = n; this.side = side; this.kinds = kinds; this.a = []; this.meshes = geos.map(g => { const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .45, metalness: .05 }), n); m.castShadow = true; m.frustumCulled = false; scene.add(m); return m; });
    if (light) { this.L = new THREE.InstancedMesh(LITE, new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }), n); this.L.material.color.setScalar(3); this.L.frustumCulled = false; scene.add(this.L); }
    const c = new THREE.Color(); for (let i = 0; i < n; i++) { const g = i % 5 === 0 && geos.length > 1 ? 1 : 0; this.a.push({ r: -1, s: 0, d: 1, v: speed * (.7 + Math.random() * .6), g, o: Math.random() }); this.meshes.forEach(m => m.setColorAt(i, c.setHex(cols[g][Math.random() * cols[g].length | 0]))); }
  }
  spawn(a, c, rad, any) { for (let k = 0; k < 14; k++) { const cx = (c.x + (Math.random() - .5) * 2 * rad) * 4 >> 9, cy = (-c.z + (Math.random() - .5) * 2 * rad) * 4 >> 9, L = W.cells.get(cx + ',' + cy); if (!L) continue; const r = L[Math.random() * L.length | 0]; if (!this.kinds.includes(W.kind(r)) || W.len[r] < 8) continue; W.at(r, 0, P); if (!any && Math.hypot(P.x - c.x, -P.y - c.z) < rad * .4) continue; a.r = r; a.s = Math.random() * W.len[r]; a.d = W.m[r * 5 + 3] ? 1 : Math.random() < .5 ? 1 : -1; return; } a.r = -1; }
  step(dt, c, rad, dark, on) {
    this.meshes.forEach(m => m.visible = on); if (this.L) this.L.visible = on && dark > .3; if (!on) return;
    for (let i = 0; i < this.n; i++) {
      const a = this.a[i]; if (a.r < 0) { this.spawn(a, c, rad, true); }
      if (a.r >= 0) {
        a.s += a.v * dt * a.d * (W.kind(a.r) > 2 ? .6 : 1); const L = W.len[a.r];
        if (a.s < 0 || a.s > L) { const e = a.s > L ? 1 : 0, k = e ? W.o[a.r + 1] - 1 : W.o[a.r], o = (W.ends.get(W.p[k * 2] + ',' + W.p[k * 2 + 1]) || []).filter(([r, b]) => r !== a.r && this.kinds.includes(W.kind(r)) && !(b && W.m[r * 5 + 3])); if (o.length) { const [r, b] = o[Math.random() * o.length | 0]; a.r = r; a.d = b ? -1 : 1; a.s = b ? W.len[r] : 0; } else if (this.side < 0 && Math.random() < .9) { a.d *= -1; a.s = Math.min(L, Math.max(0, a.s)); } else this.spawn(a, c, rad); }
      }
      if (a.r >= 0) {
        W.at(a.r, a.s, P); const w = W.width(a.r), one = W.m[a.r * 5 + 3], off = this.side < 0 ? (W.kind(a.r) < 5 ? w / 2 + .9 : (a.o - .5) * w * .6) * (W.kind(a.r) < 5 && a.o > .5 ? -1 : 1) : one ? (a.o - .5) * Math.max(0, w - 3) : Math.max(1.5, w * .24) * a.d, x = P.x + P.dy * off, y = P.y - P.dx * off;
        if (Math.hypot(x - c.x, -y - c.z) > rad * 1.35) { this.spawn(a, c, rad); }
        Hi.position.set(x, groundAt(x, y) + .2 + (this.side < 0 ? Math.abs(Math.sin(a.s * 3)) * .05 : 0), -y); Hi.rotation.y = Math.atan2(P.dy * a.d, P.dx * a.d); Hi.scale.setScalar(1);
      } else Hi.scale.setScalar(0);
      Hi.updateMatrix(); this.meshes.forEach((m, g) => { if (g === a.g) m.setMatrixAt(i, Hi.matrix); else m.setMatrixAt(i, ZERO); }); this.L?.setMatrixAt(i, Hi.matrix);
    }
    this.meshes.forEach(m => m.instanceMatrix.needsUpdate = true); if (this.L) this.L.instanceMatrix.needsUpdate = true;
  }
}
const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);

// ---------- fireworks over the cathedral
const FN = 9000, fp = new Float32Array(FN * 3).fill(-9999), fc = new Float32Array(FN * 3), fv = new Float32Array(FN * 3), fl = new Float32Array(FN), fk = new Float32Array(FN * 3); let fi = 0, shows = 0, nextF = 0; const shells = [];
const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(fp, 3)); fg.setAttribute('color', new THREE.BufferAttribute(fc, 3));
const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'), g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, '#fff'); g.addColorStop(.35, 'rgba(255,255,255,.6)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
const fw = new THREE.Points(fg, new THREE.PointsMaterial({ size: 2.6, map: dot, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false })); fw.frustumCulled = false; fw.visible = false; scene.add(fw);
const spark = (x, y, z, vx, vy, vz, l, c) => { const i = fi = (fi + 1) % FN; fp.set([x, y, z], i * 3); fv.set([vx, vy, vz], i * 3); fl[i] = l; fk.set([c.r * 3, c.g * 3, c.b * 3], i * 3); };
function fireworks(dt) {
  fw.visible = shows > 0 || shells.length > 0 || fw.userData.live; if (!fw.visible) return;
  if (shows > 0) { shows -= dt; nextF -= dt; if (nextF < 0) { nextF = .12 + Math.random() * .42; shells.push({ x: (Math.random() - .5) * 120, y: 20, z: 40 + Math.random() * 60, v: 58 + Math.random() * 20, t: 1.3 + Math.random() * .5, h: Math.random() }); } }
  for (let i = shells.length - 1; i >= 0; i--) {
    const s = shells[i]; s.t -= dt; s.v -= 22 * dt; s.y += s.v * dt; ca.setHSL(.09, 1, .6); spark(s.x, s.y, s.z, 0, -4, 0, .45, ca);
    if (s.t < 0) { shells.splice(i, 1); const n = 190, sp = 24 + Math.random() * 16; ca.setHSL(s.h, .95, .58); cb.setHSL((s.h + .12) % 1, .9, .65); for (let k = 0; k < n; k++) { const a = Math.random() * 6.283, u = Math.random() * 2 - 1, r = Math.sqrt(1 - u * u), f = sp * (.88 + Math.random() * .2); spark(s.x, s.y, s.z, r * Math.cos(a) * f, u * f, r * Math.sin(a) * f, 1.5 + Math.random() * 1.1, k % 3 ? ca : cb); } }
  }
  let live = false; for (let i = 0; i < FN; i++) { if (fl[i] <= 0) continue; fl[i] -= dt; const j = i * 3, dr = Math.exp(-1.5 * dt); if (fl[i] <= 0) { fp[j + 1] = -9999; continue; } live = true; fv[j] *= dr; fv[j + 1] = fv[j + 1] * dr - 8 * dt; fv[j + 2] *= dr; for (let k = 0; k < 3; k++) { fp[j + k] += fv[j + k] * dt; fc[j + k] = fk[j + k] * Math.min(1, fl[i]) ** 1.5; } }
  fw.userData.live = live; fg.attributes.position.needsUpdate = fg.attributes.color.needsUpdate = true;
}

// ---------- moving around
const ctl = new MapControls(cam, canvas); ctl.enableDamping = true; ctl.dampingFactor = .09; ctl.maxPolarAngle = 1.53; ctl.minDistance = 8; ctl.maxDistance = 9000; ctl.zoomToCursor = true; ctl.zoomSpeed = 1.1;
const gl = new GLTFLoader(); let mode = 'fly', fly = null, yaw = 0, pitch = 0, vel = V(0, 0, 0), tour = -1, tourT = 0; const keys = new Set(), walk = V(0, 0, 0);
const world = ([x, h, y]) => V(x, h + groundAt(x, y), -y); // city metres to scene
function go(p, l, s = 2.6, done) { const d = cam.position.distanceTo(p); fly = { p0: cam.position.clone(), l0: ctl.target.clone(), p, l, t: 0, s: calm ? .01 : s * Math.min(1.7, .7 + d / 2500), up: Math.min(900, d * .22), done }; ctl.enabled = false; }
let antes = null; // hour to return to after a place that has its own
function place(o, s) { setMode('fly'); if (o.h) { antes ??= auto ?? hour; auto = o.h; } else if (antes !== null) { auto = antes; antes = null; } $('cap').hidden = false; $('cn').textContent = o.n; $('ct').textContent = o.t; const c = o.cam; go(world([c[0], c[1], c[2]]), world(o.look), s); document.querySelectorAll('#places button').forEach(b => { const on = b.dataset.id === o.id; b.setAttribute('aria-pressed', on); if (on) b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: calm ? 'auto' : 'smooth' }); }); }
function setMode(m) {
  if (m !== 'tour') tour = -1; const was = mode; mode = m === 'tour' ? 'fly' : m; for (const k of ['fly', 'walk', 'tour']) $('m-' + k).setAttribute('aria-pressed', k === m); $('help').textContent = HELP[m]; $('pad').hidden = !(m === 'walk' && coarse); canvas.style.cursor = m === 'walk' ? 'grab' : '';
  if (m === 'walk' && was !== 'walk') {
    fly = null; ctl.enabled = false; $('cap').hidden = true; let x = ctl.target.x, y = -ctl.target.z; if (Math.hypot(x, y) < 75) { x = 14; y = 62; }
    let best = null, bd = 1e9; for (let r = 0; r < 2 && !best; r++) for (let a = -1 - r; a < 2 + r; a++) for (let b = -1 - r; b < 2 + r; b++) for (const i of W.cells.get(((x * 4 >> 9) + a) + ',' + ((y * 4 >> 9) + b)) || []) { if (W.kind(i) > 7) continue; for (let k = W.o[i]; k < W.o[i + 1]; k++) { const X = W.p[k * 2] / 4, Y = W.p[k * 2 + 1] / 4, d = Math.hypot(X - x, Y - y); if (d < bd && !solid(X, Y)) { bd = d; best = [X, Y]; } } }
    if (best && (bd > 1 || solid(x, y)) && !(x === 14 && y === 62)) [x, y] = best; const t = V(x, groundAt(x, y) + 1.7, -y), aim = ctl.target.clone(); if (x === 14) aim.set(0, 22, -20); const f = aim.sub(t); if (Math.hypot(f.x, f.z) < 3) cam.getWorldDirection(f); yaw = Math.atan2(-f.x, -f.z); pitch = Math.max(-.2, Math.min(.5, Math.atan2(f.y, Math.hypot(f.x, f.z)))); if (x !== 14) pitch = .06; walk.copy(t); vel.set(0, 0, 0); cam.position.copy(t);
  } else if (m !== 'walk' && was === 'walk') { cam.getWorldDirection(vel); ctl.target.copy(cam.position).addScaledVector(vel, 40); vel.set(0, 0, 0); ctl.enabled = true; const p = cam.position.clone().add(V(-Math.sin(yaw) * -70, 60, -Math.cos(yaw) * -70)); if (m === 'fly') go(p, ctl.target.clone().setY(walk.y), 1.4); }
  else if (m === 'fly' && !fly) ctl.enabled = true;
}
const HELP = { fly: coarse ? 'Un dedo mueve, dos dedos giran y acercan' : 'Arrastra para moverte, clic derecho para girar, rueda para acercar, WASD para volar', walk: coarse ? 'Arrastra para mirar y mantén Avanzar para caminar' : 'WASD o flechas para caminar, Shift para correr, arrastra para mirar', tour: 'Recorrido por los lugares de la ciudad. Toca la vista para detenerlo' };
const SOLID = [[309.6, 321, -74.2, -62.8], [-27, 27, -43, 35], [-126, -89, -175, -159], [360, 409, 328, 352], [-350, -306, 99, 118], [362, 413, -67, -51], [372, 451, 70, 85], [1521, 1583, -168, -150], [-305, -261, 279, 291], [1026.5, 1041.5, 53, 68], [995, 1009, 96, 110], [-148, -137, 6, 18], [355, 372, 346, 358], [355, 373, 321, 332], [2, 48, 78, 167], [-243, -193, 39, 65], [-231, -201, -85, -48], [-194, -156, -84, -47], [-284, -239, 82, 173], [441, 516, 67, 154], [362, 403, -102, -66], [-352, -290, 123, 185], [-335, -290, 185, 256]];
const AREAS = [], inside = (x, y) => AREAS.some(([a, b, c, d, p]) => { if (x < a || x > b || y < c || y > d) return false; let k = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) k = !k; return k; }); // enclosures, lake and sheds of the zoo
const solid = (x, y) => inside(x, y) || SOLID.some(s => x > s[0] - .5 && x < s[1] + .5 && y > s[2] - .5 && y < s[3] + .5) || B.hit(x, y) !== null || !!tumbas?.hit(x, y);
addEventListener('keydown', e => { if (e.target.matches?.('input') || e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.toLowerCase(); if ('wasdqe'.includes(k) || k.startsWith('arrow') || k === 'shift') { keys.add(k); if (k.startsWith('arrow') && !e.target.closest?.('button')) e.preventDefault(); if (k !== 'shift') halt(); } });
addEventListener('keyup', e => { keys.delete(e.key.toLowerCase()); if (e.key === 'Shift') keys.delete('shift'); }); addEventListener('blur', () => keys.clear());
const halt = () => { if (tour >= 0) setMode('fly'); if (fly && mode === 'fly') { ctl.target.copy(fly.cl || ctl.target); fly = null; ctl.enabled = true; } };
let drag = null; canvas.addEventListener('pointerdown', e => { halt(); if (mode === 'walk') { drag = [e.clientX, e.clientY, e.pointerId]; canvas.setPointerCapture(e.pointerId); canvas.style.cursor = 'grabbing'; } }, true);
canvas.addEventListener('pointermove', e => { if (mode === 'walk' && drag && drag[2] === e.pointerId) { yaw += (e.clientX - drag[0]) * .0042; pitch = Math.max(-1.2, Math.min(1.4, pitch + (e.clientY - drag[1]) * .0042)); drag[0] = e.clientX; drag[1] = e.clientY; } });
for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => { drag = null; if (mode === 'walk') canvas.style.cursor = 'grab'; }); canvas.addEventListener('wheel', () => { halt(); }, { passive: true, capture: true });
$('pad').addEventListener('pointerdown', () => keys.add('w')); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) $('pad').addEventListener(n, () => keys.delete('w'));

function move(dt) {
  const f = (keys.has('w') || keys.has('arrowup')) - (keys.has('s') || keys.has('arrowdown')), r = (keys.has('d') || keys.has('arrowright')) - (keys.has('a') || keys.has('arrowleft')), run = keys.has('shift') ? 3 : 1;
  if (mode === 'walk') {
    const s = 3.2 * run * 1.4, tx = (-Math.sin(yaw) * f + Math.cos(yaw) * r), tz = (-Math.cos(yaw) * f - Math.sin(yaw) * r), l = Math.hypot(tx, tz) || 1, k = 1 - Math.exp(-9 * dt); vel.x += (tx / l * s * (f || r ? 1 : 0) - vel.x) * k; vel.z += (tz / l * s * (f || r ? 1 : 0) - vel.z) * k;
    const nx = walk.x + vel.x * dt, nz = walk.z + vel.z * dt, m = .4; if (!solid(nx + Math.sign(vel.x) * m, -walk.z)) walk.x = nx; if (!solid(walk.x, -(nz + Math.sign(vel.z) * m))) walk.z = nz; walk.x = Math.max(-7100, Math.min(6500, walk.x)); walk.z = Math.max(-4700, Math.min(5300, walk.z));
    walk.y += (groundAt(walk.x, -walk.z) + 1.95 - walk.y) * Math.min(1, 12 * dt); cam.position.copy(walk); cam.rotation.set(pitch, yaw, 0, 'YXZ'); return;
  }
  if (fly) {
    fly.t = Math.min(1, fly.t + dt / fly.s); const e = fly.t < .5 ? 4 * fly.t ** 3 : 1 - (-2 * fly.t + 2) ** 3 / 2; cam.position.lerpVectors(fly.p0, fly.p, e); cam.position.y += Math.sin(Math.PI * e) * fly.up; const g = groundAt(cam.position.x, -cam.position.z) + 3; if (cam.position.y < g) cam.position.y = g; fly.cl = V(0, 0, 0).lerpVectors(fly.l0, fly.l, Math.min(1, e * 1.15)); cam.lookAt(fly.cl);
    if (fly.t >= 1) { ctl.target.copy(fly.l); const d = fly.done; fly = null; ctl.enabled = true; d?.(); } return;
  }
  if (tour >= 0) { tourT += dt; const a = dt * .055, o = cam.position.clone().sub(ctl.target).applyAxisAngle(V(0, 1, 0), a); cam.position.copy(ctl.target).add(o); if (tourT > 7) { tourT = 0; tour = (tour + 1) % PLACES.length; const k = tour; place(PLACES[k], 3.4); tour = k; $('m-tour').setAttribute('aria-pressed', true); $('m-fly').setAttribute('aria-pressed', false); $('help').textContent = HELP.tour; } }
  if (f || r || keys.has('q') || keys.has('e')) { const h = Math.max(12, cam.position.distanceTo(ctl.target)), s = h * .9 * run * dt; cam.getWorldDirection(vel); vel.y = 0; vel.normalize(); const d = V(vel.x * f - vel.z * r, (keys.has('e') - keys.has('q')) * .7, vel.z * f + vel.x * r).multiplyScalar(s); vel.set(0, 0, 0); cam.position.add(d); ctl.target.add(d); }
  ctl.target.x = Math.max(-7000, Math.min(6400, ctl.target.x)); ctl.target.z = Math.max(-4700, Math.min(5300, ctl.target.z)); ctl.update(); const g = groundAt(cam.position.x, -cam.position.z) + 2.5; if (cam.position.y < g) cam.position.y = g;
}

// ---------- interface
$('places').append(...PLACES.map(o => { const b = document.createElement('button'); b.type = 'button'; b.id = 'p-' + o.id; b.dataset.id = o.id; b.textContent = o.n; b.setAttribute('aria-pressed', false); b.onclick = () => place(o); return b; }));
$('tags').append(...PLACES.map(o => { const b = document.createElement('button'); b.type = 'button'; b.textContent = o.n; b.tabIndex = -1; b.setAttribute('aria-hidden', true); b.onclick = () => place(o); o.el = b; return b; }));
$('m-fly').onclick = () => setMode('fly'); $('m-walk').onclick = () => setMode('walk'); $('m-tour').onclick = () => { setMode('tour'); place(PLACES[0], 2); tour = 0; tourT = 0; $('m-tour').setAttribute('aria-pressed', true); $('m-fly').setAttribute('aria-pressed', false); $('help').textContent = HELP.tour; };
$('hour').oninput = e => { auto = antes = null; setHour(+e.target.value); }; let auto = null;
$('fire').onclick = () => { auto = 21; shows = 38; if (mode !== 'walk') { setMode('fly'); go(world([92, 26, 178]), V(0, 58, -10), 2.6); $('cap').hidden = false; $('cn').textContent = 'Encendido de la catedral'; $('ct').textContent = 'Luces y pirotecnia sobre las torres, como en las noches de espectáculo.'; } };
$('src').onclick = () => $('info').showModal(); $('close').onclick = () => $('info').close(); $('info').onclick = e => { if (e.target === $('info')) $('info').close(); };
const tv = V(0, 0, 0); let tick = 0, slow = 0;
function tags() { const w = innerWidth, h = innerHeight, used = [], far = Math.max(900, (cam.position.y + 40) * 26); for (const o of PLACES) { tv.set(o.x, groundAt(o.x, o.y) + o.top, -o.y); const d = tv.distanceTo(cam.position); tv.project(cam); const on = o.top > 0 && mode === 'fly' && tv.z < 1 && Math.abs(tv.x) < .93 && tv.y < .8 && tv.y > -.6 && d > 170 && d < Math.min(6500, far), X = (tv.x + 1) / 2 * w, Y = (1 - tv.y) / 2 * h, ok = on && !used.some(([a, b, c]) => Math.abs(a - X) < (c + o.n.length) * 4.6 + 8 && Math.abs(b - Y) < 34); o.el.hidden = !ok; if (ok) { used.push([X, Y, o.n.length]); o.el.style.transform = `translate(-50%,-100%) translate(${X.toFixed(1)}px,${Y.toFixed(1)}px)`; } } }

let last = 0; const foc = V(0, 0, 0);
// nothing but cars and people ever moves, so the rest of the scene keeps its place without being recomputed on every frame
const still = o => { o.updateMatrixWorld(true); o.updateMatrixWorld = () => {}; return o; };
// if the browser cannot keep up, lower the resolution and then the effects, a step at a time
let level = 0, win = 0, winT = 0, warm = 0, bad = 0;
function lighter() { level++; q = Math.max(.4, q * .8); if (level === 2) for (const t of [comp.renderTarget1, comp.renderTarget2]) t.samples = 0; if (level === 3) bloom.enabled = false; size(); }
function frame(t) {
  requestAnimationFrame(frame); const raw = (t - last) / 1000, dt = Math.min(.25, raw); last = t; if (document.hidden) return; step(dt);
  if (raw > .6 || queue.length || (warm += raw) < 4) return; win++; winT += raw; if (winT > 1.5) { slow = winT / win; win = winT = 0; bad = slow > .036 ? bad + 1 : 0; if (bad > 1 && level < 5) { lighter(); bad = 0; warm = 3; } }
}
// the little train that circles the zoo lake
let tren = null;
async function trenZoo({ rail, z }) {
  const [a, b] = await Promise.all(['zooloco', 'zoocoche'].map(n => grab('pack/' + n + '.json').then(d => gl.parseAsync(d, '')))), eng = dressModel(a.scene), car = dressModel(b.scene), L = [0];
  for (let i = 0; i < rail.length; i++) { const p = rail[i], q = rail[(i + 1) % rail.length]; L.push(L[i] + Math.hypot(q[0] - p[0], q[1] - p[1])); }
  tren = { rail, z, L, s: 0, cars: [eng, ...Array.from({ length: 5 }, (_, i) => i ? car.clone() : car)] }; for (const c of tren.cars) scene.add(c);
}
function rueda(dt, c) {
  const { rail, L, z, cars } = tren, T = L[L.length - 1], on = Math.hypot(c.x + 172, c.z - 2113) < Math.min(haze, 1400) + 200; for (const k of cars) k.visible = on; if (!on) return; tren.s = (tren.s + dt * 3.2) % T;
  const at = s => { s = (s % T + T) % T; let i = 0, j = L.length - 1; while (j - i > 1) { const m = i + j >> 1; if (L[m] <= s) i = m; else j = m; } const f = (s - L[i]) / (L[i + 1] - L[i]), p = rail[i], q = rail[(i + 1) % rail.length]; return [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f]; };
  cars.forEach((k, i) => { const s = tren.s - i * 4.05, a = at(s + 1.1), b = at(s - 1.1); k.position.set((a[0] + b[0]) / 2, z, -(a[1] + b[1]) / 2); k.rotation.y = Math.atan2(a[1] - b[1], a[0] - b[0]); });
}
// how far one can see: about 2 km in the street, more from above, never past what has been built so far. What the haze hides is not drawn
let haze = 1500; const hidden = [], queue = [];
function veil(c, alt, dt) {
  const gap = k => Math.hypot(k.x - c.x, k.z - c.z) - k.r; let far = Math.min(16000, 2000 + alt * 11) * (level > 2 ? .65 : 1);
  if (queue.length) {
    const t0 = performance.now(); let best;
    do { best = 0; for (let i = 1; i < queue.length; i++) if (gap(queue[i]) < gap(queue[best])) best = i; hidden.push(B.build(queue.splice(best, 1)[0].c)); } while (queue.length && performance.now() - t0 < 5);
    let near = 1e9; for (const k of queue) near = Math.min(near, gap(k)); far = Math.min(far, Math.max(900, near));
  }
  haze += (far - haze) * Math.min(1, dt * (far < haze ? 6 : 1.5)); scene.fog.far = haze; scene.fog.near = haze * .28; for (const k of hidden) k.o.visible = gap(k) < haze;
}
function step(dt) {
  U.time.value += dt; U.show.value = shows > 0 ? 1 : 0; if (auto !== null) { const d = auto - hour; if (Math.abs(d) < .03) { setHour(auto); auto = null; } else setHour(hour + d * Math.min(1, dt * 1.6) + Math.sign(d) * .004); }
  for (let k = Math.ceil(dt / .05), i = 0; i < k; i++) move(dt / k); const c = cam.position, alt = Math.max(1, c.y - groundAt(c.x, -c.z)); cam.near = Math.min(12, Math.max(.25, alt * .035)); cam.updateProjectionMatrix(); sky.position.copy(c); veil(c, alt, dt); if (tren) rueda(dt, c);
  cam.getWorldDirection(tv); const reach = mode === 'walk' ? 70 : Math.min(900, Math.max(60, cam.position.distanceTo(ctl.target) * .9)), sz = mode === 'walk' ? 150 : Math.min(1500, Math.max(130, reach * 1.25)); foc.copy(c).addScaledVector(tv, reach); foc.y = groundAt(foc.x, -foc.z);
  const sc = sun.shadow.camera; if (Math.abs(sc.right - sz) > sz * .08) { sc.left = sc.bottom = -sz; sc.right = sc.top = sz; sc.near = 10; sc.far = 6000; sc.updateProjectionMatrix(); sun.shadow.normalBias = sz / 420; }
  const st = sz / 512 * 4; foc.set(Math.round(foc.x / st) * st, foc.y, Math.round(foc.z / st) * st); sun.target.position.copy(foc); sun.position.copy(foc).addScaledVector(sunDir, 2600);
  if (T) T.lod(c, coarse ? 160 : 330 * q * q, haze); tumbas?.lod(c, haze, coarse ? .5 : q, R.domElement.height); const low = alt < 420; traffic?.step(dt, foc, low ? 480 : 1500, U.night.value, alt < 1600); walkers?.step(dt, foc, 170, 0, alt < 220); fireworks(dt);
  if (++tick % 20 === 0) { B?.updateTanks(foc.x, -foc.z, alt < 500); if (mode === 'walk' && W) $('street').textContent = W.name(walk.x, -walk.z); $('street').hidden = mode !== 'walk' || !$('street').textContent; }
  R.shadowMap.needsUpdate = tick % (level > 2 ? 4 : 2) === 0; tags(); comp.render(dt);
}
window.__app = { cam, ctl, place, PLACES, setHour, step, setMode, R, scene, walk, look: (a, b) => { yaw = a; pitch = b; }, get slow() { return slow; }, get q() { return q; }, get level() { return level; }, lighter, get tumbas() { return tumbas; }, view: (p, l) => { fly = null; tour = -1; ctl.enabled = true; cam.position.copy(world(p)); ctl.target.copy(world(l)); cam.lookAt(ctl.target); } };

(async () => {
  try {
    size(); say('Descargando calles y edificios'); const away = m => Math.hypot(m[1], m[2]) > 1300, model = ([n, x, y, a = 0, abs], b) => b.then(b => gl.parseAsync(b, '')).then(o => { const m = dressModel(o.scene); m.position.set(x, abs ? 0 : groundAt(x, y), -y); m.rotation.y = a * Math.PI / 180; scene.add(still(m)); if (!abs) hidden.push({ o: m, x, z: -y, r: { zoo: 480, campus: 480, deportivo: 430, panteon: 330 }[n] || 160 }); }), file = m => grab('pack/' + m[0] + '.json');
    const first = MODELS.filter(m => !away(m)), packs = first.map(file); const [ter, bl, rd, tr, js, g1, g2, g3, g4, g5] = await Promise.all(FILES.map(grab)), meta = JSON.parse(new TextDecoder().decode(js));
    say('Levantando el terreno'); const [t1, t2, t3, t4, t5] = await Promise.all([tex(g1), tex(g2), tex(g3), tex(g4), tex(g5)]); scene.add(still(buildTerrain(ter, t1, t2, meta.centro, t3, meta.zoologico, t4, meta.campus, t5, meta.panteon)));
    for (const p of [...meta.zoo.solid, ...meta.solid]) { const X = p.map(q => q[0]), Y = p.map(q => q[1]); AREAS.push([Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y), p]); } setHour(hour);
    B = new Buildings(bl, meta); scene.add(still(B.group)); cam.position.copy(world([230, 165, 420])); ctl.target.copy(world([0, 22, 0])); cam.lookAt(ctl.target);
    const jobs = first.map((m, i) => model(m, packs[i]));
    W = new Roads(rd, meta.roads, meta.names); await rest(); W.build(); scene.add(still(W.group)); hidden.push(...W.tiles); await rest(); T = new Trees(tr, meta.trees); scene.add(still(T.group)); await Promise.all(jobs);
    const order = meta.chunks.slice().sort((a, b) => Math.hypot(a[0] - 14, a[1] - 11) - Math.hypot(b[0] - 14, b[1] - 11)); let k = 0, n = 0, t0 = performance.now();
    const start = order.filter(c => Math.hypot(c[0] - 14, c[1] - 11) < 4.6), all = start.reduce((s, c) => s + c[3], 0); for (const c of order.slice(start.length)) queue.push({ c, x: meta.x0 + (c[0] + .5) * meta.C, z: -(meta.y0 + (c[1] + .5) * meta.C), r: meta.C * .75 });
    for (const c of start) { hidden.push(B.build(c)); n += c[3]; if (performance.now() - t0 > 40) { $('bar').style.width = 70 + 30 * n / all + '%'; say(n.toLocaleString('es-MX') + ' edificios en pie'); await rest(); t0 = performance.now(); } }
    traffic = new Movers([CAR, VAN], coarse ? 200 : 520, [0, 1, 2, 3], 9, 1, [[0xe9e7e2, 0xb9bcc0, 0x2a2c30, 0x8c1c1c, 0x23406b, 0x6e7176, 0xd8d4cc], [0xffffff, 0xf4efe4, 0xe8ecf0]], true);
    walkers = new Movers([MAN], coarse ? 80 : 240, [3, 4, 6, 7, 0, 1, 2], 1.25, -1, [[0xc94f3d, 0xe8e2d4, 0x3d5a80, 0x2d2f36, 0xd9a441, 0x5b8c5a, 0xb56576, 0x8d99ae]], false);
    $('count').textContent = meta.n.toLocaleString('es-MX'); document.body.classList.add('ready'); setTimeout(() => $('load').remove(), 900); setMode('fly'); if (soft) { lighter(); lighter(); lighter(); $('gpu').hidden = false; } place(PLACES[0], 4); last = performance.now(); requestAnimationFrame(frame); for (const m of MODELS.filter(away)) await model(m, file(m)).catch(() => rest().then(() => model(m, file(m)))).catch(e => console.warn(m[0], e)); await grab('pack/tumbas.json').then(b => { tumbas = new Panteon(b, meta.tumbas, MAN); scene.add(tumbas.group); }).catch(e => console.warn('tumbas', e)); await trenZoo(meta.zoo).catch(e => console.warn('tren', e)); // the far landmarks arrive while one is already looking around; a failed one is tried once more
  } catch (e) { console.error(e); say('No se pudo cargar la ciudad. Recarga la página; si sigue igual, prueba en una computadora con aceleración gráfica.'); }
})();
