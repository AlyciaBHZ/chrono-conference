/* The 818-pixel picture and its architectural frame are separate layers.
   A live render clears the aperture. The web player draws the matching still. */
FILM.hud = false;
FILM.cinemaSubtitles = true;
const aperture = { x: 0, y: 62, w: W, h: 818 };
for (const scene of TL.scenes) FILM.alphaScenes[scene.id] = true;

function envelope(time, start, end, fade = 0.32) {
  return ease(clamp((time - start) / fade)) * ease(clamp((end - time) / fade));
}

function nightExposure(S) {
  if (S.i < 6) return 0;
  if (S.i > 6) return 1;
  return ease(clamp((S.u - 29) / 12));
}

function frame(S, still = 'plate-' + S.id + '.jpg') {
  plate(still, aperture, { zoomTo: 1, vignette: 0 });
  const blend = nightExposure(S);
  const ceramic = mix('#F4F1EE', '#05080E', blend);
  const edge = mix('#CBD5E1', '#294153', blend);
  fillBox(0, 0, W, aperture.y, ceramic, 1);
  fillBox(0, 880, W, H - 880, ceramic, 1);
  for (const y of [61.5, 880.5, 921.5]) line(0, y, W, y, edge, 1, 1);
  const label = { fam: F.mono, w: 700, size: 20, base: 'middle' };
  if (blend < 1) txt('◐ CHRONOAI · DAYLIGHT POLARITY', 52, 32, {
    ...label, c: '#0B1220', a: clamp(1 - 2 * blend)
  });
  if (blend > 0) txt('◑ THE OMEGA INSTITUTE · DEEP-SPACE POLARITY · LIVE.TRURETURING.ORG', 52, 32, {
    ...label, c: '#B5E9FA', a: clamp(2 * blend - 1)
  });
  const chapter = DATA.chapters.find(c => c.start === SC[S.id].start);
  const start = S.i === 7 ? 2.8 : 0;
  if (chapter && S.u < start + 2.5) txt(chapter.en, W - 52, 32, {
    ...label, size: 17, align: 'right', c: mix('#334155', '#D2E7F1', blend),
    a: envelope(S.u, start, start + 2.5)
  });
  // The camera provides its own exposure transitions. Protect both chrome bands
  // when the shared engine dips the painted portion of an alpha-backed shot.
  if (alphaScene(S.id)) frameBarHeight = H / 2;
}

function subtitles(t) {
  const S = sceneState(t, sceneIndex(t));
  if (alphaScene(S.id) && S.i === 9 && S.u >= 27) return;
  const cue = TL.lines.find(l => t >= l.start - 0.12 && t < l.end + 0.26);
  if (!cue) return;
  const blend = nightExposure(S);
  const opts = { align: 'center', base: 'middle', a: envelope(t, cue.start - 0.12, cue.end + 0.26, 0.12) };
  ctx.save();
  if (blend > 0 && blend < 1) {
    const alpha = Math.sin(Math.PI * blend);
    ctx.shadowColor = blend < 0.45 ? 'rgba(255,255,255,' + alpha + ')' : 'rgba(0,0,0,' + alpha + ')';
    ctx.shadowBlur = 4;
    ctx.shadowOffsetY = 1;
  }
  if (SUBS.zh) txt(cue.zh, W / 2, SUBS.en ? 974 : 999, {
    ...opts, size: 40, fam: F.zh, w: 700, c: mix('#0B1220', '#F1F5F9', blend)
  });
  if (SUBS.en) txt(cue.en, W / 2, SUBS.zh ? 1031 : 999, {
    ...opts, size: 29, fam: F.raj, w: 600, c: mix('#334155', '#BAE6FD', blend)
  });
  ctx.restore();
}

SCENES.s01_the_shift = S => frame(S,
  S.u < 22 ? undefined : S.u < 36 ? 'manifesto-deck.jpg' : 'companions.jpg');
SCENES.s02_through_the_glass = S => frame(S,
  S.u < 4.5 ? 'office-bay.jpg' : S.u < 7 ? 'phone-scan.jpg' : S.u < 12.5 ? 'rebuild.jpg' :
  S.u < 24.5 ? undefined : S.u < 28 ? 'seat-booking.jpg' : S.u < 32.5 ? 'portal.jpg' :
  S.u < 46.5 ? 'arena-spatial.jpg' : 'tide-arena.jpg');
