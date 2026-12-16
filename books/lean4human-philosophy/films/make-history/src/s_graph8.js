// v8 · shots 6–7 in solid 3D.
// 6: the Lean statement is typed in metal type and sealed in a crystal of ice.
// 7: the map of 6,025 questions as a lit field of spheres; the dive; the first proof lights a node
//    from inside, a gold dial and "@you" are set around it; agents claim more; the map wakes.
import { TextGeometry } from 'three/examples/jsm/geometries/TextGeometry.js';
import { LineSegments2 } from 'three/examples/jsm/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/examples/jsm/lines/LineSegmentsGeometry.js';
import { LineMaterial } from 'three/examples/jsm/lines/LineMaterial.js';
import { THREE, scene, camera, bloom, bokeh, grade, renderer, toScreen, glowTex, canvasTex, rng, gauss, clamp, lerp, ss, eo, ei, eio, pulse, spline, W, H, text3d, font, M, studioEnv, makeEnv, keySpot, shade, noiseTex, dofPoints, ribbons } from './core.js';

// one glyph as solid type with its origin at the pen position on the baseline, so a row keeps the font's own advance
const _gg = new Map();
function glyph(ch, f, size, depth, bevel) {
  const k = [ch, f, size, depth, bevel].join('|'); if (_gg.has(k)) return _gg.get(k);
  const g = new TextGeometry(ch, { font: font(f), size, depth, curveSegments: 6, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * .6, bevelSegments: 2 });
  g.translate(0, 0, -depth / 2); g.computeVertexNormals(); _gg.set(k, g); return g;
}
const adv = (ch, f, size) => { const F = window.FONTS[f], gl = F.glyphs[ch]; return (gl ? gl.ha : F.resolution * .6) * size / F.resolution; };
// a row of glyph meshes, centred on x; returns the meshes so each can be animated
function typeRow(str, f, size, depth, bevel, mat) {
  const g = new THREE.Group(), ms = []; let x = 0;
  for (const ch of str) { if (ch !== ' ') { const m = new THREE.Mesh(glyph(ch, f, size, depth, bevel), mat); m.position.x = x; g.add(m); ms.push(m); } x += adv(ch, f, size); }
  for (const m of ms) m.position.x -= x / 2;
  return { g, ms, width: x };
}
// per-instance emission on a lit instanced mesh
function instEm(mesh, n) {
  const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); mesh.geometry.setAttribute('aEm', a);
  mesh.material.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aEm;\nvarying vec3 vEm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvEm = aEm;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vEm;').replace('vec3 totalEmissiveRadiance = emissive;', 'vec3 totalEmissiveRadiance = emissive + vEm;');
  };
  mesh.material.customProgramCacheKey = () => 'instEm-' + mesh.material.type;
  return a;
}

