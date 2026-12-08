import assert from 'node:assert/strict';
import {mkdir, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';
import {launch} from './browser.mjs';
import {redactUrl} from './camera/world.mjs';

const DEFAULT = 'http://127.0.0.1:8000/chrono-conference/cinema/';
const targetPattern = /\.\/media(?:-rc2|-v03)?\/[\w.-]+|https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/releases\/download\/[\w.-]+\/[\w.-]+/g;
const targets = [
  ['Teaser', '#trailer-player', '[aria-controls="trailer-player"]'],
  ['Feature', '#feature-player', '[aria-controls="feature-player"]'],
  ...Array.from({length: 10}, (_, i) => {
    const id = 'M'+String(i+1).padStart(2, '0');
    return [id, '#module-player', '#module-'+id+' .still'];
  }),
];

function safeMessage(value) {
  return redactUrl(value).replace(/(https?:\/\/[^\s"'?<>]+)\?[^\s"'<>]+/g, '$1?[redacted]');
}

export function releaseAsset(address) {
  const url = new URL(address);
  if (url.origin !== 'https://github.com') return null;
  const parts = /^\/([\w.-]+)\/([\w.-]+)\/releases\/download\/([\w.-]+)\/([\w.-]+)$/.exec(url.pathname);
  return parts ? {repo: parts[1]+'/'+parts[2], tag: parts[3], name: parts[4]} : null;
}

function githubDownloads(token) {
  const releases = new Map();
  return async (address, range) => {
    const asset = releaseAsset(address), key = asset.repo+'/'+asset.tag;
    const headers = {Authorization: 'Bearer '+token};
    if (!releases.has(key)) {
      releases.set(key, (async () => {
        const url = 'https://api.github.com/repos/'+asset.repo+'/releases/tags/'+asset.tag;
        const response = await fetch(url, {headers: {...headers, Accept: 'application/vnd.github+json'},
                                           redirect: 'error', signal: AbortSignal.timeout(30000)});
        if (!response.ok) {
          await response.body?.cancel();
          throw new Error(`Release ${key} returned HTTP ${response.status}`);
        }
        return (await response.json()).id;
      })());
    }
    const release = await releases.get(key);
    let id;
    // Release listings are paginated. Look up assets by exact name.
    const cache = 'assets:'+key;
    if (!releases.has(cache)) {
      releases.set(cache, (async () => {
        const entries = new Map();
        for (let page = 1; ; page++) {
          const url = `https://api.github.com/repos/${asset.repo}/releases/${release}/assets?per_page=100&page=${page}`;
          const response = await fetch(url, {headers: {...headers, Accept: 'application/vnd.github+json'},
                                             redirect: 'error', signal: AbortSignal.timeout(30000)});
          if (!response.ok) {
            await response.body?.cancel();
            throw new Error(`Asset list for ${key} returned HTTP ${response.status}`);
          }
          const rows = await response.json();
          for (const row of rows) entries.set(row.name, row.id);
          if (rows.length < 100) return entries;
        }
      })());
    }
    id = (await releases.get(cache)).get(asset.name);
    if (!id) throw new Error(`Missing release asset ${key}/${asset.name}`);
    return fetch(`https://api.github.com/repos/${asset.repo}/releases/assets/${id}`, {
      headers: {...headers, Accept: 'application/octet-stream', ...(range ? {Range: range} : {})},
      redirect: 'manual', signal: AbortSignal.timeout(30000),
    });
  };
}

async function checkAsset(address, local, download) {
  const range = 'bytes=0-1023';
  let head;
  if (local) {
    head = await fetch(address, {method: 'HEAD', signal: AbortSignal.timeout(30000)});
    assert.equal(head.status, 200, safeMessage(address));
  }
  let response = download ? await download(address, range) :
    await fetch(address, {headers: {Range: range}, signal: AbortSignal.timeout(30000)});
  try {
    if (response.status === 302 && download) {
      const signed = response.headers.get('location');
      assert.equal(new URL(signed).protocol, 'https:');
      await response.body?.cancel();
      response = await fetch(signed, {headers: {Range: range}, signal: AbortSignal.timeout(30000)});
    }
    assert.equal(response.status, 206, safeMessage(address));
    const contentRange = response.headers.get('content-range');
    assert.match(contentRange, /^bytes 0-\d+\/\d+$/, safeMessage(address));
    return {url: safeMessage(address), head: head?.status, range: response.status, contentRange};
  } finally {
    await response.body?.cancel();
  }
}

function monitor(page, events) {
  page.on('console', message => {
    if (message.type() === 'error') events.console.push(safeMessage(message.text()));
  });
  page.on('pageerror', error => events.page.push(safeMessage(error.message)));
  page.on('requestfailed', request => {
    if (request.failure()?.errorText !== 'net::ERR_ABORTED') {
      events.request.push([safeMessage(request.url()), request.failure()?.errorText]);
    }
  });
  page.on('response', response => {
    if (response.status() >= 400) events.http.push([response.status(), safeMessage(response.url())]);
  });
}

async function overflow(page) {
  return page.evaluate(() => Math.max(0, document.body.scrollWidth-innerWidth,
                                      document.documentElement.scrollWidth-innerWidth));
}

async function playback(context, cinema, events, allowed, [label, selector, button]) {
  const page = await context.newPage();
  try {
    monitor(page, events);
    assert.equal((await page.goto(cinema)).status(), 200);
    await page.locator(button).click();
    await page.waitForFunction(sel => {
      const video = document.querySelector(sel);
      return video.readyState === 4 && video.currentTime > .2 && video.webkitAudioDecodedByteCount > 0;
    }, selector, {timeout: 30000});
    const sample = await page.locator(selector).evaluate(async video => {
      const before = video.currentTime;
      const frame = await new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error('Playback frame timed out')), 6000);
        function next(_, metadata) {
          if (video.currentTime > before+.2) {
            clearTimeout(timer);
            resolve(metadata);
          } else video.requestVideoFrameCallback(next);
        }
        video.requestVideoFrameCallback(next);
      });
      return {
        width: video.videoWidth, height: video.videoHeight, advancedSeconds: video.currentTime-before,
        audioDecodedBytes: video.webkitAudioDecodedByteCount, presentedFrames: frame.presentedFrames,
        paused: video.paused, source: video.currentSrc,
      };
    });
    assert.deepEqual([sample.width, sample.height], [1920, 818], label);
    assert(sample.advancedSeconds > .2 && sample.audioDecodedBytes > 0 &&
           sample.presentedFrames > 1 && !sample.paused, label);
    assert(allowed.has(sample.source), label+' source is absent from the catalog');
    return {...sample, source: safeMessage(sample.source), horizontalOverflow: await overflow(page)};
  } finally {
    await page.close();
  }
}

