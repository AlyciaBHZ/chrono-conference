/* The Canvas player puts clean picture plates above its switchable captions.
   Local compositing clears the aperture for the subtitled widescreen module. */
FILM.hud = false;
FILM.cinemaSubtitles = true;
const aperture = { x: 0, y: 62, w: W, h: 818 };
for (const scene of TL.scenes) FILM.alphaScenes[scene.id] = true;

function frame(S, cuts) {
  const night = S.i < 5 ? 0 : S.i === 5 ? at(S, 10, 5) : 1;
  const surface = mix('#F4F1EE', '#071220', night);
  const ink = mix('#152636', '#D6EDF5', night);
  fillBox(0, 0, W, H, surface, 1);
  const cut = cuts.findLast(([cue]) => S.u >= lineAt(S, cue).s) || cuts[0];
  // The module's baked subtitle strip was removed from each 1920x696 plate.
  const picture = alphaScene(S.id) ? aperture : { x: 0, y: 109, w: W, h: 696 };
  plate(cut[1], picture, { zoomTo: 1, vignette: 0 });
  frameBarHeight = 0;
  const label = { fam: F.mono, w: 700, size: 19, base: 'middle', c: ink };
  txt('M' + String(S.i + 1).padStart(2, '0'), 52, 32, label);
  txt(sceneName(S.id), W - 52, 32, { ...label, align: 'right' });
  if (alphaScene(S.id)) frameBarHeight = H / 2;
}

// The module already carries both caption rows when used for local compositing.
const playerSubtitles = subtitles;
subtitles = (t, mode) => {
  if (!alphaScene(TL.scenes[sceneIndex(t)].id)) playerSubtitles(t, mode);
};

SCENES.m01_the_shift = S => frame(S, [
  [0, 'lobby.jpg'],
  [4, 'manifesto-deck.jpg'],
  [6, 'companions.jpg'],
  [8, 'office.jpg']
]);
SCENES.m02_through_the_glass = S => frame(S, [
  [0, 'office-bay.jpg'],
  [2, 'phone-scan.jpg'],
  [4, 'rebuild.jpg'],
  [6, 'portal.jpg'],
  [8, 'arena-spatial.jpg']
]);
SCENES.m03_nyxid = S => frame(S, [
  [0, 'nyxid-lobby.jpg'],
  [3, 'nyxid-surfaces.jpg'],
  [7, 'nyxid-memory.jpg'],
  [11, 'nyxid-mission.jpg'],
  [12, 'nyxid-revoked.jpg']
]);
SCENES.m04_heca_and_ornn = S => frame(S, [
  [0, 'studio-wall.jpg'],
  [2, 'heca-fleet.jpg'],
  [4, 'heca-canvas.jpg'],
  [8, 'heca-review.jpg'],
  [10, 'ornn-registry.jpg']
]);
SCENES.m05_physical_companions = S => frame(S, [
  [0, 'physical-companions.jpg'],
  [2, 'nyxbot-deck.jpg'],
  [4, 'waterfront.jpg']
]);
SCENES.m06_night_shift_to_orbit = S => frame(S, [
  [0, 'ops-lobby.jpg'],
  [2, 'ops-live.jpg'],
  [6, 'tide-arena.jpg'],
  [9, 'lobby-cosmos.jpg'],
  [10, 'ascent.jpg']
]);
SCENES.m07_orbital_observatory = S => frame(S, [
  [0, 'orbital-screen.jpg'],
  [3, 'station.jpg'],
  [6, 'observatory-live.jpg'],
  [7, 'truth-galaxies.jpg']
]);
SCENES.m08_four_original_honors = S => {
  frame(S, [
    [0, 'medal-refutation.jpg'],
    [3, 'medal-kernel.jpg'],
    [4, 'medal-logic.jpg'],
    [6, 'medal-endurance.jpg'],
    [8, 'medal-fellowship.jpg']
  ]);
  if (!alphaScene(S.id)) {
    const declarations = [
      [3, 'D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result'],
      [4, 'D5/S3/ConceptDynamics/InformationEscape/CatalogKernel.jointKernel_antitone'],
      [5, 'D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.lowersEscape_iff_not_mem_semanticClosureWithout']
    ];
    for (const [cue, gid] of declarations) {
      const line = lineAt(S, cue);
      if (S.u >= line.s && S.u < line.e && leanCite(gid)?.kind === 'theorem') {
        pill(52, 837, 'LEAN ✓  ' + gid.split('/').pop(), { kind: 'lean', size: 20 });
      }
    }
  }
};
SCENES.m09_living_monographs = S => frame(S, [
  [0, 'books.jpg'],
  [4, 'book-evidence.jpg'],
  [7, 'book-lab.jpg'],
  [10, 'book-editions.jpg']
]);
SCENES.m10_build_for_what_comes_next = S => frame(S, [
  [0, 'starfield.jpg'],
  [1, 'return-flight.jpg'],
  [3, 'marina-bay.jpg'],
  [4, 'taiji-united.jpg']
]);

FILM.poster = () => ctx.drawImage(ASSETS['cover-taiji.jpg'], 0, 0, W, H);
