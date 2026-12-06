import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { open, urls } from './web.mjs';
import { encode } from '../encoder.mjs';
import { installRedaction, observatoryTelemetry } from './redact.mjs';

const shots = [
  ['o1_stations_radar_cabin_galaxies', 1140, 1],
  ['o2_galaxy_matrix_zoom', 540, 2],
  ['o4_coda_galaxies', 840, 4],
  ['c08_station_relays', 480, 1],
];

export async function shootObservatory(output, jpegArgs) {
  const context = await open();
  try {
    const page = await context.newPage();
    const app = 'window.sceneAccess={holoCam,holoWorld,truthNebula,genesisScrub,drawHolo3DFrame,galaxyWorldFrame,handoffSummary,departments,skipIntroCinema,stopCinemaDirector};';
    await page.route('**/assets/app.mjs*', async route => {
      const response = await route.fetch();
      await route.fulfill({response, body:(await response.text())+'\n'+app});
    });
    const response = await page.goto(urls.obs, {waitUntil:'domcontentloaded'});
    if (!response?.ok()) throw new Error('Observatory returned HTTP ' + response?.status());
    await page.locator('#hud-zen-toggle[aria-pressed=false]').click();
    await installRedaction(page, observatoryTelemetry + ',.hive-cells,.hive-cell');
    await page.addStyleTag({content:'#hive-board,#holo-gl,#holo-3d{width:1920px!important;height:1080px!important}'});
    await page.waitForFunction(() => window.sceneAccess?.holoCam.gl && sceneAccess.truthNebula.loaded
      && sceneAccess.departments().length > 0 && sceneAccess.handoffSummary().length > 0, null, {timeout:60000});
    const stats = await page.evaluate(() => {
      const s = sceneAccess;
      s.skipIntroCinema();
      s.stopCinemaDirector();
      cancelAnimationFrame(s.holoCam.raf);
      s.holoCam.raf = -1;
      return {truth_nodes:s.truthNebula.counts.truth_nodes, galaxies:s.truthNebula.clusters.length,
              departments:s.departments().length,
              station_relays:s.handoffSummary().reduce((count, pair) => count + pair.count, 0)};
    });
    if (!Number.isFinite(stats.truth_nodes)) throw new Error('Live truth node count is unavailable');
    await page.evaluate(await readFile(new URL('./observatory-director.js', import.meta.url), 'utf8'));
    for (const [name, count, id] of shots) {
      await page.evaluate(id => filmDirector.start(id,'holo'),id);
      await encode(join(output,name+'.mp4'), jpegArgs, async write => {
        for (let frame = 0; frame < count; frame++) {
          const data = await page.evaluate(async ({id,frame}) => {
            const time = frame / 30;
            if (id===2 && frame>318 && frame<390) {
              const u = (frame-318)/(390-318);
              return filmDirector.dissolve(time,u*u*(3-2*u));
            }
            if (id===2 && frame===390) filmDirector.start(2,'matrix');
            return filmDirector.frame(time);
          }, {id,frame});
          await write(Buffer.from(data, 'base64'));
        }
      });
    }
    return {...stats, source:urls.obs, captured_at:new Date().toISOString()};
  } finally {
    await context.browser().close();
  }
}
