/* The live masters and the JPEG plates share an 818-pixel aperture. The
   chapter rail, evidence rail and bilingual captions sit outside the artwork. */
FILM.hud = false;
FILM.cinemaSubtitles = true;
const night = pal('deep-space');
const obsidian = night.bg;
const aperture = { x: 0, y: 62, w: W, h: 818 };
for (const scene of TL.scenes) FILM.alphaScenes[scene.id] = true;

function envelope(time, start, end, fade = 0.32) {
  return ease(clamp((time - start) / fade)) * ease(clamp((end - time) / fade));
}

function frame(S, chapterStart = 0, still = 'plate-' + S.id + '.jpg') {
  if (still) plate(still, aperture, { zoomTo: 1, vignette: 0 });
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
  if (window.ALPHA_MODE && t >= TL.lines.at(-1).end) return;
  const cue = TL.lines.find(l => t >= l.start - 0.12 && t < l.end + 0.26);
  if (!cue) return;
  const a = envelope(t, cue.start - 0.12, cue.end + 0.26, 0.12);
  function row(text, y, family, weight, size, color) {
    txt(text, W / 2, y, { size, fam: family, w: weight, c: color, a, align: 'center', base: 'middle' });
  }
  if (SUBS.zh) row(cue.zh, SUBS.en ? 974 : 999, F.zh, 700, 40, night.ink);
  if (SUBS.en) row(cue.en, SUBS.zh ? 1031 : 999, F.raj, 600, 29, night.dim);
}

function evidence(S, cue, label, kind, x = 64) {
  const l = lineAt(S, cue);
  return pill(x, 884, label, { a: envelope(S.u, l.s, l.e), kind, size: 18, h: 31 });
}

// The still player follows the same screen and deck changes as the moving cut.
SCENES.s01_the_shift = S => frame(S, 0,
  S.u < 22 ? undefined : S.u < 36 ? 'manifesto-deck.jpg' : S.u < 42 ? 'office.jpg' :
  S.u < 48 ? 'companions.jpg' : 'tide-arena.jpg');
SCENES.s02_through_the_glass = S => frame(S, 0,
  S.u < 5 ? 'office-bay.jpg' : S.u < 7.5 ? 'phone-scan.jpg' : S.u < 13 ? 'rebuild.jpg' :
  S.u < 27 ? undefined : S.u < 41 ? 'arena-spatial.jpg' : 'tide-arena.jpg');
SCENES.s03_nyxid_zero_secret = S => frame(S, 0,
  S.u < 16 ? undefined : S.u < lineAt(S, 6).s ? 'nyxid-deck.jpg' :
  S.u < 41.5 ? 'nyxid-revoked-deck.jpg' : 'nyxid-revoked.jpg');
SCENES.s04_skills_and_workspaces = S => frame(S, 0,
  S.u < 13.5 || S.u >= 37.5 ? 'studio-wall.jpg' : undefined);
SCENES.s05_judges_and_physical_world = S => frame(S, 0,
  S.u < 7.5 ? 'companions.jpg' : S.u < 21.5 ? 'nyxbot-deck.jpg' : undefined);
SCENES.s06_ai_employees_live = S => frame(S, 0, S.u < 14 ? undefined : 'operations-deck.jpg');
SCENES.s07_arena_and_donna = S => frame(S, 0,
  S.u < 7 ? 'office.jpg' : S.u < 15.5 ? 'tide-arena.jpg' : S.u < 26 ? 'office-bay.jpg' :
  S.u < 36 ? undefined : 'nebula.jpg');
SCENES.s08_one_more_thing_omega = S => frame(S, 2.8,
  S.u < 5.5 ? 'nebula.jpg' : S.u < 21.5 ? undefined : S.u < 35.5 || S.u >= 49 ? 'station.jpg' : 'omega-deck.jpg');

const fredkinGid = 'D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result';
const kernelGid = 'D5/S3/ConceptDynamics/InformationEscape/CatalogKernel.jointKernel_antitone';
const noveltyGid = 'D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.lowersEscape_iff_not_mem_semanticClosureWithout';

function frozen(S, cue, gid, x) {
  if (leanCite(gid)?.kind !== 'theorem') return 0;
  return evidence(S, cue, 'LEAN ✓  ' + gid.split('/').pop(), 'lean', x);
}

SCENES.s09_proof_on_blackboard = S => {
  // Cue 63 opens the constellation. The terminal and the DAG have their
  // own still plates so the chapter player shows the same evidence as the film.
  const medals = [
    [lineAt(S, 2).s, 'medal-refutation.jpg'],
    [lineAt(S, 4).s - 5.5, 'medal-kernel.jpg'],
    [lineAt(S, 4).s, 'medal-logic.jpg'],
    [lineAt(S, 4).s + 2.52, 'medal-dag.jpg'],
    [lineAt(S, 5).s, 'medal-endurance.jpg'],
    [lineAt(S, 6).s, 'medal-fellowship.jpg'],
    [lineAt(S, 8).s, 'station.jpg']
  ];
  const still = medals.findLast(([start]) => S.u >= start);
  frame(S, 0, still?.[1]);

  frozen(S, 3, fredkinGid, 64);
  const kernelWidth = frozen(S, 4, kernelGid, 64);
  frozen(S, 4, noveltyGid, 64 + kernelWidth + 20);
  evidence(S, 7, '127 decade-old problems · oldest 47 yrs');
  evidence(S, 8, 'OPEN · Unsolved frontier problems', 'open');
};

SCENES.s10_build_for_what_comes_next = S => {
  if (alphaScene(S.id) && S.u >= 27) {
    ctx.clearRect(0, 0, W, H);
    return;
  }
  frame(S, 0, S.u < 14 ? 'station.jpg' : S.u < 27 ? 'tide-arena.jpg' : undefined);
};

// In the still player, hold the first clean frame after the closing subtitles
// clear. Seeking to the end then shows the same horizon as playing through it.
const renderCinemaFrame = window.renderAt;
const closingCue = TL.lines.at(-1);
window.renderAt = t => {
  const hold = closingCue.end + 0.27;
  renderCinemaFrame(!alphaScene(closingCue.scene) && t > hold ? hold : t);
};

FILM.poster = () => {
  plate('cover-horizon.jpg', { x: 0, y: 0, w: W, h: H }, { zoomTo: 1, vignette: 0 });
};
