import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { rename, rm } from 'node:fs/promises';

// One input image per edit frame. Wait for the encoder even when capture fails.
export async function encode(file, args, capture) {
  const temporary = file.replace(/\.mp4$/, '.partial.mp4');
  const child = spawn('ffmpeg', ['-nostdin', '-hide_banner', '-loglevel', 'error', '-y', ...args, temporary],
    {stdio:['pipe','ignore','inherit']});
  const finished = once(child, 'close');
  finished.catch(() => {});
  child.stdin.on('error', () => {});
  try {
    await capture(bytes => new Promise((resolve,reject) => {
      child.stdin.write(bytes,error => error ? reject(error) : resolve());
    }));
    child.stdin.end();
    const [code, signal] = await finished;
    if (code !== 0) throw new Error('Encoder failed: ' + (signal || code));
    await rename(temporary, file);
  } finally {
    if (child.exitCode === null && child.signalCode === null) child.kill();
    await finished.catch(() => {});
    await rm(temporary, {force:true});
  }
}
