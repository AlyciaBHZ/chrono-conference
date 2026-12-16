// Shared renderer, post chain, helpers and materials for the v8 film (lit solid 3D).
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { BokehPass } from 'three/examples/jsm/postprocessing/BokehPass.js';

export const W = 1920, H = 1080;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const eo = x => 1 - Math.pow(1 - clamp(x), 3);
export const ei = x => Math.pow(clamp(x), 3);
export const eio = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const pulse = (t, at, up, down) => t < at ? ss(at - up, at, t) : Math.exp(-(t - at) / down);
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function gauss(r) { const u = Math.max(1e-9, r()), v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
export const col = (hex, k = 1) => new THREE.Color(hex).multiplyScalar(k);
// keyframe interpolation: keys = [[t, ...values]], eased in-out between keys
export function keys(t, ks, ease = eio) {
  if (t <= ks[0][0]) return ks[0].slice(1);
  for (let i = 0; i < ks.length - 1; i++) {
    const [a, b] = [ks[i], ks[i + 1]];
    if (t <= b[0]) { const u = ease((t - a[0]) / (b[0] - a[0])); return a.slice(1).map((v, j) => lerp(v, b[j + 1], u)); }
  }
  return ks[ks.length - 1].slice(1);
}

// ------------------------------------------------------------------ renderer + post
export const canvas = document.getElementById('c3');
export const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.toneMapping = (window.TM === 'aces') ? THREE.ACESFilmicToneMapping : THREE.AgXToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
export const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
export const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 30000);
const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
export const composer = new EffectComposer(renderer, rt);
composer.setPixelRatio(1); composer.setSize(W, H);
export const renderPass = new RenderPass(scene, camera);
export const bokeh = new BokehPass(scene, camera, { focus: 10, aperture: 0.0004, maxblur: 0.006 });
bokeh.enabled = false;
export const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.4, 0.6, 1.0);
const GradeShader = {
  uniforms: { tDiffuse: { value: null }, uFade: { value: 0 }, uFadeColor: { value: new THREE.Color(0, 0, 0) }, uVig: { value: .66 }, uCA: { value: .0018 }, uLift: { value: new THREE.Color(0, 0, 0) }, uSat: { value: 1.08 }, uCon: { value: 1.12 }, uGrain: { value: .022 }, uTime: { value: 0 }, uShadow: { value: new THREE.Color(-.004, .004, .016) }, uHigh: { value: new THREE.Color(.012, .006, -.008) } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uFade, uVig, uCA, uSat, uCon, uGrain, uTime; uniform vec3 uFadeColor, uLift, uShadow, uHigh; varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec2 d = vUv - .5; vec2 o = d * uCA * length(d) * 2.;
      vec3 c = vec3(texture2D(tDiffuse, vUv + o).r, texture2D(tDiffuse, vUv).g, texture2D(tDiffuse, vUv - o).b);
      float l = dot(c, vec3(.2126, .7152, .0722));
      c = max(mix(vec3(l), c, uSat), 0.);
      // soft S-curve: deeper blacks, gentle shoulder
      c = clamp(c, 0., 1.);
      vec3 s = c * c * (3. - 2. * c);
      c = mix(c, s, clamp(uCon - 1., 0., 1.) * 2.);
      c += uShadow * (1. - smoothstep(0., .45, l)) + uHigh * smoothstep(.45, 1., l);
      float v = 1. - uVig * smoothstep(.18, .9, length(d * vec2(1.4, 1.)));
      c = c * v + uLift * (1. - c);
      float gr = hash(gl_FragCoord.xy * .7 + fract(uTime * .618) * 91.7) - .5;
      c += gr * uGrain * (1. - .6 * l) + (hash(gl_FragCoord.xy) - .5) / 255.;
      gl_FragColor = vec4(mix(c, uFadeColor, uFade), 1.);
    }`,
};
export const grade = new ShaderPass(GradeShader);
composer.addPass(renderPass); composer.addPass(bokeh); composer.addPass(bloom); composer.addPass(new OutputPass()); composer.addPass(grade);
export const pmrem = new THREE.PMREMGenerator(renderer);

// an environment made of a few emissive soft boxes, for metal and glass highlights
export function makeEnv(panels, bg = 0x000000) {
  const s = new THREE.Scene(); s.background = new THREE.Color(bg);
  for (const [pos, size, color, k] of panels) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]), new THREE.MeshBasicMaterial({ color: col(color, k), side: THREE.DoubleSide }));
    m.position.set(...pos); m.lookAt(0, 0, 0); s.add(m);
  }
  return pmrem.fromScene(s, 0.035).texture;
}

// ------------------------------------------------------------------ canvases → textures
export function canvasTex(w, h, draw, { srgb = true, mip = true } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8; t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
  t.userData.canvas = c; t.userData.g = g;
  return t;
}
export const glowTex = canvasTex(256, 256, (g, w) => {
  const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.12, 'rgba(255,255,255,.85)'); gr.addColorStop(.3, 'rgba(255,255,255,.28)');
  gr.addColorStop(.6, 'rgba(255,255,255,.06)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, w, w);
}, { srgb: false });

// ------------------------------------------------------------------ depth-of-field point sprites
// Each point has a world size; out-of-focus points grow into soft discs and dim to keep their energy.
export function dofPoints(n, { atlas = null, atlasBlur = null, cells = 1, maxPx = 260, additive = true } = {}) {
  const geo = new THREE.BufferGeometry();
  const P = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n), A = new Float32Array(n), K = new Float32Array(n), F = new Float32Array(n);
  geo.setAttribute('position', new THREE.BufferAttribute(P, 3));
  geo.setAttribute('aColor', new THREE.BufferAttribute(C, 3));
  geo.setAttribute('aSize', new THREE.BufferAttribute(S, 1));
  geo.setAttribute('aAlpha', new THREE.BufferAttribute(A, 1));
  geo.setAttribute('aCell', new THREE.BufferAttribute(K, 1));
  geo.setAttribute('aFocusFree', new THREE.BufferAttribute(F, 1));
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uFocus: { value: 20 }, uAperture: { value: 0 }, uScale: { value: H / (2 * Math.tan(THREE.MathUtils.degToRad(20))) }, uMaxPx: { value: maxPx },
      uOpacity: { value: 1 }, uNear: { value: new THREE.Vector2(0.5, 2) }, uMap: { value: atlas || glowTex }, uBlurMap: { value: atlasBlur || glowTex },
      uCells: { value: cells }, uAtlas: { value: atlas ? 1 : 0 }, uGain: { value: 1 },
    },
    vertexShader: `attribute vec3 aColor; attribute float aSize, aAlpha, aCell, aFocusFree;
      uniform float uFocus, uAperture, uScale, uMaxPx, uOpacity, uGain; uniform vec2 uNear;
      varying vec3 vColor; varying float vE, vBlur, vCell;
      void main(){
        vec4 mv = modelViewMatrix * vec4(position, 1.); float d = max(-mv.z, 1e-3);
        float px = aSize * uScale / d;
        float coc = (1. - aFocusFree) * uAperture * abs(d - uFocus) / d * uScale;
        float ps = sqrt(px * px + coc * coc);
        float cps = clamp(ps, 1.0, uMaxPx);
        float e = aAlpha * uOpacity * min(1., (px * px + 1.5) / (cps * cps + 1.5)) * min(1., ps / cps) ;
        e *= smoothstep(uNear.x, uNear.y, d) * step(0., -mv.z);
        vE = e * uGain; vBlur = clamp(coc / (ps + 1e-3), 0., 1.); vColor = aColor; vCell = aCell;
        gl_PointSize = vE < .0015 ? 0. : cps;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `uniform sampler2D uMap, uBlurMap; uniform float uCells, uAtlas;
      varying vec3 vColor; varying float vE, vBlur, vCell;
      void main(){
        vec2 pc = gl_PointCoord; float a;
        if (uAtlas > .5) {
          float cx = mod(vCell, uCells), cy = floor(vCell / uCells);
          vec2 uv = vec2((cx + pc.x) / uCells, 1. - (cy + pc.y) / uCells);
          a = mix(texture2D(uMap, uv).a, texture2D(uBlurMap, uv).a * 1.6, smoothstep(.15, .7, vBlur));
        } else {
          float r = length(pc - .5) * 2.;
          float sharp = texture2D(uMap, pc).r;
          float disc = smoothstep(1., .82, r) * (.55 + .45 * r * r);
          a = mix(sharp, disc * .9, smoothstep(.25, .8, vBlur));
        }
        gl_FragColor = vec4(vColor * vE, a);
      }`,
    transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
  });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false;
  pts.userData = { P, C, S, A, K, F, n };
  pts.dirty = () => { for (const k of ['position', 'aColor', 'aSize', 'aAlpha', 'aCell', 'aFocusFree']) geo.attributes[k].needsUpdate = true; };
  pts.lens = (fov, focus, aperture) => { mat.uniforms.uScale.value = H / (2 * Math.tan(THREE.MathUtils.degToRad(fov / 2))); mat.uniforms.uFocus.value = focus; mat.uniforms.uAperture.value = aperture; };
  return pts;
}

