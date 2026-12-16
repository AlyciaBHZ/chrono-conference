// Shot 1 (v8): a ruined colonnade in haze; one shaft of light falls on a brass armillary sphere.
// "For more than two thousand years, mathematics has asked questions that outlive empires."
import { THREE, camera, scene, bloom, bokeh, grade, renderer, M, text3d, studioEnv, keySpot, shade, noiseTex, shaft, dofPoints,
  rng, gauss, lerp, ss, eo, eio, clamp, spline } from './core.js';

function flutedShaft(r, h, flutes = 20, depth = .06) {
  const g = new THREE.CylinderGeometry(r * .9, r, h, flutes * 6, 10, true);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), th = Math.atan2(z, x), rr = Math.hypot(x, z);
    const k = 1 - depth * Math.pow(.5 + .5 * Math.cos(th * flutes), 3);
    p.setX(i, x / rr * rr * k); p.setZ(i, z / rr * rr * k);
  }
  g.computeVertexNormals();
  return g;
}

// a flat bevelled annulus, extruded: a ring with real edges for the metal to catch light on
function ringGeo(R, w, d) {
  const s = new THREE.Shape(); s.absarc(0, 0, R, 0, Math.PI * 2, false);
  const hole = new THREE.Path(); hole.absarc(0, 0, R - w, 0, Math.PI * 2, true); s.holes.push(hole);
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelThickness: .03, bevelSize: .025, bevelSegments: 2, curveSegments: 160 });
  g.translate(0, 0, -d / 2); return g;
}

