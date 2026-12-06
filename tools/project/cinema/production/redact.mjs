import { readFile } from 'node:fs/promises';

export async function blocklist() {
  const lists = JSON.parse(await readFile(new URL('../blocked-sha256.json', import.meta.url), 'utf8'));
  const builtin = [...lists.source,...lists.capture];
  const external = process.env.CINEMA_BLOCKLIST;
  const extra = external ? (await readFile(external, 'utf8')).split(/\s+/).filter(Boolean) : [];
  if ([...builtin, ...extra].some(value => !/^[0-9a-f]{64}$/.test(value))) {
    throw new Error('Capture blocklist must contain lowercase SHA-256 digests');
  }
  return [...new Set([...builtin, ...extra])];
}

export async function installRedaction(page, hide = '', canvas = false) {
  if (hide) await page.addStyleTag({content:hide + '{display:none!important}'});
  await page.evaluate(({digests, canvas}) => {
    const blocked = new Set(digests);
    const cache = new Map();
    const encoder = new TextEncoder();
    const normalize = word => word.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
    async function denied(word) {
      if (!cache.has(word)) {
        const hash = await crypto.subtle.digest('SHA-256', encoder.encode(word));
        cache.set(word, blocked.has(Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2, '0')).join('')));
      }
      return cache.get(word);
    }
    async function ranges(text) {
      const words = [...text.matchAll(/[\p{L}\p{N}]+/gu)];
      const hits = [];
      for (let index = 0; index < words.length; index++) {
        for (let size = Math.min(4,words.length-index); size >= 1; size--) {
          const last = words[index + size - 1];
          const end = last.index + last[0].length;
          const word = normalize(text.slice(words[index].index, end));
          const root = text.slice(words[index].index,end).includes(' ') ? '' : word.replace(/\d[\p{L}\p{N}]*$/u, '');
          if (await denied(word) || (root && root !== word && await denied(root))) {
            hits.push([words[index].index, end]);
            index += size - 1;
            break;
          }
        }
      }
      return hits;
    }
    const scrub = (text, hits) => hits.reverse().reduce((value, [a, b]) => value.slice(0, a) + '…' + value.slice(b), text);
    const pending = new Set();
    const canvasText = new Map();
    if (canvas) {
      for (const method of ['fillText', 'strokeText']) {
        const draw = CanvasRenderingContext2D.prototype[method];
        CanvasRenderingContext2D.prototype[method] = function (value, ...args) {
          const text = String(value);
          if (!canvasText.has(text)) pending.add(text);
          return draw.call(this, canvasText.get(text) ?? text, ...args);
        };
      }
    }
    window.cleanCanvasCapture = async () => {
      const texts = [...pending];
      pending.clear();
      let changed = false;
      for (const text of texts) {
        const filtered = scrub(text, await ranges(text));
        canvasText.set(text, filtered);
        changed ||= filtered !== text;
      }
      return changed;
    };
    const clean = async () => {
      const tree = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let node; (node = tree.nextNode());) {
        const parent = node.parentElement;
        if (!parent || parent.closest('script,style,noscript,[hidden]')) continue;
        const text = node.data;
        const hits = await ranges(text);
        if (!hits.length || node.data !== text) continue;
        const row = parent.closest('.scifi-log-line,.cell-notice,.fui-corner-telemetry');
        if (row) row.style.setProperty('display', 'none', 'important');
        else node.data = scrub(text, hits);
      }
    };
    window.cleanCapture = clean;
  }, {digests:await blocklist(), canvas});
  await page.evaluate(() => window.cleanCapture());
}

export const observatoryTelemetry = '.log-tag,.hive-cell .cell-notice,.fui-corner-telemetry';
