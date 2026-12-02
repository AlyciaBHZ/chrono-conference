/* Local preview of two edits to the existing keynote: M08 Logic Ratchet and M09 research loop.
   Uses the shared books-template Canvas engine and native narrated timeline.
   The sixteen-state counts are computed from the partitions; only the cited recoverability theorem uses a Lean badge.
   Source figures and methodology records are in data/facts.json. */
'use strict';

FILM.hud = false;
const FX = DATA.data.facts;
const G_RECOVER = 'D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.lowersEscape_false_of_recoverable';
const FULL = { x: 0, y: 0, w: W, h: H };
const grp = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
const rad = d => d * Math.PI / 180;

/* ---------- small drawing kit ---------- */
const fadeS = (S, i = 0.6, o = 0.6) => clamp(S.u / i) * clamp((S.d - S.u) / o);
/* visible from line k0 (k0 <= 0: scene start) until line k1 starts (k1 < 0: scene end) */
function span(S, k0, k1 = -1, fi = 0.7, fo = 0.6) {
  const a = k0 <= 0 ? clamp(S.u / fi) : clamp((S.u - lineAt(S, k0).s + 0.25) / fi);
  const b = k1 < 0 ? 0 : clamp((S.u - lineAt(S, k1).s + 0.45) / fo);
  return a * (1 - b);
}
function T(s, x, y, size, c = C.white, o = {}) { txt(s, x, y, Object.assign({ size, fam: F.disp, w: 600, c }, o)); }
function Mth(s, x, y, size, c = C.white, o = {}) { txt(s, x, y, Object.assign({ size, fam: F.math, w: 400, c }, o)); }
function kick(S, mod, a, cap, cap2) {
  txt(`${mod} · ${sceneName(S.id)}`, 120, 92, { size: 20, fam: F.mono, w: 700, c: C.cyan, a: a * 0.9, ls: 3 });
  if (cap) txt(cap, W - 120, 92, { size: 20, fam: F.mono, w: 600, c: C.dim, a: a * 0.9, align: 'right', ls: 1 });
  if (cap2) txt(cap2, W - 120, 122, { size: 20, fam: F.mono, w: 600, c: C.dim, a: a * 0.9, align: 'right', ls: 1 });
}
function note(label, a, x = 120, y = 112) { if (a > 0.003) pill(x, y, label, { a, size: 17, h: 32, radius: 3 }); }
function rr(x, y, w, h, r, a, fill, stroke, lw = 1.5) {
  if (a <= 0.003) return;
  ctx.save(); ctx.globalAlpha = a; ctx.beginPath(); ctx.roundRect(x, y, w, h, r);
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
  ctx.restore();
}
function disc(x, y, r, col, a) {
  if (a <= 0.003 || r <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.restore();
}
function polyFill(pts, col, a, stroke) {
  if (a <= 0.003) return;
  ctx.save(); ctx.globalAlpha = a; ctx.beginPath();
  pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath();
  if (col) { ctx.fillStyle = col; ctx.fill(); }
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 2; ctx.stroke(); }
  ctx.restore();
}

function dashEllipse(cx, cy, rx, ry, col, a, lw = 1.5) {
  if (a <= 0.003) return;
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash([8, 10]);
  ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, TAU); ctx.stroke(); ctx.restore();
}
/* full-frame plate, top-aligned and zoomed so the baked caption near the bottom of the source stays out of frame */
function sky(name, zoom, a, o = {}) {
  if (a <= 0.003) return;
  plate(name, FULL, { p: 1, zoomFrom: zoom, zoomTo: zoom, panX: o.panX || 0, panY: 4000, vignette: 0.35, dim: o.dim || 0, a });
}

