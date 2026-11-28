/* Titles, cuts and captions share the measured narration clock. The full-frame
   plate supplies the same composition when the player runs without the clips. */
FILM.cinemaSubtitles = true;
FILM.hud = false;
const obsidian = '#04070E';
const chapterInk = '#FFFFFF';
const night = 'deep-space';
FILM.defaultPolarity = night;
Object.assign(POLARITY[night], { bg: obsidian, ink: chapterInk, secondary: '#DCEBFA' });
const company = 'ChronoAI Pte. Ltd.';
const institute = 'The Omega Institute (Independent)';
const aperture = { x: 0, y: 0, w: W, h: H };
for (const scene of TL.scenes) {
  FILM.polarity[scene.id] = night;
  FILM.alphaScenes[scene.id] = true;
}

function frame(S, location) {
  const split = S.i === TL.scenes.length - 1;
  plate(S.id + '.jpg', aperture, { p: S.p, zoomTo: 1.035, vignette: 0 });
  fillBox(0, 916, W, 124, obsidian, 1);
  cinemaFrame(S, {
    polarity: night, barHeight: 40, chapterInk,
    leftLabel: split ? company + ' · Singapore' : S.i >= 7 ? institute : company,
    chapterLabel: '', rightLabel: split ? institute : String(S.i + 1).padStart(2, '0') + ' / ' + TL.scenes.length,
    slateLeft: location, slateRight: '2026 · 11 · 28'
  });
  txt(sceneName(S.id), split ? 914 : W / 2, 20, { fam: F.disp, size: 21, w: 700, ls: 0.5,
    c: chapterInk, align: split ? 'right' : 'center', base: 'middle' });
}

function opacity(p) {
  return eo(p / 0.09) * ease((1 - p) / 0.10);
}

// Each card is contained within one half of the aperture. The middle of the
// live capture stays visible and the terminal output has its own reading area.
function card(p, label, rows, options = {}) {
  const a = opacity(p);
  if (a <= 0) return;
  const { right = false, y = 116, size = 50, family = F.disp, kind, layer } = options;
  const labelSize = 20, inset = 27, lineHeight = Math.round(size * 1.14);
  const maxWidth = 824;
  const widths = rows.map(s => tw(s, size, family, 700));
  const fitted = Math.min(size, Math.floor(size * (maxWidth - 2 * inset) / Math.max(...widths)));
  const width = Math.ceil(Math.max(tw(label, labelSize, F.mono, 700, 1.1),
    ...rows.map(s => tw(s, fitted, family, 700))) + 2 * inset);
  const height = 63 + lineHeight * rows.length;
  const dx = (right ? 1 : -1) * 24 * (1 - eo(p / 0.13));
  const x = (right ? W - 75 - width : 75) + dx;
  const accent = kind ? pal(night)[kind] : C.secondary;
  glassCard(x, y, width, height, a, { polarity: night, fill: rgba(obsidian, 0.91),
    border: rgba(C.white, 0.34), topRule: false, radius: 12 });
  if (layer) {
    const cell = (width - 2 * inset - 15) / 4;
    for (let n = 0; n < 4; n++) {
      fillBox(x + inset + n * (cell + 5), y + height - 10, cell, 2, n === layer - 1 ? chapterInk : C.dim, a);
    }
  }
  txt(label, x + inset, y + 33, { fam: F.mono, size: labelSize, ls: 1.1, w: 700, c: accent, a });
  rows.forEach((s, i) => txt(s, x + inset, y + 44 + lineHeight * (i + 0.80), {
    fam: family, size: fitted, w: 700, c: chapterInk, a }));
}

const productCard = { right: true, y: 690, size: 39 };
const stackCard = { ...productCard, y: 710, size: 36 };

SCENES.s01_the_shift = S => {
  frame(S, '14F · Singapore');
  card(Q(S, 4, 'A model is only an engine', 1.45), 'ANALOGY', ['THE MODEL IS', 'ONLY AN ENGINE'], { kind: 'amber' });
  card(Q(S, 4, 'we built', 2.85), 'ANALOGY', ['WE BUILT THE', 'ENTIRE VEHICLE'], { kind: 'amber' });
  card(Q(S, 5, 'Singapore office', 6.6), 'SINGAPORE · 14F', ['ZERO CAMERAS', 'ZERO STAGE CREW', 'RUNNING LIVE'], { size: 44 });
};

