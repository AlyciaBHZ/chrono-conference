import { launch } from '../browser.mjs';
export const siteBase = (process.env.CINEMA_SITE_BASE || 'http://127.0.0.1:8000/chrono-conference').replace(/\/$/, '');
export const urls = {
  site: 'https://www.chrono-ai.fun/',
  arena: siteBase + '/launch-keynote/viz/launch-arena/?lang=en',
  portal: siteBase + '/',
  ops: siteBase + '/ai-employee-operations/viz/ai-team-work-ledger/?lang=en',
  v1: siteBase + '/agent-infrastructure/viz/nyxid-credential-flow/?lang=en',
  v2: siteBase + '/launch-keynote/viz/engine-vehicle-stack/?lang=en',
  v3: siteBase + '/agent-infrastructure/viz/harness-delta-judge/?lang=en',
  v4: siteBase + '/research-truth-engine/viz/truth-dag-observatory/?lang=en',
  obs: 'https://live.trureturing.org/',
  books: 'https://books.trureturing.org/',
};
export async function open(size = {width:1920, height:1080}) {
  const browser = await launch();
  try {
    return await browser.newContext({viewport:size, deviceScaleFactor:1, colorScheme:'light', locale:'en-US'});
  } catch (error) {
    await browser.close();
    throw error;
  }
}
export const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
