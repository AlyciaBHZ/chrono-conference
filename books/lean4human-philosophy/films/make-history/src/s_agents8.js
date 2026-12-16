// Shot 4 (v8): the agents.
// A glass probe assembles in the dark and lights. It divides into a swarm that races down a canyon of stacked paper,
// turning page after page as it passes. Out of the canyon the swarm fans into a delta of search paths, grown as metal
// tubes; dead ends cool to oxblood. The survivors run on toward one black monolith far away: the judge.
// "Today, a new kind of mind has joined the search. / Agents that read paper after paper, try path after path,
//  and never sleep. / But a proof is only as strong as its judge."
import { THREE, camera, scene, bloom, bokeh, grade, renderer, M, studioEnv, keySpot, shade, noiseTex, canvasTex, dofPoints, RoundedBoxGeometry, glowTex,
  rng, gauss, lerp, ss, eo, eio, clamp, spline } from './core.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const EQ = ['∀ n > 2, ∃ p q, n = p + q', 'ζ(s) = ∑ n⁻ˢ', '⊢ a + b = b + a', '∫ f dμ ≤ ‖f‖', 'π(x) ~ x / log x', 'ρ = ∑ pᵢ |ψᵢ⟩⟨ψᵢ|', '∃ k, 2ᵏ ∣ m', 'a² + b² = c²'];

// a printed page: title, two columns of grey "words", now and then a display equation; unreadable on purpose
function paperTex(seed) {
  const r = rng(seed);
  return canvasTex(512, 724, (g, w, h) => {
    g.fillStyle = '#e6dfd0'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(110,95,70,${(r() * .06).toFixed(3)})`; g.fillRect(r() * w, r() * h, 1 + r() * 2.5, 1); }
    const ink = a => `rgba(34,32,40,${a.toFixed(3)})`;
    let y = 56;
    g.fillStyle = ink(.6); g.fillRect(w / 2 - 150 - r() * 40, y, 300 + r() * 80, 13); y += 28;
    g.fillStyle = ink(.32); g.fillRect(w / 2 - 90, y, 180, 7); y += 36;
    const cols = r() < .65 ? [[40, 206], [266, 206]] : [[52, 408]];
    for (const [x0, cw] of cols) {
      let yy = y;
      while (yy < h - 60) {
        if (r() < .13) {
          g.fillStyle = ink(.75); g.font = `italic ${15 + (r() * 5 | 0)}px "DejaVu Serif"`; g.textAlign = 'center';
          g.fillText(EQ[(r() * EQ.length) | 0], x0 + cw / 2, yy + 20); yy += 40; continue;
        }
        const n = 4 + (r() * 7 | 0);
        for (let k = 0; k < n && yy < h - 60; k++) {
          const lw = k === n - 1 ? cw * (.3 + r() * .5) : cw;
          let x = x0; while (x < x0 + lw - 8) { const ww = 7 + r() * 30; g.fillStyle = ink(.24 + r() * .14); g.fillRect(x, yy, Math.min(ww, x0 + lw - x), 4.5); x += ww + 5; }
          yy += 11;
        }
        yy += 10;
      }
    }
    g.fillStyle = ink(.35); g.fillRect(w / 2 - 6, h - 34, 12, 6);
  });
}

// the side of a ream: page edges in fine horizontal lines
function edgeTex(seed) {
  const r = rng(seed);
  return canvasTex(128, 256, (g, w, h) => {
    g.fillStyle = '#d8d0bf'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 2) { g.fillStyle = `rgba(80,70,52,${(.06 + r() * .2).toFixed(3)})`; g.fillRect(0, y, w, 1); }
    for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(60,50,40,${(r() * .08).toFixed(3)})`; g.fillRect(r() * w, r() * h, 1, 1 + r() * 4); }
  });
}

// one icosahedron, cut into 20 thick glass plates that can fly in and lock together
function facetGeos(R, th) {
  const ico = new THREE.IcosahedronGeometry(R, 0), p = ico.attributes.position, out = [];
  const v = i => new THREE.Vector3().fromBufferAttribute(p, i);
  for (let f = 0; f < p.count; f += 3) {
    const a = v(f), b = v(f + 1), c = v(f + 2), ctr = a.clone().add(b).add(c).divideScalar(3), n = ctr.clone().normalize();
    const loc = q => q.clone().sub(ctr).multiplyScalar(.955);
    const A = loc(a), Bq = loc(b), C = loc(c), inn = q => q.clone().multiplyScalar(.78).addScaledVector(n, -th);
    const A2 = inn(A), B2 = inn(Bq), C2 = inn(C);
    const tri = [A, Bq, C, A2, C2, B2, A, A2, B2, A, B2, Bq, Bq, B2, C2, Bq, C2, C, C, C2, A2, C, A2, A];
    const geo = new THREE.BufferGeometry().setFromPoints(tri); geo.computeVertexNormals();
    out.push({ geo, ctr, n });
  }
  return out;
}