/* ---------- the research loop (research_loop, return_to_live) ---------- */
const LOOP = [['HUMAN DIRECTION', -90], ['AI EXPLORATION', -18], ['LEAN CHECK', 54], ['SCHOLARS', 126], ['PUBLISHING', 198]];
const loopXY = (o, deg) => [o.cx + o.rx * Math.cos(rad(deg)), o.cy + o.ry * Math.sin(rad(deg))];
function nodeGlyph(i, x, y, r, col, a) {
  if (a <= 0.003) return;
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 2.5;
  if (i === 0) {          // direction: a needle
    ctx.beginPath(); ctx.moveTo(x, y - r * 0.6); ctx.lineTo(x + r * 0.2, y); ctx.lineTo(x - r * 0.2, y); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x, y + r * 0.6); ctx.lineTo(x + r * 0.2, y); ctx.lineTo(x - r * 0.2, y); ctx.closePath(); ctx.stroke();
  } else if (i === 1) {   // exploration: a fan
    for (let k = 0; k < 4; k++) {
      const t = rad(-70 + k * 46), ex = x + r * 0.55 * Math.cos(t), ey = y + r * 0.55 * Math.sin(t);
      ctx.beginPath(); ctx.moveTo(x - r * 0.3, y); ctx.lineTo(ex, ey); ctx.stroke();
      ctx.beginPath(); ctx.arc(ex, ey, 4, 0, TAU); ctx.fill();
    }
  } else if (i === 2) {   // kernel check
    ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(x - r * 0.35, y); ctx.lineTo(x - r * 0.08, y + r * 0.3); ctx.lineTo(x + r * 0.4, y - r * 0.3); ctx.stroke();
  } else if (i === 3) {   // scholars
    for (const dx of [-0.32, 0, 0.32]) { ctx.beginPath(); ctx.arc(x + dx * r, y - r * 0.12, r * 0.13, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(x + dx * r, y + r * 0.32, r * 0.2, Math.PI, TAU); ctx.stroke(); }
  } else {                // publishing: a page
    ctx.strokeRect(x - r * 0.3, y - r * 0.4, r * 0.6, r * 0.8);
    for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.moveTo(x - r * 0.18, y - r * 0.18 + k * r * 0.18); ctx.lineTo(x + r * 0.18, y - r * 0.18 + k * r * 0.18); ctx.stroke(); }
  }
  ctx.restore();
}
function drawPacket(x, y, s, shape, a) {
  if (a <= 0.003) return;
  if (shape === 'diamond') polyFill([[x, y - 16 * s], [x + 12 * s, y], [x, y + 16 * s], [x - 12 * s, y]], C.now, a);
  else if (shape === 'page') rr(x - 11 * s, y - 14 * s, 22 * s, 28 * s, 2, a, C.now);
  dot(x, y, 22 * s, 'g', a * (shape === 'dot' ? 1 : 0.6));
}
function drawLoop(o) {
  if (o.a <= 0.003) return;
  dashEllipse(o.cx, o.cy, o.rx, o.ry, C.dim, o.a * 0.55);
  const r = 52 * o.s;
  LOOP.forEach(([label, deg], i) => {
    const [x, y] = loopXY(o, deg), hot = i === o.focus;
    disc(x, y, r, C.surface, o.a * 0.92);
    ring(x, y, r, hot ? C.now : (i === 1 ? C.cyan : C.white), o.a * (hot ? 1 : 0.6), hot ? 3 : 1.6);
    nodeGlyph(i, x, y, r, i === 1 ? C.cyan : C.white, o.a);
    txt(label, x, y + r + 40, { size: 26, fam: F.disp, w: 700, align: 'center', c: hot ? C.now : C.white, a: o.la, ls: 1 });
  });
  const [px, py] = loopXY(o, o.deg);
  drawPacket(px, py, o.s, o.shape || 'dot', o.pa);
}