// ------------------------------------------------------------------ camera-facing ribbons (comet trails)
export function ribbons(nTrails, nSeg) {
  const nv = nTrails * nSeg * 2;
  const geo = new THREE.BufferGeometry();
  const P = new Float32Array(nv * 3), C = new Float32Array(nv * 4);
  const idx = [];
  for (let i = 0; i < nTrails; i++) for (let k = 0; k < nSeg - 1; k++) {
    const a = (i * nSeg + k) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
  }
  geo.setIndex(idx);
  geo.setAttribute('position', new THREE.BufferAttribute(P, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute('aCol', new THREE.BufferAttribute(C, 4).setUsage(THREE.DynamicDrawUsage));
  const mat = new THREE.ShaderMaterial({
    vertexShader: 'attribute vec4 aCol; varying vec4 vCol; void main(){ vCol = aCol; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec4 vCol; void main(){ gl_FragColor = vec4(vCol.rgb * vCol.a, 1.); }',
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false;
  const tmp = { a: new THREE.Vector3(), b: new THREE.Vector3(), t: new THREE.Vector3(), v: new THREE.Vector3(), o: new THREE.Vector3() };
  // pts: array of nSeg points (Vector3-like {x,y,z}); width(k), color(k) -> [r,g,b,a]
  mesh.setTrail = (i, pts, camPos, width, color) => {
    for (let k = 0; k < nSeg; k++) {
      const p = pts[k], q = pts[Math.min(k + 1, nSeg - 1)], r = pts[Math.max(k - 1, 0)];
      tmp.t.set(r.x - q.x, r.y - q.y, r.z - q.z);
      tmp.v.set(camPos.x - p.x, camPos.y - p.y, camPos.z - p.z);
      tmp.o.crossVectors(tmp.t, tmp.v); const l = tmp.o.length();
      if (l > 1e-6) tmp.o.multiplyScalar(width(k) / l); else tmp.o.set(0, 0, 0);
      const base = (i * nSeg + k) * 2, c = color(k);
      P.set([p.x + tmp.o.x, p.y + tmp.o.y, p.z + tmp.o.z, p.x - tmp.o.x, p.y - tmp.o.y, p.z - tmp.o.z], base * 3);
      C.set(c, base * 4); C.set(c, base * 4 + 4);
    }
  };
  mesh.hide = i => { for (let k = 0; k < nSeg * 2; k++) C[((i * nSeg * 2) + k) * 4 + 3] = 0; };
  mesh.dirty = () => { geo.attributes.position.needsUpdate = true; geo.attributes.aCol.needsUpdate = true; };
  return mesh;
}

// additive textured quad (text, glyphs) that always faces where it is pointed
export function texQuad(tex, w, h, { color = 0xffffff, k = 1, additive = true } = {}) {
  const m = new THREE.MeshBasicMaterial({ map: tex, color: col(color, k), transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending, side: THREE.DoubleSide });
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), m);
}

// expanding ring on a plane (shockwave)
export function shockRing() {
  const mat = new THREE.ShaderMaterial({
    uniforms: { uR: { value: 1 }, uW: { value: .3 }, uA: { value: 0 }, uCol: { value: col(0x6cd4a0, 3) } },
    vertexShader: 'varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform float uR, uW, uA; uniform vec3 uCol; varying vec2 vP;
      void main(){ float r = length(vP); float x = (r - uR) / uW; float a = exp(-x * x) + .35 * exp(-pow((r - uR * .82) / (uW * 2.5), 2.)) ;
        a *= smoothstep(uR * 1.2, 0., r) * .9 + .1; gl_FragColor = vec4(uCol * a * uA, 1.); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
  m.set = (R, w, a, c) => { m.scale.setScalar(R * 1.4); mat.uniforms.uR.value = 1 / 1.4; mat.uniforms.uW.value = w / (R * 1.4); mat.uniforms.uA.value = a; if (c) mat.uniforms.uCol.value.copy(c); m.visible = a > 1e-3; };
  return m;
}

// soft volumetric light shaft (open cone with view-dependent soft edges)
export function shaft(rTop, rBot, h, color, k) {
  const mat = new THREE.ShaderMaterial({
    uniforms: { uCol: { value: col(color, k) }, uA: { value: 1 } },
    vertexShader: `varying float vY; varying vec3 vN, vV; void main(){ vY = uv.y; vec4 wp = modelMatrix * vec4(position, 1.);
      vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - wp.xyz); gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `uniform vec3 uCol; uniform float uA; varying float vY; varying vec3 vN, vV;
      void main(){ float e = pow(abs(dot(vN, vV)), 2.2); float f = smoothstep(0., .25, vY) * smoothstep(1., .55, vY) ;
        gl_FragColor = vec4(uCol * e * f * uA, 1.); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  });
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBot, h, 48, 1, true), mat);
  return m;
}

// project a world point to stage pixels
const _v = new THREE.Vector3();
export function toScreen(p) { camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); _v.copy(p).project(camera); return { x: (_v.x * .5 + .5) * W, y: (-_v.y * .5 + .5) * H, vis: _v.z < 1 && _v.z > -1 }; }
export { THREE };

// smooth path through keyframes (Catmull-Rom with time-aware tangents): ks = [[t, ...values]]
export function spline(t, ks) {
  const n = ks.length;
  if (t <= ks[0][0]) return ks[0].slice(1);
  if (t >= ks[n - 1][0]) return ks[n - 1].slice(1);
  let i = 0; while (t > ks[i + 1][0]) i++;
  const k0 = ks[Math.max(i - 1, 0)], k1 = ks[i], k2 = ks[i + 1], k3 = ks[Math.min(i + 2, n - 1)];
  const dt = k2[0] - k1[0], u = (t - k1[0]) / dt, u2 = u * u, u3 = u2 * u;
  const h00 = 2 * u3 - 3 * u2 + 1, h10 = u3 - 2 * u2 + u, h01 = -2 * u3 + 3 * u2, h11 = u3 - u2;
  return k1.slice(1).map((p1, j) => {
    const p0 = k0[j + 1], p2 = k2[j + 1], p3 = k3[j + 1];
    const m1 = i === 0 ? 0 : (p2 - p0) / (k2[0] - k0[0]) * dt;
    const m2 = i + 2 >= n ? 0 : (p3 - p1) / (k3[0] - k1[0]) * dt;
    return h00 * p1 + h10 * m1 + h01 * p2 + h11 * m2;
  });
}

// ================================================================== v8 3D kit: shadows, extruded type, PBR materials, studio light
import { Font } from 'three/examples/jsm/loaders/FontLoader.js';
import { TextGeometry } from 'three/examples/jsm/geometries/TextGeometry.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export { RoundedBoxGeometry };
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const _fonts = {};
export const font = name => (_fonts[name] ||= new Font(window.FONTS[name]));
const _tg = new Map();
// solid extruded, bevelled type; geometry is centred per align/valign and cached
export function text3d(str, { f = 'serif', size = 1, depth = .2, bevel = .025, curve = 5, align = 'center', valign = 'middle' } = {}) {
  const key = [str, f, size, depth, bevel, curve, align, valign].join('|');
  if (_tg.has(key)) return _tg.get(key);
  const g = new TextGeometry(str, { font: font(f), size, depth, curveSegments: curve, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * .6, bevelSegments: 2 });
  g.computeBoundingBox();
  const b = g.boundingBox;
  const dx = align === 'center' ? -(b.min.x + b.max.x) / 2 : align === 'right' ? -b.max.x : -b.min.x;
  const dy = valign === 'middle' ? -(size * .72) / 2 : valign === 'top' ? -size * .72 : 0;
  g.translate(dx, dy, -depth / 2);
  g.computeVertexNormals();
  _tg.set(key, g);
  return g;
}

// one palette of physical materials for the whole film
export const M = {
  gold: () => new THREE.MeshPhysicalMaterial({ color: 0xd2a050, metalness: 1, roughness: .26, clearcoat: .3, clearcoatRoughness: .2 }),
  brass: () => new THREE.MeshPhysicalMaterial({ color: 0x8a6430, metalness: 1, roughness: .42 }),
  steel: () => new THREE.MeshPhysicalMaterial({ color: 0x1a1d22, metalness: 1, roughness: .32, clearcoat: .6, clearcoatRoughness: .15 }),
  obsidian: () => new THREE.MeshPhysicalMaterial({ color: 0x050608, metalness: .15, roughness: .2, clearcoat: 1, clearcoatRoughness: .06 }),
  stone: (map, bump) => new THREE.MeshStandardMaterial({ color: 0x5b544c, roughness: .9, metalness: 0, map: map || null, bumpMap: bump || null, bumpScale: bump ? 1.2 : 0 }),
  glass: (tint = 0xbfeeff) => new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: .06, transmission: 1, thickness: 1.2, ior: 1.46, attenuationColor: new THREE.Color(tint), attenuationDistance: 3, clearcoat: 1, clearcoatRoughness: .05, specularIntensity: 1 }),
  paper: map => new THREE.MeshStandardMaterial({ color: 0xffffff, map: map || null, roughness: .82, metalness: 0 }),
  emissive: (c, k = 1) => new THREE.MeshStandardMaterial({ color: 0x000000, emissive: new THREE.Color(c), emissiveIntensity: k, roughness: 1 }),
};

// a softbox studio rendered to a PMREM environment: warm key, cool rim strips, faint floor bounce
export function studioEnv({ key = 0xffe2b8, keyK = 2.2, rim = 0x9fd8ff, rimK = 1.4, fill = 0x30404a, fillK = .5 } = {}) {
  return makeEnv([
    [[-30, 30, 25], [30, 16], key, keyK],
    [[38, 12, -28], [5, 40], rim, rimK],
    [[-40, 6, -30], [4, 36], rim, rimK * .7],
    [[0, -30, 0], [60, 60], fill, fillK],
    [[30, 25, 30], [12, 12], 0xffffff, keyK * .45],
  ]);
}

// a spot light that casts soft shadows
export function keySpot(color, intensity, { angle = .5, penumbra = .8, decay = 1.2, dist = 0, mapSize = 2048, bias = -.0004, near = 1, far = 200 } = {}) {
  const l = new THREE.SpotLight(color, intensity, dist, angle, penumbra, decay);
  l.castShadow = true; l.shadow.mapSize.set(mapSize, mapSize); l.shadow.bias = bias; l.shadow.normalBias = .02;
  l.shadow.camera.near = near; l.shadow.camera.far = far; l.shadow.radius = 4;
  return l;
}
export const shade = (o, cast = true, recv = true) => { o.traverse(m => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = recv; } }); return o; };

// procedural greyscale noise canvas (stone, paper fibre, frost); octave value noise
export function noiseTex(w, h, { scale = 64, oct = 5, seed = 1, contrast = 1, base = .5, srgb = false, repeat = 1 } = {}) {
  const r = rng(seed), G = 256, grid = new Float32Array(G * G).map(() => r());
  const at = (x, y) => grid[((y & 255) * G) + (x & 255)];
  const vn = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    return lerp(lerp(at(xi, yi), at(xi + 1, yi), u), lerp(at(xi, yi + 1), at(xi + 1, yi + 1), u), v); };
  const t = canvasTex(w, h, (g) => {
    const im = g.createImageData(w, h), d = im.data;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let s = 0, a = .5, f = 1 / scale; for (let o = 0; o < oct; o++) { s += a * vn(x * f, y * f); a *= .5; f *= 2; }
      const v = clamp(base + (s - .5) * contrast) * 255; const i = (y * w + x) * 4; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  }, { srgb });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat);
  return t;
}
