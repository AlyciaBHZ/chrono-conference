/* The live masters and the JPEG plates share an 818-pixel aperture. The
   chapter rail, evidence rail and bilingual captions sit outside the artwork. */
FILM.hud = false;
FILM.cinemaSubtitles = true;
const obsidian = '#04070E';
const night = pal('deep-space');
night.bg = obsidian;
const aperture = { x: 0, y: 62, w: W, h: 818 };
for (const scene of TL.scenes) FILM.alphaScenes[scene.id] = true;

function envelope(time, start, end, fade = 0.32) {
  return ease(clamp((time - start) / fade)) * ease(clamp((end - time) / fade));
}

function frame(S, chapterStart = 0, still = 'plate-' + S.id + '.jpg') {
  plate(still, aperture, { zoomTo: 1, vignette: 0 });
  fillBox(0, 0, W, aperture.y, obsidian, 1);
  fillBox(0, 880, W, 200, obsidian, 1);
  line(64, 920.5, W - 64, 920.5, night.edge, 1, 1);
  const chapter = DATA.chapters.find(c => c.start === SC[S.id].start);
  if (chapter && S.u >= chapterStart && S.u < chapterStart + 2.5) {
    const width = tw(chapter.en, 20, F.mono, 700, 1) + 42;
    pill((W - width) / 2, 12, chapter.en, {
      size: 20, h: 38, w: width, a: envelope(S.u, chapterStart, chapterStart + 2.5), polarity: 'deep-space'
    });
  }
}

// This film reserves a full-width subtitle band. The shared player controls
// still select the languages and the measured narration sets both cue times.
function subtitles(t) {
  const cue = TL.lines.find(l => t >= l.start - 0.12 && t < l.end + 0.26);
  if (!cue) return;
  const a = envelope(t, cue.start - 0.12, cue.end + 0.26, 0.12);
  function row(text, y, family, weight, nominal, color) {
    const width = tw(text, nominal, family, weight);
    const size = Math.min(nominal, Math.floor(nominal * (W - 128) / width));
    txt(text, W / 2, y, { size, fam: family, w: weight, c: color, a, align: 'center', base: 'middle' });
  }
  if (SUBS.zh) row(cue.zh, SUBS.en ? 974 : 999, F.zh, 700, 40, night.ink);
  if (SUBS.en) row(cue.en, SUBS.zh ? 1031 : 999, F.raj, 600, 29, night.dim);
}

function evidence(S, cue, label, kind, x = 64) {
  const l = lineAt(S, cue);
  pill(x, 884, label, { a: envelope(S.u, l.s, l.e), kind, size: 18, h: 31 });
}

SCENES.s01_the_shift = S => frame(S);
SCENES.s02_through_the_glass = S => {
  frame(S);
  evidence(S, 0, 'Singapore  ·  14th-floor lobby  /  5.9 MB');
  evidence(S, 1, 'Raw mesh  ·  340,000 triangles  /  −61°');
  evidence(S, 3, 'Commit history  ·  Nov 9–28  /  87 commits');
  evidence(S, 4, '#08  Marina Bay glass     #22  18 Flower Town mats');
  evidence(S, 5, '#34  Tide Arena  ·  4 floating stands  /  1,108 seats');
  evidence(S, 6, '#87  Live snapshot  ·  53 realism commits  /  16-bit normals  /  <96 MB');
};
SCENES.s03_nyxid_zero_secret = S => {
  frame(S);
  evidence(S, 2, 'NyxID  ·  HTTP 200');
  evidence(S, 3, 'NyxID  ·  HTTP 200 → revoke → HTTP 401');
  evidence(S, 4, 'Row-bound AAD  ·  ring-v1  /  49 collections');
  evidence(S, 5, 'eligibility_revision  ·  queued work cancelled');
  evidence(S, 6, '55 services  /  42 OpenAPI-to-MCP specs  /  9 channels  /  BYOK');
};
SCENES.s04_skills_and_workspaces = S => {
  frame(S);
  evidence(S, 3, 'Docker × 2  +  Mac  ·  zero-knowledge relay');
  evidence(S, 4, 'Noise IK pairing  ·  QR valid for 60 s     Noise XX transport  ·  7.24 ms');
  evidence(S, 6, 'Desktop  /  browser  /  phone  ·  27 integrations  /  isolated Git worktrees');
};
SCENES.s05_judges_and_physical_world = S => {
  frame(S);
  evidence(S, 1, 'Z3  ·  double write on retry     completeness_proven = false');
  evidence(S, 7, 'ESP32-P4 wall panel  ·  robot dog patrol  /  300-second approval window');
};
SCENES.s06_ai_employees_live = S => {
  frame(S);
  evidence(S, 1, '102 / 120 workflows  ·  85% coverage');
  evidence(S, 3, 'Social  ·  product name missing in all 3 drafts  /  rewrite → Lark approval → live');
  evidence(S, 4, 'HR  ·  audited coverage 15/20 → 14/20');
  evidence(S, 5, 'Rehearsal  ·  65-minute stall  /  3-minute bypass');
};
SCENES.s07_arena_and_donna = S => {
  frame(S);
  evidence(S, 3, 'Donna  ·  30 cited answers  /  unverified questions go to a human');
};
SCENES.s08_one_more_thing_omega = S => {
  // Reveal the chapter title after the speaker delivers its opening words.
  const reveal = lineAt(S, 1).s;
  const audit = lineAt(S, 7);
  const duringAudit = S.u >= audit.s && S.u < lineAt(S, 8).s;
  frame(S, reveal, duringAudit ? 'pr-repair-audit.jpg' : undefined);
  if (!alphaScene(S.id) && S.u < reveal) {
    fillBox(0, aperture.y, W, aperture.h, obsidian, 0.7 * clamp((reveal - S.u) / 0.6));
  }
  evidence(S, 2, 'live.trureturing.org  ·  last night’s broadcast');
  evidence(S, 3, 'Direction  /  Research  /  Review  /  Verification  /  Books  /  Publication  /  Outreach  /  Studio');
  evidence(S, 6, 'Executable counterexamples  ·  false positive rate 30% → 0%  /  precision 100%');
  evidence(S, 7, '24,925 PRs audited  ·  repair sample 557/935  /  median 31.9 min');
};
const kernelGid = 'D5/S3/ConceptDynamics/InformationEscape/CatalogKernel.jointKernel_antitone';
const noveltyGid = 'D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.lowersEscape_iff_not_mem_semanticClosureWithout';
const fredkinGid = 'D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result';