/* ---------- the sixteen states (logic_sixteen_states, living_monograph) ---------- */
const NST = 16;
const bitOf = (s, k) => (s >> k) & 1;
/* groups of states that agree on every observed bit, in key order */
function partition(bits) {
  const m = new Map();
  for (let s = 0; s < NST; s++) {
    const key = bits.map(k => bitOf(s, k)).join('');
    if (!m.has(key)) m.set(key, []);
    m.get(key).push(s);
  }
  return [...m.keys()].sort().map(k => m.get(k));
}
const pairsLeft = groups => groups.reduce((n, g) => n + g.length * (g.length - 1) / 2, 0);
const STAGES = [[], [0], [0, 0], [0, 0, 1]];
function layout16(bits, cx, cy, wide, step) {
  const groups = partition(bits), g = groups.length, pos = new Array(NST), boxes = [];
  const sp = g === 1 ? 0 : g === 2 ? wide * 0.62 : wide;
  groups.forEach((members, j) => {
    const gx = g === 1 ? cx : cx - sp / 2 + sp * j / (g - 1);
    const cols = members.length >= 8 ? 4 : 2, rows = Math.ceil(members.length / cols);
    members.forEach((s, i) => { pos[s] = [gx + (i % cols - (cols - 1) / 2) * step, cy + (Math.floor(i / cols) - (rows - 1) / 2) * step]; });
    boxes.push([gx - cols * step / 2, cy - rows * step / 2, cols * step, rows * step]);
  });
  return { groups, pos, boxes };
}
/* dots move from layout A to layout B as k goes 0 → 1; observed bits of each 4-bit word light up */
function drawStates(A, B, k, o) {
  if (o.a <= 0.003) return;
  const e = ease(k), size = o.word || 20, cw = tw('0', size, F.mono, 700);
  if (k >= 1 && o.membrane !== false) B.boxes.forEach(([x, y, w, h]) => rr(x - 10, y - 4, w + 20, h + 14, 18, o.a * 0.6, null, C.cyan, 1.2));
  for (let s = 0; s < NST; s++) {
    const x = lerp(A.pos[s][0], B.pos[s][0], e), y = lerp(A.pos[s][1], B.pos[s][1], e);
    const pulse = o.scan != null ? clamp(1 - Math.abs(x - o.scan) / 90) : 0;
    dot(x, y - 10, (o.r || 16) * (1 + 0.35 * pulse), 'c', o.a);
    if (o.words === false) continue;
    const word = s.toString(2).padStart(4, '0'), x0 = x - 2 * cw, y0 = y + 26;
    for (let c = 0; c < 4; c++) {
      const bit = 3 - c, seen = o.bits.includes(bit);
      txt(word[c], x0 + c * cw, y0, { size, fam: F.mono, w: 700, c: seen ? (bit === o.focusBit ? C.now : C.white) : C.dim, a: o.a * (seen ? 1 : 0.55) });
    }
  }
}

/* ---------- computed number theory: S(n) = Σ_{d<d′ | n} 1/(d′ − d) ---------- */

/* the first ten nontrivial zeros of ζ on the critical line (imaginary parts, standard tables) */


FILM.init.push(() => {
  const counts = STAGES.map(bits => pairsLeft(partition(bits)));
  if (counts.join() !== '120,56,56,24') throw new Error('Sixteen-state pair counts do not match the narration');
  if (FX.methodology.collaborative_above_autonomous > FX.methodology.comparisons) throw new Error('Invalid methodology comparison totals');
});

/* =========================== M07 · THE LIVE OBSERVATORY =========================== */

/* =========================== M08 · FOUR ORIGINAL HONORS =========================== */
function medal(x, y, r, kind, a, hot) {
  if (a <= 0.003) return;
  const col = hot ? C.now : C.white;
  polyFill([[x - r * 0.55, y - r - 120], [x - r * 0.1, y - r - 120], [x + r * 0.15, y - r * 0.7], [x - r * 0.25, y - r * 0.7]], rgba(C.cyan, 0.35), a);
  polyFill([[x + r * 0.55, y - r - 120], [x + r * 0.1, y - r - 120], [x - r * 0.15, y - r * 0.7], [x + r * 0.25, y - r * 0.7]], rgba(C.dim, 0.45), a);
  disc(x, y, r, C.surface, a); ring(x, y, r, col, a, hot ? 4 : 2.5); ring(x, y, r * 0.82, col, a * 0.6, 1.5);
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 3;
  if (kind === 0) { ctx.beginPath(); for (let i = 0; i < 16; i++) { const t = -Math.PI / 2 + i * TAU / 16, rr2 = i % 2 ? r * 0.22 : r * 0.58; ctx.lineTo(x + rr2 * Math.cos(t), y + rr2 * Math.sin(t)); } ctx.closePath(); ctx.fill(); }
  if (kind === 1) { ctx.beginPath(); for (let i = 0; i < 12; i++) { const t = i * TAU / 12; ctx.lineTo(x + r * 0.42 * Math.cos(t), y + r * 0.42 * Math.sin(t)); ctx.lineTo(x + r * 0.6 * Math.cos(t + 0.35), y + r * 0.6 * Math.sin(t + 0.35)); ctx.lineTo(x + r * 0.42 * Math.cos(t + 0.52), y + r * 0.42 * Math.sin(t + 0.52)); } ctx.closePath(); ctx.stroke(); ctx.beginPath(); ctx.arc(x, y, r * 0.15, 0, TAU); ctx.fill(); }
  if (kind === 2) { ctx.lineWidth = 2; for (let i = 0; i < 48; i++) { const t = i * TAU / 48; ctx.beginPath(); ctx.moveTo(x + r * 0.42 * Math.cos(t), y + r * 0.42 * Math.sin(t)); ctx.lineTo(x + r * (i % 4 ? 0.55 : 0.64) * Math.cos(t), y + r * (i % 4 ? 0.55 : 0.64) * Math.sin(t)); ctx.stroke(); } }
  if (kind === 3) for (let i = 0; i < 3; i++) { const t = -Math.PI / 2 + i * TAU / 3; ctx.beginPath(); ctx.arc(x + r * 0.2 * Math.cos(t), y + r * 0.2 * Math.sin(t), r * 0.3, 0, TAU); ctx.stroke(); }
  ctx.restore();
}

