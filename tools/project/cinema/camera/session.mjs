import { viewer, work, source } from './world.mjs';
import { join, basename } from 'node:path';
import { mkdir } from 'node:fs/promises';
import { run } from './capture.mjs';
import init from './init.mjs';
import look from './look.mjs';
import glass from './clear-glass.mjs';

await mkdir(work, {recursive:true});
const {page,browser} = await viewer();
const file = route => basename(new URL(route.request().url()).pathname);
try {
  await page.route('**/cinema-lib/*.js', route => route.fulfill({
    path:join(process.env.CINEMA_THREE,file(route)),contentType:'text/javascript',
  }));
  await page.route(/\/v9local\/[^/]+\.mjs(?:\?|$)/, route => route.fulfill({
    path:join(source,file(route)),contentType:'text/javascript',
  }));
  await page.route('**/v9-ground/*.jpg', route => route.fulfill({
    path:join(process.env.CINEMA_EARTH,file(route)),contentType:'image/jpeg',
  }));
  await page.route('**/cinema-media/*.mp4', route => {
    const name = file(route);
    const folder = name.startsWith('o1_') ? 'live-ui' : /^m0[34]_/.test(name)
      ? 'deep-assets/'+name.slice(0,3) : 'decks';
    return route.fulfill({path:join(work,'..',folder,name),contentType:'video/mp4'});
  });
  console.log(await init(page),await look(page),await glass(page));
  await run(page,new URLSearchParams(process.argv[2] || ''));
} finally {
  await browser.close();
}