// ------------------------------------------------------------------ 6 · a question becomes a precise, frozen target
export function frozen8(B) {
  const g = new THREE.Group();
  const env = studioEnv({ key: 0xe6f6ff, keyK: 2.2, rim: 0x9fd8ff, rimK: 1.7, fill: 0x16222b, fillK: .45 });
  const LINES = ['theorem goldbach :', '  ∀ n : ℕ, 2 < n → Even n →', '    ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ n = p + q'];
  const F = 'monoM', S = .42, DEP = .15, BEV = .016, LH = S * 1.72, A = adv('M', F, S);
  const ncol = Math.max(...LINES.map(l => [...l].length));
  const base = {
    kw: () => M.gold(),
    ty: () => new THREE.MeshPhysicalMaterial({ color: 0x86c8f2, metalness: .85, roughness: .32, clearcoat: .6, clearcoatRoughness: .1 }),
    tx: () => new THREE.MeshPhysicalMaterial({ color: 0xe8edf1, metalness: 1, roughness: .34, clearcoat: .5, clearcoatRoughness: .1 }),
  };
  const text = new THREE.Group(); g.add(text);
  const chars = []; let k = 0;
  LINES.forEach((l, row) => {
    let c = 0;
    for (const tok of l.split(/(\s+)/)) {
      const kind = /^(theorem|∀|∃)$/.test(tok) ? 'kw' : /^(ℕ,?|Nat\.Prime|Even)$/.test(tok) ? 'ty' : 'tx';
      for (const ch of tok) {
        if (ch !== ' ') {
          const mat = base[kind](); mat.envMap = env; mat.envMapIntensity = 1.3; mat.emissive = new THREE.Color(0x6fc8ff); mat.emissiveIntensity = 0;
          const m = new THREE.Mesh(glyph(ch, F, S, DEP, BEV), mat); m.castShadow = true;
          m.position.set((c - ncol / 2) * A, (1 - row) * LH - S * .36, 0);
          chars.push({ m, k, p: m.position.clone() }); text.add(m);
        }
        c++; k++;
      }
    }
  });
  const total = k;
  const cursor = new THREE.Mesh(new THREE.BoxGeometry(A * .8, S * 1.02, DEP), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x9fe4ff, emissiveIntensity: 1.6 })); text.add(cursor);
  text.rotation.x = -.05;
  // floor: dark slate that takes the type's shadow
  const nb = noiseTex(512, 512, { scale: 48, oct: 5, seed: 9, contrast: 1.3, repeat: 6 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(240, 240), new THREE.MeshStandardMaterial({ color: 0x020304, roughness: .82, metalness: .1, bumpMap: nb, bumpScale: .6, envMap: env, envMapIntensity: .35 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -3.3; floor.receiveShadow = true; g.add(floor);
  // the crystal: a hexagonal prism with pointed ends, grown left to right around the statement
  const prof = [new THREE.Vector2(0, -11.2), new THREE.Vector2(2.3, -8.5), new THREE.Vector2(2.3, 8.5), new THREE.Vector2(0, 11.2)];
  const cgeo = new THREE.LatheGeometry(prof, 6); cgeo.rotateZ(-Math.PI / 2);
  const clip = new THREE.Plane(new THREE.Vector3(-1, 0, 0), -12);
  const ice = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: .04, transmission: 1, thickness: 2.5, ior: 1.0, attenuationColor: new THREE.Color(0x9fdcff), attenuationDistance: 3, clearcoat: 1, clearcoatRoughness: .03, specularIntensity: 1, envMap: env, envMapIntensity: 1.2, flatShading: true, clippingPlanes: [clip] });
  const crystal = new THREE.Mesh(cgeo, ice); crystal.rotation.x = .52; crystal.castShadow = true; g.add(crystal);
  // the freezing front: a thin hexagonal ring of cold light riding the clip plane
  const front = new THREE.Mesh(new THREE.TorusGeometry(1, .018, 6, 6), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xbff0ff, emissiveIntensity: 2.4 }));
  front.geometry.rotateY(Math.PI / 2); g.add(front);
  // light: cool key from above-front with shadow, ice rim behind, a low warm kicker for the gold
  const key = keySpot(0xeaf6ff, 320, { angle: .4, penumbra: 1, near: 8, far: 80, mapSize: 2048 }); key.position.set(-6, 26, 12); key.target.position.set(-1.2, 0, 0);
  const fillF = new THREE.DirectionalLight(0xcfe6ff, .55); fillF.position.set(-2, 3, 12); g.add(fillF); g.add(key, key.target);
  const rim = new THREE.SpotLight(0x8fd0ff, 900, 0, .45, .7, 1.4); rim.position.set(9, 9, -26); rim.target.position.set(0, 0, 0); g.add(rim, rim.target);
  g.add(new THREE.HemisphereLight(0x1d2a36, 0x050607, .5));
  // frost in the air
  const r = rng(21), D = 380, dust = dofPoints(D, { maxPx: 22 });
  const dd = []; for (let i = 0; i < D; i++) dd.push([(r() - .5) * 40, -3 + r() * 12, -14 + r() * 26, r() * 6.28]);
  { const { C, S: SZ, A: AL } = dust.userData; for (let i = 0; i < D; i++) { C.set([.9, 1.1, 1.25], i * 3); SZ[i] = .02 + r() * .03; AL[i] = .2 + r() * .4; } }
  g.add(dust);
  const fog = new THREE.FogExp2(0x05080b, .03);
  const T0 = B.l9 + .1, T1 = B.frozen - .45;
  return [{
    g, t0: B.graph, t1: B.six,
    update(t) {
      scene.fog = fog; scene.background.setRGB(.005, .008, .011);
      renderer.localClippingEnabled = true;
      const c = spline(t, [[B.graph, -6.5, 1.3, 17.5, -2.8], [B.prec, -3, 1.1, 17, -1.4], [B.frozen - .3, 2, 2.4, 19, .3], [B.six - .6, 7, 3.6, 21, .2], [B.six, 3, 2, 9, 0]]);
      camera.fov = 36; camera.position.set(c[0], c[1], c[2]); camera.lookAt(c[3], -.2, 0);
      // typing: each glyph is struck in, hot, then cools
      let next = null;
      for (const ch of chars) {
        const tk = T0 + ch.k / total * (T1 - T0), u = clamp((t - tk) / .16);
        ch.m.visible = t >= tk;
        const s = Math.max(1e-3, eo(u)); ch.m.scale.set(s, s, s);
        ch.m.position.set(ch.p.x, ch.p.y, ch.p.z + .45 * (1 - eo(u)));
        ch.m.material.emissiveIntensity = t >= tk ? .2 * (1 - ss(0, .5, t - tk)) + .05 : 0;
        if (t < tk && !next) next = ch;
      }
      const typing = t > T0 - .3 && t < B.frozen;
      cursor.visible = typing && (t * 2.4) % 1 < .62;
      if (next) cursor.position.set(next.p.x + A * .42, next.p.y + S * .36, 0); else { const l = chars[chars.length - 1]; cursor.position.set(l.p.x + A * 1.42, l.p.y + S * .36, 0); }
      // freezing: the crystal sweeps across from left to right
      const fu = eo(clamp((t - B.frozen + .05) / .95));
      const fx = lerp(-11.6, 11.6, fu);
      clip.constant = fx; crystal.visible = fu > 0;
      const rad = 2.3 * clamp((11.2 - Math.abs(fx)) / 2.7);
      front.visible = fu > 0 && fu < .999; front.position.set(fx, 0, 0); front.rotation.set(.52 + Math.PI / 6, 0, 0); front.scale.set(1, rad, rad);
      front.material.emissiveIntensity = 1.3 * (1 - ss(.85, 1, fu));
      // shrink into a single point as the map arrives
      const sh = ei(clamp((t - (B.six - .6)) / .6)), sc = 1 - .97 * sh;
      for (const o of [text, crystal, front]) o.scale.setScalar(o === front ? 1 : sc);
      front.scale.set(sc, rad * sc, rad * sc);
      { const { P } = dust.userData; for (let i = 0; i < D; i++) { const [x, y, z, ph] = dd[i]; P.set([x + Math.sin(t * .3 + ph) * .5, y + Math.cos(t * .23 + ph) * .3, z], i * 3); } dust.dirty(); dust.lens(36, camera.position.length(), .03); }
      bokeh.enabled = true; bokeh.uniforms.focus.value = camera.position.length(); bokeh.uniforms.aperture.value = .00005; bokeh.uniforms.maxblur.value = .005;
      bloom.strength = .4; bloom.threshold = .8; bloom.radius = .6;
      renderer.toneMappingExposure = 1.08;
      grade.uniforms.uFade.value = Math.max(1 - ss(B.graph, B.graph + .5, t), ss(B.six - .3, B.six, t) * .9);
    },
  }];
}


