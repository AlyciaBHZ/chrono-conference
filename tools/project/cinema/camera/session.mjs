import { viewer, work, source } from './world.mjs';
import { join, basename } from 'node:path';
import { once } from 'node:events';
import { createReadStream } from 'node:fs';
import { mkdir, stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { run } from './capture.mjs';
import init from './init.mjs';
import look from './look.mjs';
import glass from './clear-glass.mjs';

await mkdir(work, {recursive:true});
const {page,browser} = await viewer();
const file = route => basename(new URL(route.request().url()).pathname);
const inputs = new Map();
const origin = new URL(page.url()).origin;
const mediaServer = createServer(async (request, response) => {
  const path = inputs.get(request.url);
  if (!path || request.method !== 'GET') {
    response.writeHead(404).end();
    return;
  }
  try {
    const {size} = await stat(path);
    response.writeHead(200, {
      'Content-Type':'video/mp4', 'Content-Length':size, 'Access-Control-Allow-Origin':origin,
    });
    const stream = createReadStream(path);
    stream.on('error', error => response.destroy(error));
    response.on('close', () => stream.destroy());
    stream.pipe(response);
  } catch (error) {
    response.writeHead(500).end();
    console.error(error);
  }
});
try {
  mediaServer.listen(0, '127.0.0.1');
  await once(mediaServer, 'listening');
  const mediaUrl = path => {
    const resource = '/'+encodeURIComponent(basename(path));
    inputs.set(resource, path);
    return 'http://127.0.0.1:'+mediaServer.address().port+resource;
  };
  await page.route('**/cinema-lib/*.js', route => route.fulfill({
    path:join(process.env.CINEMA_THREE,file(route)),contentType:'text/javascript',
  }));
  await page.route(/\/v9local\/[^/]+\.mjs(?:\?|$)/, route => route.fulfill({
    path:join(source,file(route)),contentType:'text/javascript',
  }));
  await page.route('**/v9-ground/*.jpg', route => route.fulfill({
    path:join(process.env.CINEMA_EARTH,file(route)),contentType:'image/jpeg',
  }));
  console.log(await init(page),await look(page),await glass(page));
  await run(page,new URLSearchParams(process.argv[2] || ''),mediaUrl);
} finally {
  try {
    await browser.close();
  } finally {
    if (mediaServer.listening) {
      const closed = new Promise(resolve => mediaServer.close(resolve));
      mediaServer.closeAllConnections();
      await closed;
    }
  }
}
