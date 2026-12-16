// Shots 2–3 (v8): Goldbach's letter on a walnut desk, then the endless stone well of his question.
// "In seventeen forty-two, Goldbach asked one about prime numbers."  "Euler could not prove it. No one has since."
import { THREE, camera, scene, bloom, bokeh, grade, renderer, M, text3d, studioEnv, makeEnv, keySpot, shade, noiseTex, shaft, dofPoints,
  canvasTex, RoundedBoxGeometry, rng, gauss, lerp, ss, eo, eio, clamp, spline } from './core.js';

const isPrime = n => { if (n < 2) return false; for (let d = 2; d * d <= n; d++) if (n % d === 0) return false; return true; };

// ------------------------------------------------------------------ local textures
function valueNoise(seed) {
  const r = rng(seed), G = 256, grid = new Float32Array(G * G).map(() => r());
  const at = (x, y) => grid[((y & 255) * G) + (x & 255)];
  const vn = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    return lerp(lerp(at(xi, yi), at(xi + 1, yi), u), lerp(at(xi, yi + 1), at(xi + 1, yi + 1), u), v); };
  return (x, y, oct = 4) => { let s = 0, a = .5, n = 0; for (let o = 0; o < oct; o++) { s += a * vn(x, y); n += a; x *= 2.03; y *= 2.03; a *= .5; } return s / n; };
}
// walnut: long warped growth rings plus fine open pores, as a colour map and a matching bump map
function walnut(w, h, seed = 5) {
  const f = valueNoise(seed), val = new Float32Array(w * h), pore = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / w, v = y / h;
    const ring = v * 22 + f(u * 2.2, v * 9, 4) * 5 + f(u * .6, v * 1.4, 3) * 6;
    const s = .5 + .5 * Math.sin(ring * Math.PI * 2);
    val[y * w + x] = Math.pow(s, 2.2) * .75 + f(u * 6, v * 40, 3) * .25;
    pore[y * w + x] = Math.pow(f(u * 10, v * 420, 2), 3);
  }
  const map = canvasTex(w, h, (g) => {
    const im = g.createImageData(w, h), d = im.data;
    for (let i = 0; i < w * h; i++) { const a = val[i], p = pore[i];
      d[i * 4] = clamp(lerp(30, 86, a) - p * 40, 0, 255); d[i * 4 + 1] = clamp(lerp(17, 52, a) - p * 26, 0, 255); d[i * 4 + 2] = clamp(lerp(10, 30, a) - p * 16, 0, 255); d[i * 4 + 3] = 255; }
    g.putImageData(im, 0, 0);
  });
  const bump = canvasTex(w, h, (g) => {
    const im = g.createImageData(w, h), d = im.data;
    for (let i = 0; i < w * h; i++) { const b = clamp(.55 + val[i] * .25 - pore[i] * .9) * 255; d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = b; d[i * 4 + 3] = 255; }
    g.putImageData(im, 0, 0);
  }, { srgb: false });
  for (const t of [map, bump]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
  return { map, bump };
}

