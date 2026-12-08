import {fileURLToPath} from 'node:url';
import {join,dirname} from 'node:path';
import {existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
export const source=dirname(fileURLToPath(import.meta.url));
export const out=join(process.env.CINEMA_WORK || '.cache/cinema','camera'), work=out;
const review=process.env.TILE_CACHE_DIR;

export function viewerUrl(raw, look='day') {
 const url = new URL(raw);
 url.searchParams.set('view', 'extended');
 if (look !== 'day') url.searchParams.set('look', look);
 return url.href;
}

export function redactUrl(raw) {
 return String(raw).replace(/((?:#|&)share=)[^&#\s"'<>]*/gi, '$1[redacted]');
}

export function redactViewerLog(raw) {
 let message = redactUrl(raw);
 const hash = process.env.CINEMA_VIEWER?.split('#', 2)[1];
 const share = new URLSearchParams(hash).get('share');
 if (share) {
  for (const value of new Set([share, encodeURIComponent(share)])) {
   message = message.replaceAll(value, '[redacted]');
  }
 }
 return message;
}

export async function viewer(look='day'){
 const {launch}=await import('../browser.mjs');
 const browser=await launch();
 let ctx;
 try{
 ctx=await browser.newContext({viewport:{width:1920,height:818},deviceScaleFactor:1});
 }catch(error){await browser.close();throw error}
 const page=await ctx.newPage();
 try{
 await page.addInitScript(()=>{
  const orig=HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext=function(type,opts,...rest){return orig.call(this,type,type.includes('webgl')?{...opts,preserveDrawingBuffer:true}:opts,...rest)};
 });
 await page.route(/\/external\?|https:\/\/tiles\.openfreemap\.org\//,async route=>{
  const u=new URL(route.request().url()),tile=u.searchParams.get('url')||u.href;
  if(new URL(tile).origin!=='https://tiles.openfreemap.org')return route.continue();
  const key=createHash('sha256').update(tile).digest('hex');
  const paths=review?(tile.endsWith('/planet')?[join(review,'tile-index.json')]:[join(review,key),join(review,'tiles',key)]):[];
  const path=paths.find(existsSync);
  if(path)await route.fulfill({path,contentType:tile.endsWith('pbf')?'application/x-protobuf':tile.endsWith('png')?'image/png':'application/json',headers:{'Access-Control-Allow-Origin':'*'}});
  else if(u.href===tile)await route.continue();
  else await route.fulfill({response:await route.fetch({url:tile}),headers:{'Access-Control-Allow-Origin':'*'}});
 });
 await page.route(/\/embed\//,r=>r.fulfill({contentType:'text/html',body:'<!doctype html><title>Stage</title>'}));
 page.on('requestfailed',r=>{if(r.resourceType()==='script')console.log('script failed',redactViewerLog(r.url()),redactViewerLog(r.failure()?.errorText))});
 page.on('console',m=>{if(m.type()==='error'&&m.text().includes('module'))console.log('module',redactViewerLog(m.text()))});
 page.on('pageerror',e=>console.error('Viewer:',redactViewerLog(e.message)));
 await page.goto(viewerUrl(process.env.CINEMA_VIEWER,look),{waitUntil:'domcontentloaded'});
 const view=page.locator('.viewer'); await view.waitFor({timeout:45000});
 console.log('Entry',look,redactViewerLog(JSON.stringify(await view.evaluate(e=>({...e.dataset})))));
 if(look==='day' && await view.getAttribute('data-mode')!=='extended'){
   const ext=page.locator('button[data-mode="extended"]').first();if(await ext.count())await ext.click();
 }
 await page.waitForFunction(()=>{
  const el=document.querySelector('.viewer'),f=el?.[Object.keys(el||{}).find(k=>k.startsWith('__reactFiber$'))];
  for(let n=f;n;n=n.return)for(let h=n.memoizedState;h;h=h.next){
   const v=h.memoizedState?.current;
   if(v?.renderer?.isWebGLRenderer&&v.camera&&v.controls) window.shotView=v;
  }
  const d=el?.dataset;return window.shotView&&d?.ready==='true'&&+d.modelsLoaded>0&&d.modelsPending==='0'&&d.texturesPending==='0';
 },null,{timeout:160000});
 await page.addStyleTag({content:`html,body{overflow:hidden!important;background:#091122!important}.viewer{position:fixed!important;inset:0!important;height:100vh!important;width:100vw!important;z-index:2147483647!important;border:0!important;border-radius:0!important;isolation:isolate}.viewer > :not(.viewer__canvas):not(.viewer__live-screens){visibility:hidden!important}.viewer__live-screens,.viewer__canvas{pointer-events:none!important}`});
 await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 const data=await page.evaluate(()=>{
  const v=window.shotView;v.renderer.setAnimationLoop(null);v.showBroadcast?.('office',false);v.setCutaway(null);v.setMoreLabels(false);v.controls.enableDamping=false;v.controls.maxDistance=1e10;v.controls.minDistance=.001;v.flight=null;
  v.overlay.traverse(o=>{if(o.userData.accent)o.visible=false}); v.autoFramed=false;
  v.camera.far=2e8;v.camera.near=.04;v.camera.updateProjectionMatrix();
  window.shotTime=101000;Object.defineProperty(performance,'now',{configurable:true,value:()=>window.shotTime});
  const gl=v.renderer.getContext(),x=gl.getExtension('WEBGL_debug_renderer_info');
  return {dataset:{...document.querySelector('.viewer').dataset},gpu:gl.getParameter(x?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER),canvas:[gl.drawingBufferWidth,gl.drawingBufferHeight],stages:[...(v.broadcast?.stages||[])].map(([id,s])=>[id,s.root.matrixWorld.elements]),protos:Object.keys(v),layers:v.scene.children.map(c=>[c.name,c.type,c.children.length]),screens:document.querySelectorAll('.viewer__live-screens iframe').length};
 });
 console.log('Scene',look,redactViewerLog(JSON.stringify(data)));
 return {browser,ctx,page,data,cdp:await ctx.newCDPSession(page)};
 }catch(error){
  console.error('Load failure',redactViewerLog(page.url()));
  await browser.close();
  throw error;
 }
}