SCENES.s02_through_the_glass = S => {
  frame(S, 'Street Corner / Tide Arena');
  card(Q(S, 0, 'Through the glass', 3.2), 'STREET CORNER', ['MARINA BAY']);
  card(Q(S, 1, '1,108', 2.44), 'TIDE ARENA', ['1,108 ATOMIC SEATS']);
  card(Q(S, 2, 'Eighteen flower mats', 4.62), 'FLOWER TOWN', ['18 FLOWER MATS']);
  card(Q(S, 4, 'In sixty days', 8.57), '60 DAYS · 15 ENGINEERS', ['141,624 COMMITS']);
};

SCENES.s03_nyxid_zero_secret = S => {
  frame(S, 'NyxID / scoped proxy');
  card(Q(S, 0, 'Rule one', 3.15), 'NYXID', ['AN AGENT PROMPT', 'IS NOT A VAULT']);
  card(Q(S, 2, 'A smart hotel keycard', 4.8), 'ANALOGY', ['SMART HOTEL KEYCARD'], { ...productCard, kind: 'amber' });
  card(Q(S, 4, 'HTTP 200', 4.8), 'NYXID v0.78.0 PROXY · LIVE CLI', ['CLI v0.71.0 · HTTP 200'], productCard);
  card(Q(S, 5, 'One command', 2.42), 'ACCESS CONTROL', ['HTTP 200 → REVOKE'], productCard);
  card(Q(S, 5, 'HTTP 401', 1.24), 'ACCESS CONTROL', ['HTTP 200 → REVOKE → HTTP 401'], productCard);
  card(Q(S, 6, '55 built-in services', 4.92), '0 KEYS EXPOSED', ['55 SERVICES · 42 MCP SPECS'], productCard);
  card(Q(S, 7, 'open signup', 6.0), 'OPEN SIGNUP · LIVE VOICE SDK', ['1 CREDIT PER DOLLAR'], productCard);
};

SCENES.s04_skills_and_workspaces = S => {
  frame(S, 'Ornn / CMA / heca');
  card(Q(S, 1, 'Ornn', 10.4), 'L2   ORNN', ['163 SCANNED SKILLS'], { ...stackCard, layer: 1 });
  card(Q(S, 4, 'Layer three', 10.4), 'L3   CMA v0.12.0', ['2.1 s HOT RELOAD · APACHE 2.0'], { ...stackCard, layer: 2 });
  card(Q(S, 6, 'On your own machine', 8.6), 'L3   HECA', ['27 INTEGRATIONS · ONE CANVAS'], { ...stackCard, layer: 3 });
};

SCENES.s05_judges_and_physical_world = S => {
  frame(S, 'chrono-harness / physical spaces');
  card(Q(S, 0, 'chrono-harness', 8.5), 'L4   CHRONO-HARNESS', ['21 RUST JUDGES'], { ...stackCard, layer: 4 });
  card(Q(S, 2, '540 Verus-verified Rust files', 6.4), 'SOURCE INVENTORY', ['540 VERUS-VERIFIED RUST FILES'], stackCard);
  card(Q(S, 4, 'Layer five', 7), 'L5   PHYSICAL SPACES', ['CHRONO-METAVERSE', 'CHRONO-CD'], stackCard);
};

SCENES.s06_ai_employees_live = S => {
  frame(S, 'OPS//LEDGER');
  card(Q(S, 1, '102 of 120 workflows', 7.8), '9 AI EMPLOYEES', ['85% WORKFLOWS (102/120)'], productCard);
  card(Q(S, 7, 'Zero unauthorized cash transfers', 4.5), 'HUMAN APPROVAL GATE', ['CASH & COMMITMENTS'], productCard);
};

SCENES.s07_arena_and_donna = S => {
  frame(S, 'LAUNCH//ARENA / Flower Town');
  card(Q(S, 1, '1,108 seats', 5.0), 'LAUNCH//ARENA', ['1,108 LOCKED SEATS', '0 COLLISIONS'], productCard);
  card(Q(S, 2, 'Donna', 6), 'DONNA · 29 s MEDIAN', ['ZERO DROPPED BOOKINGS'], productCard);
  card(Q(S, 5, 'dress rehearsal', 9), '11/12 STAGES', ['DEC 17 PILOT'], productCard);
};