// shader patch: tubes appear along their arc as uT passes each vertex's time aT; the fresh end glows and cools to metal;
// a dead end (aDead) flushes red at the tip and then cools to oxblood
const U = { uT: { value: 0 } };
function growMat(mat, head, deadCol = new THREE.Color(0x0a0b0d), deadHead = new THREE.Color(.12, .24, .3)) {
  mat.onBeforeCompile = sh => {
    sh.uniforms.uT = U.uT; sh.uniforms.uHead = { value: head }; sh.uniforms.uDeadCol = { value: deadCol }; sh.uniforms.uDeadHead = { value: deadHead };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aT; attribute float aDead; varying float vT; varying float vDead;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvT = aT; vDead = aDead;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uT; uniform vec3 uHead, uDeadCol, uDeadHead; varying float vT; varying float vDead;')
      .replace('#include <clipping_planes_fragment>', 'if (vT > uT) discard;\n#include <clipping_planes_fragment>')
      .replace('#include <color_fragment>', '#include <color_fragment>\nfloat dm = smoothstep(vDead + .05, vDead + .6, uT); diffuseColor.rgb = mix(diffuseColor.rgb, uDeadCol, dm);')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .75, dm);')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = mix(metalnessFactor, .3, dm);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nfloat age = uT - vT; vec3 hc = mix(uHead, uDeadHead, smoothstep(vDead - .25, vDead - .02, uT));\ntotalEmissiveRadiance += hc * (.9 * exp(-age * 4.) + .3 * exp(-age * 2.2) + .004) * (1. - smoothstep(vDead, vDead + .7, uT));');
  };
  mat.customProgramCacheKey = () => 'grow1';
  return mat;
}
function growDepth() {
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  d.onBeforeCompile = sh => {
    sh.uniforms.uT = U.uT;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aT; varying float vT;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvT = aT;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uT; varying float vT;').replace('#include <clipping_planes_fragment>', 'if (vT > uT) discard;\n#include <clipping_planes_fragment>');
  };
  d.customProgramCacheKey = () => 'growDepth1';
  return d;
}

