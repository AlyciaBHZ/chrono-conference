import assert from 'node:assert/strict';
import test from 'node:test';
import {redactUrl, viewerUrl} from './world.mjs';
import {snapshot} from './dressing.mjs';

const fragment = '#'+new URLSearchParams({share: '<SHARE_TOKEN>', other: 'value'});
const online = new URL('https://example.org/s/street-corner?mode=preview'+fragment);

test('places viewer options before the intact authorization fragment', () => {
  const url = new URL(viewerUrl(online, 'night'));
  assert.equal(url.hash, fragment);
  assert.deepEqual(Object.fromEntries(url.searchParams), {mode: 'preview', view: 'extended', look: 'night'});
  assert.equal(new URL(viewerUrl(online)).searchParams.has('look'), false);
  assert.equal(redactUrl('Error loading '+url), 'Error loading '+url.href.replace(online.hash, '#' + ['share', '[redacted]&other=value'].join('=')));
});

test('uses the authorized head sequence for the online member snapshot', async () => {
  const calls = [];
  const document = {anchors: []};
  const response = await snapshot('flower-town', online, async (path, options) => {
    calls.push([path, options]);
    return {ok: true, json: async () => calls.length === 1 ? {seq: 339} : document};
  });
  const headers = {Authorization: 'Share <SHARE_TOKEN>'};
  assert.equal(response, document);
  assert.deepEqual(calls, [
    ['/api/public/spaces/flower-town/head?universe=street-corner', {headers}],
    ['/api/public/spaces/flower-town/snapshot?universe=street-corner&seq=339', {headers}],
  ]);
});

test('fetches the local snapshot directly and rejects a failed response', async () => {
  const local = new URL('http://127.0.0.1:4382/s/street-corner');
  await assert.rejects(snapshot('chronoai-lobby', local, async (path, options) => {
    assert.equal(path, '/api/public/spaces/chronoai-lobby/snapshot');
    assert.equal(options, undefined);
    return {ok: false, status: 404};
  }), /HTTP 404/);
});
