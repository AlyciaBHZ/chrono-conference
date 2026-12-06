import {flight} from './flight.mjs?v=glimpse';
export const shots=[
 ['v11_s01_daylight_entry_easter_egg',0,900,'office'],
 ['v11_screen1_lobby_nyxid',2,480,'office',[3.30,1.57,9.90],[5.35,1.56,6.20],[6.05,2.95,2.5],[6.02,1.44,1.13],58,38],
 ['v11_screen1_lobby_ornn_heca',3,420,'office',[5.35,1.56,6.20],[3.40,1.58,9.80],[6.02,1.44,1.13],[6.1,2.95,2.50],38,58],
 ['v11_screen2_arena_spatial',1,420,'office',[-6,12.5,34],[.8,9.8,19.5],[5.8,6,3],[6.02,7.35,-.52],52,46],
 ['v11_screen2_arena_ops',5,420,'office',[.8,9.8,19.5],[-6,12.5,34],[6.02,7.35,-.52],[5.8,6,3],46,52],
 ['v11_screen3_bay_nyxbot',4,480,'city',[195,155,915],[95,145,795],[-210,130,450],[-200,145,445],46,44],
 ['v11_s07_sapphire_earth_ascent',0,540,'office'],
 ['v11_screen4_orbit_omega',6,480,'orbit',[.38,.09,2.98],[.68,.19,2.15],[.38,.03,0],[.76,.21,.4],50,46]
];
// Time-parametrized monotone cubic Hermite interpolation. Yaw is unwrapped throughout the reveal.
function curve(keys,t){
 const idx=keys.findIndex(k=>k[0]>=t);
 if(idx<=0)return (idx===0?keys[0]:keys.at(-1)).slice(1);
 const a=idx-1,b=idx,dt=keys[b][0]-keys[a][0],s=(t-keys[a][0])/dt;
 const slope=(k,j)=>(keys[k+1][j]-keys[k][j])/(keys[k+1][0]-keys[k][0]);
 const tangent=(k,j)=>{
  if(k===0)return .7*slope(0,j);
  if(k===keys.length-1)return .65*slope(k-1,j);
  const u=slope(k-1,j),v=slope(k,j);
  return u*v<=0?0:2*u*v/(u+v);
 };
 return keys[a].slice(1).map((v,k)=>(2*s**3-3*s*s+1)*v+(s**3-2*s*s+s)*dt*tangent(a,k+1)+(-2*s**3+3*s*s)*keys[b][k+1]+(s**3-s*s)*dt*tangent(b,k+1));
}
const rad=Math.PI/180;
const eyeKeys=[[0,2.02,1.56,2.62],[3.8,2.82,1.57,5.75],[8,3.45,1.58,9.50],[14,3.62,1.59,8.93],[20,3.85,1.60,8.10],[25.3,4.25,1.56,9.10],[30,3.9,1.52,10.60]];
const lensKeys=[[0,68,-1,60],[3.8,47,-1.1,58],[8,22.249,10.8,58],[14,25,9,57],[20,29.010,5.2,54],[21.4,18,-1.1,52],[24,-49,-3.6,56],[26.8,-118,-5.1,56],[29,-155,-5.9,53],[30,-159.955,-5.8,52]];
export function pose(shot,i){
 const [,id,n,stage,p0,p1,t0,t1,f0,f1]=shot,t=i/(n-1);
 if(shot[0].includes('s07'))return flight(25*t);
 if(!p0){
  const eye=curve(eyeKeys,30*t),[yaw,pitch,fov]=curve(lensKeys,30*t),y=yaw*rad,p=pitch*rad;
  const d=[Math.sin(y)*Math.cos(p),Math.sin(p),-Math.cos(y)*Math.cos(p)];
  return {eye,aim:eye.map((v,j)=>v+d[j]*6),fov};
 }
 const s=.50*t+.50*t*t*(3-2*t),lerp=(a,b)=>a.map((x,j)=>x+(b[j]-x)*s);
 return {eye:lerp(p0,p1),aim:lerp(t0,t1),fov:f0+(f1-f0)*s};
}
