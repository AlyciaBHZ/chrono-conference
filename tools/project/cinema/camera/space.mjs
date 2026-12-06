import {surface} from '/v9local/earth-surface.mjs';
import {spline} from '/v9local/curves.mjs';
const R=6378137;
const smooth=(a,b,t)=>{const x=Math.max(0,Math.min(1,(t-a)/(b-a)));return x*x*x*(10+x*(-15+x*6))};
const skyFragment=`
varying vec3 ray;
uniform vec3 voidColor,ice,localUp;
uniform float air,ang;
float hash(vec2 p){
 vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);
}
vec3 dust(vec2 uv,vec2 scale,float rarity,float offset){
 vec2 grid=uv*scale+offset,id=floor(grid),cell=fract(grid);
 vec2 ctr=.15+.70*vec2(hash(id+7.31),hash(id+73.4));
 float magnitude=hash(id+9.18);
 float sigma=.034+.058*pow(magnitude,3.);
 vec2 footprint=clamp(fwidth(grid),vec2(.01),vec2(.85));
 vec2 sig=sqrt(vec2(sigma*sigma)+footprint*footprint/12.);
 vec2 d=(cell-ctr)/sig;
 float star=step(rarity,hash(id+2.18))*exp(-.5*dot(d,d))*sigma*sigma/(sig.x*sig.y);
 return star*(.08+.92*pow(magnitude,2.))*mix(ice,vec3(.98,.99,1.),hash(id-41.6));
}
void main(){
 vec3 d=normalize(ray);
 vec2 uv=vec2(atan(d.x,d.z)/6.283185+.5,asin(clamp(d.y,-1.,1.))/3.141593+.5);
 vec3 field=voidColor+dust(uv,vec2(760.,380.),.82,8.3)+dust(uv,vec2(250.,125.),.955,37.1);
 float altitude=dot(d,localUp)+ang;
 vec3 atmosphere=mix(vec3(.68,.77,.84),vec3(.046,.16,.33),1.-exp(-3.7*max(0.,altitude)));
 vec3 col=mix(field,atmosphere,air)+vec3(.03,.15,.34)*exp(-abs(altitude)*20.)*air*(1.-air);
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
}`;
const turn=[[12,0],[13.5,0],[14.3,6],[15.5,29],[17,67],[18,83],[18.5,85.6],[19.2,74],[20.3,42],[21.5,12],[22.8,0],[34,0]];
export async function install(T,v){
 if(window.spaceVersion===import.meta.url)return;
 window.spaceVersion=import.meta.url;
 const native=v.broadcast.earth.earth,root=v.broadcast.stages.get('orbit').root,center=native.getWorldPosition(new T.Vector3());
 const sea=v.broadcast.sky;
 if(!window.nativeEarthShader)window.nativeEarthShader=native.material.fragmentShader;
 native.material.fragmentShader=window.nativeEarthShader.replace('vec3(.72,.44,.21)','vec3(.09,.57,.96)').replace('vec3(.18,.65,.56)','vec3(.06,.65,.90)').replace('vec3(.18,.62,.62)','vec3(.09,.65,.97)');
 native.material.needsUpdate=true;
 const uniforms={voidColor:{value:new T.Color('#020612')},ice:{value:new T.Color('#38BDF8')},ang:{value:0},air:{value:0},localUp:{value:new T.Vector3(0,1,0)}};
 const skyMat=new T.ShaderMaterial({uniforms,fragmentShader:skyFragment,vertexShader:sea.material.vertexShader,depthWrite:false,depthTest:false,side:T.BackSide,toneMapped:false});
 sea.material=skyMat;
 const scene=new T.Scene(),sky=new T.Mesh(sea.geometry,skyMat.clone());sky.frustumCulled=false;sky.renderOrder=-999;scene.add(sky);
 const loader=new T.TextureLoader();
 const [dayMap,wide,clouds,regional]=await Promise.all(['earth.jpg','regionwide.jpg','cloud-mask.jpg','straits.jpg'].map(f=>loader.loadAsync('/v9-ground/'+f)));
 for(const m of [dayMap,wide,regional]){m.colorSpace=T.SRGBColorSpace;m.anisotropy=8;}
 const {globe,un}=surface(T,native,{dayMap,wide,clouds,regional},R);scene.add(globe);
 const ring=new T.Group(),tilt=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,0,1),new T.Vector3(.35,.62,.70).normalize());
 for(const [rad,start,span,thick,color] of [[1.16,0,2*Math.PI,.00125,'#0EA5E9'],[1.187,.3,2.1,.0008,'#10B981'],[1.187,3.45,2.35,.0008,'#38BDF8']]){
  const path=Array.from({length:241},(_,i)=>{const a=start+span*i/240;return new T.Vector3(rad*Math.cos(a),rad*Math.sin(a),0).applyQuaternion(tilt)});
  const geo=new T.TubeGeometry(new T.CatmullRomCurve3(path),240,thick,6,false);
  ring.add(new T.Mesh(geo,new T.MeshBasicMaterial({color,transparent:true,opacity:0,depthWrite:false,toneMapped:false})));
 }
 scene.add(ring);
 const c=v.camera.clone();c.near=.000002;c.far=220;c.zoom=1;c.aspect=1920/818;
 const renderer=v.renderer,canvas=renderer.domElement,composite=document.createElement('canvas');composite.width=1920;composite.height=818;
 const dc=composite.getContext('2d',{alpha:false});
 function orbital(t){
  const u=Math.max(0,Math.min(1,(t-18)/16)),s=.5*u+.5*u*u*(3-2*u);
  const eye=[.38+.3*s,.09+.1*s,2.98-.83*s];
  const aim=[.38+.38*s,.03+.18*s,.40*s];
  const dir=new T.Vector3(...aim).sub(new T.Vector3(...eye)).applyAxisAngle(new T.Vector3(0,1,0),-T.MathUtils.degToRad(spline(turn,t)[0]));
  return {eye,aim:dir.add(new T.Vector3(...eye)).toArray(),fov:50-4*s};
 }
 window.orbitPose=i=>orbital(18+i/30);
 const curtainWall=new Set();
 v.content.traverse(object=>{
  for(const material of [object.material].flat()){
   if(material?.name==='MBFC Tower 1 bay-facing curtain wall')curtainWall.add(material);
  }
 });
 function drawFlightOffice(p,t){
  // The original ascent looks back through the office cutaway as it clears the facade.
  const ceilings=v.roomCeilings;
  const objects=[...(ceilings??[]).flatMap(ceiling=>ceiling.objects),...curtainWall];
  const visibility=objects.map(object=>object.visible);
  if(ceilings)v.roomCeilings=[];
  for(const object of objects)object.visible=false;
  try{simplePose({...p,stage:'office'},t)}
  finally{
   if(ceilings)v.roomCeilings=ceilings;
   objects.forEach((object,index)=>{object.visible=visibility[index]});
  }
 }
 window.ascentDraw=(p,i)=>{
  const t=i/30,u=smooth(7.38,8.53,t);
  if(u<1){
   v.renderer.toneMappingExposure=window.captureExposure*(1+.32*smooth(2.3,4.3,t));
   drawFlightOffice(p,t);
   if(u>0){dc.globalAlpha=1;dc.drawImage(canvas,0,0)}
  }
  if(u===0)return {camera:v.camera,canvas,phase:'office'};
  const pos=new T.Vector3(...p.eye).sub(center).multiplyScalar(1/R);
  c.position.copy(pos);c.up.set(0,1,0);c.lookAt(new T.Vector3(...p.aim).sub(center).multiplyScalar(1/R));c.fov=p.fov;
  const tGlobal=18+(i-540)/30,w=smooth(10.3,13.6,t);
  if(w>0){
   const o=orbital(tGlobal),end=root.localToWorld(new T.Vector3(...o.eye)).sub(center).multiplyScalar(1/R);
   const dest=root.localToWorld(new T.Vector3(...o.aim)).sub(center).multiplyScalar(1/R);
   const up=new T.Vector3(0,1,0).transformDirection(root.matrixWorld);
   const rot=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(end,dest,up));
   const radius=pos.length(),softLimit=2.98+.04*(1-Math.exp(-Math.max(0,radius-2.98)));
   pos.setLength(Math.min(radius,softLimit));c.position.copy(pos).lerp(end,w);c.quaternion.slerp(rot,w);c.fov+=(o.fov-c.fov)*w;
  }
  c.updateProjectionMatrix();c.updateMatrixWorld(true);
  const su=sky.material.uniforms;su.localUp.value.copy(c.position).normalize();su.ang.value=Math.sqrt(Math.max(0,1-1/c.position.lengthSq()));
  su.air.value=1-smooth(8.48,10.65,t);un.holo.value=smooth(9.48,11.35,t);un.lowAir.value=1-smooth(8.4,10,t);
  for(const m of ring.children)m.material.opacity=.51*smooth(10.6,12.15,t);
  renderer.render(scene,c);
  if(u<1){dc.globalAlpha=u;dc.drawImage(canvas,0,0);dc.globalAlpha=1;}
  return {camera:c,canvas:u<1?composite:canvas,phase:u<1?'atmosphere transition':t<11.35?'Singapore and atmosphere':'holographic orbit'};
 };
}
