import { redactViewerLog, viewer, work, source } from './world.mjs';
import { join, basename } from 'node:path';
import { mkdir, open } from 'node:fs/promises';
import { run } from './capture.mjs';
import init from './init.mjs';
import look from './look.mjs';
import glass from './clear-glass.mjs';

async function servePlate(route, path) {
  const range = /^bytes=(\d+)-(\d+)$/.exec(route.request().headers().range);
  if (!path || !range || route.request().method() !== 'GET') {
    await route.fulfill({status: 404});
    return;
  }
  const file = await open(path);
  try {
    const {size} = await file.stat();
    const start = Number(range[1]), end = Math.min(Number(range[2]), size-1);
    if (start > end || end-start >= 4*1024*1024) {
      await route.fulfill({status: 416});
      return;
    }
    const body = Buffer.alloc(end-start+1);
    const {bytesRead} = await file.read(body, 0, body.length, start);
    if (bytesRead !== body.length) throw Error('Incomplete capture plate');
    await route.fulfill({status: 206, body, contentType: 'video/mp4', headers: {
      'Content-Range': `bytes ${start}-${end}/${size}`,
    }});
  } finally {
    await file.close();
  }
}

async function record() {
  await mkdir(work, {recursive: true});
  const {page, browser} = await viewer();
  try {
    const file = route => basename(new URL(route.request().url()).pathname);
    const origin = new URL(page.url()).origin;
    const inputs = new Map();
    // Serve only registered capture plates, in bounded reads on the viewer origin.
    await page.route(origin + '/cinema-take/*', route => servePlate(route, inputs.get(route.request().url())));
    const mediaUrl = path => {
      const url = origin + '/cinema-take/' + encodeURIComponent(basename(path));
      inputs.set(url, path);
      return url;
    };
    await page.route('**/cinema-lib/*.js', route => route.fulfill({
      path: join(process.env.CINEMA_THREE, file(route)), contentType: 'text/javascript',
    }));
    await page.route(/\/v9local\/[^/]+\.mjs(?:\?|$)/, route => route.fulfill({
      path: join(source, file(route)), contentType: 'text/javascript',
    }));
    await page.route('**/v9-ground/*.jpg', route => route.fulfill({
      path: join(process.env.CINEMA_EARTH, file(route)), contentType: 'image/jpeg',
    }));
    const setup = await init(page), lighting = await look(page), glazing = await glass(page);
    console.log(redactViewerLog(JSON.stringify([setup, lighting, glazing])));
    await run(page, new URLSearchParams(process.argv[2] || ''), mediaUrl, lighting);
  } finally {
    await browser.close();
  }
}

try {
  await record();
} catch (error) {
  console.error(redactViewerLog(error.stack || error.message || error));
  process.exitCode = 1;
}
