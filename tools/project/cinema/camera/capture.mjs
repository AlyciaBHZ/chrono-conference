import {execFileSync} from 'node:child_process';
import {encode} from '../encoder.mjs';
import {work as base} from './world.mjs';
import {readdir,readFile,writeFile,mkdir} from 'node:fs/promises';
import {join} from 'node:path';
import {extraPaths} from './extra-paths.mjs';

function lobbyPose(id,i) {
 let u=i/539;
 if(id===2)u=1-u;
 const k=.5*u+.5*u*u*(3-2*u);
 const lerp=(a,b)=>a.map((value,j)=>value+(b[j]-value)*k);
 return {eye:lerp([3.30,1.57,9.90],[5.35,1.56,6.20]),
         aim:lerp([6.05,2.95,2.50],[6.02,1.44,1.13]),fov:58-20*k};
}

export async function run(page,params,mediaUrl,lighting){
 const {shots,pose}=await import('./path.mjs');
 const {installDeck,draw}=await import('./rig.mjs');
 const ids=(params.get('ids')||'0,1,2,3,4,5,6,7').split(',').map(Number);
 const scout=params.has('scout');
 const lobby=params.has('deep-lobby')?[
  [1,'m03_screen1_lobby_nyxid_soul','m03_ui01_'],
  [2,'m04_screen1_lobby_heca_fleet','m04_ui02_'],
 ]:[];
 const jobs=[...ids.map(id=>[id]),...lobby],results=[];
 for(const [id,variant,prefix] of jobs){
  const shot=[...shots,...extraPaths][id], [label,num,count,stage]=shot;
  const [name,n]=variant?[variant,540]:[label,count];
  const deckdir=variant?join(base,'../deep-assets',variant.slice(0,3)):join(base,'../decks');
  const egg='o1_stations_radar_cabin_galaxies.mp4';
  const files=await readdir(deckdir);
  const main=files.find(f=>variant?f.startsWith(prefix)&&f.endsWith('.mp4')&&!f.endsWith('.partial.mp4'):f.startsWith('v11_deck0'+num+'_')&&f.endsWith('_screen16x9.mp4'));
  if(!main)throw new Error('Missing 16:9 screen deck for shot '+name);
  const media=id===6?[main,egg]:id<3?[main,egg]:[main];
  const specs=[];
  for(const file of media){
   const path=join(file===egg?join(base,'../live-ui'):deckdir,file);
   const buf=await readFile(path),ix=buf.indexOf(Buffer.from('avcC'));
   if(ix<4)throw Error('No AVC configuration');
   const configStart=ix+4,configEnd=ix-4+buf.readUInt32BE(ix-4);
   const packets=JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts_time,pos,size,flags','-of','json',path],{maxBuffer:2**22})).packets.map(p=>[Math.round(Number(p.pts_time)*30),Number(p.pos),Number(p.size),p.flags.includes('K')]);
   specs.push({file,url:mediaUrl(path),size:buf.length,packets,codec:'avc1.'+buf.subarray(configStart+1,configStart+4).toString('hex'),configStart,configEnd});
  }
  const rig=await page.evaluate(installDeck,{media:specs,id,stage});
  console.log('Projection',id,rig);
  if(rig.bars.some(x=>x<1)||rig.flowers!==18)throw Error('Unexpected set dressing '+JSON.stringify(rig));
  const frames=scout?(params.has('frames')?params.get('frames').split(',').map(Number):id===0?[0,45,110,180,240,425,580,630,675,720,755,800,850,899]:id===1?[0,210,378,479]:[0,Math.floor(n*.56),n-1]):Array.from({length:n},(_,i)=>i);
  const states=[];const folder=join(base,'scouts');
  const take=variant||id;
  const directory=variant?deckdir:base;
  if(scout)await mkdir(folder,{recursive:true});
  const capture=async write=>{
   for(const i of frames){
    const result=await page.evaluate(draw,{pose:variant?lobbyPose(id,i):pose(shot,i),i,id,stage,scout});
    const bytes=Buffer.from(result.jpg,'base64');states.push(result.state);
    if(scout)await writeFile(join(folder,'scout-'+take+'-'+String(i).padStart(3,'0')+'.jpg'),bytes);
    else await write(bytes);
   }
  };
  if(scout)await capture();
  else await encode(join(directory,name+'.mp4'),['-f','image2pipe','-framerate','30','-c:v',id>=6?'png':'mjpeg','-i','pipe:0','-an','-vf',id>=6?'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p,setsar=1':'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1','-c:v','libx264','-threads','8','-preset','fast','-b:v','36M','-minrate','36M','-maxrate','36M','-bufsize','8M','-x264-params','nal-hrd=cbr:force-cfr=1:keyint=60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart'],capture);
  await writeFile(join(base,(scout?'scout-':'take-')+take+'.json'),JSON.stringify({media:specs.map(s=>({file:s.file,frames:s.packets.length})),id,stage,rig,lighting,states}));
  console.log('Finished',name,frames.length);results.push({name,frames:frames.length});
 }
 return results;
}
