// Shot 5 (v8): the kernel. A black steel monolith on a stepped dais in a dark hall; the turnstile ⊢ is cut into its face
// and inlaid with gold. Glass proof tablets pass through a sheet of light: one holds, one shatters, and three from
// three kinds of author are judged the same way.
// "So the final word belongs to the Lean kernel. Every step holds, or nothing counts.
//  It doesn't care who you are. A professor, a student, or an agent. Only whether you are right."
import { THREE, scene, camera, bloom, bokeh, grade, renderer, M, studioEnv, keySpot, shade, noiseTex, shaft, dofPoints, canvasTex,
  toScreen, RoundedBoxGeometry, text3d, rng, gauss, lerp, ss, eo, eio, clamp, pulse, spline, col } from './core.js';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';

const EM = 0x6cd4a0, GOLD = 0xe7c278, BLOOD = 0xc4473c, ICE = 0xa9e4f5, LABEL = '#e9e4d8';
const SW = 3.4, SH = 2.1, SD = .32;                // proof tablet: a thick glass slab
const TOP = 1.05;                                   // dais top
const GLASS = window.K8_GLASS || 'tx';              // 'tx' = transmission, 'cheap' = clearcoat + opacity

// ⊢ outline, centred; inset > 0 shrinks it (for the inlay that sits inside the groove)
function turnPts(s, oy, inset = 0) {
  const a = -1.15 * s + inset, b = -.8 * s - inset, h = 1.55 * s - inset, t = .17 * s - inset, R = 1.25 * s - inset;
  return [[a, -h], [b, -h], [b, -t], [R, -t], [R, t], [b, t], [b, h], [a, h]].map(([x, y]) => new THREE.Vector2(x, y + oy));
}

// floor height under a point: the three steps of the dais, then the hall floor
const hF = (x, z) => { const r = Math.hypot(x, z); return r < 5.8 ? TOP : r < 7.4 ? .7 : r < 9 ? .35 : 0; };

// the code on a tablet: base lines, and a separate layer of verdict marks revealed by the scan
const LY = i => 200 + i * 104;
function drawLines(cx, w, lines, head) {
  cx.font = '500 25px JBM'; cx.fillStyle = 'rgba(150,170,182,.8)'; cx.fillText(head, 66, 82);
  cx.fillStyle = 'rgba(190,225,240,.16)'; cx.fillRect(58, 104, w - 116, 2);
  lines.forEach((l, i) => { cx.font = '500 35px JBM'; cx.fillStyle = 'rgba(232,242,247,.96)'; cx.fillText(l, 124, LY(i)); });
}
function drawMarks(cx, w, lines, bad) {
  lines.forEach((l, i) => {
    const y = LY(i), isBad = bad && /sorry/.test(l);
    if (isBad) {   // an editor's error squiggle under the failing step, not a red bar
      cx.strokeStyle = 'rgba(214,92,78,.95)'; cx.lineWidth = 3; cx.beginPath(); for (let x = 124; x <= 260; x += 4) cx.lineTo(x, y + 12 + Math.sin(x * .45) * 3.5); cx.stroke();
      cx.font = '700 34px JBM'; cx.fillStyle = '#e0786a'; cx.fillText('✕', 70, y); }
    else { cx.font = '700 36px JBM'; cx.fillStyle = '#6cd4a0'; cx.fillText('✓', 70, y); }
  });
}
const TW = 1024, TH = 632;

// a jittered grid cut into triangles: the pre-fractured pieces of one slab
function fracture(r, nx, ny, fr) {
  const P = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
    let x = i / nx, y = j / ny;
    if (i > 0 && i < nx) x += (r() - .5) * .75 / nx;
    if (j > 0 && j < ny) y += (r() - .5) * .75 / ny;
    P.push([(x - .5) * SW, (y - .5) * SH]);
  }
  const id = (i, j) => j * (nx + 1) + i, tris = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = P[id(i, j)], b = P[id(i + 1, j)], c = P[id(i + 1, j + 1)], d = P[id(i, j + 1)];
    if (r() < .5) tris.push([a, b, c], [a, c, d]); else tris.push([a, b, d], [b, c, d]);
  }
  // the fault: grid row `fr` runs through the failing line; the crack follows it, and pieces with an edge on it glow at the break
  const row = Array.from({ length: nx + 1 }, (_, i) => P[id(i, fr)]), onRow = new Set(row);
  const fault = tris.map(t => t.filter(p => onRow.has(p)).length >= 2);
  return { tris, row, fault };
}

