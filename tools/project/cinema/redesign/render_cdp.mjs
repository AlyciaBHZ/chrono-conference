import { once } from 'node:events';
import { createReadStream } from 'node:fs';
import { mkdir, readFile, realpath, stat, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { basename, dirname, extname, isAbsolute, relative, resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs as parseOptions } from 'node:util';

const integer = (name, value, min, max = Number.MAX_SAFE_INTEGER) => {
  const number = Number(value);
  if (!/^\d+$/.test(String(value)) || !Number.isSafeInteger(number) || number < min || number > max) {
    throw new Error(`${name} must be an integer from ${min} to ${max}`);
  }
  return number;
};

export function parseArgs(argv) {
  const { values } = parseOptions({
    args: argv,
    options: {
      html: { type: 'string' },
      timeline: { type: 'string' },
      'settle-rafs': { type: 'string', default: '1' },
      gpu: { type: 'boolean', default: false },
      frames: { type: 'string' },
      'contact-sheet': { type: 'string' },
      'contact-cols': { type: 'string', default: '3' },
      video: { type: 'string' },
      format: { type: 'string', default: 'jpeg' },
      'jpeg-quality': { type: 'string', default: '96' },
      codec: { type: 'string', default: 'libx264' },
      crf: { type: 'string', default: '17' },
      preset: { type: 'string', default: 'medium' },
    },
  });
  const { html, timeline, gpu, video, format, codec, preset } = values;
  const contactSheet = values['contact-sheet'];
  const frames = values.frames?.split(',').map(frame => integer('frame index', frame.trim(), 0));
  if (!html || !timeline) throw new Error('--html and --timeline are required');
  if (video ? frames || contactSheet : !frames || !contactSheet) {
    throw new Error('Choose --video or --frames with --contact-sheet');
  }
  if (video && extname(video) !== '.mp4') throw new Error('--video requires an .mp4 path');
  if (contactSheet && !/\.(png|jpe?g)$/i.test(contactSheet)) {
    throw new Error('--contact-sheet requires a PNG or JPEG path');
  }
  if (!['jpeg', 'png'].includes(format)) throw new Error('--format must be jpeg or png');
  if (codec !== 'libx264') throw new Error('--codec must be libx264');
  return {
    html, timeline, gpu, video, contactSheet, frames, format, codec, preset,
    settleRafs: integer('--settle-rafs', values['settle-rafs'], 0),
    contactCols: integer('--contact-cols', values['contact-cols'], 1),
    jpegQuality: integer('--jpeg-quality', values['jpeg-quality'], 1, 100),
    crf: integer('--crf', values.crf, 0, 51),
  };
}

export function parseFps(value) {
  if (!/^\d+(?:\.\d+|\/\d+)?$/.test(String(value))) throw new Error('Invalid timeline fps');
  const [numerator, denominator = 1] = String(value).split('/').map(Number);
  const fps = numerator / denominator;
  if (!Number.isFinite(fps) || fps <= 0) throw new Error('Invalid timeline fps');
  return fps;
}

export function ffmpegArgs({ format, codec, crf, preset }, rate) {
  return [
    '-f', 'image2pipe', '-framerate', String(rate), '-c:v', format === 'jpeg' ? 'mjpeg' : 'png',
    '-i', 'pipe:0', '-an', '-c:v', codec, '-crf', String(crf), '-preset', preset,
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,' +
      'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
    '-r', String(rate), '-fps_mode', 'cfr',
    '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-movflags', '+faststart', '-video_track_timescale', '48000', '-movie_timescale', '48000',
  ];
}

const mime = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.otf': 'font/otf', '.ttf': 'font/ttf', '.woff2': 'font/woff2',
};

function contains(directory, file) {
  const path = relative(directory, file);
  return !isAbsolute(path) && path !== '..' && !path.startsWith('..' + sep);
}