/* schematic qubit channel: Φ maps the Bloch disk onto an ellipse via A = Rot(φ) diag(s1, s2) Rot(−φ) */

/* deterministic 4×4 heat tile; sym: Hermitian-looking (mirror across the diagonal) */

SCENES.logic_sixteen_states = S => {
  const u = S.u, a = fadeS(S);
  kick(S, 'M08', a);
  medal(1730, 230, 52, 1, a * span(S, 0, 1) * 0 + a * 0.9 * (1 - at(S, 5, 0.6, -0.3)), true);
  T('When does a new result add knowledge?', 960, 480, 48, C.white, { a: a * span(S, 0, 1), align: 'center', w: 700 });
  const t1 = phraseAt(S, 2, 'Observe bit zero') + 0.5, t2 = phraseAt(S, 3, 'Observe bit zero again'),
    t3 = phraseAt(S, 4, 'observe bit one') + 0.5;
  const k1 = clamp((u - t1) / 1.3), k3 = clamp((u - t3) / 1.3);
  const cx = 960, cy = 560, wide = 1080, step = 92;
  const Lay = STAGES.map(b => layout16(b, cx, cy, wide, step));
  let A = Lay[0], B = Lay[1], k = k1;
  if (k3 > 0) { A = Lay[2]; B = Lay[3]; k = k3; }
  const bits = k3 >= 0.5 ? STAGES[3] : u >= t2 + 0.5 ? STAGES[2] : k1 >= 0.5 ? STAGES[1] : STAGES[0];
  const sa = a * at(S, 1, 0.8, -0.2) * (1 - 0.85 * at(S, 5, 0.8, -0.2));
  const scanT = (u - t2) / 2.2, scan = scanT > 0 && scanT < 1 ? lerp(300, 1620, scanT) : null;
  drawStates(A, B, k, { a: sa, bits: [...new Set(bits)], focusBit: k3 > 0 ? 1 : 0, scan, membrane: k1 > 0 });
  /* the meter is the pair count of the current partition, computed */
  const groups = partition(bits), n = pairsLeft(groups);
  const ma = a * at(S, 1, 0.8, 0.6) * (1 - at(S, 5, 0.6, -0.2));
  T(String(n), 960, 260, 96, C.white, { a: ma, align: 'center', w: 700 });
  T('indistinguishable pairs', 960, 300, 26, C.dim, { a: ma, align: 'center' });
  txt(`${groups.length} group${groups.length > 1 ? 's' : ''} · pairs of distinct states`, 960, 334, { size: 20, fam: F.mono, c: C.dim, a: ma, align: 'center' });
  [['observe bit 0', t1 - 0.5], ['bit 0 again', t2], ['observe bit 1', t3 - 0.5]].forEach(([s, t], j) => {
    const ca = ma * clamp((u - t) / 0.5);
    pill(120, 170 + j * 44, s, { a: ca, size: 20, h: 34, radius: 3, kind: j === 2 && k3 > 0 ? 'now' : j < 2 && k3 <= 0 && u >= t ? 'now' : undefined });
  });
  const zero = ma * clamp((u - t2 - 1.0) / 0.5) * (1 - clamp((u - t3 + 0.6) / 0.5));
  T('+0 · nothing new', 1180, 262, 30, C.now, { a: zero, fam: F.mono });
  const gold = a * Q(S, 3, 'You cannot mine the same gold twice', 0.6) * (1 - clamp((u - t3 + 0.4) / 0.5));
  if (gold > 0.003) {
    polyFill([[1560, 230], [1610, 210], [1650, 240], [1630, 280], [1575, 275]], C.now, gold);
    statusTag(1530, 300, 'argued', 'ANALOGY', gold);
  }
  if (u < lineAt(S, 5).s - 0.3) badge(a * at(S, 1, 0.5) , 'computed');
  /* line 5: the general theorem, briefly */
  const la = a * at(S, 5, 0.8, -0.2);
  if (la > 0.003) {
    badge(la, 'lean');
    rr(330, 260, 1260, 420, 6, la, rgba(C.surface, 0.94), C.lean, 1.5);
    T('A recoverable entry cannot lower information escape', 960, 350, 40, C.white, { a: la, align: 'center', w: 700 });
    T('Known information adds no new distinction', 960, 435, 38, C.white, { a: la, align: 'center' });
    txt('可由已有知识恢复的信息，不会增加新的分辨能力', 960, 495, { size: 32, fam: F.zh, c: C.dim, a: la, align: 'center' });
    txt('Lean 4 · recoverability theorem', 960, 590, { size: 28, fam: F.mono, c: C.lean, a: la * Q(S, 5, 'Lean proves', 0.6), align: 'center' });
  }
};

