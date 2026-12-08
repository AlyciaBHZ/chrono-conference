// Browser-side frame-indexed AVC decoding and projection onto the venue's native meshes.
export async function installDeck(spec) {
 const T=window.T,v=window.shotView;
 window.deckProjection?.dispose();
 // The camera crosses the translucent stadium veil. Clear that optical layer for the arena lenses.
 const veilMaterials=new Set();
 v.content.traverse(o=>{
  if(o.name!=='veil')return;
  o.traverse(child=>{
   for(const m of (Array.isArray(child.material)?child.material:[child.material])){
    if(m?.transparent&&m.color?.getHexString()==='538ed8')veilMaterials.add(m);
   }
  });
 });
 const arena=[3,4,6].includes(spec.id);
 if(arena&&veilMaterials.size!==1)throw Error('Cannot isolate the arena veil');
 for(const m of veilMaterials)m.visible=!arena;
 async function reader(spec){
 const bytes = new Uint8Array(spec.size);
 const chunkSize = 4*1024*1024;
 for (let start = 0; start < bytes.length; start += chunkSize) {
  const end = Math.min(start+chunkSize, bytes.length)-1;
  const response = await fetch(spec.url, {headers: {Range: `bytes=${start}-${end}`}});
  if (response.status !== 206 || response.headers.get('Content-Range') !== `bytes ${start}-${end}/${bytes.length}`) {
   throw Error('Capture plate range unavailable: ' + spec.file);
  }
  const chunk = new Uint8Array(await response.arrayBuffer());
  if (chunk.length !== end-start+1) throw Error('Incomplete capture plate: ' + spec.file);
  bytes.set(chunk, start);
 }
 const config={codec:spec.codec,description:bytes.slice(spec.configStart,spec.configEnd),hardwareAcceleration:'prefer-software'};
 let cache=new Map(),decoder,nextPacket=0,want=0,signal=null,flush=null,err=null,last=-1;
 function reset(index){
  if(decoder)decoder.close();
  for(const f of cache.values())f.close();
  cache.clear();flush=null;err=null;
  nextPacket=spec.packets.findLastIndex(p=>p[3]&&p[0]<=index);
  decoder=new VideoDecoder({output:f=>{
   const i=Math.round(f.timestamp*30/1e6);
   if(i>=want)cache.set(i,f);else f.close();
   signal?.();signal=null;
  },error:e=>{err=e;signal?.();signal=null;}});
  decoder.configure(config);
 }
 async function frame(i){
  want=i;
  if(last+1!==i||!decoder)reset(i);
  for(const p of cache.keys())if(p<i){cache.get(p).close();cache.delete(p)}
  while(nextPacket<spec.packets.length && (spec.packets[nextPacket][0]<=i+25||nextPacket===0)){
   const [idx,pos,size,key]=spec.packets[nextPacket++];
   decoder.decode(new EncodedVideoChunk({type:key?'key':'delta',timestamp:Math.round(idx*1e6/30),data:bytes.subarray(pos,pos+size)}));
  }
  if(nextPacket===spec.packets.length&&!flush)flush=decoder.flush();
  while(!cache.has(i)){
   if(err)throw err;
   await new Promise((resolve,reject)=>{let timer=setTimeout(()=>reject(Error('Decoder timeout '+i)),7000);signal=()=>{clearTimeout(timer);resolve()};});
  }
  const out=cache.get(i);cache.delete(i);last=i;return out;
 }
 return {frame,dispose(){decoder?.close();for(const f of cache.values())f.close()}};
 }

 const readers=await Promise.all(spec.media.map(reader)),surfaces=[];
 const office=spec.stage==='office';
 const targets=screens.map(([title,m])=>({m,padded:office||title.includes('LED 大屏墙'),source:title.includes('LED 大屏墙')?0:Math.min(1,readers.length-1)}));
 let monitor;
 v.content.traverse(o=>{if(o.userData.entities?.some(e=>e.entity?.entityId==='rb.reception-monitor-1'))monitor=o.children.find(c=>c.isMesh&&c.geometry.attributes.position.count===4)||o.getObjectByName('model_2')});
 if(!monitor)throw Error('Missing reception display quad');
 if(!window.receptionOriginal){
  window.receptionOriginal=monitor.material;
 }
 if(!window.receptionTurn){
  const housing=monitor.parent,parent=housing.parent,pivot=new T.Group();
  parent.add(pivot);pivot.position.copy(parent.worldToLocal(new T.Box3().setFromObject(housing).getCenter(new T.Vector3())));
  pivot.attach(housing);pivot.rotateY(-2.76);window.receptionTurn=pivot;
 }
 if(readers.length>1){
  monitor.material=new T.MeshBasicMaterial({side:T.DoubleSide});
  targets.push({m:monitor,source:1,padded:false});
 }else monitor.material=window.receptionOriginal;
 for(const {m,source,padded} of targets){
  let surface=surfaces.find(s=>s.padded===padded&&s.source===source);
  if(!surface){
   const canvas=document.createElement('canvas');
   canvas.width=padded?2048:1920;canvas.height=padded?1083:1080;
   const ctx=canvas.getContext('2d',{alpha:false}),bezel=source===1?'#05080E':'#F5F7FA';
   ctx.fillStyle=bezel;ctx.fillRect(0,0,canvas.width,canvas.height);
   const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=v.renderer.capabilities.getMaxAnisotropy();
   surface={padded,canvas,ctx,tex,source,bezel};surfaces.push(surface);
  }
  Object.assign(m.material,{map:surface.tex,blending:T.NormalBlending,premultipliedAlpha:false,opacity:1,transparent:false,toneMapped:false});
  if([3,4].includes(spec.id)){
   // Filter emissive UI in display space before converting back into renderer-linear light.
   surface.tex.colorSpace=T.NoColorSpace;surface.tex.needsUpdate=true;m.material.fog=false;
   m.material.onBeforeCompile=shader=>{
    shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n diffuseColor.rgb=sRGBTransferEOTF(vec4(diffuseColor.rgb,1.)).rgb;');
   };
  }else{
   m.material.fog=true;m.material.onBeforeCompile=()=>{};
  }
  m.material.color.set('#ffffff');m.material.needsUpdate=true;m.visible=true;
 }
 function scanlines(parent){
  let count=0;
  parent.traverse(o=>{for(const mat of (Array.isArray(o.material)?o.material:[o.material]))if(mat?.color?.getHexString()==='0d3d56'){mat.opacity=.04;mat.transparent=true;count++}});
  return count;
 }
 const bars=[scanlines(v.content.getObjectByName('tide-arena.mirror')),scanlines(v.broadcast.panel.children[0])];
 v.liveScreens.render=()=>{};

 const update=async(i)=>{
  const indices=[];
  await Promise.all(readers.map(async(r,j)=>{
   const k=i%spec.media[j].packets.length,f=await r.frame(k);
   indices[j]=Math.round(f.timestamp*30/1e6);
   if(indices[j]!==k||f.displayWidth!==1920||f.displayHeight!==1080)throw Error('Wrong decoded source frame');
   for(const {ctx,canvas,tex,source} of surfaces)if(source===j){
    ctx.drawImage(f,(canvas.width-1920)/2,Math.floor((canvas.height-1080)/2),1920,1080);tex.needsUpdate=true;
   }
   f.close();
  }));return indices;
 };
 window.deckProjection={update,dispose(){for(const r of readers)r.dispose();for(const s of surfaces)s.tex.dispose();if(monitor.material!==window.receptionOriginal){monitor.material.dispose();monitor.material=window.receptionOriginal}}};
 if(spec.id===6||spec.id===7){const {install}=await import('/v9local/space.mjs');await install(T,v);}
 return {bars,surfaces:surfaces.map(s=>({width:s.canvas.width,height:s.canvas.height,source:s.source,bezel:s.padded?s.bezel:null})),flowers:flowers.children.length,reception:readers.length>1};
}
export async function draw({pose,i,id,stage,scout}){
 const v=shotView,T=window.T;
 const decoded=await window.deckProjection.update(i);
 if(id===7)pose=window.orbitPose(i);
 if(stage==='orbit'){
  const root=v.broadcast.stages.get('orbit').root;
  const cv=p=>root.localToWorld(new T.Vector3(...p)).toArray();
  pose.eye=cv(pose.eye);pose.aim=cv(pose.aim);
  pose.up=new T.Vector3(0,1,0).transformDirection(root.matrixWorld).toArray();
 }
 if(window.captureExposure===undefined)window.captureExposure=v.renderer.toneMappingExposure;
 v.renderer.toneMappingExposure=stage==='office'&&pose.eye[1]>7 ? window.captureExposure*1.32 : window.captureExposure;
 v.camera.near=stage==='orbit'?5000:.04;v.camera.far=2e8;
 const ascent=id===6?window.ascentDraw(pose,i):null;
 if(!ascent)simplePose({...pose,stage},i/30);
 const cam=ascent?.camera||v.camera,canvas=ascent?.canvas||v.renderer.domElement;
 if(canvas.width!==1920||canvas.height!==818||v.renderer.getContext().isContextLost()||v.broadcast.active.stop.id!==stage)throw Error('Capture surface or stage mismatch');
 const state={orientation:cam.quaternion.toArray(),eye:cam.position.toArray(),stage,phase:ascent?.phase,deck:decoded,framesDrawn:v.renderer.info.render.frame};
 {
  state.projected=screens.map(([title,m])=>{
   const p=m.geometry.parameters;
   return {title,center:m.getWorldPosition(new T.Vector3()).toArray(),corners:[[-1,1],[1,1],[1,-1],[-1,-1]].map(([x,y])=>{const q=m.localToWorld(new T.Vector3(x*p.width/2,y*p.height/2,0)).project(cam);return [960*(1+q.x),409*(1-q.y),q.z]})};
  });
 }
 return {state,jpg:canvas.toDataURL(id>=6?'image/png':'image/jpeg',.98).split(',')[1]};
}