async function serveScene(html) {
  const scene = await realpath(html);
  const sceneDir = dirname(scene);
  const assetsDir = resolve(sceneDir, '../assets');
  const mounts = new Map([['scene', sceneDir], ['assets', assetsDir]]);
  const server = createServer(async (request, response) => {
    try {
      const url = new URL(request.url, 'http://127.0.0.1');
      if (url.pathname === '/favicon.ico') {
        response.writeHead(204).end();
        return;
      }
      const [, mount, ...parts] = url.pathname.split('/');
      const directory = mounts.get(mount);
      if (!directory) throw new Error('Unknown mount');
      const file = await realpath(resolve(directory, ...parts.map(decodeURIComponent)));
      if (!contains(directory, file) || !(await stat(file)).isFile()) throw new Error('Not a scene file');
      response.setHeader('Content-Type', mime[extname(file).toLowerCase()] || 'application/octet-stream');
      createReadStream(file).on('error', error => response.destroy(error)).pipe(response);
    } catch {
      response.writeHead(404).end();
    }
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const url = `http://127.0.0.1:${server.address().port}/scene/${encodeURIComponent(basename(scene))}`;
  return { server, url };
}

async function contactSheet(browser, capture, options, width, height, fps) {
  const { frames, contactCols, contactSheet: file } = options;
  const columns = Math.min(contactCols, frames.length);
  const tileWidth = Math.min(480, width);
  const tileHeight = Math.max(1, Math.round(height * tileWidth / width));
  const labelHeight = 26;
  const page = await browser.newPage();
  await page.evaluate(({ width, height }) => {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    document.body.append(canvas);
    const context = canvas.getContext('2d');
    context.fillStyle = '#131820';
    context.fillRect(0, 0, width, height);
    context.font = '13px monospace';
  }, { width: columns * tileWidth, height: Math.ceil(frames.length / columns) * (tileHeight + labelHeight) });
  for (const [index, frame] of frames.entries()) {
    const data = await capture(frame, 'png');
    await page.evaluate(async ({ data, x, y, tileWidth, tileHeight, label }) => {
      const image = new Image();
      image.src = 'data:image/png;base64,' + data;
      await image.decode();
      const context = document.querySelector('canvas').getContext('2d');
      context.drawImage(image, x, y, tileWidth, tileHeight);
      context.fillStyle = '#ffffff';
      context.fillText(label, x + 6, y + tileHeight + 17, tileWidth - 12);
    }, {
      data,
      x: index % columns * tileWidth,
      y: Math.floor(index / columns) * (tileHeight + labelHeight),
      tileWidth, tileHeight, label: `Frame ${frame}  ${(frame / fps).toFixed(3)} s`,
    });
  }
  const type = /\.png$/i.test(file) ? 'image/png' : 'image/jpeg';
  const data = await page.evaluate(type => document.querySelector('canvas').toDataURL(type, 0.96), type);
  if (!data.startsWith(`data:${type};base64,`)) throw new Error('Contact sheet is too large to encode');
  await mkdir(dirname(resolve(file)), { recursive: true });
  await writeFile(file, Buffer.from(data.split(',')[1], 'base64'));
}

async function main(argv) {
  const options = parseArgs(argv);
  const timeline = JSON.parse(await readFile(options.timeline, 'utf8'));
  const width = integer('width', timeline.width, 1);
  const height = integer('height', timeline.height, 1);
  const frames = integer('total_frames', timeline.total_frames, 1);
  const fps = parseFps(timeline.fps);
  if (options.frames?.some(frame => frame >= frames)) throw new Error(`Frame index must be below ${frames}`);
  if (options.video && (width % 2 || height % 2)) throw new Error('H.264 yuv420p requires even dimensions');

  const { launch } = await import('../browser.mjs');
  const { encode } = await import('../encoder.mjs');
  process.env.CINEMA_GPU = options.gpu ? (process.env.CINEMA_GPU || 'auto') : 'swiftshader';
  const { server, url } = await serveScene(options.html);
  let browser;
  try {
    browser = await launch();
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('requestfailed', request => errors.push(`Could not load ${request.url()}`));
    page.on('response', response => {
      if (response.status() >= 400) errors.push(`HTTP ${response.status()} loading ${response.url()}`);
    });
    await page.goto(url, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready.then(() => undefined));
    const checkScene = () => {
      if (errors.length) throw new Error(errors.join('\n'));
    };
    checkScene();
    const cdp = await page.context().newCDPSession(page);
    const capture = async (index, format = options.format) => {
      await page.evaluate(async ({ index, fps, settleRafs }) => {
        if (typeof window.renderFrame !== 'function') throw new Error('Scene must expose window.renderFrame');
        await window.renderFrame(index / fps, index, fps);
        for (let i = 0; i < settleRafs; i++) await new Promise(resolve => requestAnimationFrame(resolve));
      }, { index, fps, settleRafs: options.settleRafs });
      checkScene();
      const { data } = await cdp.send('Page.captureScreenshot', {
        format,
        ...(format === 'jpeg' ? { quality: options.jpegQuality } : {}),
        fromSurface: true,
        captureBeyondViewport: true,
        clip: { x: 0, y: 0, width, height, scale: 1 },
      });
      return data;
    };
    if (options.video) {
      const file = resolve(options.video);
      await mkdir(dirname(file), { recursive: true });
      await encode(file, ffmpegArgs(options, timeline.fps), async write => {
        for (let index = 0; index < frames; index++) {
          await write(Buffer.from(await capture(index), 'base64'));
        }
      });
    } else {
      await contactSheet(browser, capture, options, width, height, fps);
    }
  } finally {
    try {
      await browser?.close();
    } finally {
      await new Promise((resolve, reject) => server.close(error => error ? reject(error) : resolve()));
    }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2)).catch(error => {
    console.error(error.message);
    process.exitCode = 1;
  });
}