/* =========================== M09 · PUBLISHING AND THE NEXT ROUND =========================== */
function bars(x, y, ws, a, col = C.white, gap = 28, h = 14) { ws.forEach((w, i) => fillBox(x, y + i * gap, w, h, col, a)); }
function paperCard(x, y, a) {
  if (a <= 0.003) return;
  rr(x, y, 520, 560, 6, a, rgba(C.surface, 0.95), C.dim, 1.5);
  fillBox(x, y, 520, 40, C.cyan, a * 0.12);
  txt('PAPER · v2', x + 20, y + 28, { size: 20, fam: F.mono, w: 700, c: C.cyan, a, ls: 2 });
  bars(x + 30, y + 80, [380, 300], a * 0.85, C.white, 34, 20);
  txt('AUTHORS', x + 30, y + 180, { size: 18, fam: F.mono, w: 700, c: C.dim, a });
  bars(x + 140, y + 167, [110], a * 0.6); bars(x + 270, y + 167, [110], a * 0.6);
  pill(x + 30, y + 210, 'DOI', { a, size: 18, h: 30 });
  bars(x + 30, y + 280, [450, 430, 460, 380, 300, 420], a * 0.25, C.white, 34, 12);
}
SCENES.mathesis_record = S => {
  const u = S.u, a = fadeS(S);
  kick(S, 'M09', a);
  const ia = a * span(S, 0, 1);
  T('MATHESIS', 960, 380, 72, C.white, { a: ia, align: 'center', fam: F.orb, w: 800, ls: 6 });
  T('open mathematical research and preprints', 960, 435, 30, C.dim, { a: ia, align: 'center' });
  [['read it', 'read', 620], ['check it', 'check', 960], ['build on it', 'build on', 1300]].forEach(([ph, w, x]) => T(w, x, 580, 44, C.cyan, { a: ia * Q(S, 0, ph, 0.5), align: 'center', w: 700 }));
  /* line 1: paper → statements → evidence (illustrative layout) */
  const pa = a * span(S, 1, 2);
  if (pa > 0.003) {
    note('ILLUSTRATIVE LAYOUT', pa);
    paperCard(160, 200, pa);
    const sk = Q(S, 1, 'a paper opens into its statements', 0.6), ek = Q(S, 1, 'sources and proof evidence', 0.6);
    [0, 1, 2].forEach(i => {
      const y = 230 + i * 180, k = pa * clamp(sk * 3 - i);
      line(680, 480, 680 + 140 * k, y + 60, C.dim, k, 1.5);
      rr(820, y, 460, 120, 6, k, rgba(C.surface, 0.95), i === 1 ? C.now : C.dim, i === 1 ? 2.5 : 1.5);
      txt(`STATEMENT ${i + 1}`, 840, y + 34, { size: 20, fam: F.mono, w: 700, c: i === 1 ? C.now : C.dim, a: k });
      bars(840, y + 58, [380, 300], k * 0.6, C.white, 26, 12);
    });
    ['source · original text', 'Lean source', 'computation'].forEach((s, i) => {
      const y = 300 + i * 120, k = pa * clamp(ek * 3 - i);
      line(1280, 470, 1380, y, C.dim, k, 1.5);
      rr(1380, y - 36, 380, 64, 6, k, rgba(C.surface, 0.95), C.cyan, 1.5);
      T(s, 1400, y + 6, 28, C.white, { a: k });
    });
  }
  /* line 2: four different quantities, kept apart */
  const ca = a * span(S, 2, 3);
  if (ca > 0.003) {
    const M = FX.mathesis;
    txt(`Mathesis catalog snapshot · ${M.as_of}`, W - 120, 92, { size: 20, fam: F.mono, c: C.dim, a: ca, align: 'right' });
    const p0 = Q(S, 2, '266 public papers', 0.6);
    T(String(M.papers), 340, 430, 120, C.white, { a: ca * p0, align: 'center', w: 700 });
    T('public papers', 340, 480, 32, C.dim, { a: ca * p0, align: 'center' });
    [['259 with DOIs', M.with_doi, 'with DOI'], ['262 linked to Lean source', M.with_lean_source, 'linked to Lean source']].forEach(([ph, v, lab], i) => {
      const k = Q(S, 2, ph, 1.0), y = 340 + i * 150;
      T(`${v}  ${lab}`, 600, y, 32, C.white, { a: ca * clamp(k * 2) });
      fillBox(600, y + 20, 600, 22, C.dim, ca * 0.18);
      fillBox(600, y + 20, 600 * v / M.papers * ease(k), 22, C.cyan, ca * 0.9);
      txt(`of ${M.papers}`, 1210, y + 38, { size: 20, fam: F.mono, c: C.dim, a: ca * k });
    });
    line(1320, 240, 1320, 760, C.dim, ca * 0.5, 1);
    const sk = Q(S, 2, '1,706 registered statements', 1.6);
    T(grp(M.statements), 1380, 320, 72, C.white, { a: ca * clamp(sk * 3), w: 700 });
    T('registered statements', 1382, 362, 28, C.dim, { a: ca * clamp(sk * 3) });
    const lit = Math.floor(sk * M.statements);
    for (let i = 0; i < lit; i++) fillBox(1380 + (i % 58) * 7, 400 + Math.floor(i / 58) * 7, 4, 4, C.cyan, ca * 0.8);
  }
  /* line 3: feedback is credited and turns into a new question */
  const fa = a * at(S, 3, 0.8, -0.2);
  if (fa > 0.003) {
    rr(460, 380, 520, 130, 6, fa, rgba(C.surface, 0.95), C.now, 2.5);
    txt('STATEMENT 2', 480, 414, { size: 20, fam: F.mono, w: 700, c: C.now, a: fa });
    bars(480, 440, [440, 360], fa * 0.6, C.white, 28, 12);
    const gk = Q(S, 3, 'report gaps', 0.6), ck = Q(S, 3, 'verified work carries their names', 0.6), nk = Q(S, 3, 'open gaps become new questions', 0.6);
    rr(1040, 300, 330, 80, 30, fa * gk, rgba(C.surface, 0.95), C.white, 2);
    T('reader: gap in step 3?', 1205, 350, 26, C.white, { a: fa * gk, align: 'center' });
    line(1040, 360, 980, 420, C.white, fa * gk, 2);
    pill(1060, 410, 'CREDITED · contributor name', { a: fa * ck, size: 20, h: 38, radius: 3 });
    const m = ease((u - phraseAt(S, 3, 'open gaps become new questions')) / 2.0);
    const qx = lerp(1205, 1760, m), qy = lerp(560, 320, m) - 80 * Math.sin(m * Math.PI);
    dot(qx, qy, 26, 'g', fa * nk);
    Mth('?', qx, qy + 12, 34, C.bg, { a: fa * nk, align: 'center' });
    T('new question → Live', qx - 60, qy + 70, 28, C.now, { a: fa * nk * m, align: 'center' });
  }
};

