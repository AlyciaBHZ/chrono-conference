import { THREE, scene, camera, composer, bloom, bokeh, grade, renderer, ss, clamp, W, H } from './core.js';
import { letter8, tower8 } from './s_legacy8.js';
import { temple } from './s_temple.js';
import { agents8 } from './s_agents8.js';
import { kernel8 } from './s_kernel8.js';
import { ending } from './s_end.js';
import { frozen8, galaxy8 } from './s_graph8.js';

const TL = window.TL, FPS = 30, DUR = TL.duration;
const ln = i => TL.lines[i].start, le = i => TL.lines[i].end;
const SC = Object.fromEntries(TL.scenes.map(s => [s.id, [s.start, s.end]]));
// beats: line starts plus phrase onsets measured from the narration's own pauses
const B = {
  l0: ln(0), math: ln(0) + 1.93, l1: ln(1), gold: ln(1) + 1.63, l2: ln(2), noone: ln(2) + 1.42,
  now: SC.now[0], today: ln(3), mind: ln(3) + .66, l4: ln(4), path: ln(4) + 2.45, sleep: ln(4) + 4.03, judge: ln(5), judgeE: le(5),
  kern: SC.kernel[0], word: ln(6), step: ln(7), nothing: ln(7) + 1.21, care: ln(8), prof: ln(8) + 1.6, stud: ln(8) + 2.45, agent: ln(8) + 3.16, right: ln(8) + 4.31, rightE: le(8),
  graph: SC.graph[0], l9: ln(9), prec: ln(9) + 1.39, frozen: ln(9) + 4.32, six: ln(10), gb: ln(10) + 1.95, quant: ln(10) + 2.8, together: ln(11), know: ln(11) + 1.73, yet: ln(11) + 3.47,
  call: SC.call[0], dark: ln(12), first: ln(13), light: ln(13) + 2.4, forever: ln(13) + 4.15, bring: ln(14), claim: ln(14) + 1.1, hist: ln(14) + 2.11, histE: le(14),
  end: SC.end[0], l15: ln(15), tag: ln(15) + 1.22, dur: DUR,
};
window.B = B; window.SCENE = scene; window.COMPOSER = composer;
const $ = id => document.getElementById(id);
const labs = $('labs');
export function label(cls, html) { const d = document.createElement('div'); d.className = 'lab ' + cls; d.innerHTML = html; labs.appendChild(d); return d; }

let shots = [];
async function init() {
  for (const f of ['600 40px "Inter Variable"', '500 40px "Inter Tight Variable"', '200 40px "Inter Tight Variable"', '500 20px JBM', '700 20px JBM', '400 20px JBM', '500 20px "Noto Sans CJK SC"', '400 20px "DejaVu Serif"', 'italic 400 20px "DejaVu Serif"'])
    await document.fonts.load(f, 'Aa中文⊢∀¬∧⟨⟩✓✕ℕπ∑');
  await document.fonts.ready;
  const pageImg = await new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = 'tex/page.jpg'; });
  shots = [...temple(B), letter8(B, pageImg), tower8(B), ...agents8(B), ...kernel8(B, label), ...frozen8(B), ...galaxy8(B, label), ending(B)];
  for (const s of shots) { s.g.visible = false; scene.add(s.g); }
}

function subtitles(t) {
  let cur = null; for (const l of TL.lines) if (l.i < 15 && t >= l.start - .08 && t < l.end + .3) cur = l;
  if (cur) { $('sen').textContent = cur.en; $('szh').textContent = cur.zh; const a = ss(cur.start - .08, cur.start + .1, t) * (1 - ss(cur.end + .15, cur.end + .3, t)); $('sub').style.opacity = a.toFixed(3); }
  else $('sub').style.opacity = 0;
  $('subbg').style.opacity = t < B.end ? 1 : 0;
}

async function renderAt(t) {
  bloom.strength = .9; bloom.radius = .55; bloom.threshold = .8;
  renderer.toneMappingExposure = 1; bokeh.enabled = false;
  grade.uniforms.uFade.value = 0; grade.uniforms.uFadeColor.value.setRGB(0, 0, 0); grade.uniforms.uVig.value = .66; grade.uniforms.uCA.value = .0018; grade.uniforms.uLift.value.setRGB(0, 0, 0);
  scene.environment = null; scene.fog = null; scene.background.setRGB(0, 0, 0); camera.up.set(0, 1, 0); camera.fov = 40; camera.near = .05; camera.far = 30000;
  for (const d of labs.children) d.style.opacity = 0;
  $('end').style.opacity = 0; $('gl').style.opacity = 0;
  for (const s of shots) {
    const on = t >= s.t0 && t < s.t1;
    s.g.visible = on;
    if (on) s.update(t);
  }
  // v7 restraint: every shot keeps its own relative balance, but glow is halved,
  // bloom only catches true highlights, and no transition ever goes to white.
  const R = window.RESTRAINT || { k: .5, thr: .4, exp: .9 };
  bloom.strength *= R.k; bloom.threshold = Math.max(bloom.threshold + R.thr, .95);
  renderer.toneMappingExposure *= R.exp;
  const fc = grade.uniforms.uFadeColor.value;
  if (fc.r + fc.g + fc.b > 1.5) fc.setRGB(.004, .006, .012);
  grade.uniforms.uTime.value = Math.round(t * FPS);
  camera.updateProjectionMatrix();
  composer.render();
  subtitles(t);
}
window.READY = init().then(() => { window.renderAt = renderAt; });
window.FILM = { FPS, DUR, B };
