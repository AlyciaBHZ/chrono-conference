const rad=Math.PI/180;
export const ease=(a,b,t)=>{const u=Math.max(0,Math.min(1,(t-a)/(b-a)));return u*u*u*(10+u*(-15+6*u))};
// Nonuniform time-parameterized Catmull–Rom, with one tangent shared by both spans.
export function spline(keys,t){
 let j=0;while(j<keys.length-2&&keys[j+1][0]<t)j++;
 const a=keys[j],b=keys[j+1],span=b[0]-a[0],u=Math.max(0,Math.min(1,(t-a[0])/span));
 const tangent=(i,k)=>{let p=keys[Math.max(0,i-1)],q=keys[Math.min(keys.length-1,i+1)];return(q[k]-p[k])/(q[0]-p[0])};
 return a.slice(1).map((x,k)=>x*(1-3*u*u+2*u**3)+b[k+1]*(3*u*u-2*u**3)+span*(tangent(j,k+1)*(u-2*u*u+u**3)+tangent(j+1,k+1)*(u**3-u*u)));
}
export function prepare(data){
 let prev=0;return data.map(([t,e,a,fov],i)=>{let [x,y,z]=a.map((v,k)=>v-e[k]),yaw=Math.atan2(x,z)/rad;
 if(i){while(yaw-prev>180)yaw-=360;while(yaw-prev< -180)yaw+=360}prev=yaw;
 return [t,...e,yaw,Math.atan2(y,Math.hypot(z,x))/rad,fov];})
}
export function sample(keys,t){const [x,y,z,yaw,pitch,fov]=spline(keys,t),dir=[Math.sin(yaw*rad)*Math.cos(pitch*rad),Math.sin(pitch*rad),Math.cos(yaw*rad)*Math.cos(pitch*rad)];return {eye:[x,y,z],aim:dir.map((v,k)=>[x,y,z][k]+v*1000),fov}}
const L=[8.91,1.995,5.244];
export const lobby=prepare([
 [0,[1.94,1.49,.37],[2.9,1.03,7.7],50],[3,[2.74,1.43,2.85],[2.62,.82,7.2],52],
 [5.7,[3.14,1.38,5.65],[2.67,.87,9.1],52],[7.15,[3.4,1.45,6.65],[4.75,1.14,8.4],51],
 [9.9,[3.96,1.56,6.74],[8.35,1.54,5.3],48],[11.7,[4.63,1.65,5.84],[8.75,1.75,5.31],41],
 [13.6,[5.08,1.72,4.76],L,31],[16,[5.32,1.77,4.08],L,22],[18.4,[5.46,1.78,3.96],L,21.5],
 [20.1,[5.15,1.72,4.47],[8.71,1.80,5.03],34],[22.1,[4.35,1.61,6.55],[7.09,1.45,3],53],
 [23.6,[3.64,1.56,9.1],[6.12,1.40,2.4],52],[25,[3.3,1.64,12.95],[3.91,1.4,7.2],53],
 [26.5,[3.15,1.50,15.48],[2.05,.74,13.3],55],[27.8,[-1.0,4.7,18.1],[3.8,1.35,12.1],56],
 [30,[-31,19,1],[9.5,3.1,25],55]]);