SCENES.methodology_trace = S => {
  const u = S.u, a = fadeS(S);
  const MT = FX.methodology;
  kick(S, 'M09', a, `${MT.title} · ${MT.version}`, `doi:${MT.doi}`);
  const ta = a * span(S, 0, 1);
  T(MT.title, 960, 460, 56, C.white, { a: ta, align: 'center', w: 700 });
  T('methodology paper · public samples, evaluation records, scripts', 960, 520, 28, C.dim, { a: ta, align: 'center' });
  const wa = a * span(S, 1, 2);
  if (wa > 0.003) {
    const lit = Math.round(Q(S, 1, '260 of 300 pairwise comparisons', 2.5) * MT.collaborative_above_autonomous);
    for (let i = 0; i < MT.comparisons; i++) {
      const x = 200 + (i % 20) * 30, y = 250 + Math.floor(i / 20) * 30;
      if (i < lit) fillBox(x, y, 24, 24, C.cyan, wa * 0.9); else rr(x, y, 24, 24, 2, wa * 0.6, null, C.dim, 1);
    }
    T(`${lit} / ${MT.comparisons}`, 900, 420, 96, C.white, { a: wa, w: 700 });
    T(`${(MT.collaborative_above_autonomous / MT.comparisons * 100).toFixed(1)}%`, 904, 475, 40, C.cyan, { a: wa });
    T('pairwise comparisons: collaborative work', 904, 540, 30, C.white, { a: wa });
    T('scored above fully autonomous AI', 904, 580, 30, C.white, { a: wa });
    T(`${MT.papers} papers · ${MT.evaluator_families} model-family evaluators`, 904, 640, 26, C.dim, { a: wa });
  }
  const ra = a * at(S, 2, 0.8, -0.2);
  if (ra > 0.003) {
    const x0 = 200, x1 = 1720, hx = h => x0 + (x1 - x0) * h / MT.trace_hours, ty = 420, dim4 = 1 - 0.6 * at(S, 4, 0.6, -0.2);
    line(x0, ty, x1, ty, C.white, ra, 2);
    for (let h = 0; h <= MT.trace_hours; h++) line(hx(h), ty - (h % 11 ? 6 : 14), hx(h), ty + (h % 11 ? 6 : 14), C.white, ra * 0.7, 1.5);
    [0, 11, 22, 33].forEach(h => txt(`${h} h`, hx(h), ty + 44, { size: 22, fam: F.mono, c: C.dim, a: ra, align: 'center' }));
    line(hx(0), ty - 40, hx(MT.steering_hours), ty - 40, C.now, ra, 3);
    txt(`first ${MT.steering_hours} h`, hx(MT.steering_hours / 2), ty - 52, { size: 22, fam: F.mono, w: 700, c: C.now, a: ra, align: 'center' });
    const mk = Q(S, 2, '31 short messages', 1.2);
    rr(200, 180, 400, 150, 6, ra * dim4, rgba(C.surface, 0.9), C.now, 1.5);
    for (let i = 0; i < Math.round(mk * MT.messages); i++) rr(220 + (i % 11) * 34, 200 + Math.floor(i / 11) * 40, 24, 18, 5, ra * dim4, C.now);
    T(`${MT.messages} short messages from the researcher`, 640, 270, 32, C.white, { a: ra * mk * dim4 });
    const ak = a * Q(S, 3, 'AI did the derivations', 0.8) * dim4;
    fillBox(x0, 490, x1 - x0, 40, C.cyan, ak * 0.3);
    for (let i = 0; i < 40; i++) fillBox(x0 + ((i * 38 + S.t * 60) % (x1 - x0 - 10)), 490, 4, 40, C.cyan, ak * 0.5);
    T('AI · derivations · counterexample checks · formalization · writing', 200, 574, 28, C.cyan, { a: ak });
    const lk = a * Q(S, 3, 'Six Lean units', 0.6) * dim4, rk = a * Q(S, 3, '52 refuted claims', 1.0) * dim4;
    for (let i = 0; i < MT.lean_units; i++) { rr(200 + i * 44, 630, 34, 34, 3, lk, null, C.white, 2); nodeGlyph(2, 217 + i * 44, 647, 34, C.white, lk); }
    T(`${MT.lean_units} Lean units passed the kernel`, 200, 720, 28, C.white, { a: lk });
    for (let i = 0; i < Math.round(rk * MT.refuted_claims); i++) Mth('×', 820 + (i % 13) * 28, 650 + Math.floor(i / 13) * 26, 24, C.orange, { a: rk });
    T(`${MT.refuted_claims} refuted claims kept for correction`, 820, 770, 28, C.white, { a: rk });
    const hk = a * Q(S, 4, 'what to pursue', 0.6);
    if (hk > 0.003) {
      const hx2 = 1500, hy = 660;
      ring(hx2, hy, 70, C.now, hk, 4); ring(hx2, hy, 16, C.now, hk, 3);
      for (let i = 0; i < 6; i++) { const t = i * TAU / 6 + 0.3 * Math.sin(S.t); line(hx2 + 16 * Math.cos(t), hy + 16 * Math.sin(t), hx2 + 90 * Math.cos(t), hy + 90 * Math.sin(t), C.now, hk, 3); }
      T('decide · revise · redirect', 1500, 790, 32, C.white, { a: hk, align: 'center' });
      arrow(1430, 600, 1300, 540, C.now, hk, 2.5);
    }
  }
};

