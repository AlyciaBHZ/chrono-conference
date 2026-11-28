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

function frame(S) {
  plate('plate-' + S.id + '.jpg', aperture, { zoomTo: 1, vignette: 0 });
  fillBox(0, 0, W, aperture.y, obsidian, 1);
  fillBox(0, 880, W, 200, obsidian, 1);
  line(64, 920.5, W - 64, 920.5, night.edge, 1, 1);
  const chapter = DATA.chapters.find(c => c.start === SC[S.id].start);
  if (chapter && S.u < 2.5) {
    const width = tw(chapter.en, 20, F.mono, 700, 1) + 42;
    pill((W - width) / 2, 12, chapter.en, {
      size: 20, h: 38, w: width, a: envelope(S.u, 0, 2.5), polarity: 'deep-space'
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
SCENES.s02_through_the_glass = S => frame(S);
SCENES.s03_nyxid_zero_secret = S => {
  frame(S);
  evidence(S, 2, 'NyxID  ·  HTTP 200');
  evidence(S, 3, 'NyxID  ·  HTTP 200 → revoke → HTTP 401');
  evidence(S, 4, 'ring-v1  ·  49 collections');
  evidence(S, 5, 'eligibility_revision');
};
SCENES.s04_skills_and_workspaces = S => frame(S);
SCENES.s05_judges_and_physical_world = S => frame(S);
SCENES.s06_ai_employees_live = S => {
  frame(S);
  evidence(S, 3, 'Social  ·  3 rejected drafts  /  approved → live in 3m23s');
  evidence(S, 4, 'HR  ·  audited coverage 15/20 → 14/20');
  evidence(S, 5, 'Rehearsal  ·  65-minute stall  /  3-minute bypass');
};
SCENES.s07_arena_and_donna = S => frame(S);
SCENES.s08_one_more_thing_omega = S => {
  frame(S);
  // The still-only player shares the live cut’s dark departure.
  if (!alphaScene(S.id) && S.u < 2.5) {
    fillBox(0, aperture.y, W, aperture.h, obsidian, clamp((2.5 - S.u) / 0.6));
  }
};
const kernelGid = 'D5/S3/ConceptDynamics/InformationEscape/CatalogKernel.jointKernel_antitone';
const noveltyGid = 'D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.lowersEscape_iff_not_mem_semanticClosureWithout';
const fredkinGid = 'D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result';

function frozen(S, cue, gid, x) {
  const citation = leanCite(gid);
  if (citation?.kind === 'theorem') evidence(S, cue, 'LEAN ✓  ' + gid.split('/').pop(), 'lean', x);
}

SCENES.s09_proof_on_blackboard = S => {
  frame(S);
  frozen(S, 2, fredkinGid, 64);
  frozen(S, 4, kernelGid, 64);
  frozen(S, 4, noveltyGid, 680);
};
SCENES.s10_build_for_what_comes_next = S => {
  frame(S);
  const a = envelope(S.u, lineAt(S, 8).s, S.d, 0.7);
  if (a > 0) {
    fillBox(0, aperture.y, W, aperture.h, obsidian, a * 0.85);
    txt('We build glory together.', W / 2, 470, {
      fam: F.disp, size: 78, w: 700, c: night.ink, a, align: 'center', base: 'middle'
    });
  }
};

FILM.poster = () => {
  fillBox(0, 0, W, H, obsidian, 1);
  plate('plate-s02_through_the_glass.jpg', aperture, { zoomTo: 1, vignette: 0 });
  txt('CHRONOAI  /  SINGAPORE', 68, 38, { fam: F.mono, size: 20, w: 600, c: night.dim, ls: 1.5 });
  txt('We build glory together.', 65, 973, { fam: F.disp, size: 65, w: 700, c: night.ink });
  txt('与智能体共创荣耀', 69, 1032, { fam: F.zh, size: 31, w: 600, c: night.dim });
};