async function viewport(browser, cinema, output, report, allowed, download, name, width, height) {
  const isMobile = name === 'mobile';
  const context = await browser.newContext({viewport: {width, height}, isMobile, hasTouch: isMobile,
                                            serviceWorkers: 'block'});
  const events = {console: [], page: [], request: [], http: []};
  const summary = report.viewports[name] = {width, height, events, playback: {}};
  try {
    if (download) {
      await context.route(url => allowed.has(url.href) && Boolean(releaseAsset(url)), async route => {
        try {
          const request = route.request();
          const response = await download(request.url(), request.headers().range);
          const location = response.headers.get('location');
          if (response.status === 302 && new URL(location).protocol === 'https:') {
            await response.body?.cancel();
            await route.fulfill({status: 302, headers: {location}});
          } else if (response.ok && !response.headers.get('content-type')?.includes('json')) {
            await route.fulfill({status: response.status, headers: Object.fromEntries(response.headers),
                                 body: Buffer.from(await response.arrayBuffer())});
          } else {
            await response.body?.cancel();
            throw new Error(`Private asset returned HTTP ${response.status}`);
          }
        } catch (error) {
          events.request.push(safeMessage(error.message));
          await route.abort();
        }
      });
    }
    const page = await context.newPage();
    monitor(page, events);
    assert.equal((await page.goto(cinema)).status(), 200);
    summary.art = await page.evaluate(async () => {
      const images = [...document.querySelectorAll('#module-grid img')];
      for (const image of images) image.loading = 'eager';
      const posters = [...document.querySelectorAll('#trailer-player,#feature-player')].map(video => {
        const image = new Image();
        image.src = video.poster;
        return image;
      });
      const dimensions = files => Promise.all(files.map(async image => {
        await image.decode();
        return [image.naturalWidth, image.naturalHeight];
      }));
      return {covers: await dimensions(posters), thumbnails: await dimensions(images)};
    });
    assert.deepEqual(summary.art.covers, [[1920, 818], [1920, 818]]);
    assert.deepEqual(summary.art.thumbnails, Array.from({length: 10}, () => [1280, 546]));
    summary.horizontalOverflow = await overflow(page);
    for (const id of ['giant-screen', 'baseline']) {
      await page.locator('#'+id+' summary').click();
      await page.waitForFunction(id => document.getElementById(id).querySelector('video').currentSrc, id);
    }
    summary.horizontalOverflow = Math.max(summary.horizontalOverflow, await overflow(page));
    if (!isMobile) {
      await page.screenshot({path: join(output, 'cinema-proof.jpg'), fullPage: true, type: 'jpeg', quality: 94});
    }
    for (const target of targets) {
      const result = await playback(context, cinema, events, allowed, target);
      summary.playback[target[0]] = result;
      summary.horizontalOverflow = Math.max(summary.horizontalOverflow, result.horizontalOverflow);
    }
    assert.equal(summary.horizontalOverflow, 0);
    for (const [kind, list] of Object.entries(events)) assert.deepEqual(list, [], name+' '+kind);
  } finally {
    await context.close();
  }
}

