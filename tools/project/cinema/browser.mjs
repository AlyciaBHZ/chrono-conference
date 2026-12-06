import { chromium } from 'playwright-chromium';

export function browserOptions(backend = process.env.CINEMA_GPU || 'auto') {
  const angle = backend === 'auto' ? (process.platform === 'darwin' ? 'metal' : 'gpu') : backend;
  return {
    executablePath: process.env.CHROME_BIN || undefined,
    headless: true,
    args: [
      '--enable-gpu', '--ignore-gpu-blocklist', '--disable-background-timer-throttling',
      '--disable-renderer-backgrounding', '--autoplay-policy=no-user-gesture-required',
      ...(angle === 'gpu' ? [] : ['--use-angle=' + angle]),
      ...(angle === 'swiftshader' ? ['--enable-unsafe-swiftshader'] : []),
    ],
  };
}

export async function launch() {
  const start = async options => {
    const browser = await chromium.launch(options);
    try {
      const page = await browser.newPage();
      const webgl = await page.evaluate(() => Boolean(document.createElement('canvas').getContext('webgl2')));
      if (!webgl) throw new Error('Browser has no WebGL 2 context');
      await page.close();
      return browser;
    } catch (error) {
      await browser.close();
      throw error;
    }
  };
  try {
    return await start(browserOptions());
  } catch (error) {
    if (process.platform !== 'linux' || (process.env.CINEMA_GPU || 'auto') !== 'auto') throw error;
    console.warn('Default WebGL backend failed, trying SwiftShader:', error.message);
    return start(browserOptions('swiftshader'));
  }
}

if (process.argv.includes('--probe')) {
  const browser = await launch();
  console.log('Browser ' + browser.version() + ', WebGL 2 available');
  await browser.close();
}