SCENES.return_to_live = S => {
  const u = S.u, a = fadeS(S);
  sky('station.jpg', 1.3 + 0.05 * clamp(u / S.d), 1, { dim: 0.25 });
  const t0 = phraseAt(S, 0, 'the new question enters research'), m = ease((u - t0 + 0.6) / 2.4);
  const x = lerp(1880, 960, m), y = lerp(260, 640, m) - 90 * Math.sin(m * Math.PI);
  dot(x, y, 26, 'g', a * clamp((u - t0 + 0.8) * 2));
  const la = a * Q(S, 0, 'the loop turns again', 0.8);
  const o = { cx: 960, cy: 600, rx: 360, ry: 120, s: 0.55, a: la, la: 0, focus: -1, deg: -90 + (u - phraseAt(S, 0, 'the loop turns again')) * 70, pa: la, shape: 'dot' };
  if (la > 0.003) drawLoop(o);
  const ha = a * Q(S, 1, 'human-in-the-loop research', 0.8);
  T('HUMAN-IN-THE-LOOP', 140, 250, 52, C.white, { a: ha, fam: F.orb, w: 800, ls: 4 });
  txt('live.trureturing.org', 144, 300, { size: 30, fam: F.mono, w: 700, c: C.cyan, a: ha });
};

FILM.poster = () => {
  sky('station.jpg', 1.3, 1, { dim: 0.6 });
  rr(0,0,W,H,0,0.75,C.bg);
  txt('M08 · LOGIC RATCHET   /   M09 · RESEARCH LOOP',120,160,{size:26,fam:F.mono,w:700,c:C.cyan,ls:2});
  T('From new knowledge to the next question',120,275,62,C.white,{w:700});
  txt('逻辑棘轮 · 科研闭环',124,345,{size:46,fam:F.zh,w:700,c:C.white});
  const A=layout16([],570,600,650,66),B=layout16([0],570,600,650,66);
  drawStates(A,B,1,{a:0.9,bits:[0],focusBit:0,membrane:true});
  drawLoop({cx:1370,cy:600,rx:220,ry:140,s:0.6,a:0.9,la:0,focus:-1,deg:30,pa:1,shape:'page'});
  T('FOUR ORIGINAL HONORS',570,830,28,C.dim,{align:'center'});
  T('MATHESIS → FEEDBACK → LIVE',1370,830,28,C.dim,{align:'center'});
};