SCENES.s08_one_more_thing_omega = S => {
  frame(S, 'Orbital passage / live.trureturing.org');
  const pause = Q(S, 0, 'One more thing.', 3.37);
  const a = opacity(pause);
  if (a > 0) {
    fillBox(0, 40, W, 876, obsidian, 0.64 * a);
    txt('One more thing.', 78, 498 + 12 * (1 - eo(pause / 0.14)), {
      size: 92, fam: F.disp, w: 700, c: chapterInk, a });
  }
  card(Q(S, 3, 'Deorbit', 4.68), 'live.trureturing.org', ['THE OMEGA INSTITUTE', '(INDEPENDENT)']);
  card(Q(S, 4, 'Radar', 4), 'ORBITAL RADAR', ['8 ORBITAL DEPARTMENTS · 500 RELAY HANDOFFS'], { size: 37 });
  card(Q(S, 5, 'eight spirals', 8), 'VOICE GUIDE · ALEXANDRA', ['8 SPIRAL GALAXIES · 17 PUBLIC REPOS', '19,022 VERIFIED NODES · 28,774 DEPENDENCY EDGES'], { ...productCard, size: 33 });
  card(Q(S, 6, '223,231', 5.65), '6.02M LINES', ['223,231 FROZEN', 'LEAN 4 THEOREMS']);
  card(Q(S, 8, '2,278 problems', 6), '720 HOURS', ['2,278 LITERATURE PROBLEMS', '684 FROM JOURNALS'], { size: 44 });
};

const kernelGid = 'D5/S3/ConceptDynamics/InformationEscape/CatalogKernel.jointKernel_antitone';
const noveltyGid = 'D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.lowersEscape_iff_not_mem_semanticClosureWithout';
const fredkinGid = 'D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result';

function proof(p, gid, rows, y) {
  if (leanCite(gid)?.kind === 'theorem') {
    card(p, 'LEAN ✓', rows, { right: true, y, size: 30, family: F.mono, kind: 'lean' });
  }
}

SCENES.s09_proof_on_blackboard = S => {
  frame(S, 'Lean 4 / Mathematical Atlas / Mathesis');
  card(Q(S, 0, 'Same models', 5), 'SAME MODELS.', ['RADICALLY DIFFERENT RESULTS.'], { size: 46 });
  proof(Q(S, 2, 'explicit witness', 6.75), fredkinGid,
    ['FredkinEntanglingPowerRefutation.result', '> 2.00034 ebits · sorryAx: 0'], 690);
  const ratchet = Q(S, 3, 'Two frozen theorems', 4.03);
  proof(ratchet, kernelGid, ['jointKernel_antitone'], 562);
  proof(ratchet, noveltyGid, ['lowersEscape_iff_not_mem_semanticClosureWithout'], 676);
  card(Q(S, 7, 'Replay Levent', 4.9), 'LEVENT ALPÖGE · LEAN 4 REPLAY', ['8,490 PUBLIC SHARDS'], productCard);
  card(Q(S, 8, '3 bilingual monographs', 5.75), '3 BILINGUAL MONOGRAPHS', ['225 OPEN MATHESIS PAPERS'], productCard);
  card(Q(S, 9, 'Verified truth', 5.55), 'OPEN · FRONTIERS MARKED RED', ['ERH · GRAND RH · ZERO SIMPLICITY'],
    { ...productCard, kind: 'open' });
};

function codaTitle(p) {
  card(p, '面向未来的造物', ['Build for What', 'Comes Next'], { y: 108, size: 65 });
}

SCENES.s10_build_for_what_comes_next = S => {
  frame(S, 'Marina Bay / the observatory');
  codaTitle(Q(S, 0, 'Pull back', 4.1));
  card(Q(S, 1, 'Intelligence is becoming abundant', 8.5), 'INTELLIGENCE IS ABUNDANT.', ['TRUST IS WHAT', 'WE BUILD NEXT.']);
  card(Q(S, 3, 'Street Corner opens', 3.7), 'Street Corner', ['Dec 17 · 16:00 SGT']);
  const endpoints = Q(S, 4, 'Check proofs', 12.2);
  card(endpoints, 'CHRONOAI · SINGAPORE', ['nyxid.ai', 'contact@chrono-ai.fun'], { right: false, size: 44 });
  card(endpoints, 'THE OMEGA INSTITUTE', ['live.trureturing.org'], { right: true, size: 44 });
  codaTitle(Q(S, 6, 'Pick up the chalk', 5.6));
};

FILM.poster = () => {
  plate('s10_build_for_what_comes_next.jpg', aperture, { zoomTo: 1, vignette: 0 });
  fillBox(0, 0, W, 66, obsidian);
  txt(company + ' · Singapore', 75, 40, { size: 23, fam: F.mono, c: chapterInk });
  txt(institute, W - 75, 40, { size: 23, fam: F.mono, c: chapterInk, align: 'right' });
  codaTitle(0.5);
};