export function kernel8(B, label) {
  const g = new THREE.Group();
  const r = rng(905);
  const env = studioEnv({ keyK: 1.7, rimK: 1.3, fillK: .25 });
  const T_Y = 1.65;                                   // ⊢ centre above the monolith's centre

  // ---------------- the hall: a black mirror under a thin skin of polished stone
  const mirror = new Reflector(new THREE.PlaneGeometry(400, 400), { clipBias: .003, textureWidth: 960, textureHeight: 540, color: 0x7d838c });
  mirror.rotation.x = -Math.PI / 2; g.add(mirror);
  let tok = 0, lastTok = -1;
  const rOB = mirror.onBeforeRender;
  mirror.onBeforeRender = function (rr, s, c) { if (s.overrideMaterial || lastTok === tok) return; lastTok = tok; rOB.call(this, rr, s, c); };
  const fMap = noiseTex(1024, 1024, { scale: 70, oct: 6, seed: 21, contrast: 1.3, base: .5, srgb: true, repeat: 8 });
  const fRough = noiseTex(512, 512, { scale: 24, oct: 5, seed: 22, contrast: 1.6, base: .5, repeat: 14 });
  const skin = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: 0x141518, map: fMap, roughness: .5, roughnessMap: fRough, metalness: 0, transparent: true, opacity: .62, envMap: env, envMapIntensity: .25 }));
  skin.rotation.x = -Math.PI / 2; skin.position.y = .004; skin.receiveShadow = true; g.add(skin);

  // ---------------- the dais: three polished black steps, each edged with a gold line
  const dRough = noiseTex(512, 512, { scale: 30, oct: 5, seed: 23, contrast: 1.4, base: .42, repeat: 3 });
  const daisMat = new THREE.MeshPhysicalMaterial({ color: 0x0c0d10, metalness: 0, roughness: .3, roughnessMap: dRough, clearcoat: .7, clearcoatRoughness: .1, envMap: env, envMapIntensity: .7 });
  const dais = new THREE.Group(); g.add(dais);
  const inlays = [];
  [[9, .35], [7.4, .7], [5.8, 1.05]].forEach(([R, y], i) => {
    const st = new THREE.Mesh(new THREE.CylinderGeometry(R, R, .35, 160), daisMat); st.position.y = y - .175; dais.add(st);
    const im = M.gold(); im.envMap = env; im.emissive = new THREE.Color(0); im.roughness = .3;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(R - .16, .028, 8, 320), im); ring.rotation.x = Math.PI / 2; ring.position.y = y + .004; dais.add(ring);
    inlays.push({ m: im, R });
  });
  shade(dais, false, true);

  // ---------------- the monolith: brushed black steel, a polished face plate with ⊢ cut through it, gold in the groove
  const MW = 4.6, MH = 13, MD = 1.3, MC = new THREE.Vector3(0, TOP + MH / 2, 0);
  const brush = noiseTex(256, 256, { scale: 6, oct: 4, seed: 24, contrast: 1.8, base: .5, repeat: 1 }); brush.repeat.set(6, .08);
  const bodyMat = new THREE.MeshPhysicalMaterial({ color: 0x15171b, metalness: 1, roughness: .34, roughnessMap: brush, clearcoat: .5, clearcoatRoughness: .2, envMap: env, envMapIntensity: 1.25 });
  const plateRough = noiseTex(512, 512, { scale: 50, oct: 5, seed: 25, contrast: 1.2, base: .3 }); plateRough.repeat.set(.18, .18);
  const plateMat = new THREE.MeshPhysicalMaterial({ color: 0x07080a, metalness: .55, roughness: .16, roughnessMap: plateRough, clearcoat: 1, clearcoatRoughness: .05, envMap: env, envMapIntensity: 1.5 });
  const mono = new THREE.Group(); mono.position.copy(MC); g.add(mono);
  mono.add(new THREE.Mesh(new RoundedBoxGeometry(MW, MH, MD, 4, .07), bodyMat));
  const pw = 4.24, ph = 12.64;
  const plateS = new THREE.Shape(); plateS.moveTo(-pw / 2, -ph / 2); plateS.lineTo(pw / 2, -ph / 2); plateS.lineTo(pw / 2, ph / 2); plateS.lineTo(-pw / 2, ph / 2); plateS.closePath();
  plateS.holes.push(new THREE.Path(turnPts(1.05, T_Y)));
  const plate = new THREE.Mesh(new THREE.ExtrudeGeometry(plateS, { depth: .12, bevelEnabled: true, bevelThickness: .035, bevelSize: .03, bevelSegments: 3, curveSegments: 4 }), plateMat);
  plate.position.z = MD / 2 + .035; mono.add(plate);
  const inlayMat = new THREE.MeshPhysicalMaterial({ color: 0xd2a050, metalness: 1, roughness: .22, clearcoat: .4, clearcoatRoughness: .15, envMap: env, envMapIntensity: 1.2, emissive: new THREE.Color(GOLD), emissiveIntensity: 0 });
  const inlay = new THREE.Mesh(new THREE.ExtrudeGeometry(new THREE.Shape(turnPts(1.05, T_Y, .07)), { depth: .045, bevelEnabled: true, bevelThickness: .015, bevelSize: .015, bevelSegments: 2 }), inlayMat);
  inlay.position.z = MD / 2 + .015; mono.add(inlay);
  // the groove floor: a thin light line deep in the cut, so the ⊢ reads as carved even before the gold wakes
  const grooveMat = new THREE.MeshBasicMaterial({ color: col(GOLD, 0) });
  const groove = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(turnPts(1.05, T_Y, -.0))), grooveMat); groove.position.z = MD / 2 + .003; mono.add(groove);
  // engraved name, small, under the sign
  const nameMat = M.gold(); nameMat.envMap = env; nameMat.envMapIntensity = .9;
  const name = new THREE.Mesh(text3d('L E A N    K E R N E L', { f: 'displayM', size: .2, depth: .02, bevel: .004, curve: 4 }), nameMat);
  name.position.set(0, T_Y - 2.05, MD / 2 + .2); mono.add(name);
  // gold capping line on top and bottom of the face plate
  for (const y of [ph / 2 - .25, -ph / 2 + .25]) { const s = new THREE.Mesh(new THREE.BoxGeometry(pw - .5, .025, .02), nameMat); s.position.set(0, y, MD / 2 + .2); mono.add(s); }
  shade(mono, true, true);
  const TS = MC.clone().add(new THREE.Vector3(0, T_Y, MD / 2 + .1));          // where the ⊢ sits in the world
  // the sign casts light: a wide spot set inside the monolith below the ⊢ washes the tablets and the dais (gold, emerald when a proof holds).
  // It sits behind the face plate and aims down and out, so the polished face, the inlay and the engraving never catch a hot spot from it.
  const signL = new THREE.SpotLight(GOLD, 0, 0, .8, .5, 2); signL.position.set(0, TS.y - 2.6, -.35); signL.target.position.set(0, 3.5, 5); g.add(signL, signL.target);

  // ---------------- the hall beyond: colossal piers in haze, a cool glow far behind
  const pierMat = new THREE.MeshStandardMaterial({ color: 0x0e1014, roughness: .55, metalness: .4, envMap: env, envMapIntensity: .35 });
  const pierG = new THREE.BoxGeometry(2.6, 60, 2.6);
  for (const s of [-1, 1]) for (let k = 0; k < 5; k++) { const p = new THREE.Mesh(pierG, pierMat); p.position.set(s * (24 + k * 2), 30, -8 - k * 18); g.add(p); }
  const back = new THREE.Mesh(new THREE.PlaneGeometry(320, 150), new THREE.ShaderMaterial({ uniforms: { uC: { value: new THREE.Color(0x6d8aa8).multiplyScalar(.13) }, uK: { value: 1 } }, fog: false, depthWrite: false,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uC; uniform float uK; varying vec2 vU; void main(){ vec2 d = (vU - vec2(.5, .3)) * vec2(1., 2.2); float a = exp(-dot(d, d) * 9.) * .85 + exp(-dot(d, d) * 2.) * .3; gl_FragColor = vec4(uC * a * uK, 1.); }' }));
  back.position.set(0, 40, -110); g.add(back);

  // ---------------- light
  const key = keySpot(0xffd9a8, 1500, { angle: .3, penumbra: .65, decay: 1.4, far: 140, mapSize: 2048, near: 10 });
  key.position.set(-4, 42, 17); key.target.position.set(0, 5, 1.5); g.add(key, key.target);
  const rims = [-1, 1].map(s => { const l = new THREE.SpotLight(0x9cc8ff, 900, 0, .2, .55, 1.5); l.position.set(s * 15, 22, -26); l.target.position.set(0, 8, 0); g.add(l, l.target); return l; });
  const fill = new THREE.HemisphereLight(0x1c2836, 0x050403, .45); g.add(fill);
  // (no frontal spot: on polished glass it reads as a blown highlight; the studio environment gives the faces their sheen)
  const shafts = [[0, 2.4, 1.5, 6.2, .1, 0, 1], [-6.5, 0, .6, 3.4, .07, .16, .55], [6.5, -1, .6, 3.4, .06, -.14, .55]].map(([x, z, rt, rb, tx, tz, k]) => {
    const s = shaft(rt, rb, 46, 0xffdcae, .055); s.position.set(x, 24, z); s.rotation.x = tx; s.rotation.z = tz; s.userData.k = k; g.add(s); return s;
  });
  const D = 300, dust = dofPoints(D, { maxPx: 16 }); g.add(dust);
  const dd = []; for (let i = 0; i < D; i++) dd.push([gauss(r) * 5.5, r() * 22, -1.2 + gauss(r) * 2.2, r() * 6.28]);   // in the light above and behind the tablets, never between them and the lens
  { const { C, S, A } = dust.userData; for (let i = 0; i < D; i++) { C.set([1.25, 1.08, .82], i * 3); S[i] = .018 + r() * .02; A[i] = .22 + r() * .35; } }

  // ---------------- proof tablets
  const slabG = new RoundedBoxGeometry(SW, SH, SD, 3, .06);
  // thick glass: a fresnel rim of ice light on the rounded edges and side faces, so the slab reads as a block, not a panel
  const glassMat = tint => { const m = GLASS === 'tx'
    ? new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: .07, transmission: 1, thickness: .7, ior: 1.5, attenuationColor: new THREE.Color(tint), attenuationDistance: .75, clearcoat: .8, clearcoatRoughness: .06, specularIntensity: .6, envMap: env, envMapIntensity: 1.7 })
    : new THREE.MeshPhysicalMaterial({ color: tint, metalness: 0, roughness: .06, transparent: true, opacity: .3, depthWrite: false, clearcoat: 1, clearcoatRoughness: .04, envMap: env, envMapIntensity: 2 });
    const RU = { uRimC: { value: col(ICE, 1) }, uRimK: { value: .42 } }; m.userData.rim = RU.uRimK;
    m.onBeforeCompile = s => { Object.assign(s.uniforms, RU); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uRimC; uniform float uRimK;')
      .replace('#include <opaque_fragment>', 'float fz = pow(1. - clamp(abs(dot(normal, normalize(vViewPosition))), 0., 1.), 2.5); outgoingLight += uRimC * fz * uRimK; outgoingLight = min(outgoingLight, vec3(2.5));\n#include <opaque_fragment>'); };
    m.customProgramCacheKey = () => 'slab8'; return m; };
  const sheetMat = () => new THREE.ShaderMaterial({ uniforms: { uC: { value: col(EM, 1) }, uA: { value: 0 } }, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uC; uniform float uA; varying vec2 vU; void main(){ float d = abs(vU.y - .5) * 2.; float x = abs(vU.x - .5) * 2.; float a = exp(-d * d * 18.) * .8 + exp(-d * 4.) * .2; a *= smoothstep(1., .72, x); gl_FragColor = vec4(uC * a * uA, 1.); }' });
  function mkTablet(lines, bad, tint, head = 'Solution.lean') {
    const T = new THREE.Group(); g.add(T);
    const glass = new THREE.Mesh(slabG, glassMat(tint)); T.add(glass);
    const tB = canvasTex(TW, TH, (cx, w) => drawLines(cx, w, lines, head)), tM = canvasTex(TW, TH, (cx, w) => drawMarks(cx, w, lines, bad));
    const txt = new THREE.Mesh(new THREE.PlaneGeometry(SW - .1, SH - .06), new THREE.ShaderMaterial({
      uniforms: { tB: { value: tB }, tM: { value: tM }, uScan: { value: 2 }, uA: { value: 1 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: 'uniform sampler2D tB, tM; uniform float uScan, uA; varying vec2 vU; void main(){ vec4 b = texture2D(tB, vU), m = texture2D(tM, vU); float rev = step(uScan, vU.y); vec3 c = b.rgb * b.a * .72 + m.rgb * m.a * rev * 1.05; gl_FragColor = vec4(c * uA, 1.); }' }));
    txt.position.z = SD / 2 + .004; txt.renderOrder = 2; T.add(txt);
    // edge light: four hairlines just inside the glass, kept faint so the glass itself carries the form
    const edgeMat = new THREE.MeshBasicMaterial({ color: col(ICE, .15) });
    const e = .07;
    for (const [x, y, w, h] of [[0, SH / 2 - e, SW - 2 * e, .01], [0, -SH / 2 + e, SW - 2 * e, .01], [SW / 2 - e, 0, .01, SH - 2 * e], [-SW / 2 + e, 0, .01, SH - 2 * e]]) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, .04), edgeMat); b.position.set(x, y, 0); T.add(b);
    }
    // the scan: a horizontal sheet of light, and the bright line where it cuts the glass
    const sheet = new THREE.Mesh(new THREE.PlaneGeometry(SW + 1.4, 1.6), sheetMat()); sheet.rotation.x = -Math.PI / 2; T.add(sheet);
    const cutMat = new THREE.MeshBasicMaterial({ color: col(EM, 2.2), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    const cut = new THREE.Mesh(new THREE.BoxGeometry(SW - .1, .016, SD + .03), cutMat); T.add(cut);
    T.userData = { glass, txt, edgeMat, sheet, cut, tint };
    T.visible = false;
    return T;
  }
  // scan to uv height u (1 = top, 0 = bottom); off when a < 0
  function scanAt(T, u, a, c = EM) {
    const { txt, sheet, cut } = T.userData;
    txt.material.uniforms.uScan.value = a > 0 ? u : (u < .5 ? -1 : 2);
    const y = (u - .5) * SH;
    sheet.position.y = y; cut.position.y = y;
    sheet.visible = cut.visible = a > 0;
    sheet.material.uniforms.uA.value = .55 * a; sheet.material.uniforms.uC.value.copy(col(c, 1));
    cut.material.color.copy(col(c, 2.2)); cut.material.opacity = a;
  }

  const CODE = {
    ok: ['have h₁ : Even (a + b) := by', '  exact Even.add ha hb'],
    bad: ['have h : a*c*(b*d) = a*d*(b*c) := by', '  ring_nf', '  sorry'],
    p: ['theorem step (n : ℕ) : n + 0 = n := by', '  simp'],
    s: ['example : (2 : ℤ) ∣ 10 := by', '  decide'],
    a: ['lemma key (hp : p.Prime) : 2 ≤ p :=', '  hp.two_le'],
  };
  const tOk = mkTablet(CODE.ok, false, 0xcfeef8), tBad = mkTablet(CODE.bad, true, 0xcfeef8);
  const WHO = [
    { code: CODE.p, at: B.prof, from: new THREE.Vector3(-17, 11, -14), mid: new THREE.Vector3(-10, 8, -1), slot: new THREE.Vector3(-3.95, 5.0, 4.4), lab: label('tag', 'Professor') },
    { code: CODE.s, at: B.stud, from: new THREE.Vector3(0, 30, -22), mid: new THREE.Vector3(0, 18, 0), slot: new THREE.Vector3(0, 5.0, 5.2), lab: label('tag', 'Student') },
    { code: CODE.a, at: B.agent, from: new THREE.Vector3(17, 10, -14), mid: new THREE.Vector3(10, 7.5, -1), slot: new THREE.Vector3(3.95, 5.0, 4.4), lab: label('tag', 'Agent') },
  ];
  for (const w of WHO) { w.T = mkTablet(w.code, false, 0xcfeef8); w.lab.style.color = LABEL; }

  // ---------------- the rejected tablet's pieces: one mesh, every shard transformed on the CPU each frame
  const FR = fracture(r, 9, 6, 2), tris = FR.tris, NSH = tris.length;
  const VPS = 24, pos = new Float32Array(NSH * VPS * 3), nor = new Float32Array(NSH * VPS * 3);
  const bary = new Float32Array(NSH * VPS * 3), side = new Float32Array(NSH * VPS), flt = new Float32Array(NSH * VPS);
  const SL = [];   // per shard: local verts, normals, centroid, dynamics
  const h2 = SD / 2;
  tris.forEach(([a, b, c], si) => {
    if ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0) [b, c] = [c, b];
    const cx = (a[0] + b[0] + c[0]) / 3, cy = (a[1] + b[1] + c[1]) / 3;
    const V = [], N = [], Bc = [], Sd = [];
    const add = (p, z, n, bc, s) => { V.push(p[0] - cx, p[1] - cy, z); N.push(...n); Bc.push(...bc); Sd.push(s); };
    // faces carry barycentrics (their outline catches light like a polished bevel);
    // break faces carry their depth (0 at the back rim, 1 at the front) so both rims of every break glint
    const E = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], bk = [0, 1, 1], fr = [1, 0, 1];
    [a, b, c].forEach((p, k) => add(p, h2, [0, 0, 1], E[k], 0));
    [a, c, b].forEach((p, k) => add(p, -h2, [0, 0, -1], E[k], 0));
    for (const [p, q] of [[a, b], [b, c], [c, a]]) {
      const dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy), n = [dy / l, -dx / l, 0];
      add(p, -h2, n, bk, 1); add(q, -h2, n, bk, 1); add(q, h2, n, fr, 1);
      add(p, -h2, n, bk, 1); add(q, h2, n, fr, 1); add(p, h2, n, fr, 1);
    }
    bary.set(Bc, si * VPS * 3); side.set(Sd, si * VPS); flt.fill(FR.fault[si] ? 1 : 0, si * VPS, (si + 1) * VPS);
    // impact at the failing line; pieces fly away from it, toward the viewer, and fall
    const ix = -.55, iy = -.3, dx = cx - ix, dy = cy - iy, dl = Math.hypot(dx, dy) + .15;
    const sp = (1.1 + r() * 1.7) / (.6 + dl * .8);
    SL.push({ V: new Float32Array(V), N: new Float32Array(N), cx, cy,
      vl: new THREE.Vector3(dx / dl * sp + gauss(r) * .3, dy / dl * sp * .6 + .5 + r() * .9, .9 + r() * 1.8),
      ax: new THREE.Vector3(gauss(r), gauss(r), gauss(r)).normalize(), w: 3 + r() * 9, yaw: r() * 6.28 });
  });
  const shardG = new THREE.BufferGeometry();
  shardG.setAttribute('position', new THREE.BufferAttribute(pos, 3)); shardG.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  shardG.setAttribute('aBary', new THREE.BufferAttribute(bary, 3)); shardG.setAttribute('aSide', new THREE.BufferAttribute(side, 1)); shardG.setAttribute('aFault', new THREE.BufferAttribute(flt, 1));
  // thick dark glass: a smoky interior, a clearcoat that mirrors the room, and ice-cyan light running along every edge;
  // red lives only on the break faces of the pieces that sat on the fault line, and only for an instant
  const SU = { uIce: { value: col(ICE, 1) }, uBlood: { value: col(BLOOD, 1) }, uEdge: { value: 1 }, uRim: { value: .12 }, uFault: { value: 0 } };
  const shardMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: .05, transmission: 1, thickness: .55, ior: 1.52,
    attenuationColor: new THREE.Color(0x1a262c), attenuationDistance: .25, clearcoat: 1, clearcoatRoughness: .03, specularIntensity: .6, envMap: env, envMapIntensity: 1.25 });
  shardMat.onBeforeCompile = s => {
    Object.assign(s.uniforms, SU);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aBary; attribute float aSide, aFault; varying vec3 vBary; varying float vSide, vFault;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvBary = aBary; vSide = aSide; vFault = aFault;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uIce, uBlood; uniform float uEdge, uRim, uFault; varying vec3 vBary; varying float vSide, vFault;')
      .replace('#include <opaque_fragment>', `float bm = min(min(vBary.x, vBary.y), vBary.z);
        float ef = 1. - smoothstep(0., mix(.03, .07, vSide), bm);
        float fz = pow(1. - clamp(abs(dot(normal, normalize(vViewPosition))), 0., 1.), 4.);
        outgoingLight += uIce * (ef * (.35 + .65 * fz) * uEdge + fz * uRim);
        outgoingLight += uBlood * vFault * vSide * ef * uFault;
        outgoingLight = min(outgoingLight, vec3(2.2));
        #include <opaque_fragment>`);
  };
  shardMat.customProgramCacheKey = () => 'shard8';
  const shards = new THREE.Mesh(shardG, shardMat); shards.frustumCulled = false; shards.castShadow = true; shards.receiveShadow = true; g.add(shards);
  // the fault line: a thin crack that runs out from the failing step along the row the slab will break on
  const crack = (() => {
    const P = [], D = [], U = [], I = [], w = .011, ix = -.55;
    FR.row.forEach((p, k) => {
      const q = FR.row[Math.min(k + 1, FR.row.length - 1)], o = FR.row[Math.max(k - 1, 0)];
      const tx = q[0] - o[0], ty = q[1] - o[1], l = Math.hypot(tx, ty), nx = -ty / l * w, ny = tx / l * w;
      P.push(p[0] + nx, p[1] + ny, 0, p[0] - nx, p[1] - ny, 0); D.push(Math.abs(p[0] - ix), Math.abs(p[0] - ix)); U.push(0, 1);
      if (k) { const b = (k - 1) * 2; I.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); }
    });
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('aD', new THREE.Float32BufferAttribute(D, 1)); geo.setAttribute('aV', new THREE.Float32BufferAttribute(U, 1)); geo.setIndex(I);
    const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ uniforms: { uC: { value: col(BLOOD, 1.7) }, uR: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'attribute float aD, aV; varying float vD, vV; void main(){ vD = aD; vV = aV; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: 'uniform vec3 uC; uniform float uR; varying float vD, vV; void main(){ if (vD > uR) discard; float a = 1. - abs(vV * 2. - 1.); a = a * a * smoothstep(uR, uR - .25, vD); gl_FragColor = vec4(uC * a, 1.); }' }));
    m.position.z = SD / 2 + .01; m.renderOrder = 3; tBad.add(m); return m;
  })();
  const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _qf = new THREE.Quaternion(), _v = new THREE.Vector3(), _p = new THREE.Vector3();
  const _x = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);
  let shatterQ = null, shatterM = null;
  function shardsAt(st) {
    const G = 9.8, dt = 1 / 120;
    SL.forEach((s, si) => {
      // start: the piece where it sat in the slab, moving with the slab's frame
      const p = _p.set(s.cx, s.cy, 0).applyMatrix4(shatterM);
      const v = s.vl.clone().applyQuaternion(shatterQ);
      let ang = 0, landed = -1, n = Math.round(st / dt), wv = s.w; const qL = new THREE.Quaternion();
      for (let k = 0; k < n; k++) {
        if (landed < 0) {
          v.y -= G * dt; p.addScaledVector(v, dt); ang += wv * dt;
          const fl = hF(p.x, p.z) + .1;
          if (p.y < fl) { p.y = fl; if (Math.abs(v.y) > 1.6) { v.y = -v.y * .22; v.x *= .55; v.z *= .55; wv *= .5; } else { landed = k * dt; qL.setFromAxisAngle(s.ax, ang).premultiply(shatterQ); } }
        } else { const f = Math.exp(-9 * dt); v.x *= f; v.z *= f; p.x += v.x * dt; p.z += v.z * dt; p.y = hF(p.x, p.z) + h2; }
      }
      if (landed < 0) _q.setFromAxisAngle(s.ax, ang).premultiply(shatterQ);
      else { _qf.setFromAxisAngle(new THREE.Vector3(0, 1, 0), s.yaw).multiply(_x); _q.copy(qL).slerp(_qf, eo((st - landed) / .22)); }
      const V = s.V, N = s.N, o = si * VPS * 3;
      for (let k = 0; k < VPS; k++) {
        _v.set(V[k * 3], V[k * 3 + 1], V[k * 3 + 2]).applyQuaternion(_q).add(p); pos[o + k * 3] = _v.x; pos[o + k * 3 + 1] = _v.y; pos[o + k * 3 + 2] = _v.z;
        _v.set(N[k * 3], N[k * 3 + 1], N[k * 3 + 2]).applyQuaternion(_q); nor[o + k * 3] = _v.x; nor[o + k * 3 + 1] = _v.y; nor[o + k * 3 + 2] = _v.z;
      }
    });
    shardG.attributes.position.needsUpdate = true; shardG.attributes.normal.needsUpdate = true;
  }

  // ---------------- choreography
  const HOV = new THREE.Vector3(.2, 4.95, 4.7);
  const T1 = { a: B.step - .65, s: B.step + .02, v: B.step + .5 };            // holds
  const T2 = { a: B.step + .62, s: B.nothing - .02, v: B.nothing + .42, x: 33.42 };   // fails, shatters on the boom
  const face = (T, p) => { T.rotation.set(.08, Math.atan2(camera.position.x - p.x, camera.position.z - p.z) * .85 - .32, 0); };
  const fly = (T, t, a, dur, from, mid, to) => {
    const u = eo((t - a) / dur), b1 = from.clone().lerp(mid, u), b2 = mid.clone().lerp(to, u);
    T.position.copy(b1.lerp(b2, u));
    return u;
  };
  const accepted = [T1.v, B.right + .4];

  const CAM = [
        [B.kern, 7.5, .8, 31, 0, 8.6, 0], [B.word + 1, 4.6, 2.4, 24, 0, 8.3, 0], [B.step - .7, 2.4, 4.8, 16.5, .1, 6.6, 2.4],
        [B.step + .9, 1.3, 5.4, 13.4, .2, 5.9, 3.4], [T2.x + .1, .7, 5.3, 12.6, .3, 5.2, 4.2], [B.care + .4, -1.2, 4.6, 17.5, 0, 4.6, 3],
        [B.stud, 0, 6.2, 20.4, 0, 5.7, 2.6], [B.right - .2, 0, 6.3, 18.8, 0, 5.85, 3], [B.right + .9, 0, 6.4, 19.2, 0, 6.1, 2.4], [B.graph, 0, 8.6, 27.5, 0, 7.2, 0]];
  const camAt = t => { const c = spline(t, CAM); return new THREE.Vector3(c[0], c[1], c[2]); };
  // the rejected tablet's pose at any moment, from the camera path alone (so a render can start mid-shot)
  const badPose = (T, t) => { fly(T, t, T2.a, .55, new THREE.Vector3(12, 9, -3), new THREE.Vector3(7, 7, 3), HOV); const c = camAt(t);
    T.rotation.set(.08, Math.atan2(c.x - T.position.x, c.z - T.position.z) * .85 + .3, 0); T.scale.setScalar(1); T.updateMatrixWorld(true); };
  { const P = new THREE.Group(); badPose(P, T2.x); shatterQ = P.quaternion.clone(); shatterM = P.matrixWorld.clone(); }
  const fog = new THREE.FogExp2(0x05070a, .017);
  const shot = {
    g, t0: B.kern, t1: B.graph,
    update(t) {
      tok++;
      scene.fog = fog;
      scene.background.setRGB(.006, .008, .011);
      camera.fov = 34; camera.near = .3; camera.far = 600;
      const [px, py, pz, lx, ly, lz] = spline(t, CAM);
      camera.position.set(px, py, pz); camera.lookAt(lx, ly, lz);

      // lights come on with the first boom; the sign wakes on "Lean kernel"
      const L = eo((t - 27.92) / .45);
      key.intensity = 1500 * (.04 + .96 * L);

      rims.forEach(l => { l.intensity = 900 * (.55 + .45 * L); });
      back.material.uniforms.uK.value = .7 + .3 * L;
      const accP = Math.max(...accepted.map(a => pulse(t, a + .15, .06, .55)));
      const rejP = pulse(t, T2.v, .05, .5);
      const boom3 = pulse(t, 39.5, .05, .9);
      const wake = ss(B.word + 1.25, B.word + 2.1, t);
      // the ⊢ stays gold metal; a verdict shows only as a rim of light in the groove around it and a wash from its lamp
      const held = ss(B.right + .4, B.right + .8, t);
      inlayMat.emissive.copy(col(GOLD, 1)); inlayMat.emissiveIntensity = .06 + .2 * wake + .08 * accP;
      const vc = col(GOLD, 1).lerp(col(EM, 1), clamp(accP * 1.4 + held)).lerp(col(BLOOD, 1), rejP * .9);
      grooveMat.color.copy(vc).multiplyScalar(.3 * wake + 1.6 * accP + 1.1 * rejP + .9 * held + 1.4 * boom3);
      signL.color.copy(vc); signL.intensity = (100 * wake + 150 * accP + 90 * held + 200 * boom3) * L;
      shafts.forEach((s, i) => { s.material.uniforms.uA.value = s.userData.k * L * (.75 + .25 * wake + .3 * accP); s.rotation.y = t * .04 * (i + 1); });
      { const { P } = dust.userData; for (let i = 0; i < D; i++) { const [x, y, z, ph] = dd[i]; P.set([x + Math.sin(t * .25 + ph) * .5, (y + t * .2 + ph) % 22, z + Math.cos(t * .2 + ph) * .5], i * 3); } dust.dirty(); }
      // the step inlays: a wave of emerald runs outward on the last boom
      inlays.forEach(({ m, R }, i) => {
        const w = pulse(t, 39.5 + (9 - R) * .07, .06, .8);
        m.emissive.copy(col(EM, 1)); m.emissiveIntensity = 1.3 * w + .25 * accP;
      });

      // ---- tablet 1: holds, then is taken into the sign
      {
        const T = tOk; T.visible = t > T1.a && t < T1.v + .55;
        if (T.visible) {
          fly(T, t, T1.a, .65, new THREE.Vector3(-13, 8.5, 10), new THREE.Vector3(-5, 7.5, 8), HOV); face(T, T.position);
          const u = clamp((t - T1.s) / (T1.v - T1.s));
          scanAt(T, 1 - u, t > T1.s && t < T1.v + .1 ? 1 - ss(T1.v - .05, T1.v + .1, t) : 0);
          if (t > T1.v) T.userData.txt.material.uniforms.uScan.value = -1;
          const ok = ss(T1.v - .05, T1.v + .1, t);
          T.userData.edgeMat.color.copy(col(ICE, .15)).lerp(col(EM, 1.0), ok);
          const k = eio((t - T1.v - .1) / .42);
          if (k > 0) { T.position.lerp(TS, k); T.scale.setScalar(1 - .9 * k); T.rotation.y *= 1 - k; } else T.scale.setScalar(1);
        }
      }
      // ---- tablet 2: one step fails; it trembles, then breaks on the boom
      {
        const T = tBad; T.visible = t > T2.a && t < T2.x;
        if (T.visible) {
          badPose(T, t);
          const stop = (LY(2) - 26) / TH;                      // the scan halts just above the failing line, uv from top
          const u = eio(clamp((t - T2.s) / (T2.v - T2.s)));
          scanAt(T, lerp(1, 1 - stop - .06, u), t > T2.s ? 1 : 0, t > T2.v ? BLOOD : EM);
          if (t > T2.v) T.userData.txt.material.uniforms.uScan.value = -1;
          T.userData.edgeMat.color.copy(col(ICE, .15));   // no red frame: the failure shows as the crack alone
          crack.visible = t > T2.v; crack.material.uniforms.uR.value = lerp(0, 2.4, eo((t - T2.v) / (T2.x - T2.v)));
          const tr = ss(T2.v, T2.x, t) * .03;
          T.position.x += Math.sin(t * 97) * tr; T.position.y += Math.sin(t * 131 + 1) * tr * .6;
        }
      }
      shards.visible = t >= T2.x;
      if (shards.visible) {
        const st = t - T2.x;
        shardsAt(st);
        SU.uEdge.value = .6 + .7 * Math.exp(-st / .3); SU.uFault.value = 1.6 * Math.exp(-st / .22);
      }

      // ---- the three: each arrives from its own side; one sheet of light judges all three alike
      WHO.forEach((w, i) => {
        const T = w.T; T.visible = t > w.at - 1.15;
        if (!T.visible) { w.lab.style.opacity = 0; return; }
        const u = fly(T, t, w.at - 1.15, 1.15, w.from, w.mid, w.slot);
        T.position.y += .18 * ss(39.45, 40.2, t);
        // turned a little inward, toward the monolith, and tipped forward: the camera sees the inner side and the lit top of each block
        const yc = Math.atan2(camera.position.x - T.position.x, camera.position.z - T.position.z);
        T.rotation.set(.1, yc + (i === 1 ? .16 : -Math.sign(w.slot.x) * .42) + (1 - u) * (i - 1) * 1.4, (1 - u) * (1 - i) * .3);
        const su = clamp((t - (B.right - .25)) / .65);
        scanAt(T, 1 - su, t > B.right - .25 && t < B.right + .5 ? 1 - ss(B.right + .35, B.right + .5, t) : 0);
        if (t > B.right + .45) T.userData.txt.material.uniforms.uScan.value = -1;
        const ok = ss(B.right + .3, B.right + .45, t);
        T.userData.edgeMat.color.copy(col(ICE, .15 + .15 * (1 - u))).lerp(col(EM, 1.0 + .6 * boom3), ok);
        T.userData.txt.material.uniforms.uA.value = 1;
        const sp = toScreen(T.position.clone().add(new THREE.Vector3(0, -1.5, 0)));
        w.lab.style.left = sp.x + 'px'; w.lab.style.top = sp.y + 'px';
        w.lab.style.opacity = (ss(w.at - .1, w.at + .25, t) * (1 - ss(B.rightE - .1, B.rightE + .3, t))).toFixed(3);
      });

      bokeh.enabled = true;
      const fd = camera.position.distanceTo(new THREE.Vector3(lx, ly, lz));
      bokeh.uniforms.focus.value = fd; bokeh.uniforms.aperture.value = .00008; bokeh.uniforms.maxblur.value = .0035;
      dust.lens(34, fd, .03);
      bloom.strength = .55; bloom.threshold = .7; bloom.radius = .55;
      renderer.toneMappingExposure = 1.12;
      grade.uniforms.uFade.value = Math.max(1 - ss(B.kern, B.kern + .3, t), ss(B.graph - .45, B.graph - .05, t));
    },
  };
  return [shot];
}
