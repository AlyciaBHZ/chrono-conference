(() => {
  const {holoCam:cam,holoWorld:world,drawHolo3DFrame:draw,truthNebula,galaxyWorldFrame,handoffSummary,genesisScrub}=sceneAccess;
  const engine=cam.gl;
  const canvas=document.querySelector('#holo-gl');
  const film=document.createElement('canvas');
  film.width=1920; film.height=1080;
  const ctx=film.getContext('2d',{alpha:false});
  const hud=document.querySelector('#holo-3d');
  const hudCtx=hud.getContext('2d');
  hudCtx.fillText=hudCtx.strokeText=()=>{};
  let viewfinder=false;
  const begin=hudCtx.beginPath.bind(hudCtx),move=hudCtx.moveTo.bind(hudCtx),stroke=hudCtx.stroke.bind(hudCtx);
  hudCtx.beginPath=()=>{viewfinder=false;begin()};
  hudCtx.moveTo=(x,y)=>{if(x===22&&y===76)viewfinder=true;move(x,y)};
  hudCtx.stroke=(...args)=>{if(!viewfinder)stroke(...args)};
  const nativeCamera=engine.setCamera.bind(engine);
  const nativeRender=engine.render.bind(engine);
  const realNow=performance.now.bind(performance);
  const epoch=realNow()+10000;
  let pose,override,filmTime=null,shot=0,phase='',eventLog=[];
  Object.defineProperty(performance,'now',{configurable:true,value:()=>filmTime===null?realNow():filmTime});
  engine.setCamera=(...site)=>nativeCamera(...(pose??site));
  engine.render=params=>nativeRender({...params,...override});
  const clamp=x=>Math.min(1,Math.max(0,x));
  const smooth=(t,a,b)=>{const u=clamp((t-a)/(b-a));return u*u*(3-2*u)};
  const mix=(a,b,w)=>a+(b-a)*w;
  const galaxy=(name,id)=>{
    const cluster=truthNebula.clusters.find(c=>c.name===name)||truthNebula.clusters.find(c=>c.id===id);
    if(!cluster)throw Error('Live galaxy anchor unavailable: '+name);
    return galaxyWorldFrame(cluster.id).center;
  };
  const [ax,ay,az]=galaxy('Arith',2);
  const [cx,cy,cz]=galaxy('Combinatorics',0);
  const [ox,oy,oz]=galaxy('Observer',6);
  const click = selector=>{const button=document.querySelector(selector);button.click();button.blur()};
  let routes=[];
  function start(id,look){
    shot=id;phase=look;eventLog=[];filmTime=null;
    if(genesisScrub.open) click('#genesis-scrub-btn');
    click('button[data-mode="organization"]');
    click('button[data-layer="'+(id===1?'station':id===3?'mix':'galaxy')+'"]');
    click('button[data-look="'+look+'"]');
    if(id===1)click('button[data-mode="journey"]');
    cam.themeFadeStart=cam.sonarStart=-999999;
    routes=handoffSummary().filter(b=>world[b.from] && world[b.to]);
    cam.bootAge=20;
    document.activeElement?.blur();
  }
  function prepare(t){
    filmTime=epoch+t*1000;
    const u=t/[0,38,18,24,28][shot];
    let station=0,nebula=1.16,boost=1,focus=0;
    if(shot===1){
      const open=smooth(t,-3,13), fly=smooth(t,18,37.95), dissolve=smooth(t,20,29);
      const yaw=-0.45+0.030*t;
      pose=[yaw,mix(.335,.195,fly),mix(25.9-5.7*open,7.5,fly)-.018*t,
        mix(-.22,ax,fly),mix(2.35,ay,fly),mix(.25,az,fly),0];
      station=1-dissolve;nebula=mix(.22,1.18,dissolve);boost=dissolve;focus=1-dissolve;
      if(t>=8 && !eventLog.includes('radar')){
        click('button[data-mode="organization"]');
        document.activeElement.blur();
        window.dispatchEvent(new KeyboardEvent('keydown',{key:' ',code:'Space',bubbles:true,cancelable:true}));
        if(cam.sonarStart!==filmTime)throw Error('Space radar did not fire');
        eventLog.push('radar');
      }
      if(t>=22 && !eventLog.includes('galaxy')){
        click('button[data-layer="galaxy"]');eventLog.push('galaxy');
      }
      if(t>=28.0 && !eventLog.includes('evolution')){
        click('#genesis-scrub-btn');if(!genesisScrub.playing)throw Error('Evolution did not start');
        eventLog.push('evolution');
      }
      if(genesisScrub.open){
        // Phase in the native chronological filter through the dissolving station.
        // Its ordinary playback rate lasts through the last frame.
        genesisScrub.value=clamp(.08+(t-28)*.088);
      }
    }else if(shot===2){
      const push=.16*u+.84*smooth(t,-2,20);
      pose=[-.46+.34*u,.56-.21*u,mix(20.4,4.1,push),
        mix(cx+4.9,cx,push),mix(2.72,cy,push),mix(cz+6.8,cz,push),-.035];
    }else if(shot===3){
      const glide=.36*u+.64*smooth(t,-4,28);
      pose=[-.57+.85*u,.255+.10*u,24.5-5.8*glide,
        -.55+.82*glide,2.27+.45*glide,-.60+.29*u,0.0];
      station=1;nebula=.90;boost=0;focus=.38;
    }else{
      // Camera recedes throughout the orbit, exposing neighboring clusters along the right crop.
      pose=[.14+.38*u,.65-.17*u,6.8+17.5*u,
        mix(3.7,.15,u),mix(3.52,2.85,u),mix(az,oz+4.2,u),.015];
    }
    override={stationAlpha:station,galaxyAlpha:nebula,stationFocus:focus,galaxyBoost:boost,exposure:1};
    if(shot===1 && genesisScrub.open){
      // Ease the fully grown sky into the playback's age cut without a step.
      override.genesisCut=mix(1.05,genesisScrub.value,smooth(t,28,29.8));
    }
    Object.assign(cam,{yaw:pose[0],pitch:pose[1],dist:pose[2],stationAlpha:station,galaxyAlpha:nebula,galaxyBoost:boost,stationFocus:focus});
    cam.time=12+t-1/30;
    cam.bootAge=18+t;
  }
  // The Journey panel summarizes records by department pair. Draw each counted citation
  // along that same pair of real projected station anchors in the clean camera pass.
  function relays(t){
    const opacity=1-smooth(t,7.4,9.5);
    if(opacity<=0)return;
    ctx.save();ctx.globalCompositeOperation='screen';
    routes.forEach(({from,to,count},k)=>{
      const a=world[from],b=world[to],rgb=a.hex.join(',');
      const p=engine.project(a.x,a.y+a.baseH*.74,a.z),q=engine.project(b.x,b.y+b.baseH*.74,b.z);
      if(!p||!q)return;
      const curve=(s,m,n)=>({x:(1-s)*(1-s)*p.x+2*(1-s)*s*m+s*s*q.x,y:(1-s)*(1-s)*p.y+2*(1-s)*s*n+s*s*q.y});
      for(let i=0;i<count;i++){
        const f=(i+.5)/count, a1=f*6.283185+k, bend=Math.min(76,Math.hypot(q.x-p.x,q.y-p.y)*.15);
        const m=(p.x+q.x)*.5+Math.cos(a1)*11, n=(p.y+q.y)*.5-bend*(.7+.6*f);
        ctx.strokeStyle='rgba('+rgb+','+(opacity*.47/Math.sqrt(count))+')';ctx.lineWidth=.8;
        ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.quadraticCurveTo(m,n,q.x,q.y);ctx.stroke();
        const point=curve((t*(.12+.018*(k%4))+i*.618033989+k*.21)%1,m,n);
        ctx.fillStyle='rgba('+rgb+','+(opacity*Math.min(.8,5/Math.sqrt(count)))+')';
        ctx.fillRect(point.x-.9,point.y-.9,1.8,1.8);
      }
    });
    ctx.restore();
  }
  // Optical light spread stays anchored to the observatory's sampled DAG vertices.
  // Each sprite uses the source star position, cluster, and chronological age.
  const palettes=[[116,180,250],[137,174,255],[249,194,137],[167,148,249],[104,215,202],[125,161,247],[232,166,197],[132,172,211],[70,242,138]];
  const starSprites=palettes.map(rgb=>{
    const plate=document.createElement('canvas');plate.width=plate.height=72;
    const p=plate.getContext('2d'),g=p.createRadialGradient(36,36,0,36,36,36);
    for(const [radius,a] of [[0,.98],[.045,.95],[.09,.65],[.18,.28],[.33,.09],[.56,.028],[.78,.009],[1,0]])
      g.addColorStop(radius,'rgba('+rgb.join(',')+','+a+')');
    p.fillStyle=g;p.fillRect(0,0,72,72);return plate;
  });
  const lights=truthNebula.stars.map((s,i)=>({p:engine.mapSkyPointBase(s[0]/1000,s[1]/1000,s[2]/1000,s[3]),cid:s[3],
    age:s[4]/100,power:.45+Math.min(9,s[5]||2)*.095,seed:((i*0.618033989)%1)}));
  function stellarLight(t){
    if(phase==='light')return;
    const gain=shot===3?.14:shot===1?mix(.11,.93,smooth(t,18,30)):.91;
    const cut=override.genesisCut??1.05;
    ctx.save();ctx.globalCompositeOperation='lighter';
    for(const l of lights){
      const p=engine.project(...l.p);if(!p||p.z<.62||p.x< -65||p.x>1985||p.y< -65||p.y>1145)continue;
      const visible=clamp((cut-l.age+.045)/.1);
      if(!visible)continue;
      const d=Math.min(2.3,Math.max(.6,19/p.z)),power=l.power*(.92+.08*Math.sin(t*.7+l.seed*11));
      const r=(3.0+9.5*power*power)*d;
      const sprite=starSprites[phase==='matrix'?8:l.cid]||starSprites[0];
      ctx.globalAlpha=clamp(gain*(.68+power*.19)*visible);
      ctx.drawImage(sprite,p.x-r,p.y-r,2*r,2*r);
      if(l.seed>.82){
        const halo=r*(3+l.seed);ctx.globalAlpha=gain*.032*visible;
        ctx.drawImage(sprite,p.x-halo,p.y-halo,2*halo,2*halo);
      }
    }
    ctx.restore();
  }

  function frame(t){
    prepare(t);
    try{
      draw(1/30);
      if(engine.gl.isContextLost())throw Error('Browser lost its WebGL context');
      ctx.drawImage(canvas,0,0,1920,1080);
      ctx.drawImage(hud,0,0);
      stellarLight(t);
      if(shot===1)relays(t);
      return film.toDataURL('image/jpeg',.985).split(',')[1];
    }finally{filmTime=null}
  }
  async function dissolve(t,alpha){
    const copy = async data => createImageBitmap(await (await fetch('data:image/jpeg;base64,'+data)).blob());
    const before=await copy(frame(t));
    start(2,'matrix');
    const after=await copy(frame(t));
    ctx.drawImage(before,0,0);
    ctx.globalAlpha=alpha;
    ctx.drawImage(after,0,0);
    ctx.globalAlpha=1;
    before.close();after.close();
    const merged=film.toDataURL('image/jpeg',.985).split(',')[1];
    start(2,'holo');
    return merged;
  }
  window.filmDirector={start,frame,dissolve,events:()=>eventLog};
})();