export function agents8(B) {
  const g = new THREE.Group(), r = rng(404);
  const env = studioEnv({ keyK: 1.6, rimK: 1.5, fillK: .3 });
  const P0 = new THREE.Vector3(0, 3.3, 0);
  const Z0 = -30, Z1 = -112, MZ = -330;          // canyon from Z0 to Z1; the monolith's front face at MZ
  const tL = B.mind + .55;                        // the swarm launches

  // ---------------- camera: close on the probe, then a fast run down the canyon, out over the delta, crane up to the judge
  const CK = [
    [B.now, 2.2, 3.0, 7.4, 0, 3.3, 0],
    [B.mind, 1.2, 3.3, 5.0, 0, 3.35, 0],
    [B.mind + .95, .5, 3.7, 4.0, 0, 3.8, -20],
    [B.l4 - .35, 0, 4.1, -16, 0, 4.6, -50],
    [B.l4 + 1.0, .7, 4.5, -44, 0, 4.9, -80],
    [B.path - .1, -.5, 5.8, -94, 0, 4.4, -132],
    [B.path + .9, 0, 11, -124, 0, 2.8, -172],
    [B.sleep + .6, -5, 16.5, -154, 0, 4, -216],
    [B.judge + .3, -3, 18.5, -176, 0, 16, -300],
    [B.judge + 1.6, -16, 23, -190, 0, 38, -330],
    [B.kern, -44, 29, -208, -2, 54, -330],
  ];
  const camAt = t => spline(t, CK);

  // ---------------- floor: dark polished stone under everything
  const fMap = noiseTex(1024, 1024, { scale: 80, oct: 6, seed: 21, contrast: 1.1, base: .5, srgb: true, repeat: 14 });
  const fRough = noiseTex(512, 512, { scale: 26, oct: 5, seed: 22, contrast: 1.6, base: .5, repeat: 24 });
  const floorMat = new THREE.MeshStandardMaterial({ color: 0x15161a, map: fMap, roughness: .78, roughnessMap: fRough, metalness: .05, envMap: env, envMapIntensity: .14 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(900, 1000), floorMat);
  floor.rotation.x = -Math.PI / 2; floor.position.z = -300; floor.receiveShadow = true; g.add(floor);

  // ---------------- the probe: 20 glass plates around a light
  const glass = new THREE.MeshPhysicalMaterial({ color: 0x0e1418, metalness: 0, roughness: .1, transparent: true, opacity: .3, envMap: env, envMapIntensity: 3.6, clearcoat: 1, clearcoatRoughness: .02, specularIntensity: 1, ior: 1.5, iridescence: .45, iridescenceIOR: 1.35, iridescenceThicknessMinimum: 180, iridescenceThicknessMaximum: 620, side: THREE.DoubleSide, depthWrite: false });
  const cheapGlass = new THREE.MeshPhysicalMaterial({ color: 0x8fc4da, metalness: .1, roughness: .16, transparent: true, opacity: .32, envMap: env, envMapIntensity: 2.0, clearcoat: 1, clearcoatRoughness: .04, iridescence: .5, iridescenceIOR: 1.3, side: THREE.DoubleSide, depthWrite: false });
  const hero = new THREE.Group(); g.add(hero);
  const facets = facetGeos(1.15, .16).map(({ geo, ctr, n }, i) => {
    const m = new THREE.Mesh(geo, glass); m.userData = { ctr, n, d: 3 + r() * 5, ax: new THREE.Vector3(gauss(r), gauss(r), gauss(r)).normalize(), spin: (r() - .5) * 9, lock: B.today - .25 + r() * .3 - (i % 3) * .04 };
    m.castShadow = true; hero.add(m); return m;
  });
  const heroCore = new THREE.Mesh(new THREE.SphereGeometry(.13, 48, 32), new THREE.MeshBasicMaterial({ color: 0x000000 })); hero.add(heroCore);
  const heroGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0x000000, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); heroGlow.scale.setScalar(2.4); hero.add(heroGlow);
  const gold = M.gold(); gold.envMap = env; gold.envMapIntensity = 1.2;
  const gimbal = [new THREE.Mesh(new THREE.TorusGeometry(1.9, .028, 10, 160), gold), new THREE.Mesh(new THREE.TorusGeometry(2.15, .02, 10, 160), gold)];
  for (const m of gimbal) { m.castShadow = true; hero.add(m); }
  const heroL = new THREE.PointLight(0xa8e2ff, 0, 0, 2); g.add(heroL);
  const hKey = new THREE.SpotLight(0xffd6a8, 0, 0, .22, .6, 1.5); hKey.position.set(-9, 14, 8); hKey.target.position.copy(P0); g.add(hKey, hKey.target);
  const hRim = new THREE.SpotLight(0x9cc8ff, 0, 0, .2, .6, 1.5); hRim.position.set(7, 9, -14); hRim.target.position.copy(P0); g.add(hRim, hRim.target);

  // ---------------- the swarm: instanced crystals with a lit heart each; also rides the heads of the search paths later
  const NX = 480;
  const xGeo = new THREE.OctahedronGeometry(1, 0); xGeo.scale(.34, 1, .34);
  const xMesh = new THREE.InstancedMesh(xGeo, cheapGlass, NX); xMesh.frustumCulled = false; g.add(xMesh);
  const cMesh = new THREE.InstancedMesh(new THREE.SphereGeometry(.09, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }), NX); cMesh.frustumCulled = false; g.add(cMesh);
  cMesh.setColorAt(0, new THREE.Color(1, 1, 1));
  const NS = 40, NEAR = 12, swarm = [];
  for (let i = 0; i < NS; i++) {
    const d = new THREE.Vector3(gauss(r), gauss(r) * .8, gauss(r) - .4).normalize(); if (d.z > .1) { d.z = .1; d.normalize(); }
    const near = i <= NEAR;
    swarm.push({ dir: d, lx: clamp(gauss(r) * (near ? 1.0 : 1.4), -1.9, 1.9), ly: near ? 1.8 + r() * 4.6 : 2 + r() * 8, lead0: near ? 3 + r() * 9 : 28 + r() * 30, v: near ? (i % 6 === 5 ? -2.5 - r() * 2.5 : .3 + Math.pow(r(), 1.4) * 2.6) : 1 + r() * 2, ph: r() * 6.28, w: .7 + r() * 1.3, s: near ? .55 + r() * .3 : .2 + r() * .12, born: B.mind + r() * .25 });
  }
  for (const c of swarm) if (c.v < 0) { c.lx = (r() < .5 ? -1 : 1) * (1.3 + r() * .5); c.ly = 2.2 + r() * 4; }
  swarm[0] = { ...swarm[0], lx: 0, ly: 3.7, lead0: 4, v: 9, s: .5, born: B.mind - 1 };   // the hero itself
  const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _o = new THREE.Object3D(), _q = new THREE.Quaternion(), _y = new THREE.Vector3(0, 1, 0), _c = new THREE.Color();
  function flowPos(c, t, o) {
    const cz = camAt(t)[2], dt = Math.max(0, t - tL);
    const lead = c.lead0 + c.v * dt;
    return o.set(c.lx + Math.sin(t * c.w + c.ph) * .5, c.ly + Math.cos(t * c.w * .8 + c.ph) * .32, cz - lead);
  }
  function swarmPos(c, i, t, o) {
    if (i === 0) { const base = _b.copy(P0).add(new THREE.Vector3(0, Math.sin(t * 1.3) * .08, 0)); flowPos(c, t, o); return o.lerp(base, 1 - ss(B.mind + .3, B.mind + 1.5, t)); }
    const k = eo((t - c.born) / .65);
    const burst = _b.copy(P0).addScaledVector(c.dir, 1.0 + 2.6 * k);
    flowPos(c, t, o);
    return o.lerp(burst, 1 - ss(B.mind + .3, B.mind + 1.4, t));
  }
  const swL = [1, 2, 3].map(() => { const l = new THREE.PointLight(0x9fdcff, 0, 0, 2); g.add(l); return l; });

  // ---------------- the canyon: towers of reams, and loose pages hanging in the air that turn as the swarm goes by
  const canyon = new THREE.Group(); g.add(canyon);
  const pages = [0, 1, 2, 3].map(i => paperTex(500 + i));
  const eTex = edgeTex(7);
  const paperM = pages.map(tx => { const m = M.paper(tx); m.roughness = .85; m.color.set(0xd9d2c4); return m; });
  const edgeM = M.paper(eTex); edgeM.color.set(0xcfc6b4); edgeM.roughness = .92;
  const darkEdge = new THREE.MeshStandardMaterial({ color: 0x3a352d, roughness: .95 });
  const reams = [];
  for (const side of [-1, 1]) for (let row = 0; row < 3; row++) {
    for (let z = Z0 + 2 - r() * 2; z > Z1 - 6; z -= 2.9 + r() * 1.4) {
      const x = side * (4.7 + row * 3.1 + (r() - .5) * .8);
      const Hh = (row === 0 ? 4 + r() * 7 : row === 1 ? 9 + r() * 10 : 14 + r() * 14) * (z > Z0 - 6 ? .6 : 1);
      let y = 0, lean = (r() - .5) * .03, lx = 0, yaw = (r() - .5) * .3;
      while (y < Hh) {
        const th = .22 + r() * .34;
        reams.push([x + lx + (r() - .5) * .12, y + th / 2, z + (r() - .5) * .14, yaw + (r() - .5) * .14, th]);
        y += th; lx += lean * th * 3;
      }
    }
  }
  const reamGeo = new THREE.BoxGeometry(1, 1, 1);
  const reamMesh = new THREE.InstancedMesh(reamGeo, [edgeM, edgeM, paperM[0], darkEdge, edgeM, edgeM], reams.length);
  reams.forEach(([x, y, z, yaw, th], i) => { _o.position.set(x, y, z); _o.rotation.set(0, yaw, 0); _o.scale.set(2.1, th, 2.97); _o.updateMatrix(); reamMesh.setMatrixAt(i, _o.matrix); });
  reamMesh.castShadow = reamMesh.receiveShadow = true; canyon.add(reamMesh);
  // loose pages, hung in the air at the canyon's edges, facing in and toward the lens
  const sheetGeo = new THREE.BoxGeometry(2.1, 2.97, .018);
  const sheetSets = [0, 1, 2, 3].map(k => {
    const list = [];
    for (let i = 0; i < 120; i++) {
      const side = r() < .5 ? -1 : 1, z = Z0 + 4 - r() * (Z0 - Z1 + 2);
      list.push({ p: new THREE.Vector3(side * (2.9 + r() * 1.8), 1.2 + Math.pow(r(), 1.8) * 12, z), yaw: -side * (.75 + (r() - .5) * .5), rx: (r() - .5) * .25, rz: (r() - .5) * .3, ph: r() * 6.28, dz: (r() - .5) * 6 });
    }
    const m = new THREE.InstancedMesh(sheetGeo, [edgeM, edgeM, edgeM, edgeM, paperM[k], paperM[(k + 1) % 4]], list.length);
    m.castShadow = m.receiveShadow = true; m.frustumCulled = false; canyon.add(m);
    return { m, list };
  });
  // a few pages lying on the floor of the canyon
  const lying = new THREE.InstancedMesh(sheetGeo, [edgeM, edgeM, edgeM, edgeM, paperM[2], paperM[3]], 70);
  for (let i = 0; i < 70; i++) { _o.position.set((r() - .5) * 7, .02, Z0 + 6 - r() * (Z0 - Z1 + 8)); _o.rotation.set(-Math.PI / 2, 0, r() * 6.28); _o.scale.set(1, 1, 1); _o.updateMatrix(); lying.setMatrixAt(i, _o.matrix); }
  lying.receiveShadow = true; canyon.add(lying);

  // ---------------- the delta: search trees grown as tubes, merged into one mesh each, revealed by time in the shader
  const segs = [], treeGeos = [], farGeos = [], convGeos = [], leaves = [];
  function addSeg(curve, t0, t1, dead, rad, list, tub, parent, kind) {
    const tg = new THREE.TubeGeometry(curve, tub, rad, 6, false);
    const n = tg.attributes.position.count, aT = new Float32Array(n), aD = new Float32Array(n);
    for (let v = 0; v < n; v++) { aT[v] = t0 + (t1 - t0) * (Math.floor(v / 7) / tub); aD[v] = dead ? t1 : 1e5; }
    tg.setAttribute('aT', new THREE.BufferAttribute(aT, 1)); tg.setAttribute('aDead', new THREE.BufferAttribute(aD, 1));
    list.push(tg);
    const s = { curve, t0, t1, dead, rad, parent, kind, end: curve.getPointAt(1), kids: 0 }; segs.push(s); if (parent) parent.kids++;
    return s;
  }
  function grow(rr, p, dir, depth, t0, maxD, list, rad0, parent, kind) {
    const L = (kind === 'far' ? 15 : 17.5) * Math.pow(.94, depth) * (.8 + rr() * .45);
    const q = p.clone().addScaledVector(dir, L);
    q.y = clamp(q.y, 1.1 + rr() * .6, 21 - rr() * 3);
    const nd = q.clone().sub(p).normalize();
    const side = new THREE.Vector3(-nd.z, 0, nd.x).normalize();
    const m1 = p.clone().lerp(q, .34).addScaledVector(side, (rr() - .5) * L * .2).add(new THREE.Vector3(0, (rr() - .5) * L * .12, 0));
    const m2 = p.clone().lerp(q, .68).addScaledVector(side, (rr() - .5) * L * .14);
    m1.y = Math.max(m1.y, .9); m2.y = Math.max(m2.y, .9);
    const curve = new THREE.CatmullRomCurve3([p, m1, m2, q], false, 'centripetal');
    const dur = (.27 + rr() * .13) * (kind === 'far' ? 1.15 : 1);
    const dead = depth >= 3 && rr() < .3;
    const s = addSeg(curve, t0, t0 + dur, dead, rad0 * Math.pow(.86, depth), list, 14, parent, kind);
    s.depth = depth;
    if (dead) return;
    if (depth === maxD) { if (kind === 'main') leaves.push(s); return; }
    const nb = depth < 3 ? 2 : rr() < .55 ? 2 : 1;
    for (let k = 0; k < nb; k++) {
      const yaw = nb === 2 ? (k ? 1 : -1) * (.16 + rr() * .3) : (rr() - .5) * .35, pitch = (rr() - .5) * .3;
      const cd = nd.clone().applyAxisAngle(_y, yaw); cd.y += pitch; if (cd.z > -.45) cd.z = -.45; cd.normalize();
      grow(rr, q, cd, depth + 1, t0 + dur, maxD, list, rad0, s, kind);
    }
  }
  const NT = 7;
  for (let j = 0; j < NT; j++) {
    const rr = rng(900 + j), yaw = (j - (NT - 1) / 2) * .17 + (rr() - .5) * .08;
    const d = new THREE.Vector3(0, .03, -1).applyAxisAngle(_y, yaw).normalize();
    grow(rr, new THREE.Vector3((j - (NT - 1) / 2) * .62, 2.2 + rr() * 3, Z1 + 1), d, 0, B.path - .75 + j * .07 + rr() * .1, 9, treeGeos, .08, null, 'main');
  }
  for (let j = 0; j < 14; j++) {
    const rr = rng(1300 + j), side = j % 2 ? 1 : -1;
    const p = new THREE.Vector3(side * (40 + rr() * 110), 1.5 + rr() * 4, -130 - rr() * 200);
    const d = new THREE.Vector3(side * (rr() - .3) * .5, .02, -1).normalize();
    grow(rr, p, d, 0, B.path - .6 + rr() * 1.4, 6, farGeos, .065, null, 'far');
  }
  // the survivors converge on the judge
  leaves.sort((a, b) => a.end.x - b.end.x);
  const conv = [];
  const pick = leaves.filter((s, i) => i % Math.max(1, Math.round(leaves.length / 18)) === 0);
  pick.forEach((s, i) => {
    const rr = rng(1700 + i), u = pick.length > 1 ? i / (pick.length - 1) : .5;
    const b = new THREE.Vector3(lerp(-7, 7, u), .9 + rr() * 1.2, MZ + .4);
    const e = s.end, dir = e.clone().sub(s.curve.getPointAt(.9)).normalize();
    const c1 = e.clone().addScaledVector(dir, 7); c1.y += 2.5 + rr() * 2;
    const c2 = e.clone().lerp(b, .45); c2.y = 9 + rr() * 9;
    const c3 = e.clone().lerp(b, .82); c3.y = 4 + rr() * 3; c3.x = lerp(c3.x, b.x, .5);
    const curve = new THREE.CatmullRomCurve3([e, c1, c2, c3, b], false, 'centripetal');
    const t0 = Math.max(s.t1 + .05, B.judge - .45 + rr() * .6), t1 = t0 + 1.5 + rr() * .55;
    const cs = addSeg(curve, t0, t1, false, .12, convGeos, 64, s, 'conv'); conv.push(cs);
  });
  const steel = growMat(new THREE.MeshPhysicalMaterial({ color: 0x161b1f, metalness: .85, roughness: .48, envMap: env, envMapIntensity: .3 }), new THREE.Color(1.0, 2.2, 2.8));
  const farSteel = growMat(new THREE.MeshPhysicalMaterial({ color: 0x14191c, metalness: .85, roughness: .5, envMap: env, envMapIntensity: .25 }), new THREE.Color(.7, 1.55, 2.0));
  const goldT = growMat(M.gold(), new THREE.Color(1.25, .9, .42)); goldT.envMap = env; goldT.envMapIntensity = 1.3;
  const dDepth = growDepth();
  const delta = new THREE.Group(); g.add(delta);
  const mk = (geos, mat) => { const m = new THREE.Mesh(mergeGeometries(geos), mat); m.castShadow = m.receiveShadow = true; m.customDepthMaterial = dDepth; m.frustumCulled = false; delta.add(m); return m; };
  mk(treeGeos, steel); mk(farGeos, farSteel); mk(convGeos, goldT);
  // joints: a polished ball wherever a path forks or stops
  const joints = segs.filter(s => s.kind !== 'conv' && (s.kids > 1 || s.dead));
  const jMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 1, roughness: .2, clearcoat: .6, envMap: env, envMapIntensity: 1.3 });
  const jMesh = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), jMat, joints.length); jMesh.castShadow = true; jMesh.frustumCulled = false; delta.add(jMesh);
  const liveJ = new THREE.Color(.5, .62, .68), deadJ = new THREE.Color(.05, .055, .06);
  joints.forEach((s, i) => jMesh.setColorAt(i, s.dead ? deadJ : liveJ));
  // lights ride four lineages: root → leaf → the run to the monolith
  const lineage = s => { const L = []; for (let x = s; x; x = x.parent) L.unshift(x); return L; };
  const mid = Math.floor(conv.length / 2);
  const lines = [conv[Math.max(0, mid - 5)], conv[Math.max(0, mid - 2)], conv[Math.min(conv.length - 1, mid + 1)], conv[Math.min(conv.length - 1, mid + 4)]].map(lineage);
  const headAt = (L, t, o) => {
    if (t <= L[0].t0) return o.copy(L[0].curve.getPointAt(0));
    for (const s of L) if (t < s.t1) return t < s.t0 ? o.copy(s.curve.getPointAt(0)) : o.copy(s.curve.getPointAt((t - s.t0) / (s.t1 - s.t0)));
    return o.copy(L[L.length - 1].end);
  };
  const hdL = lines.map(() => { const l = new THREE.PointLight(0xa6e0ff, 0, 0, 2); g.add(l); return l; });

  // ---------------- the judge: a black monolith, lit only at its edges, against a cold glow far behind
  const mono = new THREE.Group(); g.add(mono);
  const grain = noiseTex(256, 1024, { scale: 9, oct: 5, seed: 61, contrast: 1.7, base: .5 }); grain.repeat.set(1, 1);
  const relief = noiseTex(512, 512, { scale: 40, oct: 5, seed: 62, contrast: 1.4, base: .5 }); relief.repeat.set(1, 4);
  const obs = new THREE.MeshPhysicalMaterial({ color: 0x2a2c31, metalness: .25, roughness: .5, roughnessMap: grain, bumpMap: relief, bumpScale: .7, clearcoat: .5, clearcoatRoughness: .25, envMap: env, envMapIntensity: .55 });
  const slab = new THREE.Mesh(new RoundedBoxGeometry(26, 100, 14, 4, 1.2), obs); slab.position.set(0, 49.6, MZ - 7); slab.castShadow = slab.receiveShadow = true; mono.add(slab);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(760, 420), new THREE.ShaderMaterial({ uniforms: { uC: { value: new THREE.Color(0x8fb4e6) }, uK: { value: 0 } }, fog: false, depthWrite: false,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uC; uniform float uK; varying vec2 vU; void main(){ float x = vU.x - .5, y = vU.y - .214; float lift = smoothstep(.0, .07, y); float band = lift * exp(-pow((y - .07) / .07, 2.)) * (exp(-x * x * 40.) + .25 * exp(-x * x * 6.)); vec2 d = vec2(x * 1.7, y - .12); float halo = lift * (exp(-dot(d, d) * 55.) * .5 + exp(-dot(d, d) * 12.) * .12); float win = smoothstep(.5, .3, abs(x)) * smoothstep(.8, .5, vU.y); gl_FragColor = vec4(uC * (band * .9 + halo) * win * uK, 1.); }' }));
  back.position.set(0, 120, MZ - 150); mono.add(back);
  const up = new THREE.SpotLight(0xffc68a, 0, 0, .42, .7, 1.3); up.position.set(0, .4, MZ + 18); up.target.position.set(0, 62, MZ - 7); mono.add(up, up.target);
  const moon = new THREE.SpotLight(0x8fb2dc, 0, 0, .3, .8, 1.2); moon.position.set(-170, 120, MZ + 25); moon.target.position.set(0, 45, MZ - 7); mono.add(moon, moon.target);

  // ---------------- light
  const key = keySpot(0xffd2a0, 1500, { angle: .55, penumbra: .75, decay: 1.6, far: 260, near: 2, mapSize: 2048 }); g.add(key, key.target);
  const rim = new THREE.SpotLight(0x8fbaf0, 0, 0, .36, .7, 1.4); g.add(rim, rim.target);
  const fill = new THREE.HemisphereLight(0x22303e, 0x0b0a09, .7); g.add(fill);
  const bounce = new THREE.SpotLight(0xe8c9a0, 0, 0, .85, 1, 1.4); g.add(bounce, bounce.target);
  key.shadow.radius = 1.5; key.shadow.normalBias = .05; key.shadow.bias = -.0008;
  const D = 600, dust = dofPoints(D, { maxPx: 22 }); g.add(dust);
  const dd = []; for (let i = 0; i < D; i++) dd.push([r() * 40, r() * 16, r() * 60, r() * 6.28]);
  { const { C, S, A } = dust.userData; for (let i = 0; i < D; i++) { C.set([1.2, 1.05, .85], i * 3); S[i] = .018 + r() * .025; A[i] = .25 + r() * .35; } }
  const fog = new THREE.FogExp2(0x000000, .03); fog.color.setRGB(.009, .011, .015);

  const shot = {
    g, t0: B.now, t1: B.kern,
    update(t) {
      U.uT.value = t;
      scene.fog = fog;
      fog.density = lerp(lerp(lerp(.034, .021, ss(B.mind, B.l4, t)), .011, ss(B.path - .3, B.path + .8, t)), .0042, ss(B.sleep, B.judge + 1, t));
      scene.background.setRGB(.009, .011, .015);
      // camera, with a slight bank in the canyon
      const c = camAt(t);
      const bank = Math.sin((t - B.l4) * 1.7) * .05 * ss(B.l4 - .8, B.l4, t) * (1 - ss(B.path - .3, B.path + .5, t));
      camera.up.set(Math.sin(bank), Math.cos(bank), 0);
      camera.position.set(c[0], c[1], c[2]); camera.lookAt(c[3], c[4], c[5]);
      camera.fov = lerp(lerp(lerp(33, 46, ss(B.mind + .4, B.l4, t)), 40, ss(B.path, B.path + 1.2, t)), 37, ss(B.judge, B.kern, t));
      camera.near = .1; camera.far = 2000;
      const cz = c[2];

      // visibility windows (also keeps the frame cost down)
      canyon.visible = t > B.mind - .2 && t < B.path + 1.1;
      delta.visible = t > B.path - 1;
      mono.visible = t > B.path - .2;

      // ---- the hero probe: plates fly in and lock, the heart lights, then it launches with the swarm
      const lit = ss(B.today - .1, B.today + .3, t);
      hero.visible = t < B.l4;
      swarmPos(swarm[0], 0, t, _a); hero.position.copy(_a);
      const hs = lerp(1, .42, ss(B.mind + .2, B.mind + 1.2, t)); hero.scale.setScalar(hs);
      hero.rotation.set(.3 + t * .21, t * .37, .1);
      for (const m of facets) {
        const u = m.userData, k = eo((t - (u.lock - .75)) / .75), off = (1 - k) * u.d;
        m.position.copy(u.ctr).addScaledVector(u.n, off);
        m.quaternion.setFromAxisAngle(u.ax, (1 - k) * u.spin);
        m.visible = t > u.lock - .8;
      }
      // after launch the hero joins the swarm's cheaper glass: no transmission pass behind the canyon
      
      const dimL = 1 - .6 * ss(B.mind, B.mind + 1, t);
      heroCore.material.color.setRGB(.55, 1.0, 1.2).multiplyScalar(lit * dimL);
      const gk = ss(B.today, B.today + .5, t) * (1 - ss(B.mind + .2, B.mind + .9, t));
      heroGlow.material.color.setRGB(.14, .3, .4).multiplyScalar(lit * dimL);
      gimbal.forEach((m, i) => { m.visible = gk > .01; m.scale.setScalar(.7 + .3 * eo(gk)); m.rotation.set(i ? 1.1 + t * .5 : t * -.4, i ? t * .3 : .5, i ? .2 : t * .6); });
      const hk = ss(B.now, B.today, t) * (1 - ss(B.mind + .2, B.mind + 1, t)); hKey.intensity = 70 * hk; hRim.intensity = 260 * hk; hKey.visible = hRim.visible = hk > 0;
      heroL.visible = t < B.l4 + .4; heroL.position.copy(_a); heroL.position.y -= 1.4; heroL.intensity = 5 * lit * (1 - .6 * ss(B.mind, B.mind + 1, t)) * (1 - ss(B.l4 - .3, B.l4 + .3, t));

      // ---- swarm and path heads share one instanced crystal mesh
      let n = 0;
      const put = (p, dir, s, cr, cg, cb) => {
        if (n >= NX || s < .005) return;
        _q.setFromUnitVectors(_y, dir); _o.position.copy(p); _o.quaternion.copy(_q); _o.scale.setScalar(s); _o.updateMatrix();
        xMesh.setMatrixAt(n, _o.matrix); _o.scale.setScalar(s * .9); _o.updateMatrix(); cMesh.setMatrixAt(n, _o.matrix); cMesh.setColorAt(n, _c.setRGB(cr, cg, cb)); n++;
      };
      const _v = new THREE.Vector3(), _p2 = new THREE.Vector3();
      if (t > B.mind - .1 && t < B.path + .6) for (let i = 1; i < NS; i++) {
        const sw = swarm[i]; if (t < sw.born) continue;
        swarmPos(sw, i, t, _a); swarmPos(sw, i, t + .03, _p2); _v.subVectors(_p2, _a);
        if (_v.lengthSq() < 1e-8) _v.copy(sw.dir); _v.normalize();
        const s = sw.s * eo((t - sw.born) / .35) * (1 - ss(Z1 + 5, Z1 - 1, _a.z));
        put(_a, _v, s, .42, .95, 1.2);
        if (i <= 3) { const l = swL[i - 1]; l.visible = t < B.path + .6; l.position.copy(_a); l.position.y += 3.5; l.intensity = 2.5 * ss(B.mind, B.mind + .5, t) * (1 - ss(B.path - .7, B.path - .1, t)); }
      }
      for (const l of swL) if (t <= B.mind - .1 || t >= B.path + .6) l.visible = false;
      // heads of growing paths: a crystal rides each live front; a dead end's crystal reddens and goes out
      if (t > B.path - 1) for (const s of segs) {
        if (t < s.t0 || t > s.t1 + (s.dead ? .35 : 0)) continue;
        const u = clamp((t - s.t0) / (s.t1 - s.t0));
        s.curve.getPointAt(u, _a); s.curve.getTangentAt(Math.min(u, .999), _v);
        const big = s.kind === 'far' ? .26 : s.kind === 'conv' ? .34 : .32;
        if (s.dead && t > s.t1 - .15) { const k = ss(s.t1 - .15, s.t1 + .35, t); put(_a, _v, big * (1 - .6 * k), .42 * (1 - k), .95 * (1 - k), 1.2 * (1 - k)); }
        else if (s.kind === 'conv') put(_a, _v, big, 1.2, .88, .42);
        else put(_a, _v, big, .42, .95, 1.2);
      }
      // where the survivors arrive, a small warm mark stays at the foot of the monolith
      for (const s of conv) if (t > s.t1) put(s.end, _y, .3 * eo((t - s.t1) / .3), 1.05, .76, .36);
      xMesh.count = n; cMesh.count = n; xMesh.instanceMatrix.needsUpdate = true; cMesh.instanceMatrix.needsUpdate = true; if (cMesh.instanceColor) cMesh.instanceColor.needsUpdate = true;

      // ---- pages turn as the swarm goes by
      if (canyon.visible) {
        const front = cz - 13;
        for (const { m, list } of sheetSets) {
          list.forEach((s, i) => {
            const f = eio(ss(s.p.z + s.dz + 3, s.p.z + s.dz - 3, front));
            _o.position.copy(s.p); _o.position.y += Math.sin(t * .7 + s.ph) * .12 + f * (1 - f) * .8;
            _o.rotation.set(s.rx + f * (1 - f) * .5, s.yaw + f * Math.PI, s.rz); _o.scale.set(1, 1, 1); _o.updateMatrix(); m.setMatrixAt(i, _o.matrix);
          });
          m.instanceMatrix.needsUpdate = true;
        }
      }

      // ---- joints pop in where paths fork or stop
      if (delta.visible) {
        joints.forEach((s, i) => { const k = eo((t - s.t1) / .2); _o.position.copy(s.end); _o.quaternion.identity(); _o.scale.setScalar(t > s.t1 ? s.rad * (s.dead ? 1.6 : 2.1) * k : 0); _o.updateMatrix(); jMesh.setMatrixAt(i, _o.matrix); });
        jMesh.instanceMatrix.needsUpdate = true;
      }
      lines.forEach((L, i) => { const l = hdL[i]; const k = ss(B.path - .7, B.path - .1, t); l.visible = k > 0; headAt(L, t, l.position); l.position.y += 2.2; const fin = L[L.length - 1]; l.intensity = 6 * k * (1 - ss(fin.t1 - .4, fin.t1 + .2, t)); l.color.set(t > fin.t0 ? 0xffcf94 : 0xa6e0ff); });

      // ---- key: follows the run down the canyon, then hangs high over the delta
      const kd = ss(B.path - .2, B.path + 1.0, t);
      key.position.set(lerp(9, -40, kd), lerp(52, 95, kd), lerp(12, -150, kd));
      key.target.position.set(0, 0, lerp(-78, -215, kd));
      key.angle = lerp(.52, .62, kd); key.intensity = lerp(4200, 2800, kd) * ss(B.now, B.today, t) * (1 - .55 * ss(B.judge, B.kern, t));
      key.shadow.camera.far = lerp(190, 260, kd); key.shadow.camera.updateProjectionMatrix();
      rim.position.set(0, 26, cz - 90); rim.target.position.set(0, 11, cz - 28); rim.intensity = 300 * ss(B.mind, B.l4, t) * (1 - ss(B.path, B.path + .6, t));
      const mk2 = ss(B.path + .2, B.judge, t);
      back.material.uniforms.uK.value = .4 * mk2; moon.intensity = 9000 * mk2;
      up.intensity = 1100 * ss(B.judge + .6, B.judge + 2.3, t);
      fill.intensity = lerp(.5, .9, kd);
      bounce.position.set(c[0], 8, cz + 5); bounce.target.position.set(c[0], 3.5, cz - 16); bounce.intensity = 150 * ss(B.mind + .3, B.l4 - .5, t) * (1 - ss(B.path - .2, B.path + .4, t)); bounce.visible = bounce.intensity > 0;

      // dust drifts around the lens
      { const { P } = dust.userData; for (let i = 0; i < D; i++) { const [x, y, z, ph] = dd[i]; P.set([c[0] - 20 + ((x + Math.sin(t * .3 + ph) * 2) % 40 + 40) % 40, .3 + (y + t * .2) % 16, cz - 52 + ((z + t * 2.0) % 60 + 60) % 60], i * 3); } dust.dirty(); dust.lens(camera.fov, 14, .02); }

      bokeh.enabled = t < B.mind + 1.2;
      bokeh.uniforms.focus.value = camera.position.distanceTo(hero.position); bokeh.uniforms.aperture.value = .00016 * (1 - ss(B.mind, B.mind + 1.1, t)); bokeh.uniforms.maxblur.value = .006;
      bloom.strength = .55; bloom.threshold = .7; bloom.radius = .6;
      renderer.toneMappingExposure = 1.1;
      grade.uniforms.uFade.value = 1 - ss(B.now, B.now + .45, t) + ss(B.kern - .32, B.kern - .04, t);
    },
  };
  return [shot];
}
