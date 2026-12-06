import {prepare,sample,spline,ease} from './curves.mjs?v=2';
const R=6378137,dir=[-.30,.55,-.78],norm=Math.hypot(...dir),axis=dir.map(x=>x/norm);
const base=[5.8,2,8];
function point(r){const w=ease(160,1350,r),openAir=[-28.7,2+r*.84,-26.8];return openAir.map((v,i)=>v*(1-w)+(base[i]+axis[i]*r)*w)}
const aim=(p,yaw,pitch)=>{let a=yaw*Math.PI/180,b=pitch*Math.PI/180;return p.map((v,k)=>v+1000*[Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)][k])};
const near=prepare([
 [0,[3.35,1.60,10.8],[6.00,6.90,-.52],55],[1.2,[3.23,1.65,12.30],[5.95,6.80,-.52],56],
 [2.4,[3.04,1.76,14.0],[5.95,6.75,-.52],56],[3.4,[2.7,2.20,16.8],[5.95,6.55,-.52],55],
 [4.3,[1.9,3.65,20.6],[5.7,6.3,.3],54],[4.87,[-2.0,6.4,23.9],[5.4,5.6,2.0],53],
 [5.47,[-13.6,12.4,22.8],[5.6,2.65,9.8],54],[6.20,[-28.5,19.2,7.3],[5.5,2.9,11.5],59],
 [7.12,[-31.2,23.4,-13.6],[4.3,2.9,12.6],62],[7.8,[-28,28.8,-28],[2.9,4.7,17.5],60],[8.45,point(67),aim(point(67),19,-19),55],
 [9.0,point(103),aim(point(103),19,-18),55],[9.4,point(150),aim(point(150),19,-16),55]]);
// Interpolate the logarithm of distance as the camera passes through six orders of scale.
const radii=[[8,48],[8.45,67],[9,103],[9.4,150],[10,295],[10.8,820],[11.55,3600],[12.25,24000],[13,150000],[13.7,900000],[14.45,4.5e6],[15.4,11.5e6],[16.75,20e6],[18.8,36e6],[21,60e6],[23.5,81e6],[24.6,84e6],[26,84.7e6]].map(([t,r])=>[t,Math.log(r)]);
const angles=[[8.45,19,-19,55],[9,19,-18,55],[9.4,19,-16,55],[10.2,19,-11,54],[11.25,20,-8,53],[12.3,21,-7,52],[13,22,-11,51],[13.7,22,-20,51],[14.45,21,-36,52],[15.4,20,-50,52],[16.75,17,-49,53],[18.1,9,-41,54],[19.5,-8,-34,56],[21,-23,-28,59],[22.5,-38,-23,61],[23.5,-42.8,-21.4,61.37],[24.1,-43.9,-20.95,61.47],[24.7,-44.25,-20.77,61.50],[26,-44.48,-20.65,61.52]];
export function flight(t){
 const r=Math.exp(spline(radii,t)[0]),pos=point(r),[yaw,pitch,fov]=spline(angles,t);
 const post={eye:pos,aim:aim(pos,yaw,pitch),fov};
 if(t>=9.4)return post;
 const p=sample(near,t);if(t<=9)return p;
 const u=ease(9,9.4,t);return {eye:p.eye.map((x,k)=>x*(1-u)+pos[k]*u),aim:p.aim.map((x,k)=>x*(1-u)+post.aim[k]*u),fov:55};
}
