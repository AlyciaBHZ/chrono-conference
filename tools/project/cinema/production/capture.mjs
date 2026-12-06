import {open,urls,wait} from './web.mjs';
import {encode} from '../encoder.mjs';
import {installRedaction,observatoryTelemetry} from './redact.mjs';
import {shootBooks} from './books.mjs';
import {shootObservatory} from './observatory.mjs';
import {mkdir,writeFile,readFile,rename} from 'node:fs/promises';
import {join} from 'node:path';

const work=process.env.CINEMA_WORK;
const output=join(work,'live-ui'), inspection=join(work,'inspection');
const names={site:'ui01_chrono_site_live',arena:'ui02_launch_arena_daylight',portal:'ui03_portal_scroll_daylight',ops:'ui04_ops_ledger_daylight',obs:'ui06_live_trureturing_4modes',v1:'v1_credential_flow',v2:'v2_engine_vehicle',v3:'v3_harness_delta',v4:'v4_truth_dag_observatory'};
const lengths={site:14,arena:16,portal:12,ops:16,obs:24,v1:14,v2:14,v3:14,v4:14};
const jpegArgs=['-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p,setsar=1','-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-threads','3','-crf','15','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart'];
const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const mix=(a,b,t)=>a+(b-a)*t;
function path(keys,t){let j=1;while(j<keys.length-1&&keys[j][0]<t)j++;const [a,b]=[keys[j-1],keys[j]],u=(t-a[0])/(b[0]-a[0]),s=.28*Math.max(0,Math.min(1,u))+.72*smooth(u);return [mix(a[1],b[1],s),mix(a[2],b[2],s)]}
const keys={
 site:[[0,420,570],[7,1200,370],[14,1540,645]],portal:[[0,1430,350],[6,1190,550],[12,1350,420]],
 arena:[[0,1000,520],[2,145,145],[3.5,145,210],[5.5,445,1054],[8,970,1054],[9.6,146,340],[12.8,1200,1054],[16,1120,465]],
 ops:[[0,124,146],[2.5,632,175],[6,921,520],[8.8,135,257],[11,640,1055],[15.99,1310,1055]],
 obs:[[0,610,580],[6,817,471],[12,1000,410],[18,770,470],[24,510,570]]};
