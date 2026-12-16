// Deterministic capture of film.html.
//   node capture.js stills OUTDIR t1 t2 ...        -> PNG per time
//   node capture.js video OUT.mp4 F0 F1            -> frames [F0, F1) piped to x264
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const [mode, out, ...rest] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--font-render-hinting=none'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => { console.error('PAGEERROR', e.message); process.exitCode = 3; });
  await p.goto('file://' + path.resolve(__dirname, '..', 'film.html'));
  await p.evaluate(() => window.READY);
  await p.evaluate(async () => {
    for (const f of ['600 40px "Inter Variable"', '600 40px "Inter Tight Variable"', '500 20px JBM', '700 20px JBM', '400 20px JBM', '500 20px "Noto Sans CJK SC"'])
      await document.fonts.load(f, 'Aa中文⊢∀¬∧⟨⟩✓✕◆▲•');
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  });
  const clip = { x: 0, y: 0, width: 1920, height: 1080 };
  const FPS = await p.evaluate(() => window.FILM.FPS);
  if (mode === 'stills') {
    for (const t of rest.map(Number)) {
      await p.evaluate(t => renderAt(t), t);
      await p.screenshot({ path: path.join(out, 't' + t.toFixed(2).padStart(6, '0') + '.png'), clip });
    }
  } else {
    const [f0, f1] = rest.map(Number);
    const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = f0; f < f1; f++) {
      await p.evaluate(t => renderAt(t), f / FPS);
      const buf = await p.screenshot({ type: 'png', clip });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 60 === 0) console.log('frame', f);
    }
    ff.stdin.end();
    const code = await new Promise(r => ff.on('close', r));
    if (code !== 0) { console.error('ffmpeg exit', code); process.exitCode = 1; }
  }
  await b.close();
})();