// ------------------------------------------------------------------ 2 · the letter on the desk
export function letter8(B, pageImg) {
  const g = new THREE.Group();
  const r = rng(1742);
  const env = makeEnv([
    [[0, 10, 40], [46, 20], 0xffcf9a, .75],      // broad warm card behind the lens: the faces of the type
    [[-40, 14, 4], [18, 26], 0xffd2a0, 1.4],     // the low sun on the left
    [[34, 22, -26], [6, 34], 0x9fc8ff, 1.1],     // cool strip behind, right
    [[-30, 18, -34], [5, 30], 0x9fc8ff, .6],
    [[0, 40, 0], [30, 30], 0x1c2430, .5],
    [[0, 12, -40], [60, 20], 0xffc890, .5],
    [[0, -30, 0], [60, 60], 0x1a120a, .4],
  ]);
  const gold = M.gold(), brass = M.brass(), obs = M.obsidian();
  for (const m of [gold, brass, obs]) m.envMap = env;
  gold.envMapIntensity = 1.25; gold.roughness = .36; gold.clearcoat = 0; brass.envMapIntensity = .8; obs.envMapIntensity = 1;

  // ---------------- the desk: varnished walnut, a long raking sheen
  const wd = walnut(1024, 1024);
  wd.map.repeat.set(1.4, 1.4); wd.bump.repeat.set(1.4, 1.4);
  const desk = new THREE.Mesh(new THREE.BoxGeometry(60, 1, 40), new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: wd.map, bumpMap: wd.bump, bumpScale: .9,
    roughness: .5, metalness: 0, clearcoat: .55, clearcoatRoughness: .32, envMap: env, envMapIntensity: .22 }));
  desk.position.y = -.5; desk.receiveShadow = true; g.add(desk);

  // ---------------- the page: Goldbach's letter, curled, with a stack of older sheets beneath
  const PW = 6.3, PH = PW * 5084 / 3200;
  const tex = new THREE.Texture(pageImg); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 16; tex.needsUpdate = true;
  const pbump = new THREE.Texture(pageImg); pbump.anisotropy = 16; pbump.needsUpdate = true;
  const lift = (x, z) => {
    const cx = clamp((x - PW * .05) / (PW * .45)), cz = clamp((z - PH * .12) / (PH * .38));
    return .125 + .035 * Math.pow(x / (PW / 2), 2) + .012 * (1 + Math.sin(x * 1.1 + z * .4)) * (.5 - z / PH) + .62 * Math.pow(cx * cz, 2.1) + .05 * Math.pow(clamp(-z / (PH / 2)), 3);
  };
  const pg = new THREE.PlaneGeometry(PW, PH, 100, 160);
  { const p = pg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = -p.getY(i); p.setXYZ(i, x, lift(x, z), z); } pg.computeVertexNormals(); }
  const paperTone = noiseTex(512, 512, { scale: 70, oct: 5, seed: 21, contrast: .5, base: .5 });
  const page = new THREE.Mesh(pg, new THREE.MeshStandardMaterial({ map: tex, color: new THREE.Color(0xece1cd), roughness: .86, metalness: 0, bumpMap: pbump, bumpScale: .55 }));
  const under = new THREE.Mesh(pg, new THREE.MeshStandardMaterial({ color: 0xcfb791, roughness: .9, side: THREE.BackSide, bumpMap: paperTone, bumpScale: .3 }));
  under.position.y = -.004;
  const paperG = new THREE.Group(); paperG.add(page, under); g.add(paperG); shade(paperG);
  const agedMap = noiseTex(512, 512, { scale: 120, oct: 6, seed: 22, contrast: .9, base: .62, srgb: true });
  const aged = new THREE.MeshStandardMaterial({ color: 0xcfc2aa, map: agedMap, roughness: .9, bumpMap: paperTone, bumpScale: .25 });
  for (let i = 0; i < 4; i++) {
    const s = new THREE.Mesh(new RoundedBoxGeometry(PW * (1 - i * .01), .018, PH * (1 - i * .008), 1, .006), aged);
    s.position.set((r() - .5) * .35, .012 + i * .022 - .0, (r() - .5) * .3); s.rotation.y = (r() - .5) * .09 + (i === 1 ? .05 : 0); s.position.y = .085 - i * .02;
    s.receiveShadow = true; s.castShadow = true; g.add(s);
  }

  // ---------------- props: a closed leather book, a brass inkwell, a dip pen
  const leatherMap = noiseTex(512, 512, { scale: 30, oct: 6, seed: 31, contrast: 1.4, base: .5, srgb: true });
  const leatherB = noiseTex(512, 512, { scale: 6, oct: 4, seed: 32, contrast: 2, base: .5 });
  const leather = new THREE.MeshPhysicalMaterial({ color: 0x5a2a1a, map: leatherMap, bumpMap: leatherB, bumpScale: .6, roughness: .62, clearcoat: .2, clearcoatRoughness: .5, envMap: env, envMapIntensity: .25 });
  const book = new THREE.Group(); book.position.set(-7.4, 0, -5.4); book.rotation.y = .42; g.add(book);
  { const c1 = new THREE.Mesh(new RoundedBoxGeometry(5.2, .16, 6.8, 2, .05), leather); c1.position.y = .08; book.add(c1);
    const c2 = c1.clone(); c2.position.y = 1.02; book.add(c2);
    const blk = new THREE.Mesh(new THREE.BoxGeometry(4.95, .8, 6.5), aged); blk.position.set(.06, .55, 0); book.add(blk);
    const sp = new THREE.Mesh(new THREE.CylinderGeometry(.55, .55, 6.8, 24, 1, false, Math.PI, Math.PI), leather); sp.rotation.x = Math.PI / 2; sp.position.set(-2.55, .55, 0); book.add(sp);
    for (const z of [-2.2, -.7, .8, 2.3]) { const band = new THREE.Mesh(new THREE.TorusGeometry(.57, .05, 8, 24, Math.PI), brass); band.rotation.y = Math.PI / 2; band.rotation.z = Math.PI / 2; band.position.set(-2.55, .55, z); book.add(band); } }
  // second, thinner book on top, turned
  { const b2 = new THREE.Group(); b2.position.set(-.2, 1.1, .3); b2.rotation.y = -.25; book.add(b2);
    const c = new THREE.Mesh(new RoundedBoxGeometry(4.4, .12, 5.8, 2, .04), leather); c.material = leather.clone(); c.material.color.set(0x23301f); c.position.y = .06; b2.add(c);
    const c2 = c.clone(); c2.position.y = .58; b2.add(c2);
    const blk = new THREE.Mesh(new THREE.BoxGeometry(4.2, .42, 5.6), aged); blk.position.set(.05, .32, 0); b2.add(blk); }
  shade(book);

  const ink = new THREE.Group(); ink.position.set(9.8, 0, -5.6); g.add(ink);
  { const prof = [[0, 0], [1.05, 0], [1.12, .06], [1.12, .16], [1.0, .24], [.98, .7], [1.05, .82], [.9, .95], [.5, 1.02], [.42, 1.18], [.5, 1.24], [.5, 1.3], [.36, 1.3], [.34, 1.06], [0, 1.06]]
      .map(([x, y]) => new THREE.Vector2(x, y));
    const body = new THREE.Mesh(new THREE.LatheGeometry(prof, 64), brass); ink.add(body);
    const well = new THREE.Mesh(new THREE.CircleGeometry(.35, 32), obs); well.rotation.x = -Math.PI / 2; well.position.y = 1.16; ink.add(well);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.5, .12, 64), obs); base.position.y = -.0; ink.add(base); body.position.y = .12; well.position.y = 1.28; }
  shade(ink);
  const pen = new THREE.Group(); pen.position.set(4.4, .1, 2.2); pen.rotation.set(0, -.62, 0); g.add(pen);
  { const lac = new THREE.MeshPhysicalMaterial({ color: 0x0b0a0a, roughness: .25, clearcoat: 1, clearcoatRoughness: .08, envMap: env, envMapIntensity: 1 });
    const holder = new THREE.Mesh(new THREE.CylinderGeometry(.075, .095, 3.2, 32), lac); holder.rotation.z = Math.PI / 2; holder.position.x = .3; pen.add(holder);
    const fer = new THREE.Mesh(new THREE.CylinderGeometry(.1, .085, .55, 32), brass); fer.rotation.z = Math.PI / 2; fer.position.x = -1.5; pen.add(fer);
    const nib = new THREE.Mesh(new THREE.ConeGeometry(.08, .7, 24, 1, false, 0, Math.PI), gold); nib.rotation.z = Math.PI / 2; nib.position.x = -2.1; nib.scale.z = .35; pen.add(nib); }
  shade(pen);
  const candle = new THREE.Group(); candle.position.set(-10.5, 0, -7.5); g.add(candle);
  { const prof = [[0, 0], [1.0, 0], [1.05, .1], [.9, .22], [.35, .4], [.22, 1.1], [.3, 1.5], [.2, 1.9], [.3, 2.1], [.55, 2.2], [.58, 2.3], [.3, 2.32], [0, 2.32]].map(([x, y]) => new THREE.Vector2(x, y));
    candle.add(new THREE.Mesh(new THREE.LatheGeometry(prof, 48), brass));
    const wax = new THREE.Mesh(new THREE.CylinderGeometry(.26, .27, 1.7, 32), new THREE.MeshPhysicalMaterial({ color: 0xe8dcc4, roughness: .55, transmission: 0, sheen: .4 })); wax.position.y = 3.15; candle.add(wax);
    const flame = new THREE.Mesh(new THREE.SphereGeometry(.09, 16, 12), M.emissive(0xffb468, 5)); flame.scale.set(1, 2.4, 1); flame.position.y = 4.2; candle.add(flame);
    const pl = new THREE.PointLight(0xffb070, 9, 0, 2); pl.position.y = 4.3; candle.add(pl); }
  shade(candle);

  // ---------------- the mathematics: solid gold type rising out of the page
  const P = (px, py) => [(px / 3200 - .5) * PW, (py / 5084 - .5) * PH];
  const items = [
    { s: '1742', f: 'serifB', size: .78, from: P(1600, 130), to: [-.6, 1.35, -4.7], at: B.l1 + .02, dur: 1.4 },
    { s: '4 = 2 + 2', f: 'serif', size: .42, from: [-1.7, -1.2], to: [-1.7, 2.55, -1.2], at: B.gold - .3, dur: 1.15 },
    { s: '6 = 3 + 3', f: 'serif', size: .42, from: [1.75, -1.5], to: [1.75, 2.5, -1.5], at: B.gold + .27, dur: 1.15 },
    { s: '8 = 3 + 5', f: 'serif', size: .38, from: [-1.8, 1.0], to: [-1.8, 1.4, 1.0], at: B.gold + .84, dur: 1.1 },
    { s: '10 = 5 + 5', f: 'serif', size: .38, from: [1.3, 1.6], to: [2.1, 1.38, 1.25], at: B.gold + 1.4, dur: 1.1 },
  ].map(it => {
    const m = new THREE.Mesh(text3d(it.s, { f: it.f, size: it.size, depth: it.size * .18, bevel: it.size * .011, curve: 9 }), gold);
    m.castShadow = true; g.add(m);
    const y0 = lift(it.from[0], it.from[1]) + it.size * .13 + .01;
    return { ...it, m, p0: new THREE.Vector3(it.from[0], y0, it.from[1]), p1: new THREE.Vector3(...it.to), ph: r() * 6.28 };
  });

  // ---------------- light: a low warm sun raking across from the left, a cool rim from behind
  const key = keySpot(0xffcf98, 640, { angle: .5, penumbra: .65, decay: 1.4, near: 3, far: 60, mapSize: 2048, bias: -.0002 });
  key.position.set(-15, 6.2, -2.5); key.target.position.set(.6, .2, .3); g.add(key, key.target);
  const rim = new THREE.SpotLight(0xa8ccff, 170, 0, .32, .8, 1.4); rim.position.set(6, 8, -12); rim.target.position.set(0, 2, -.5); g.add(rim, rim.target);
  const fill = new THREE.HemisphereLight(0x324558, 0x07080a, .5); g.add(fill);
  const D = 260, dust = dofPoints(D, { maxPx: 24 }); g.add(dust);
  const dd = []; for (let i = 0; i < D; i++) dd.push([lerp(-9, 3, r()), .3 + r() * 5, -3.5 + r() * 7, r() * 6.28]);
  { const { C, S, A } = dust.userData; for (let i = 0; i < D; i++) { C.set([1.2, 1.0, .75], i * 3); S[i] = .006 + r() * .01; A[i] = .25 + r() * .4; } }

  const fog = new THREE.FogExp2(0x05070a, .035);
  const tgt = new THREE.Vector3(), drift = new THREE.Vector3();
  return {
    g, t0: B.l1 - .2, t1: B.l2,
    update(t) {
      scene.fog = fog; scene.background.setRGB(.004, .005, .008);
      camera.fov = 34;
      // a low glide: from the date at the head of the page, down across the letter to the worked examples
      const c = spline(t, [[B.l1 - .2, -3.4, 2.9, -.6], [B.gold, -2.6, 2.45, 6.4], [B.l2, .55, 2.15, 8.9]]);
      const l = spline(t, [[B.l1 - .2, -.6, .9, -4.6], [B.gold, -.4, 1.45, -.6], [B.l2, .3, 1.75, -.1]]);
      camera.position.set(c[0], c[1], c[2]); tgt.set(l[0], l[1], l[2]); camera.lookAt(tgt);
      for (const it of items) {
        const u = clamp((t - it.at) / it.dur), e = eio(u), ey = eo(u), up = eio(u / .5);
        it.m.visible = t > it.at - .05;
        it.m.position.lerpVectors(it.p0, it.p1, e); it.m.position.y = lerp(it.p0.y, it.p1.y, ey) + Math.sin(t * 1.1 + it.ph) * .03 * u;
        if (it.s === '1742') { const k = eio((t - B.gold + .55) / 1.3); it.m.position.add(drift.set(-.4, 5.5, -2.5).multiplyScalar(k)); it.m.visible = it.m.visible && k < .999; }
        // stands up out of the page and turns gently to the lens
        const yaw = Math.atan2(camera.position.x - it.m.position.x, camera.position.z - it.m.position.z) * .35 * up;
        it.m.rotation.set(lerp(-Math.PI / 2, -.06, up), yaw, Math.sin(t * .7 + it.ph) * .03 * u, 'YXZ');
      }
      // focus pulls from the date to the equations
      const fA = camera.position.distanceTo(items[0].m.position), fB = camera.position.distanceTo(tgt);
      const focus = lerp(fA, fB, ss(B.gold - .6, B.gold + .4, t));
      bokeh.enabled = true; bokeh.uniforms.focus.value = focus; bokeh.uniforms.aperture.value = .0024; bokeh.uniforms.maxblur.value = .009;
      { const { P: PP } = dust.userData; for (let i = 0; i < D; i++) { const [x, y, z, ph] = dd[i]; PP.set([x + t * .12 + Math.sin(t * .3 + ph) * .2, y + Math.sin(t * .23 + ph) * .25, z + Math.cos(t * .19 + ph) * .2], i * 3); } dust.dirty(); dust.lens(34, focus, .05); }
      key.intensity = 640 * (.35 + .65 * ss(B.l1 - .2, B.l1 + .9, t));
      bloom.strength = .45; bloom.threshold = .7; bloom.radius = .55;
      renderer.toneMappingExposure = 1.12;
      grade.uniforms.uFade.value = 1 - ss(B.l1 - .2, B.l1 + .35, t) + ss(B.l2 - .2, B.l2, t);
    },
  };
}

