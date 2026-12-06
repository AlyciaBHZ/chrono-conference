import { join } from 'node:path';
import { open, urls } from './web.mjs';
import { encode } from '../encoder.mjs';
import { installRedaction } from './redact.mjs';

const episodes = [
  ['m09_ui01_library_and_epistemic_colors', [
    [12,'',0,.87], [12,'quantum-geometry/#verification',0,.8], [8,'quantum-geometry/en/ch01-measurement.html#prop-qubit-bloch-core',-.05,.12],
  ]],
  ['m09_ui02_interactive_labs_and_films', [
    [13,'quantum-geometry/viz/qubit-geometry/',0,.08], [13,'omega-math/viz/omega-math-workbench/',0,.06], [12,'quantum-geometry/#films',0,.7],
  ]],
  ['m09_ui03_five_formats_and_template', [
    [16,'',.18,.97], [14,'omega-math/',0,.65],
  ]],
  ['p3_live_verification_ledger', [
    [12,'',0,.83],
    [12,'quantum-geometry/#verification',0,.31],
    [8,'quantum-geometry/en/ch01-measurement.html#prop-qubit-bloch-core',-.025,.12],
  ]],
];

async function load(page, route) {
  const address = new URL(route, urls.books).href;
  const response = await page.goto(address, {waitUntil:'domcontentloaded'});
  if (!response?.ok()) throw new Error('Library page returned HTTP ' + response?.status() + ' at ' + address);
  await page.evaluate(() => document.fonts.ready);
}

async function libraryStats(page) {
  await load(page, '');
  const stats = await page.evaluate(() => ({
    books:document.querySelectorAll('article.book').length,
    lean_verified:Number(document.querySelector('.status .pill.ok strong')?.textContent.replace(/[,\s]/g,'')),
    links:[...document.querySelectorAll('article.book .cover-link')].map(a => a.href),
    source_revision:document.querySelector('.status a[href*="/tree/"]')?.getAttribute('href')?.split('/').at(-1),
  }));
  if (!stats.books || !stats.lean_verified) throw new Error('Library totals are unavailable');
  const labLinks = new Set();
  let films = 0;
  for (const link of stats.links) {
    await load(page, link);
    const catalog = await page.evaluate(() => ({
      labs:[...document.querySelectorAll('#viz article.mcard a[href]')].map(a=>a.href),
      films:document.querySelectorAll('#films article.mcard').length,
    }));
    for (const address of catalog.labs) {
      const url = new URL(address);
      if (url.origin===new URL(urls.books).origin && /\/viz\/[^/]+\/?$/.test(url.pathname)) {
        labLinks.add(url.origin+url.pathname);
      }
    }
    films += catalog.films;
  }
  const queue = [...labLinks];
  const counts = await Promise.all(Array.from({length:5},async () => {
    let count = 0;
    for (let address; (address=queue.shift());) {
      const response = await page.request.get(address,{timeout:30000});
      if (!response.ok()) throw new Error('Lab page returned HTTP '+response.status()+' at '+address);
      const html = await response.text();
      count += new Set([...html.matchAll(/\bdata-preset="([^"]+)"/g)].map(match=>match[1])).size;
      await response.dispose();
    }
    return count;
  }));
  const labs = labLinks.size;
  const experiment_cards = counts.reduce((a,b)=>a+b,0);
  const {links, ...reported} = stats;
  return {...reported, labs, films, experiment_cards, source:urls.books, captured_at:new Date().toISOString()};
}

export async function shootBooks(output, jpegArgs) {
  const context = await open();
  try {
    const page = await context.newPage();
    const stats = await libraryStats(page);
    for (const [name, beats] of episodes) {
      await encode(join(output,name+'.mp4'), jpegArgs, async write => {
        for (const [seconds, route, from, to] of beats) {
          await load(page, route);
          if (route.includes('/viz/')) {
            await page.waitForFunction(() => typeof window.TRV?.kit?.ready === 'function');
            await page.evaluate(async () => {
              await window.TRV.kit.ready();
              window.TRV.kit.flush();
            });
          }
          const target = await page.evaluate(() => ({
            start:window.scrollY, page:document.documentElement.scrollHeight-innerHeight,
          }));
          await installRedaction(page);
          await page.evaluate(() => {
            const dot = document.createElement('div');
            dot.id = 'film-pointer';
            dot.style.cssText = 'position:fixed;left:0;top:0;width:12px;height:12px;border:2px solid white;border-radius:50%;background:#285d87;box-shadow:0 0 3px #142331;pointer-events:none;z-index:2147483645';
            document.body.append(dot);
          });
          for (let index=0; index < seconds*30; index++) {
            const t = index / (seconds*30-1), eased = t*t*(3-2*t);
            const x = 340 + 1060*eased, y = 620 - 200*eased;
            await page.mouse.move(x,y);
            await page.evaluate(({x,y,scroll}) => {
              window.scrollTo({top:scroll,behavior:'instant'});
              document.getElementById('film-pointer').style.transform = 'translate('+x+'px,'+y+'px)';
            }, {x,y,scroll:target.start + target.page*(from+(to-from)*eased)});
            await page.evaluate(() => window.cleanCapture());
            await write(await page.screenshot({type:'jpeg',quality:93,clip:{x:0,y:0,width:1920,height:1080}}));
          }
        }
      });
    }
    return stats;
  } finally {
    await context.browser().close();
  }
}