// crystal shading: per-instance emission, plus light from a low sun passing through the crystal toward the lens
// (strongest on the shaded facets and toward the tip), tinted per instance
function crysShade(mesh, n, U) {
  const aEm = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3), aTr = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3);
  mesh.geometry.setAttribute('aEm', aEm); mesh.geometry.setAttribute('aTr', aTr);
  mesh.material.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aEm, aTr;\nvarying vec3 vEm, vTr;\nvarying float vH;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvEm = aEm; vTr = aTr; vH = clamp((position.y + 1.2) / 4.6, 0., 1.);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vEm, vTr;\nvarying float vH;\nuniform vec3 uSunV, uSunC;')
      .replace('vec3 totalEmissiveRadiance = emissive;', 'vec3 totalEmissiveRadiance = emissive + vEm;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{ vec3 d = normalize(-vViewPosition); float bl = .15 + .85 * pow(max(dot(d, uSunV), 0.), 2.); float sd = 1. - max(dot(normal, uSunV), 0.); totalEmissiveRadiance += vTr * uSunC * bl * (.3 + .7 * sd) * (.25 + .75 * vH * vH); }');
  };
  mesh.material.customProgramCacheKey = () => 'crys8';
  return [aEm, aTr];
}
// ------------------------------------------------------------------ 7 · the map, the call: a landscape of crystals
// Every question is a crystal standing on dark ground. Ridges rise where a field is dense, and a low warm light rakes
// across them so every spire throws a long shadow. Open questions are obsidian, known results deep emerald.
// The first proof flies in as a small ice crystal and lights one open crystal from inside; a gold dial and "@you"
// are set in the ground around it; agents land on more; the wave of "make history" crosses the land.
export function galaxy8(B, label) {
  const g = new THREE.Group();
  const NODES = window.NODES, SUBJ = window.SUBJ, N = NODES.length;
  const r = rng(5), Y = new THREE.Vector3(0, 1, 0);
  // ---- layout: spiral arms by subject, laid on the ground
  const count = {}; NODES.forEach(n => { const s = n[1] < SUBJ.length && n[1] >= 0 ? n[1] : -1; count[s] = (count[s] || 0) + 1; });
  const order = Object.keys(count).map(Number).filter(s => s >= 0).sort((a, b) => count[b] - count[a]);
  const armSeg = {}, arms = [[], [], []]; order.forEach((s, k) => arms[k % 3].push(s));
  arms.forEach((ss2, a) => { const tot = ss2.reduce((x, s) => x + count[s], 0); let u = .06; for (const s of ss2) { const sp = .92 * count[s] / tot; armSeg[s] = [a, u, u + sp]; u += sp; } });
  const armPt = (a, u) => { const th = a * 2.0944 + 3.4 * u, rho = 46 + 440 * u; return new THREE.Vector3(Math.cos(th) * rho, 0, Math.sin(th) * rho); };
  const center = {}; for (const s in armSeg) { const [a, u0, u1] = armSeg[s]; center[s] = armPt(a, (u0 + u1) / 2); }
  const PX = new Float32Array(N), PZ = new Float32Array(N), stat = new Uint8Array(N), subj = new Int16Array(N);
  NODES.forEach((n, i) => {
    const s = n[1] < SUBJ.length && n[1] >= 0 ? n[1] : -1; subj[i] = s; stat[i] = n[0];
    if (s < 0) { const a = r() * 6.283, rad = r() < .62 ? Math.abs(gauss(r)) * 56 : 60 + r() * 440; PX[i] = Math.cos(a) * rad; PZ[i] = Math.sin(a) * rad; }
    else { const [a, u0, u1] = armSeg[s], u = lerp(u0, u1, r()), c = armPt(a, u), sg = 9 + 26 * u; PX[i] = c.x + gauss(r) * sg; PZ[i] = c.z + gauss(r) * sg; }
  });
  // ---- terrain: ridges where the field is dense, plus a slow swell
  const GS = 2600, GN = 320, C = GS / GN, GW = GN + 1, hgt = new Float32Array(GW * GW);
  {
    const den = new Float32Array(GW * GW), tmp = new Float32Array(GW * GW);
    for (let i = 0; i < N; i++) { const gx = Math.round((PX[i] / GS + .5) * GN), gz = Math.round((PZ[i] / GS + .5) * GN); if (gx >= 0 && gx < GW && gz >= 0 && gz < GW) den[gz * GW + gx]++; }
    const R = 8, w = []; for (let k = -R; k <= R; k++) w.push(Math.exp(-k * k / (2 * 2.6 * 2.6)));
    for (let z = 0; z < GW; z++) for (let x = 0; x < GW; x++) { let s = 0; for (let k = -R; k <= R; k++) { const xx = x + k; if (xx >= 0 && xx < GW) s += den[z * GW + xx] * w[k + R]; } tmp[z * GW + x] = s; }
    for (let z = 0; z < GW; z++) for (let x = 0; x < GW; x++) { let s = 0; for (let k = -R; k <= R; k++) { const zz = z + k; if (zz >= 0 && zz < GW) s += tmp[zz * GW + x] * w[k + R]; } den[z * GW + x] = s; }
    let mx = 0; for (let k = 0; k < den.length; k++) mx = Math.max(mx, den[k]);
    for (let z = 0; z < GW; z++) for (let x = 0; x < GW; x++) {
      const wx = x * C - GS / 2, wz = z * C - GS / 2;
      hgt[z * GW + x] = 24 * (1 - Math.exp(-den[z * GW + x] / (mx * .15))) + 8 * Math.sin(wx * .0055 + 1.3) * Math.cos(wz * .007 - .4) + 3.4 * Math.sin((wx + wz) * .016) + 1.5 * Math.sin((wx * .7 - wz) * .03 + 2);
    }
  }
  const hAt = (x, z) => { const fx = clamp((x / GS + .5) * GN, 0, GN - 1e-3), fz = clamp((z / GS + .5) * GN, 0, GN - 1e-3), ix = Math.floor(fx), iz = Math.floor(fz), u = fx - ix, v = fz - iz, k = iz * GW + ix;
    return lerp(lerp(hgt[k], hgt[k + 1], u), lerp(hgt[k + GW], hgt[k + GW + 1], u), v); };
  const nAt = (x, z) => new THREE.Vector3(hAt(x - 3, z) - hAt(x + 3, z), 6, hAt(x, z - 3) - hAt(x, z + 3)).normalize();
  const PY = new Float32Array(N); for (let i = 0; i < N; i++) PY[i] = hAt(PX[i], PZ[i]) - .6;
  const SR = new Float32Array(N), SH = new Float32Array(N), Q = [];
  { const qs = new THREE.Quaternion(), qt = new THREE.Quaternion(), ax = new THREE.Vector3(); for (let i = 0; i < N; i++) { SR[i] = .34 + .3 * r(); SH[i] = .6 + 1.4 * Math.pow(r(), 3) + .35 * r(); const n = nAt(PX[i], PZ[i]), dh = new THREE.Vector3(n.x, 0, n.z), a0 = r() * 6.283, d = new THREE.Vector3(Math.cos(a0), 0, Math.sin(a0)); if (dh.length() > .02) d.lerp(dh.normalize(), .7).normalize(); ax.crossVectors(Y, d).normalize(); qt.setFromAxisAngle(ax, .05 + .22 * r()); qs.setFromAxisAngle(Y, r() * 1.047); Q.push(qt.clone().multiply(qs)); } }
  // ---- the cast: Goldbach, the claimed node X, the directions of the shots
  const GB = NODES.findIndex(n => /^Strong Goldbach/.test(n[4]));
  const GP = new THREE.Vector3(PX[GB], hAt(PX[GB], PZ[GB]), PZ[GB]);
  const ntP = center[0].clone(), qiP = center[3].clone();
  const f = qiP.clone().sub(GP).setY(0).normalize(), side = new THREE.Vector3(-f.z, 0, f.x);
  const LD = f.clone().applyAxisAngle(Y, 1.15).multiplyScalar(Math.cos(.33)).add(new THREE.Vector3(0, Math.sin(.33), 0)).normalize();
  let X = -1, bestN = -1e9;
  for (let i = 0; i < N; i++) if (stat[i] === 0 && i !== GB) {
    const dx = PX[i] - GP.x, dz = PZ[i] - GP.z; if (dx * dx + dz * dz > 160 * 160) continue;
    let c = 0; for (let j = 0; j < N; j++) { const ex = PX[j] - PX[i], ez = PZ[j] - PZ[i]; if (ex * ex + ez * ez < 900) c += stat[j] === 0 ? 1 : -.4; }
    if (nAt(PX[i], PZ[i]).y < .975) c -= 60;
    if (c > bestN) { bestN = c; X = i; }
  }
  const XG = new THREE.Vector3(PX[X], hAt(PX[X], PZ[X]), PZ[X]), XT = XG.clone().add(new THREE.Vector3(0, 3.2, 0));
  const clearing = new Uint8Array(N); for (let i = 0; i < N; i++) if (Math.hypot(PX[i] - PX[X], PZ[i] - PZ[X]) < 5.6) clearing[i] = 1;
  let camOff = new THREE.Vector3(0, 9, -16), bestS = -1e9;
  for (let k = 0; k < 48; k++) for (const el of [.56, .68]) {
    const a = k / 48 * 6.283, D = 20, off = new THREE.Vector3(Math.cos(a) * Math.cos(el) * D, Math.sin(el) * D, Math.sin(a) * Math.cos(el) * D);
    const cp = XT.clone().add(off); let ok = true;
    for (let s = 1; s <= 12; s++) { const q = XT.clone().addScaledVector(off, s / 12); if (q.y < hAt(q.x, q.z) + 6) ok = false; }
    let clear = 1e9, crowd = 0; const V = off.clone().negate().normalize(), ol = off.lengthSq();
    for (let j = 0; j < N; j++) { if (j === X) continue; const pj = new THREE.Vector3(PX[j], PY[j] + 1.6 * SH[j], PZ[j]), q = pj.clone().sub(XT); const u = clamp(q.dot(off) / ol); if (u > .05) clear = Math.min(clear, q.distanceTo(off.clone().multiplyScalar(u)));
      const w = pj.sub(cp), z = w.dot(V); if (z > 4 && z < 90 && w.lengthSq() - z * z < z * z * .25) crowd++; }
    const align = -new THREE.Vector3(off.x, 0, off.z).normalize().dot(f);
    const s = (ok && clear > 2.6 ? 0 : -1e6) + crowd * .5 + 60 * align;
    if (s > bestS) { bestS = s; camOff = off; }
  }
  // ---- edges: each node to its two nearest neighbours in its own subject, drawn as faint veins of light on the ground
  const bySub = {}; for (let i = 0; i < N; i++) (bySub[subj[i]] ||= []).push(i);
  const pairs = [];
  for (const s in bySub) {
    const ids = bySub[s].slice().sort((a, b) => PX[a] - PX[b]);
    ids.forEach((i, k) => { const best = []; for (let j = Math.max(0, k - 50); j < Math.min(ids.length, k + 50); j++) if (j !== k) best.push([(PX[i] - PX[ids[j]]) ** 2 + (PZ[i] - PZ[ids[j]]) ** 2, ids[j]]);
      best.sort((a, b) => a[0] - b[0]); for (const [d, j] of best.slice(0, s < 0 ? 1 : 2)) if (d < 2500) pairs.push([i, j]); });
  }
  const wp = [], wc = [];
  for (const [i, j] of pairs) { const c = stat[i] === 1 && stat[j] === 1 ? [.03, .12, .08] : [.04, .055, .075];
    for (let s = 0; s < 4; s++) { const x0 = lerp(PX[i], PX[j], s / 4), z0 = lerp(PZ[i], PZ[j], s / 4), x1 = lerp(PX[i], PX[j], (s + 1) / 4), z1 = lerp(PZ[i], PZ[j], (s + 1) / 4);
      wp.push(x0, hAt(x0, z0) + .3, z0, x1, hAt(x1, z1) + .3, z1); wc.push(...c, ...c); } }
  const wg = new LineSegmentsGeometry(); wg.setPositions(wp); wg.setColors(wc);
  const wm = new LineMaterial({ vertexColors: true, linewidth: 1.1, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }); wm.resolution.set(W, H);
  const web = new LineSegments2(wg, wm); web.frustumCulled = false; g.add(web);
  // ---- crystals
  const env = studioEnv({ keyK: 1.6, rimK: 1.3, fillK: .25 });
  const cg = new THREE.LatheGeometry([new THREE.Vector2(1, -1.2), new THREE.Vector2(1, 2.2), new THREE.Vector2(0, 3.4)], 6);
  const LH = new THREE.Vector3(LD.x, 0, LD.z).normalize(), duskP = [[[0, 40, 0], [90, 90], 0x0a1018, .6], [[0, -30, 0], [90, 90], 0x0b0c0e, .3], [[LH.x * 40, 3, LH.z * 40], [70, 9], 0xffb877, 1], [[-LH.x * 40, 3, -LH.z * 40], [50, 7], 0x6f9fd0, .45]];
  for (let k = 0; k < 8; k++) { const a = k / 8 * 6.283; duskP.push([[Math.cos(a) * 42, 2, Math.sin(a) * 42], [34, 7], 0x22303f, .5]); }
  const dusk = makeEnv(duskP);
  const crys = new THREE.InstancedMesh(cg, new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: .1, roughness: .22, specularIntensity: .45, clearcoat: .4, clearcoatRoughness: .3, sheen: 1, sheenColor: new THREE.Color(0x2a3d50), sheenRoughness: .45, envMap: dusk, envMapIntensity: 1.2, flatShading: true }), N);
  crys.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3); const sunU = { uSunV: { value: new THREE.Vector3() }, uSunC: { value: new THREE.Color() } }; const [crysEm, crysTr] = crysShade(crys, N, sunU);
  crys.castShadow = crys.receiveShadow = true; crys.frustumCulled = false; g.add(crys);
  // ---- ground
  const tgeo = new THREE.PlaneGeometry(GS, GS, GN, GN); tgeo.rotateX(-Math.PI / 2);
  { const pa = tgeo.attributes.position; for (let k = 0; k < pa.count; k++) pa.setY(k, hgt[k]); } tgeo.computeVertexNormals();
  const pools = (pick, blur) => canvasTex(2048, 2048, (cx, w) => {
    const o = document.createElement('canvas'); o.width = o.height = w; const ox = o.getContext('2d');
    ox.fillStyle = '#000'; ox.fillRect(0, 0, w, w); ox.globalCompositeOperation = 'lighter';
    for (let i = 0; i < N; i++) { const c = pick(i); if (!c) continue; const x = (PX[i] / GS + .5) * w, y = (PZ[i] / GS + .5) * w, rr = c[1] / GS * w; const gr = ox.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, c[0]); gr.addColorStop(1, 'rgba(0,0,0,0)'); ox.fillStyle = gr; ox.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    cx.filter = `blur(${blur}px)`; cx.drawImage(o, 0, 0); cx.filter = 'none';
  });
  const glowA = pools(i => stat[i] === 1 ? ['rgba(60,210,140,.16)', 15] : stat[i] === 2 ? ['rgba(110,160,230,.09)', 13] : null, 4);
  const nb = noiseTex(512, 512, { scale: 36, oct: 5, seed: 13, contrast: 1.5, repeat: 70 });
  const nm = noiseTex(512, 512, { scale: 110, oct: 4, seed: 4, contrast: 1, base: .6, srgb: true, repeat: 4 });
  const groundMat = new THREE.MeshStandardMaterial({ color: 0x6a7078, map: nm, roughness: .9, metalness: .04, bumpMap: nb, bumpScale: 1.1, envMap: env, envMapIntensity: .12, emissive: 0xffffff, emissiveMap: glowA });
  const uG = { uGlowB: { value: null }, uKA: { value: 1 }, uKB: { value: 0 } };
  groundMat.onBeforeCompile = sh => { Object.assign(sh.uniforms, uG); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uGlowB; uniform float uKA, uKB;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = texture2D(emissiveMap, vEmissiveMapUv).rgb * uKA + texture2D(uGlowB, vEmissiveMapUv).rgb * uKB;'); };
  groundMat.customProgramCacheKey = () => 'ground8c';
  const ground = new THREE.Mesh(tgeo, groundMat); ground.receiveShadow = ground.castShadow = true; g.add(ground);
  // ---- sky: near-black, a haze at the horizon and a low warm glow where the light comes from
  const FOG = [.013, .017, .024], fog = new THREE.FogExp2(new THREE.Color(...FOG), .002);
  const skyU = { uL: { value: new THREE.Vector3(LD.x, 0, LD.z).normalize() }, uK: { value: 1 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(20000, 48, 24), new THREE.ShaderMaterial({ uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 vD; uniform vec3 uL; uniform float uK;
      void main(){ float h = vD.y; vec3 c = mix(vec3(${FOG.join(',')}), vec3(.0015, .002, .004), smoothstep(-.02, .4, h));
        float s = max(dot(normalize(vec3(vD.x, 0., vD.z)), uL), 0.);
        c += vec3(.055, .03, .014) * pow(s, 5.) * exp(-max(h, 0.) * 10.) * uK;
        gl_FragColor = vec4(c, 1.); }` }));
  sky.frustumCulled = false; sky.renderOrder = -1; g.add(sky);
  // ---- light: a low warm sun raking across, a cool counter-light, a dim sky
  const key = new THREE.DirectionalLight(0xffd3a1, 2.6); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -.0003; g.add(key, key.target);
  const rimL = new THREE.DirectionalLight(0x8fc6ff, .9); rimL.position.set(-LD.x, .6, -LD.z).multiplyScalar(100);
  const hemi = new THREE.HemisphereLight(0x1b2633, 0x050403, .5);
  g.add(rimL, hemi);
  const fitShadow = (c, half) => { key.target.position.copy(c); key.position.copy(c).addScaledVector(LD, 2000); const sc = key.shadow.camera; sc.left = sc.bottom = -half; sc.right = sc.top = half; sc.near = 200; sc.far = 4200; sc.updateProjectionMatrix(); key.shadow.normalBias = half / 4096 * 3; };
  // ---- the claimed crystal: a larger one that can be lit from inside
  const hero = new THREE.Group(); hero.position.copy(XG).add(new THREE.Vector3(0, -.5, 0)); g.add(hero);
  const heroMat = new THREE.MeshPhysicalMaterial({ color: 0x0b1410, metalness: .05, roughness: .08, clearcoat: 1, clearcoatRoughness: .04, envMap: env, envMapIntensity: 1.3, flatShading: true, transparent: true, opacity: .92, depthWrite: false, emissive: 0x1d9a64, emissiveIntensity: 0 });
  const heroShell = new THREE.Mesh(cg, heroMat); heroShell.scale.set(1.35, 1.8, 1.35); heroShell.castShadow = true;
  const coreMat = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x7af5c0, emissiveIntensity: 0 });
  const heroCore = new THREE.Mesh(cg, coreMat); heroCore.scale.set(.42, 1.55, .42); heroCore.position.y = .5;
  const heroGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0x3fd08c, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); heroGlow.position.y = 3.2; heroGlow.scale.setScalar(9);
  hero.add(heroCore, heroShell, heroGlow);
  const XTIP = XG.clone().add(new THREE.Vector3(0, 3.4 * 1.8 - .5, 0));
  const xL = new THREE.PointLight(0x5fe0a0, 0, 0, 2); xL.position.copy(XG).add(new THREE.Vector3(0, 8, 0)); g.add(xL);
  // ---- the dial in the ground, and the name
  const gold = M.gold(); gold.envMap = env; gold.envMapIntensity = 1.4; gold.emissive = new THREE.Color(0x3a2810); gold.emissiveIntensity = .1;
  const nX = nAt(XG.x, XG.z);
  const dial = new THREE.Group(); dial.position.copy(XG).addScaledVector(nX, .2); dial.quaternion.setFromUnitVectors(Y, nX); g.add(dial);
  const spin = new THREE.Group(); dial.add(spin);
  const DR = 4.6;
  { const t1 = new THREE.TorusGeometry(DR, .1, 16, 220); t1.rotateX(Math.PI / 2); const t2 = new THREE.TorusGeometry(DR * .83, .04, 10, 200); t2.rotateX(Math.PI / 2);
    for (const tg of [t1, t2]) { const m = new THREE.Mesh(tg, gold); m.castShadow = m.receiveShadow = true; spin.add(m); }
    const bg = new THREE.BoxGeometry(.05, .05, 1); for (let i = 0; i < 72; i++) { const a = i / 72 * 6.283, L = i % 6 ? .22 : .42; const m = new THREE.Mesh(bg, gold); m.scale.z = L; const rr = DR - .16 - L / 2; m.position.set(Math.cos(a) * rr, 0, Math.sin(a) * rr); m.rotation.y = Math.PI / 2 - a; m.castShadow = true; spin.add(m); } }
  const youMat = M.gold(); youMat.envMap = env; youMat.envMapIntensity = 1.5; youMat.emissive = new THREE.Color(0xffc27a); youMat.emissiveIntensity = 0; youMat.transparent = true;
  const youMs = [];
  { const dl = camOff.clone().applyQuaternion(dial.quaternion.clone().invert()), phc = Math.atan2(dl.z, dl.x);
    const str = '@you', F2 = 'displayM', S2 = 1, RY = DR + .6, lam = .9; const tot = [...str].reduce((a, c) => a + adv(c, F2, S2), 0); let s = -tot / 2;
    for (const ch of str) { const w = adv(ch, F2, S2), th = phc - (s + w / 2) / RY;
      const o = new THREE.Vector3(Math.cos(th), 0, Math.sin(th)), tt = new THREE.Vector3(Math.sin(th), 0, -Math.cos(th)), yy = Y.clone().multiplyScalar(Math.cos(lam)).addScaledVector(o, -Math.sin(lam)), zz = new THREE.Vector3().crossVectors(tt, yy);
      const piv = new THREE.Group(); piv.position.copy(o).multiplyScalar(RY); piv.position.y = .18; piv.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(tt, yy, zz));
      const m = new THREE.Mesh(glyph(ch, F2, S2, .18, .015), youMat); m.position.x = -w / 2; m.castShadow = true; piv.add(m); dial.add(piv); youMs.push(m); s += w; } }
  // ---- agents: the first proof, then more
  const agMat = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x8fe6ff, emissiveIntensity: 1.25 });
  const probe = new THREE.Mesh(cg, agMat); g.add(probe);
  const beam = ribbons(1, 30); g.add(beam);
  const NA = 26, aR = ribbons(NA, 18); g.add(aR);
  const aHeads = new THREE.InstancedMesh(cg, agMat, NA); aHeads.frustumCulled = false; g.add(aHeads);
  const claims = [], claimAt = new Float32Array(N).fill(-1);
  { const cand = [], vd = new THREE.Vector3(-camOff.x, 0, -camOff.z).normalize();
    for (let i = 0; i < N; i++) if (stat[i] === 0 && i !== X) { const dx = PX[i] - XG.x, dz = PZ[i] - XG.z, d = Math.hypot(dx, dz); if (d > 7 && d < 75 && (dx * vd.x + dz * vd.z) > -.2 * d) cand.push([d, i]); }
    cand.sort((a, b) => a[0] - b[0]);
    const M2 = Math.min(cand.length, 160);
    for (let k = 0; k < NA && k < cand.length; k++) { const i = cand[Math.floor(k * M2 / NA)][1]; const cl = { i, at: B.bring + .6 + (k / NA) * 1.45 + r() * .2, from: [(r() - .5) * 70, 34 + r() * 22, (r() - .5) * 30] }; claims.push(cl); claimAt[i] = cl.at; } }
  const claimL = claims.slice().sort((a, b) => Math.hypot(PX[a.i] - XG.x, PZ[a.i] - XG.z) - Math.hypot(PX[b.i] - XG.x, PZ[b.i] - XG.z)).slice(0, 4).map(cl => { const l = new THREE.PointLight(0x5fe0a0, 0, 0, 2); l.position.set(PX[cl.i], PY[cl.i] + 5, PZ[cl.i]); g.add(l); return { l, cl }; });
  const wave = new Float32Array(N).fill(-1);
  for (let i = 0; i < N; i++) if (stat[i] === 0 && r() < .3) wave[i] = B.hist + .2 + Math.pow(Math.hypot(PX[i] - XG.x, PZ[i] - XG.z) / 700, .85) * 3.2;
  uG.uGlowB.value = pools(i => wave[i] >= 0 || i === X || claimAt[i] >= 0 ? ['rgba(70,230,160,.2)', 16] : null, 4);
  // ---- the number
  const numMat = M.gold(); numMat.envMap = env; numMat.envMapIntensity = 2.2; numMat.emissive = new THREE.Color(0x3a2810); numMat.emissiveIntensity = .18; numMat.transparent = true;
  const num = new THREE.Mesh(text3d('6,025', { f: 'displayM', size: 1.8, depth: .42, bevel: .035, curve: 10 }), numMat); g.add(num);
  const numL = new THREE.PointLight(0xffe2b8, 0, 0, 2); g.add(numL);
  const labNT = label('tag', 'Number theory'), labQI = label('tag', 'Quantum information');
  labNT.style.color = '#e7c278'; labQI.style.color = '#a9e4f5';
  window.G8 = { GP, XG, ntP, qiP, f, camOff, LD, X, GB, gbSub: SUBJ[subj[GB]] };
  // ---- camera
  const C0 = new THREE.Vector3(0, 8, 0), gy = GP.y;
  const farPos = (t2, dist = 430, pitch = .34, dy = 0) => { const yaw = Math.atan2(-f.z, -f.x) + dy + (t2 - B.together) * .03; return C0.clone().add(new THREE.Vector3(Math.cos(yaw) * Math.cos(pitch) * dist, Math.sin(pitch) * dist, Math.sin(yaw) * Math.cos(pitch) * dist)); };
  const kpt = (a, b, h) => { const v = GP.clone().addScaledVector(f, a).addScaledVector(side, b); v.y = Math.max(hAt(v.x, v.z), gy) + h; return v; };
  const lk = (a, b, h) => { const v = GP.clone().addScaledVector(f, a).addScaledVector(side, b); v.y = gy + h; return v; };
  const TA = B.together + 1.6, TS = B.yet + .5, TB = B.dark + .7, TE = B.end + .2;
  const KA = [
    [B.six, kpt(-10, 3, 7), lk(0, 0, 2.4)],
    [B.six + .75, kpt(-22, 6, 16), lk(0, 0, 1.5)],
    [B.gb - .1, kpt(-30, 9, 16), lk(6, 0, 1)],
    [B.quant + .2, kpt(-18, -24, 10), lk(70, -8, 0)],
    [B.together + .2, kpt(-90, -30, 70), lk(160, 0, 0)],
    [TA, farPos(TA), C0],
  ].map(([t, p, l]) => [t, p.x, p.y, p.z, l.x, l.y, l.z]);
  const holdCam = t2 => XT.clone().addScaledVector(camOff, (1 - .012 * (t2 - TB)) * (1 + .42 * ss(B.bring, B.claim + .6, t2))).add(new THREE.Vector3(Math.sin(t2 * .3) * .35, Math.cos(t2 * .23) * .2, 0));
  const lookX = XG.clone().add(new THREE.Vector3(camOff.x, 0, camOff.z).normalize().multiplyScalar(3)).add(new THREE.Vector3(0, .9, 0));
  const swing = (S, E, u, cen) => { const a = S.clone().sub(cen), b = E.clone().sub(cen), d0 = a.length(), d1 = b.length(); const dir = a.normalize().lerp(b.normalize(), ss(0, 1, u)).normalize(); return cen.clone().addScaledVector(dir, d0 * Math.pow(d1 / d0, u)); };
  const _o = new THREE.Object3D(), _c = new THREE.Color();
  const ALB = [[.014, .016, .021], [.02, .062, .05], [.03, .042, .06]], TR = [[.42, .3, .2], [.1, .48, .28], [.2, .32, .52]], TRG = [.3, .5, .72];
  const bpts = Array.from({ length: 30 }, () => new THREE.Vector3()), apts = Array.from({ length: 18 }, () => new THREE.Vector3());
  return [{
    g, t0: B.six, t1: B.dur + 1,
    update(t) {
      scene.fog = fog; scene.background.setRGB(...FOG);
      // ---------------- camera
      let cam, look, fov = 40, glide = 0;
      if (t < TA) { const c = spline(t, KA); cam = new THREE.Vector3(c[0], c[1], c[2]); look = new THREE.Vector3(c[3], c[4], c[5]); glide = ss(B.gb - .1, B.quant, t) * (1 - ss(B.together, TA, t)); }
      else if (t < TS) { cam = farPos(t); look = C0.clone(); }
      else if (t < TB) { const u = eio((t - TS) / (TB - TS)); cam = swing(farPos(TS), holdCam(TB), u, XT); look = C0.clone().lerp(lookX, ss(0, .55, u)); }
      else if (t < B.hist) { cam = holdCam(t); look = lookX.clone(); fov = lerp(40, 43, ss(B.bring, B.claim, t)); }
      else if (t < TE) { const u = eio((t - B.hist) / (TE - B.hist)); cam = swing(holdCam(B.hist), farPos(TE, 560, .42, .5), u, XT); look = lookX.clone().lerp(C0, ss(.05, .85, u)); fov = lerp(43, 40, u); }
      else { const u = t - TE; cam = farPos(t, 560 + u * 25, .42 + u * .01, .5); look = C0.clone().add(new THREE.Vector3(0, -40 * ss(0, 2.5, u), 0)); }
      camera.fov = fov; camera.position.copy(cam); camera.lookAt(look); camera.updateMatrixWorld(true); camera.updateProjectionMatrix();
      const cdl = cam.distanceTo(look);
      const camUp = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion), camR = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion), camF = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
      fog.density = lerp(.0013, .0052, 1 - ss(40, 300, cdl)) * (1 - .55 * glide);
      { const fwd = new THREE.Vector3(camF.x, 0, camF.z).normalize(); fitShadow(look.clone().addScaledVector(fwd, cdl * .5), clamp(cdl * 1.6, 40, 820)); }
      // ---------------- light
      const callK = ss(B.yet + 1, B.dark, t) * (1 - ss(B.hist, B.end, t));
      const na = ss(B.six + .1, B.six + .7, t) * (1 - ss(B.gb - .35, B.gb + .05, t));
      key.intensity = 2.6 * (1 - .45 * callK) * (1 - .45 * na); sunU.uSunV.value.copy(LD).transformDirection(camera.matrixWorldInverse); sunU.uSunC.value.setRGB(1, .82, .62).multiplyScalar(.22 * key.intensity / 2.6); rimL.intensity = .9 * (1 - .4 * callK); skyU.uK.value = 1 - .5 * callK;
      const endK = t >= B.end ? 1 - .6 * ss(B.end, B.end + 1.2, t) : 1;
      // ---------------- crystals
      const know = pulse(t, B.know + .2, .2, .7), dont = pulse(t, B.know + .9, .2, .7);
      const tIgn = B.light - .55;
      for (let i = 0; i < N; i++) {
        const s = stat[i]; let a = ALB[s], e0 = 0, e1 = 0, e2 = 0, k = 1;
        if (s === 1) { e1 = .02 * (1 + 3 * know); e2 = .012 * (1 + 3 * know); }
        else if (s === 2) { e0 = .004 * (1 + 2 * know); e1 = .008 * (1 + 2 * know); e2 = .014 * (1 + 2 * know); }
        else { e0 = .006 * dont; e1 = .014 * dont; e2 = .024 * dont; }
        if (i === GB) { a = [.1, .17, .22]; const kk = 1 - .6 * ss(B.gb, B.together, t); e0 = .02 * kk; e1 = .05 * kk; e2 = .07 * kk; k = 1.35; }
        let L = -1;
        if (wave[i] >= 0 && t >= wave[i]) L = wave[i];
        if (claimAt[i] >= 0 && t >= claimAt[i]) L = claimAt[i];
        if (L >= 0) { const fl = pulse(t, L, .03, .6), kk = ss(L, L + .25, t); a = [.02, .16, .1]; e0 = (.03 + .05 * fl) * kk; e1 = (.3 + .3 * fl) * kk; e2 = (.18 + .16 * fl) * kk; k *= 1 + .12 * fl; }
        e0 *= endK; e1 *= endK; e2 *= endK;
        const dx = PX[i] - cam.x, dy = PY[i] - cam.y, dz = PZ[i] - cam.z, dc = Math.sqrt(dx * dx + dy * dy + dz * dz);
        k *= (1 + .8 * ss(60, 520, dc)) * ss(2, 5, dc) * (na > 0 ? 1 - na * (1 - ss(14, 20, dc)) : 1);
        if (i === X || clearing[i]) k = 1e-4;
        _o.position.set(PX[i], PY[i], PZ[i]); _o.quaternion.copy(Q[i]); _o.scale.set(SR[i] * k, SH[i] * k, SR[i] * k); _o.updateMatrix();
        crys.setMatrixAt(i, _o.matrix); crys.instanceColor.setXYZ(i, a[0], a[1], a[2]); crysEm.setXYZ(i, e0, e1, e2); { const tr = i === GB ? TRG : L >= 0 ? TR[1] : TR[s]; crysTr.setXYZ(i, tr[0], tr[1], tr[2]); }
      }
      crys.instanceMatrix.needsUpdate = true; crys.instanceColor.needsUpdate = true; crysEm.needsUpdate = true; crysTr.needsUpdate = true;
      wm.opacity = (.5 + .45 * pulse(t, B.together + .6, .4, 1.2) - .25 * callK + .15 * ss(B.hist, B.hist + 1, t)) * endK;
      uG.uKA.value = (.012 + .03 * know) * (1 - .5 * callK) * endK; uG.uKB.value = .12 * ss(B.hist + .2, B.end + 1.5, t) * endK;
      // ---------------- the first proof arrives; the crystal lights from inside
      const bs = B.first + .35;
      if (t > bs && t < tIgn + .1) {
        const from = XTIP.clone().addScaledVector(camR, -28).addScaledVector(camUp, 16).addScaledVector(camF, -6), ctl = from.clone().lerp(XTIP, .5).add(new THREE.Vector3(0, 9, 0));
        for (let k = 0; k < 30; k++) { const u = eio(clamp((t - k * .014 - bs) / (tIgn - bs))); bpts[k].copy(from).multiplyScalar((1 - u) * (1 - u)).addScaledVector(ctl, 2 * u * (1 - u)).addScaledVector(XTIP, u * u); }
        beam.setTrail(0, bpts, cam, k => .05 * (1 - k / 30), k => [.45, 1.1, 1.5, .28 * Math.pow(1 - k / 30, 1.5)]);
        probe.visible = t < tIgn; probe.position.copy(bpts[0]); probe.quaternion.setFromUnitVectors(Y, bpts[0].clone().sub(bpts[3]).normalize()); probe.scale.set(.3, .38, .3);
      } else { beam.hide(0); probe.visible = false; }
      beam.dirty();
      { const ig = t - tIgn, fl = pulse(t, tIgn, .03, .9), kk = ss(0, .3, ig), off = 1 - ss(B.end - .3, B.end + .8, t);
        coreMat.emissiveIntensity = ig > 0 ? (1.1 + 1.3 * fl) * kk * off : 0;
        heroMat.emissiveIntensity = ig > 0 ? (.16 + .3 * fl) * kk * off : 0; heroMat.opacity = .92 - .4 * kk;
        heroGlow.material.opacity = ig > 0 ? (.22 + .25 * fl) * kk * off : 0;
        xL.intensity = ig > 0 ? (12 + 18 * fl) * kk * off : 0;
        heroShell.rotation.y = heroCore.rotation.y = t * .05; }
      for (const { l, cl } of claimL) l.intensity = t > cl.at ? 30 * ss(cl.at, cl.at + .3, t) * (1 - ss(B.end - .4, B.end + .6, t)) : 0;
      // ---------------- the dial and the name
      const dk = eo(clamp((t - tIgn - .4) / .9));
      dial.visible = dk > 0;
      spin.scale.setScalar(Math.max(1e-3, lerp(.4, 1, dk))); spin.rotation.y = t * .12 + 1.6 * (1 - dk);
      gold.emissiveIntensity = .1 + .5 * pulse(t, B.forever, .08, .7);
      youMs.forEach((mm, i) => { const u = clamp((t - (B.light + .35 + i * .14)) / .32), sc = Math.max(1e-3, eo(u)); mm.scale.set(sc, sc, sc); mm.position.y = -.3 * (1 - eo(u)); });
      youMat.emissiveIntensity = .15 + .4 * (1 - ss(B.light + .4, B.light + 1.5, t)) + .35 * pulse(t, B.forever, .08, .6);
      youMat.opacity = gold.opacity = 1;
      // ---------------- agents land on more
      claims.forEach((cl, k) => {
        const t0 = cl.at - 1.3;
        if (t < t0 || t > cl.at + .05) { aR.hide(k); _o.position.set(0, -1e4, 0); _o.scale.setScalar(1e-4); _o.quaternion.identity(); _o.updateMatrix(); aHeads.setMatrixAt(k, _o.matrix); return; }
        const tgt = new THREE.Vector3(PX[cl.i], PY[cl.i] + 3.1 * SH[cl.i], PZ[cl.i]), from = tgt.clone().addScaledVector(camR, cl.from[0]).add(new THREE.Vector3(0, cl.from[1], 0)).addScaledVector(camF, -cl.from[2] - 10);
        for (let j = 0; j < 18; j++) { const u = clamp((t - j * .012 - t0) / 1.3); apts[j].copy(from).lerp(tgt, ei(u) * .55 + u * .45); }
        aR.setTrail(k, apts, cam, j => .03 * (1 - j / 18), j => [.4, 1, 1.4, .12 * Math.pow(1 - j / 18, 1.5)]);
        _o.position.copy(apts[0]); _o.quaternion.setFromUnitVectors(Y, apts[0].clone().sub(apts[2]).normalize()); _o.scale.set(.26, .34, .26); _o.updateMatrix(); aHeads.setMatrixAt(k, _o.matrix);
      });
      aR.dirty(); aHeads.instanceMatrix.needsUpdate = true;
      // ---------------- the number
      num.visible = na > .002;
      if (num.visible) {
        const rise = 1 - eo(clamp((t - B.six - .1) / .9)), ND = 12;
        num.position.copy(cam).addScaledVector(camF, ND).addScaledVector(camUp, .55 - .8 * rise + .8 * ss(B.gb - .35, B.gb + .05, t));
        num.quaternion.copy(camera.quaternion); num.rotateY(-.2 + (t - B.six) * .06); num.rotateX(.06);
        numMat.opacity = na;
        numL.position.copy(num.position).addScaledVector(camR, -5).addScaledVector(camUp, 4).addScaledVector(camF, -5); numL.intensity = 85 * na;
      } else numL.intensity = 0;
      // ---------------- labels
      const lab = (el, p, a) => { const s = toScreen(p); el.style.left = s.x + 'px'; el.style.top = s.y + 'px'; el.style.opacity = (s.vis ? a : 0).toFixed(3); };
      lab(labNT, new THREE.Vector3(GP.x, gy + 9, GP.z), ss(B.gb - .1, B.gb + .3, t) * (1 - ss(B.quant + .4, B.quant + .9, t)));
      lab(labQI, new THREE.Vector3(qiP.x, hAt(qiP.x, qiP.z) + 30, qiP.z), ss(B.quant + .1, B.quant + .5, t) * (1 - ss(B.together + .2, B.together + .7, t)));
      // ---------------- look
      const inCall = t > TB - .4 && t < B.hist + .4;
      const fd = na > .5 ? 12 : inCall ? cam.distanceTo(lookX) : cdl;
      bokeh.enabled = true; bokeh.uniforms.focus.value = fd; bokeh.uniforms.aperture.value = inCall ? .00012 : na > .5 ? .00028 : .00003; bokeh.uniforms.maxblur.value = na > .5 ? .012 : .008;
      bloom.strength = .42; bloom.threshold = .66; bloom.radius = .6;
      renderer.toneMappingExposure = 1.1;
      grade.uniforms.uFade.value = (1 - ss(B.six, B.six + .45, t)) * .95 + (t >= B.end ? .72 * ss(B.end, B.end + 1.2, t) : 0);
      if (t >= B.end) { bokeh.uniforms.focus.value = lerp(fd, 80, ss(B.end, B.end + 1, t)); bokeh.uniforms.aperture.value = lerp(.00003, .0003, ss(B.end, B.end + 1, t)); }
    },
  }];
}