// ------------------------------------------------------------------ 3 · the well: an endless shaft of stone, his question cut into it
export function tower8(B) {
  const g = new THREE.Group();
  const r = rng(1690);
  const env = studioEnv({ key: 0xffe0b8, keyK: 1.2, rim: 0xa8d4ff, rimK: 1, fillK: .2 });
  const A = 5.6, CH = 1.3, DEP = 1.1, YT = 330;           // half-width, course height, block depth, top
  const sMap = noiseTex(512, 512, { scale: 36, oct: 4, seed: 41, contrast: 1.5, base: .52, srgb: true });
  const sBump = noiseTex(512, 512, { scale: 56, oct: 3, seed: 42, contrast: 1.5, base: .5 });
  const stone = M.stone(sMap, sBump); stone.color.set(0x67686b); stone.bumpScale = .55; stone.envMap = env; stone.envMapIntensity = .08;
  stone.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
      { vec3 sp = position; vec2 off = vec2(.37, .11);
        #ifdef USE_INSTANCING
          sp *= vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz));
          off = fract(instanceMatrix[3].xz * .173 + instanceMatrix[3].y * .0713) * 9.;
        #endif
        vec3 an = abs(normal);
        vec2 bu = (an.x > an.y && an.x > an.z) ? sp.zy : (an.y > an.z ? sp.xz : sp.xy);
        bu = bu * .2 + off;
        #ifdef USE_MAP
          vMapUv = bu;
        #endif
        #ifdef USE_BUMPMAP
          vBumpMapUv = bu;
        #endif
      }`);
  };
  stone.customProgramCacheKey = () => 'stone-boxuv';

  // ashlar courses, running bond, a few stones standing proud
  const blocks = [];
  const nRows = Math.ceil((YT + 4) / CH);
  const inscribed = [];
  // inscription slots first: wall, course, and the stretch of wall the lintel occupies
  const evens = [12, 28, 100, 98, 64, 246, 1000, 30, 52, 88, 128, 210, 360, 500, 74, 900, 2024, 46, 168, 330, 742, 1746, 60, 3000, 4096, 222, 116, 18, 390, 640, 10000, 76, 150, 812];
  const LL = 4.6;
  const slots = evens.map((n, i) => { const w = [1, 0, 3, 2][i % 4], y = i === 0 ? 12 : 3.4 + i * 2.5 + (r() - .5) * .8, along = i === 0 ? .2 : (r() - .5) * (2 * A - 4.4);
    const row = Math.round((y + 2 - CH / 2) / CH); return { n, w, row, along }; });
  const busy = (w, k, a, b) => slots.find(s => s.w === w && s.row === k && b > s.along - LL / 2 - .05 && a < s.along + LL / 2 + .05);
  for (let w = 0; w < 4; w++) for (let k = 0; k < nRows; k++) {
    const y = -2 + k * CH + CH / 2;
    let x = -A - 1 + ((k % 2) ? 1.3 : 0) + r() * .4;
    while (x < A + 1) {
      const len = 1.9 + r() * 1.6, cx = x + len / 2;
      const out = r() < .12 ? .12 + r() * .22 : r() * .06;
      const tone = .72 + r() * .34 - (r() < .06 ? .25 : 0), tilt = (r() - .5) * .012;
      const sl = busy(w, k, x, x + len);
      const pieces = sl ? [[x, sl.along - LL / 2 - .035], [sl.along + LL / 2 + .035, x + len]] : [[x, x + len]];
      for (const [a, b] of pieces) if (b - a > .05) blocks.push({ w, y, cx: (a + b) / 2, len: b - a, out: sl ? Math.min(out, .06) : out, tilt, tone });
      x += len + .07;
    }
  }
  // place the wall: wall w faces the shaft centre
  const wallPos = (w, along, y, depthIn) => {
    const d = A + DEP / 2 - depthIn;
    return w === 0 ? new THREE.Vector3(along, y, -d) : w === 1 ? new THREE.Vector3(d, y, along) : w === 2 ? new THREE.Vector3(-along, y, d) : new THREE.Vector3(-d, y, -along);
  };
  const wallRot = w => [0, -Math.PI / 2, Math.PI, Math.PI / 2][w];
  const bg = new RoundedBoxGeometry(1, CH - .07, DEP, 1, .05);
  const inst = new THREE.InstancedMesh(bg, stone, blocks.length), o = new THREE.Object3D(), cc = new THREE.Color();
  blocks.forEach((b, i) => {
    o.position.copy(wallPos(b.w, b.cx, b.y, b.out)); o.rotation.set(b.tilt, wallRot(b.w), b.tilt * .5); o.scale.set(b.len, 1, 1); o.updateMatrix();
    inst.setMatrixAt(i, o.matrix); inst.setColorAt(i, cc.setRGB(b.tone, b.tone * .97, b.tone * .93));
  });
  inst.castShadow = true; inst.receiveShadow = true; inst.frustumCulled = false; g.add(inst);
  // dark joints behind the stones
  const backM = new THREE.MeshStandardMaterial({ color: 0x0b0a09, roughness: 1 });
  for (let w = 0; w < 4; w++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(2 * A + 2.4, YT + 6), backM); p.position.copy(wallPos(w, 0, YT / 2 - 2, -DEP / 2 + .02)); p.rotation.y = wallRot(w); g.add(p); }
  // the floor of the well, wet stone
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(2 * A, 2 * A), new THREE.MeshPhysicalMaterial({ color: 0x1a1816, roughness: .3, metalness: 0, clearcoat: .6, envMap: env, envMapIntensity: .3 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -2; floor.receiveShadow = true; g.add(floor);

  // inscriptions: Goldbach sums in gold, set into stones up the walls
  const gold = M.gold(); gold.envMap = env; gold.envMapIntensity = 1; gold.roughness = .55;
  const words = [];
  for (const sl of slots) {
    const n = sl.n, ps = []; for (let p = 3; p <= n / 2; p++) if (isPrime(p) && isPrime(n - p)) ps.push(p);
    const p = ps[Math.floor(r() * Math.min(ps.length, 6))] ?? ps[0];
    const str = `${n} = ${p} + ${n - p}`, size = Math.min(.5, 3.9 / (str.length * .6));
    const m = new THREE.Mesh(text3d(str, { f: 'serif', size, depth: .05, bevel: .005, curve: 6 }), gold);
    const yy = -2 + sl.row * CH + CH / 2;
    // a dressed lintel stone carries the inscription
    const lin = new THREE.Mesh(new RoundedBoxGeometry(LL, CH - .07, DEP, 2, .05), stone);
    lin.position.copy(wallPos(sl.w, sl.along, yy, .08)); lin.rotation.y = wallRot(sl.w); g.add(lin); lin.castShadow = lin.receiveShadow = true;
    m.position.copy(wallPos(sl.w, sl.along, yy - .02, .08 + DEP / 2 + .03)); m.rotation.y = wallRot(sl.w); m.castShadow = true; g.add(m);
    words.push(m); inscribed.push(lin);
  }

  // light: warm late sun falls in from the mouth and rakes one wall; cool sky fills the rest
  const key = keySpot(0xffd2a0, 1300, { angle: .22, penumbra: .5, decay: 1.25, near: 10, far: 160, mapSize: 2048, bias: -.0003 });
  g.add(key, key.target);
  const sky = new THREE.SpotLight(0x9fbce6, 900, 0, .09, .9, 1.1); g.add(sky, sky.target);
  const hemi = new THREE.HemisphereLight(0x2c3d52, 0x050506, .32); g.add(hemi);
  // the mouth of the well, far above: a square of sky that the camera never reaches
  // far above, warm light pours in like an open doorway: a soft radial glow, never a hard white square
  const glowMat = (c, k, tight) => new THREE.ShaderMaterial({ uniforms: { uC: { value: new THREE.Color(c).multiplyScalar(k) }, uT: { value: tight } }, fog: false, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uC; uniform float uT; varying vec2 vU; void main(){ vec2 d = vU - .5; float r2 = dot(d, d); float a = exp(-r2 * uT) * .85 + exp(-r2 * uT * .2) * .15; a *= smoothstep(.25, .12, r2); gl_FragColor = vec4(uC * a, 1.); }' });
  const mouth = new THREE.Mesh(new THREE.PlaneGeometry(2 * A, 2 * A), glowMat(0xffc98a, .75, 16)); mouth.rotation.x = Math.PI / 2; mouth.position.y = YT - 4; g.add(mouth);
  // the veil of that light in the haze around the vanishing point
  const veil = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), glowMat(0xffb877, .16, 26)); veil.material.depthTest = false; veil.renderOrder = 5; g.add(veil);
  const beam = shaft(1.0, 3.4, 60, 0xffdcb0, .03); g.add(beam);
  const beam2 = shaft(2.2, 4.5, 220, 0xffd7a8, .012); g.add(beam2);
  const D = 420, dust = dofPoints(D, { maxPx: 22 }); g.add(dust);
  const dd = []; for (let i = 0; i < D; i++) dd.push([(r() - .5) * 2 * A * .9, r() * 60, (r() - .5) * 2 * A * .9, r() * 6.28]);
  { const { C, S, A: AA } = dust.userData; for (let i = 0; i < D; i++) { C.set([1.0, 1.0, 1.05], i * 3); S[i] = .01 + r() * .015; AA[i] = .18 + r() * .25; } }

  const fog = new THREE.FogExp2(0x06080c, .0125);
  const up = new THREE.Vector3(), look = new THREE.Vector3();
  return {
    g, t0: B.l2, t1: B.now,
    update(t) {
      scene.fog = fog; scene.background.setRGB(.005, .007, .01);
      const lt = t - B.l2, T = B.now - B.l2;
      camera.fov = 50;
      // rise: slow at first beside the inscriptions, then pulled up the shaft, faster and faster, never arriving
      const yC = .2 + 2.6 * lt + 58 * Math.pow(ss(B.noone - .6, B.now + .6, t), 1.6);
      const cx = lerp(-2.2, -.2, ss(B.l2, B.now, t)), cz = lerp(1.6, .2, ss(B.l2, B.now, t));
      camera.position.set(cx, yC, cz);
      // pitch from across-the-shaft to straight up; the view turns slowly as it climbs
      const pitch = lerp(.86, 1.45, eio((lt - .2) / (T - .2)));
      const az = -.25 + lt * .22;
      look.set(Math.cos(az) * Math.cos(pitch), Math.sin(pitch), Math.sin(az) * Math.cos(pitch)).multiplyScalar(10).add(camera.position);
      up.set(-Math.cos(az) * Math.sin(pitch), Math.cos(pitch), -Math.sin(az) * Math.sin(pitch));
      up.applyAxisAngle(look.clone().sub(camera.position).normalize(), lt * .09);
      camera.up.copy(up); camera.lookAt(look);
      // the sun patch stays a little above the lens on the +x wall
      key.position.set(-A + .6, yC + 70, -2.5); key.target.position.set(A, yC + 14, .5);
      sky.position.set(0, yC + 190, 0); sky.target.position.set(0, yC, 0);
      beam.position.lerpVectors(key.position, key.target.position, .42); beam.lookAt(key.target.position); beam.rotateX(Math.PI / 2);
      beam2.position.set(0, yC + 140, 0);
      veil.position.set(0, YT - 6, 0); veil.quaternion.copy(camera.quaternion);
      { const { P } = dust.userData; for (let i = 0; i < D; i++) { const [x, y, z, ph] = dd[i]; P.set([x + Math.sin(t * .3 + ph) * .3, yC - 4 + ((y + t * 1.2) % 60), z + Math.cos(t * .27 + ph) * .3], i * 3); } dust.dirty(); dust.lens(50, 12, .02); }
      bokeh.enabled = false;
      bloom.strength = .5; bloom.threshold = .7; bloom.radius = .6;
      renderer.toneMappingExposure = .95;
      grade.uniforms.uFade.value = 1 - ss(B.l2, B.l2 + .3, t) + ss(B.now - .32, B.now - .02, t);
    },
  };
}