async function record(id){
 const ctx=await open();const p=await ctx.newPage();
 try{p.setDefaultTimeout(12000);
 const response=await p.goto(urls[id],{waitUntil:'domcontentloaded',timeout:45000});
 if(!response?.ok())throw Error(id+' returned HTTP '+response?.status());
 await wait(id==='obs'?4500:1900);await p.evaluate(()=>document.fonts.ready);
 async function click(sel){await p.locator(sel).first().evaluate(e=>{e.click();e.blur()})}
 if(['arena','ops','portal'].includes(id)){await p.evaluate(()=>{document.documentElement.dataset.polarity='daylight';document.documentElement.dataset.trPalette='paper';for(const e of document.querySelectorAll('[data-book-polarity]'))e.dataset.bookPolarity='daylight'});await p.addStyleTag({content:':root,[data-book-polarity]{--tr-void:#f5f7fa!important;--tr-void-deep:#eaf0f6!important;--tr-panel-solid:#fff!important;--tr-panel-edge:#cbd5e1!important;--tr-ink:#0b1220!important;--tr-cyan:#0284c7!important;--tr-amber:#0284c7!important;--tr-ok:#07815c!important;--tr-font-display:Inter,Arial,sans-serif!important} #presetNote,#hudSub{display:none!important}'});}
 if(id==='arena')await click('[data-preset=lobby]');
 if(id==='ops'){await p.addStyleTag({content:'#roNote,#roGate,#presetNote,#hudSub{display:none!important}'});await click('[data-preset=six-roles]')}
 if(id==='obs'){await p.getByRole('button',{name:'EN',exact:true}).evaluate(e=>e.click());await click('#intro-skip-btn');await click('button[data-layer=station]');await click('button[data-look=light]');await wait(900)}
 const debug = {arena:'LAUNCH_ARENA_DEBUG',ops:'OPS_LEDGER_DEBUG',v1:'NYXID_VAULT_DEBUG',v2:'VEHICLE_STACK_DEBUG',v3:'HARNESS_DELTA_DEBUG',v4:'TRUTH_DAG_DEBUG'}[id];
 if(debug)await p.waitForFunction(key=>Boolean(window[key]?.seek),debug);
 const redactCanvas=['arena','ops'].includes(id);
 await installRedaction(p,id==='obs'?observatoryTelemetry:'',redactCanvas);
 await p.evaluate(id=>{
 const dot=document.createElement('div');dot.id='capture-pointer';dot.style.cssText='position:fixed;left:0;top:0;z-index:2147483645;pointer-events:none;transform-origin:0 0;filter:drop-shadow(0px 2px 1.5px #0b12204a)';dot.innerHTML='<svg width="23" height="30" viewBox="0 0 23 30"><path d="M2 2L19 15.8L11.5 16.5L15.2 25.5L11.6 27L7.9 18.3L3 23Z" stroke="white" stroke-width="1.6" fill="#123044"/></svg>';if(!['site','obs'].includes(id))document.documentElement.append(dot);window.filmDot=dot;
 },id);
 const file=join(output,[1,2,3,4,6].some(n=>names[id].startsWith('ui0'+n))?'raw':'.',names[id]+'.mp4');
 await encode(file, jpegArgs, async write=>{
 const log=[];const n=lengths[id]*30;
 if(id==='obs'){await p.mouse.move(...path(keys.obs,0));await p.mouse.down()}
 for(let f=0;f<n;f++){
 const t=f/30,[x,y]=path(keys[id]||[[0,660,380],[lengths[id],940,530]],t);
 if(id==='arena'&&f===105)await click('[data-preset=booking]');
 if(id==='arena'&&f===288)await click('[data-preset=checkin]');
 if(id==='ops'&&f===264)await click('[data-preset=countdown]');
 if(id==='obs'&&f===180){await p.mouse.up();await click('button[data-look=holo]');await click('button[data-mode=journey]')}
 if(id==='obs'&&f===360){await click('button[data-mode=organization]');await click('button[data-look=matrix]')}
 if(id==='obs'&&f===395){await p.locator('button.hive-cell').nth(3).evaluate(e=>e.click());}
 if(id==='obs'&&f===540){await click('#lens-back');await click('button[data-look=holo]');await click('button[data-layer=galaxy]');await p.mouse.move(800,420);await p.mouse.down()}
 if(id==='obs'&&f>540&&f%4===0)await p.mouse.wheel(0,2);
 await p.mouse.move(x,y);
 await p.evaluate(async ({id,t,f,x,y,debug,redactCanvas})=>{const s=u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)};
 if(id==='arena'&&f>=105)window.LAUNCH_ARENA_DEBUG.seek(f<288?45*s((f-105)/135):29.28+45.72*s((f-288)/135));
 if(id==='ops')window.OPS_LEDGER_DEBUG.seek(f<264?3+82*s(f/264):85*s((f-264)/215));
 if(id==='portal'){const el=document.scrollingElement;el.scrollTo({top:(el.scrollHeight-innerHeight)*(.01+.985*(.21*t/12+.79*s(t/12))),behavior:'instant'})}
 if(debug && id.startsWith('v'))window[debug].seek(t);
 window.filmDot.style.transform='translate('+x+'px,'+y+'px)';
 if(redactCanvas){
  window.TRV.kit.flush();
  if(await window.cleanCanvasCapture())window.TRV.kit.flush();
 }
 await window.cleanCapture();
 },{id,t,f,x,y,debug,redactCanvas});
 if(f%60===0 || f===n-1)log.push(await p.evaluate(({id,f})=>({frame:f,state:
  id==='arena'?{seated:LAUNCH_ARENA_DEBUG.state.seated,duplicates:LAUNCH_ARENA_DEBUG.state.duplicates}:
  id==='ops'?OPS_LEDGER_DEBUG.state.scene:
  id==='obs'?[document.documentElement.dataset.look,document.querySelector('#research-room').dataset.layer]:null
 }),{id,f}));
 await write(await p.screenshot({type:'jpeg',quality:93,clip:{x:0,y:0,width:1920,height:1080}}));
 }
 if(id==='obs')await p.mouse.up();
 await writeFile(join(inspection,'events-'+id+'.json'),JSON.stringify(log,null,2));
 });
 console.log('Finished',id,file);
 }finally{await ctx.browser().close()}
}

await Promise.all([mkdir(join(output,'raw'),{recursive:true}),mkdir(inspection,{recursive:true})]);
const statsFile=join(work,'live-stats.json');
const previous=await readFile(statsFile,'utf8').then(JSON.parse).catch(error=>{
 if(error.code!=='ENOENT')throw error;
 return {};
});
const all=[...Object.keys(names),'observatory','books'];
for(const id of (process.argv.length>2?process.argv.slice(2):all)){
 if(!all.includes(id))throw new Error('Unexpected live shot: '+id);
 if(id==='books')previous.books=await shootBooks(output,jpegArgs);
 else if(id==='observatory')previous.observatory=await shootObservatory(output,jpegArgs);
 else await record(id);
 if(id==='books'||id==='observatory'){
  await writeFile(statsFile+'.tmp',JSON.stringify(previous,null,2)+'\n');
  await rename(statsFile+'.tmp',statsFile);
 }
}
