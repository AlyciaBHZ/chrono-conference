import assert from 'node:assert/strict';
import test from 'node:test';
import { browserOptions, candidateBackends, isSoftwareRenderer } from './browser.mjs';

test('automatic backend candidates prefer platform hardware', () => {
  assert.deepEqual(candidateBackends('auto', 'darwin'), ['metal']);
  assert.deepEqual(candidateBackends('auto', 'linux'), ['gpu', 'vulkan', 'gl-egl', 'swiftshader']);
  assert.deepEqual(candidateBackends('auto', 'win32'), ['gpu']);
});

test('explicit backends bypass automatic fallback', () => {
  for (const backend of ['metal', 'gpu', 'vulkan', 'gl-egl', 'swiftshader']) {
    assert.deepEqual(candidateBackends(backend, 'linux'), [backend]);
  }
  assert.deepEqual(candidateBackends('egl', 'linux'), ['gl-egl']);
});

test('macOS defaults to Metal and honors CHROME_BIN', () => {
  const options = browserOptions('auto', 'darwin', { CHROME_BIN: 'custom-browser' });
  assert.equal(options.executablePath, 'custom-browser');
  assert.equal(options.headless, true);
  assert.ok(options.args.includes('--use-angle=metal'));
});

test('Linux backends select their own graphics flags', () => {
  const cases = [
    ['auto', []],
    ['gpu', []],
    ['vulkan', ['--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan']],
    ['gl-egl', ['--use-gl=angle', '--use-angle=gl-egl']],
    ['egl', ['--use-gl=angle', '--use-angle=gl-egl']],
    ['swiftshader', ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']],
  ];
  for (const [backend, flags] of cases) {
    const options = browserOptions(backend, 'linux', {});
    assert.equal(options.channel, 'chromium');
    assert.ok(options.args.includes('--enable-gpu'));
    assert.deepEqual(options.args.slice(browserOptions('gpu', 'linux', {}).args.length), flags);
  }
});

test('environment overrides apply when no backend is supplied', () => {
  const env = { CINEMA_GPU: 'vulkan', CHROME_BIN: 'custom-browser' };
  const options = browserOptions(undefined, 'linux', env);
  assert.equal(options.executablePath, 'custom-browser');
  assert.equal(options.channel, undefined);
  assert.ok(options.args.includes('--use-angle=vulkan'));
  assert.equal(browserOptions('gpu', 'linux', env).args.includes('--use-angle=vulkan'), false);
});

test('WebGL renderer classification is case insensitive', () => {
  for (const renderer of ['ANGLE (SwiftShader Device)', 'llvmpipe (LLVM)', 'SOFTPIPE', 'Software Rasterizer']) {
    assert.equal(isSoftwareRenderer(renderer), true, renderer);
  }
  for (const renderer of ['ANGLE Metal Renderer', 'ANGLE Vulkan Graphics', 'OpenGL GPU']) {
    assert.equal(isSoftwareRenderer(renderer), false, renderer);
  }
});