export function temple(B) {
  const g = new THREE.Group();
  const r = rng(101);
  const env = studioEnv({ keyK: 1.6, rimK: 1.1, fillK: .35 });
  // ---------------- stone
  const sMap = noiseTex(512, 512, { scale: 40, oct: 6, seed: 3, contrast: 1.5, base: .52, srgb: true });
  const sBump = noiseTex(512, 512, { scale: 14, oct: 5, seed: 4, contrast: 1.8, base: .5 });
  const stone = M.stone(sMap, sBump); stone.color.set(0x6f665b); stone.envMapIntensity = .25;
  const floorMap = noiseTex(1024, 1024, { scale: 90, oct: 6, seed: 9, contrast: 1.2, base: .5, srgb: true, repeat: 6 });
  const floorRough = noiseTex(512, 512, { scale: 30, oct: 4, seed: 10, contrast: 1.5, base: .45, repeat: 10 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: 0x2a2621, map: floorMap, roughness: .82, roughnessMap: floorRough, metalness: 0 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; g.add(floor);

  const shaftG = flutedShaft(.85, 11), baseG = new THREE.BoxGeometry(2.3, .55, 2.3), torusG = new THREE.TorusGeometry(.98, .16, 12, 48), capG = new THREE.BoxGeometry(2.4, .45, 2.4), echG = new THREE.CylinderGeometry(1.15, .85, .5, 48);
  const cols = new THREE.Group(); g.add(cols);
  const colPos = [];
  for (let side = -1; side <= 1; side += 2) for (let k = 0; k < 13; k++) {
    const z = 12 - k * 7.5, x = side * 8.5;
    const broken = (k % 4 === 2 && side < 0) || (k % 5 === 3 && side > 0) || k > 10 && r() < .5;
    const c = new THREE.Group(); c.position.set(x, 0, z);
    const b = new THREE.Mesh(baseG, stone); b.position.y = .275; c.add(b);
    const tb = new THREE.Mesh(torusG, stone); tb.rotation.x = Math.PI / 2; tb.position.y = .7; c.add(tb);
    const hgt = broken ? 3 + r() * 5 : 11;
    const sh = new THREE.Mesh(broken ? flutedShaft(.85, hgt) : shaftG, stone); sh.position.y = .7 + hgt / 2; c.add(sh);
    if (!broken) { const e = new THREE.Mesh(echG, stone); e.position.y = .7 + hgt + .25; c.add(e); const cp = new THREE.Mesh(capG, stone); cp.position.y = .7 + hgt + .72; c.add(cp); }
    else { sh.rotation.z = (r() - .5) * .04; }
    c.rotation.y = r() * .3; cols.add(c); colPos.push([x, z, broken]);
  }
  // architrave fragments over the intact pairs, and fallen drums on the floor
  for (let k = 0; k < 13; k++) if (k % 3 !== 2 && k < 10) for (const side of [-1, 1]) {
    const beam = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.1, 7.6), stone); beam.position.set(side * 8.5, 13.2, 12 - k * 7.5 - 3.75); if (k % 4 === 3) beam.rotation.z = side * .05; cols.add(beam);
  }
  const drumG = new THREE.CylinderGeometry(.85, .85, 1.6, 40);
  for (let i = 0; i < 9; i++) { const d = new THREE.Mesh(drumG, stone); d.rotation.set(Math.PI / 2, 0, r() * 3); d.rotation.z = (r() - .5) * 2.5; d.position.set((r() < .5 ? -1 : 1) * (4.5 + r() * 3), .85, 6 - r() * 70); cols.add(d); }
  shade(cols);

  // ---------------- the armillary sphere, on a stone pedestal under the light
  const AC = new THREE.Vector3(0, 7.2, -20);
  const gold = M.gold(), brass = M.brass(), obs = M.obsidian();
  for (const m of [gold, brass, obs]) m.envMap = env;
  gold.envMapIntensity = 1.1; brass.envMapIntensity = .9; obs.envMapIntensity = 1.2;
  const ped = new THREE.Group(); ped.position.set(AC.x, 0, AC.z); g.add(ped);
  const pb = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 3, .8, 64), stone); pb.position.y = .4; ped.add(pb);
  const pc = new THREE.Mesh(flutedShaft(1.1, 2.4, 16, .05), stone); pc.position.y = 2; ped.add(pc);
  const pt = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.3, .4, 64), stone); pt.position.y = 3.4; ped.add(pt);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(.12, .2, 2.8, 24), brass); stem.position.y = 4.9; ped.add(stem);
  const cradle = new THREE.Mesh(new THREE.TorusGeometry(4.9, .1, 12, 160, Math.PI), brass); cradle.position.y = 7.2; cradle.rotation.z = Math.PI; ped.add(cradle);
  const arm = new THREE.Group(); arm.position.copy(AC); g.add(arm);
  const tilt = new THREE.Group(); tilt.rotation.z = .41; arm.add(tilt);                      // the earth's axial tilt
  const rings = [];
  const addRing = (R, w, d, mat, rx, ry, ticks) => {
    const holder = new THREE.Group(); holder.rotation.set(rx, ry, 0);
    const m = new THREE.Mesh(ringGeo(R, w, d), mat); holder.add(m);
    if (ticks) {
      const tg = new THREE.BoxGeometry(.03, w * .55, d + .06), im = new THREE.InstancedMesh(tg, gold, ticks), o = new THREE.Object3D();
      for (let i = 0; i < ticks; i++) { const a = i / ticks * Math.PI * 2, rr = R - w / 2; o.position.set(Math.cos(a) * rr, Math.sin(a) * rr, 0); o.rotation.z = a + Math.PI / 2; o.scale.set(1, i % 5 === 0 ? 1.6 : 1, 1); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }
      holder.add(im);
    }
    tilt.add(holder); rings.push(holder); return holder;
  };
  addRing(4.6, .34, .18, gold, 0, 0, 120);             // meridian
  addRing(4.25, .26, .14, brass, Math.PI / 2, 0, 72);  // equator
  addRing(4.25, .22, .12, gold, Math.PI / 2 - .41, .3, 0);   // ecliptic
  addRing(3.6, .16, .1, brass, Math.PI / 2, 0, 0).position.y = 2.1;   // tropic
  addRing(3.6, .16, .1, brass, Math.PI / 2, 0, 0).position.y = -2.1;
  addRing(3.9, .18, .12, gold, 0, Math.PI / 2, 0);     // colure
  const axis = new THREE.Mesh(new THREE.CylinderGeometry(.06, .06, 11, 16), gold); tilt.add(axis);
  for (const s of [-1, 1]) { const k = new THREE.Mesh(new THREE.SphereGeometry(.2, 24, 16), gold); k.position.y = s * 5.5; tilt.add(k); }
  const core = new THREE.Mesh(new THREE.SphereGeometry(1.25, 64, 48), obs); tilt.add(core);
  const band = new THREE.Mesh(new THREE.TorusGeometry(1.27, .025, 8, 96), gold); band.rotation.x = Math.PI / 2; tilt.add(band);
  shade(arm); shade(ped);

  // ---------------- floating mathematics: solid gold glyphs drifting between the columns
  const GL = ['∑', '∫', 'π', '√', '∞', '∀', 'ℕ', '=', 'φ', '∂', '≤', 'λ', '2', '3', '5', '7', '∃', 'θ', '∇', 'e'];
  const glyphs = [];
  for (let i = 0; i < 24; i++) {
    const ch = GL[i % GL.length], s = .5 + Math.pow(r(), 2) * 1.2;
    const m = new THREE.Mesh(text3d(ch, { f: 'serifB', size: s, depth: s * .22, bevel: s * .03 }), i % 3 ? gold : brass);
    const p = new THREE.Vector3((r() - .5) * 13, 1.6 + r() * 11, 8 - r() * 52);
    if (Math.abs(p.x) < 2.2 && p.z < -12 && p.z > -28) p.x += 6 * Math.sign(p.x || 1);
    m.userData = { p, ax: new THREE.Vector3(gauss(r), gauss(r), gauss(r)).normalize(), w: .08 + r() * .18, ph: r() * 6.28, bob: .2 + r() * .4 };
    m.castShadow = true; glyphs.push(m); g.add(m);
  }

  // ---------------- light: one warm shaft from above, one cool rim from the depth
  const key = keySpot(0xffd6a0, 1400, { angle: .34, penumbra: .7, decay: 1.6, far: 120, mapSize: 2048 });
  key.position.set(-7, 38, -14); key.target.position.copy(AC).add(new THREE.Vector3(0, -3, 0)); g.add(key, key.target);
  // cool rim from high behind the instrument only (a narrow spot, so the floor never mirrors it into the lens)
  const rim = new THREE.SpotLight(0x9cc8ff, 650, 0, .22, .6, 1.6); rim.position.set(6, 30, -62); rim.target.position.copy(AC); g.add(rim, rim.target);
  // moonlight down the colonnade so the columns have form
  for (const [x, z] of [[-14, 6], [14, -10], [-14, -34], [14, -52]]) { const s = new THREE.SpotLight(0x7f97b8, 230, 0, .5, .9, 1.5); s.position.set(x * .2, 34, z); s.target.position.set(x * .55, 2, z - 4); g.add(s, s.target); }
  // a far doorway glow: the colonnade ends in light, the columns stand in silhouette
  const door = new THREE.Mesh(new THREE.PlaneGeometry(220, 120), new THREE.ShaderMaterial({ uniforms: { uC: { value: new THREE.Color(0xffc98a).multiplyScalar(.22) } }, fog: false, depthWrite: false,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uC; varying vec2 vU; void main(){ vec2 d = (vU - vec2(.5, .38)) * vec2(1., 1.6); float a = exp(-dot(d, d) * 14.) * .8 + exp(-dot(d, d) * 3.) * .35; gl_FragColor = vec4(uC * a, 1.); }' }));
  door.position.set(0, 14, -125); g.add(door);
  const fill = new THREE.HemisphereLight(0x2b3a4a, 0x0d0b09, .8); g.add(fill);
  const beam = shaft(2.2, 6.8, 40, 0xffdcae, .05); beam.position.set(AC.x - 3.5, 22, AC.z + 2.4); beam.rotation.z = -.19; beam.rotation.x = .1; g.add(beam);
  // dust in the beam
  const D = 500, dust = dofPoints(D, { maxPx: 26 }); g.add(dust);
  const dd = []; for (let i = 0; i < D; i++) dd.push([AC.x - 4 + gauss(r) * 2.6, r() * 30, AC.z + 2 + gauss(r) * 3, r() * 6.28]);
  { const { C, S, A } = dust.userData; for (let i = 0; i < D; i++) { C.set([1.3, 1.1, .8], i * 3); S[i] = .025 + r() * .03; A[i] = .35 + r() * .4; } }

  const fog = new THREE.FogExp2(0x07080a, .021);
  const shot = {
    g, t0: 0, t1: B.l1 - .2,
    update(t) {
      scene.fog = fog;
      scene.background.setRGB(.012, .013, .016);
      // camera: a slow push between the columns, rising a little, toward the instrument
      const c = spline(t, [[0, 1.2, 3.6, 16], [B.math, .6, 4.6, 5], [B.l1, -.4, 6.2, -6.5]]);
      camera.position.set(c[0], c[1], c[2]);
      camera.fov = 36;
      camera.lookAt(AC.x + .3, AC.y - .6 + .4 * ss(0, B.l1, t), AC.z);
      // the instrument turns; the rings settle into alignment as the line ends
      const turn = t * .12;
      rings.forEach((h, i) => { h.rotation.y = (i % 2 ? -1 : 1) * turn * (.4 + i * .12) + (i === 2 ? .3 : 0); });
      tilt.rotation.y = -.25 + t * .04;
      for (const m of glyphs) { const u = m.userData; m.position.copy(u.p).add(new THREE.Vector3(0, Math.sin(t * .6 + u.ph) * u.bob, 0)); m.quaternion.setFromAxisAngle(u.ax, u.ph + t * u.w); }
      { const { P } = dust.userData; for (let i = 0; i < D; i++) { const [x, y, z, ph] = dd[i]; P.set([x + Math.sin(t * .2 + ph) * .5, (y + t * .25) % 30, z + Math.cos(t * .17 + ph) * .5], i * 3); } dust.dirty(); dust.lens(36, camera.position.distanceTo(AC), .04); }
      bokeh.enabled = true; bokeh.uniforms.focus.value = camera.position.distanceTo(AC); bokeh.uniforms.aperture.value = .00012; bokeh.uniforms.maxblur.value = .006;
      bloom.strength = .5; bloom.threshold = .7; bloom.radius = .6;
      renderer.toneMappingExposure = 1.15;
      grade.uniforms.uFade.value = 1 - ss(.1, 1.6, t) + ss(B.l1 - .45, B.l1 - .2, t);
    },
  };
  return [shot];
}
