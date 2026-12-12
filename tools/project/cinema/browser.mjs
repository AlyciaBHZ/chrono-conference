import { pathToFileURL } from 'node:url';

const backendArgs = {
  metal: ['--use-angle=metal'],
  gpu: [],
  vulkan: ['--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan'],
  'gl-egl': ['--use-gl=angle', '--use-angle=gl-egl'],
  swiftshader: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
};

export function candidateBackends(backend, platform) {
  if (backend !== 'auto') return [backend === 'egl' ? 'gl-egl' : backend];
  if (platform === 'darwin') return ['metal'];
  if (platform === 'linux') return ['gpu', 'vulkan', 'gl-egl', 'swiftshader'];
  return ['gpu'];
}

export function browserOptions(backend, platform = process.platform, env = process.env) {
  const [angle] = candidateBackends(backend ?? (env.CINEMA_GPU || 'auto'), platform);
  if (!Object.hasOwn(backendArgs, angle)) throw new Error(`Unknown GPU backend: ${angle}`);
  const executablePath = env.CHROME_BIN || undefined;
  return {
    executablePath,
    // Use the full browser's headless mode on Linux for the hardware probes.
    ...(platform === 'linux' && !executablePath ? { channel: 'chromium' } : {}),
    headless: true,
    args: [
      '--enable-gpu', '--ignore-gpu-blocklist', '--disable-background-timer-throttling',
      '--disable-renderer-backgrounding', '--autoplay-policy=no-user-gesture-required',
      ...backendArgs[angle],
    ],
  };
}

export function isSoftwareRenderer(renderer) {
  return /swiftshader|llvmpipe|softpipe|software/i.test(renderer);
}

export async function launch() {
  const backend = process.env.CINEMA_GPU || 'auto';
  const candidates = candidateBackends(backend, process.platform);
  const options = candidates.map(candidate => browserOptions(candidate));
  const { chromium } = await import('playwright-chromium');

  const start = async launchOptions => {
    const browser = await chromium.launch(launchOptions);
    try {
      const page = await browser.newPage();
      const renderer = await page.evaluate(() => {
        const gl = document.createElement('canvas').getContext('webgl2');
        if (!gl) return null;
        const debug = gl.getExtension('WEBGL_debug_renderer_info');
        return (debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL)) || gl.getParameter(gl.RENDERER);
      });
      if (!renderer) throw new Error('Browser has no WebGL 2 renderer');
      await page.close();
      browser.cinemaRenderer = renderer;
      return browser;
    } catch (error) {
      await browser.close();
      throw error;
    }
  };

  if (options.length === 1) return start(options[0]);

  const failures = [];
  let fallback;
  for (const [index, candidate] of candidates.entries()) {
    let browser;
    try {
      browser = await start(options[index]);
    } catch (error) {
      failures.push(`${candidate}: ${error.message}`);
      continue;
    }
    if (candidate === 'swiftshader' || !isSoftwareRenderer(browser.cinemaRenderer)) {
      await fallback?.close();
      return browser;
    }
    if (fallback) await browser.close();
    else fallback = browser;
  }
  if (fallback) return fallback;
  throw new Error(`WebGL 2 initialization failed:\n${failures.join('\n')}`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href && process.argv.includes('--probe')) {
  const browser = await launch();
  console.log(`Browser ${browser.version()}, WebGL 2 available (${browser.cinemaRenderer})`);
  await browser.close();
}
