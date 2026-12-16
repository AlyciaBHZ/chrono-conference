// The end card: the site's Klein observatory over the gold dial, the wordmark and the call to action.
import { THREE, grade, lerp, ss, eo, eio } from './core.js';

export function ending(B) {
  const g = new THREE.Group();
  const glc = document.getElementById('gl');
  const R = window.L4H.createGlObservatory(glc, () => {});
  const $ = id => document.getElementById(id);
  return {
    g, t0: B.end - .05, t1: B.dur + 1,
    update(t) {
      const lt = t - B.end;
      glc.style.opacity = (ss(.2, 1.2, lt) * (1 - ss(B.dur - B.end - .9, B.dur - B.end - .05, lt))).toFixed(3);
      glc.style.transform = 'translate(' + (window.GLX ?? -200) + 'px, -190px) scale(.7)';
      R.renderFrame({ time: 30 + lt, yaw: lerp(.35, -.12, eio(lt / 7)), pitch: 0, specimen: 'klein', opacity: 1, scale: 1, floorPulse: lt > .4 ? Math.exp(-(lt - .4) / .6) : 0 });
      const tl = B.tag - B.end;
      $('end').style.opacity = (1 - ss(B.dur - B.end - .9, B.dur - B.end - .05, lt)).toFixed(3);
      const st = (id, a, y) => { $(id).style.opacity = a.toFixed(3); $(id).style.transform = `translateY(${y.toFixed(1)}px)`; };
      st('end', 1 - ss(B.dur - B.end - .9, B.dur - B.end - .05, lt), 0);
      document.querySelector('#end .wm').style.opacity = ss(B.l15 - B.end - .15, B.l15 - B.end + .35, lt).toFixed(3);
      st('etag', eo((lt - tl + .1) / .6), (1 - eo((lt - tl + .1) / .6)) * 24);
      st('eurl', eo((lt - tl - 1.4) / .45), 0); st('eo', ss(tl + 2, tl + 2.6, lt), 0);
      // the whole picture closes to black with the card
      if (t > B.dur - 1) { grade.uniforms.uFadeColor.value.setRGB(0, 0, 0); grade.uniforms.uFade.value = ss(B.dur - 1, B.dur - .05, t); }
    },
  };
}