async function main() {
  const {values} = parseArgs({options: {
    url: {type: 'string', default: DEFAULT},
    'out-dir': {type: 'string', default: join(process.env.CINEMA_WORK || '.cache/cinema', 'qa/site')},
    'github-token-env': {type: 'string', default: 'GH_TOKEN'},
  }});
  const cinema = new URL(values.url).href, output = values['out-dir'];
  const token = process.env[values['github-token-env']];
  const download = token ? githubDownloads(token) : null;
  const report = {url: safeMessage(cinema), viewports: {}, files: []};
  await mkdir(output, {recursive: true});
  let browser;
  try {
    const response = await fetch(cinema, {signal: AbortSignal.timeout(30000)});
    assert.equal(response.status, 200);
    const page = await response.text();
    const files = [...new Set(page.match(targetPattern))];
    assert.equal(files.length, 36, 'Screening room asset count');
    const allowed = new Set(files.map(path => new URL(path, cinema).href));
    for (const path of files) {
      const local = path.startsWith('./');
      report.files.push(await checkAsset(new URL(path, cinema).href, local, local ? null : download));
    }
    browser = await launch();
    report.chromium = browser.version();
    await viewport(browser, cinema, output, report, allowed, download, 'desktop', 1440, 900);
    await viewport(browser, cinema, output, report, allowed, download, 'mobile', 390, 844);
    report.status = 'passed';
    console.log(`Verified ${files.length} assets and playback at both viewport sizes`);
  } catch (error) {
    report.status = 'failed';
    report.error = safeMessage(error.message);
    throw error;
  } finally {
    try {
      await writeFile(join(output, 'cinema-site-qa.json'), JSON.stringify(report, null, 2)+'\n');
    } finally {
      await browser?.close();
    }
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  try {
    await main();
  } catch (error) {
    console.error(safeMessage(error.message));
    process.exitCode = 1;
  }
}
