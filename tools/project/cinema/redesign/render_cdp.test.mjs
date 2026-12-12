import assert from 'node:assert/strict';
import test from 'node:test';
import { ffmpegArgs, parseArgs, parseFps } from './render_cdp.mjs';
import { capsuleLightSweep, clamp, ease, invLerp, spring, SPRING_PRESETS } from './motion-kit.mjs';

const input = ['--html', 'scene.html', '--timeline', 'timeline.json'];

test('defaults to JPEG capture and software rendering', () => {
  const args = parseArgs([...input, '--video', 'out.mp4']);
  assert.deepEqual(args, {
    html: 'scene.html', timeline: 'timeline.json', video: 'out.mp4', gpu: false,
    contactSheet: undefined, frames: undefined, format: 'jpeg', codec: 'libx264',
    preset: 'medium', settleRafs: 1, contactCols: 3, jpegQuality: 96, crf: 17,
  });
});

test('preserves exact preview order and applies render and grid settings', () => {
  const args = parseArgs([...input, '--frames', '4, 0, 2', '--contact-sheet', 'sheet.jpg',
    '--settle-rafs', '0', '--contact-cols', '2', '--gpu']);
  assert.deepEqual(args.frames, [4, 0, 2]);
  assert.equal(args.settleRafs, 0);
  assert.equal(args.contactCols, 2);
  assert.equal(args.gpu, true);
});

test('rejects missing arguments, mixed modes, invalid paths and capture settings', () => {
  assert.throws(() => parseArgs([]), /--html and --timeline/);
  for (const args of [[], ['--frames', '0'], ['--contact-sheet', 'sheet.png'],
    ['--video', 'out.mp4', '--frames', '0', '--contact-sheet', 'sheet.png']]) {
    assert.throws(() => parseArgs([...input, ...args]), /Choose --video or/);
  }
  assert.throws(() => parseArgs([...input, '--video', 'out.webm']), /mp4 path/);
  assert.throws(() => parseArgs([...input, '--frames', '1,-2', '--contact-sheet', 'sheet.png']), /frame index/);
  assert.throws(() => parseArgs([...input, '--frames', '1,', '--contact-sheet', 'sheet.png']), /frame index/);
  for (const [key, value] of [
    ['--settle-rafs', '-1'], ['--jpeg-quality', '101'], ['--contact-cols', '0'], ['--crf', '52'],
    ['--format', 'gif'], ['--codec', 'aac'],
  ]) {
    assert.throws(() => parseArgs([...input, '--video', 'out.mp4', key, value]), new RegExp(key));
  }
});

test('accepts numeric and rational rates and rejects invalid frame clocks', () => {
  for (const fps of [30, '30', '30/1']) assert.equal(parseFps(fps), 30);
  assert.equal(parseFps('30000/1001'), 30000 / 1001);
  for (const value of [undefined, 0, -30, '30/0', '30/1/1', 'abc', Infinity]) {
    assert.throws(() => parseFps(value), /Invalid timeline fps/);
  }
});

test('passes the input format and CFR BT.709 and faststart settings to the encoder', () => {
  const options = parseArgs([...input, '--video', 'out.mp4', '--format', 'png', '--crf', '22', '--preset', 'fast']);
  assert.deepEqual(ffmpegArgs(options, '30/1'), [
    '-f', 'image2pipe', '-framerate', '30/1', '-c:v', 'png', '-i', 'pipe:0',
    '-an', '-c:v', 'libx264', '-crf', '22', '-preset', 'fast',
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,' +
      'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
    '-r', '30/1', '-fps_mode', 'cfr', '-color_range', 'tv', '-colorspace', 'bt709',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart',
    '-video_track_timescale', '48000', '-movie_timescale', '48000',
  ]);
  assert.ok(ffmpegArgs({ ...options, format: 'jpeg' }, 30).includes('mjpeg'));
});

test('motion helpers settle and keep keyframe bounds', () => {
  assert.equal(clamp(2), 1);
  assert.equal(invLerp(4, 8, 7), 0.75);
  assert.equal(ease.inOutCubic(0.5), 0.5);
  for (const preset of Object.values(SPRING_PRESETS)) {
    assert.equal(spring(-1, preset), 0);
    assert.ok(Math.abs(1 - spring(4, preset)) < 1e-8);
  }
  assert.deepEqual(capsuleLightSweep(50, 10, 0.5, 0.25), { dashArray: '30 90', dashOffset: -60 });
});