function frozen(S, cue, gid, x) {
  const citation = leanCite(gid);
  if (citation?.kind === 'theorem') evidence(S, cue, 'LEAN ✓  ' + gid.split('/').pop(), 'lean', x);
}

SCENES.s09_proof_on_blackboard = S => {
  const medals = [
    [4, 'medal-logic.jpg'], [5, 'medal-endurance.jpg'], [6, 'medal-fellowship.jpg'],
    [7, 'plate-s08_one_more_thing_omega.jpg']
  ];
  const still = medals.findLast(([cue]) => S.u >= lineAt(S, cue).s);
  frame(S, 0, still?.[1]);
  evidence(S, 1, '2025 Physical Review A  ·  four-qubit Fredkin conjecture  /  proposed bound 2 ebits');
  evidence(S, 3, 'Bloch tetrahedron obstruction  /  generic limsup divergence');
  frozen(S, 2, fredkinGid, 64);
  const ratchet = lineAt(S, 4);
  pill(64, 12, 'Medal II  ·  Logic Ratchet', { a: envelope(S.u, ratchet.s, ratchet.e), size: 20, h: 38 });
  frozen(S, 4, kernelGid, 64);
  frozen(S, 4, noveltyGid, 680);
  evidence(S, 5, '548388cd  ·  223,231 frozen theorems  /  6.02M lines  /  63 commits per hour  /  217 merges per day');
  evidence(S, 6, '485 replies  /  223 collaborators  /  32 joint papers  /  17 preprints  /  1 journal paper  /  21 OEIS entries');
  evidence(S, 7, 'Levent Alpöge’s Riemann proof  ·  8,490 replay shards     Bilingual library  ·  3 monographs  /  2,043 frozen GIDs');
  evidence(S, 9, 'OPEN  ·  ERH  /  Grand RH', 'open');
};
SCENES.s10_build_for_what_comes_next = S => {
  // At the last sample the compositor should see only the solid end of the picture.
  if (alphaScene(S.id) && S.d - S.u <= 1 / FPS + 1e-6) {
    ctx.clearRect(0, 0, W, H);
    return;
  }
  frame(S);
  const remaining = S.d - S.u;
  const hold = 0.66 + 0.34 * clamp(remaining / 2.6);
  const a = ease(clamp((S.u - lineAt(S, 6).s) / 0.7));
  if (a > 0) {
    // The live background is already solid during the dip. Let the plate supply
    // those pixels directly so the encoder never mixes two near-black layers.
    const scrim = alphaScene(S.id) ? 0.85 * clamp((remaining - 2.0) / 1.5) : 1;
    if (scrim > 0) fillBox(0, aperture.y, W, aperture.h, obsidian, a * scrim);
    txt('We build glory together.', W / 2, 470, {
      fam: F.disp, size: 78, w: 700, c: night.ink, a: a * hold, align: 'center', base: 'middle'
    });
  }
  const contact = ease(clamp((S.u - lineAt(S, 5).s) / 0.4));
  if (contact > 0) {
    pill(64, 884, 'Street Corner  ·  Dec 17  /  4 p.m. SGT     live.trureturing.org     nyxid.ai     contact@chrono-ai.fun',
      { a: contact, size: 18, h: 31 });
  }
};

FILM.poster = () => {
  fillBox(0, 0, W, H, obsidian, 1);
  plate('plate-s02_through_the_glass.jpg', aperture, { zoomTo: 1, vignette: 0 });
  txt('CHRONOAI  /  SINGAPORE', 68, 38, { fam: F.mono, size: 20, w: 600, c: night.dim, ls: 1.5 });
  txt('We build glory together.', 65, 973, { fam: F.disp, size: 65, w: 700, c: night.ink });
  txt('与智能体共创荣耀', 69, 1032, { fam: F.zh, size: 31, w: 600, c: night.dim });
};