SCENES.s03_nyxid_zero_secret = S => frame(S,
  S.u < 16 ? undefined : S.u < lineAt(S, 6).s ? 'nyxid-deck.jpg' :
  S.u < 41.5 ? 'nyxid-revoked-deck.jpg' : 'nyxid-revoked.jpg');
SCENES.s04_skills_and_workspaces = S => frame(S,
  S.u < 13 || S.u >= 37.5 ? 'studio-wall.jpg' : S.u >= 23 && S.u < 32.5 ? 'studio-live.jpg' : undefined);
SCENES.s05_judges_and_physical_world = S => frame(S,
  S.u < 7.5 ? 'companions.jpg' : S.u < 21.5 ? 'nyxbot-deck.jpg' : undefined);
SCENES.s06_ai_employees_live = S => frame(S,
  S.u < 14 ? undefined : S.u >= 22.5 && S.u < 26.5 ? 'ops-live.jpg' : 'operations-deck.jpg');
SCENES.s07_arena_and_donna = S => frame(S,
  S.u < 6.5 ? 'office.jpg' : S.u < 14.5 ? 'tide-arena.jpg' : S.u < 23.5 ? 'lobby-cosmos.jpg' :
  S.u < 39 ? undefined : 'starfield.jpg');
SCENES.s08_one_more_thing_omega = S => frame(S,
  S.u < 4.5 ? 'starfield.jpg' : S.u < 14.5 ? undefined : S.u < 27.5 ? 'station.jpg' :
  S.u < 36.5 ? 'observatory-live.jpg' : S.u < 39.5 ? 'omega-deck.jpg' : 'truth-galaxies.jpg');

const fredkinGid = 'D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result';
const kernelGid = 'D5/S3/ConceptDynamics/InformationEscape/CatalogKernel.jointKernel_antitone';
const noveltyGid = 'D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.lowersEscape_iff_not_mem_semanticClosureWithout';

function evidence(S, cue, label, kind, x = 64) {
  const l = lineAt(S, cue);
  return pill(x, 884, label, { a: envelope(S.u, l.s, l.e), kind, size: 18, h: 31 });
}

function frozen(S, cue, gid, x) {
  if (leanCite(gid)?.kind !== 'theorem') return 0;
  return evidence(S, cue, 'LEAN ✓  ' + gid.split('/').pop(), 'lean', x);
}

SCENES.s09_proof_on_blackboard = S => {
  const cut = (cue, delta = 0) => lineAt(S, cue).s + delta;
  const honors = [
    [cut(2), 'medal-refutation.jpg'], [cut(4, -6.1), 'medal-kernel.jpg'],
    [cut(4), 'medal-logic.jpg'], [cut(4, 2.7), 'medal-dag.jpg'],
    [cut(5), 'medal-endurance.jpg'], [cut(5, 4.5), 'atlas.jpg'],
    [cut(6), 'medal-fellowship.jpg'], [cut(8), 'books.jpg']
  ];
  frame(S, honors.findLast(([start]) => S.u >= start)?.[1]);
  frozen(S, 3, fredkinGid, 64);
  const width = frozen(S, 4, kernelGid, 64);
  frozen(S, 4, noveltyGid, 84 + width);
  evidence(S, 7, '127 decade-old problems · oldest 47 yrs');
  evidence(S, 8, 'OPEN · Unsolved frontier problems', 'open');
};

SCENES.s10_build_for_what_comes_next = S => {
  if (alphaScene(S.id) && S.u >= 27) {
    ctx.clearRect(0, 0, W, H);
    return;
  }
  frame(S, S.u < 14 ? 'truth-galaxies.jpg' : S.u < 23 ? 'return-flight.jpg' :
    S.u < 27 ? 'tide-arena.jpg' : undefined);
};

const renderCinemaFrame = window.renderAt;
window.renderAt = t => {
  const last = TL.lines.at(-1);
  const hold = last.end + 0.27;
  renderCinemaFrame(!alphaScene(last.scene) && t > hold ? hold : t);
};

FILM.poster = () => ctx.drawImage(ASSETS['cover-taiji.jpg'], 0, 0, W, H);
