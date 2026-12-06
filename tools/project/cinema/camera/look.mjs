export default async page=>page.evaluate(async()=>{
const T=window.T,v=shotView,wall=v.content.getObjectByName('rb.wall-a211-1'),mat=wall.material[0];
if(!window.wallOriginal)window.wallOriginal=mat.map;
const source=wallOriginal.image,poster=document.createElement('canvas');poster.width=3200;poster.height=2248;
const ctx=poster.getContext('2d');ctx.scale(8,8);ctx.drawImage(source,0,0,400,281);
// Restore the lettering at the resolution of the hero lens, following the surveyed wall artwork.
const ref=document.createElement('canvas');ref.width=400;ref.height=281;const rr=ref.getContext('2d');rr.drawImage(source,0,0);const px=rr.getImageData(0,0,400,281),old=px.data.slice();
for(let y=46;y<119;y++)for(let x=34;x<214;x++){let u=(y-46)/73;let edge=Math.min(1,(x-34)/8,(214-x)/8,(y-46)/6,(119-y)/7);for(let k=0;k<3;k++){let a=old[(44*400+x)*4+k],b=old[(121*400+x)*4+k],i=(y*400+x)*4+k;px.data[i]=Math.round(old[i]*(1-edge)+edge*((1-u)*a+u*b))}}
rr.putImageData(px,0,0);ctx.drawImage(ref,0,0);ctx.lineCap='round';ctx.lineJoin='round';
ctx.strokeStyle='#223a5a';ctx.lineWidth=1.65;ctx.beginPath();ctx.moveTo(46,75);ctx.bezierCurveTo(52,75,54,59,60,63);ctx.bezierCurveTo(63,65,66,82,72,80);ctx.bezierCurveTo(78,78,79,62,85,63);ctx.bezierCurveTo(91,65,93,74,98,75);ctx.stroke();ctx.lineWidth=3.6;ctx.beginPath();ctx.moveTo(46.5,75);ctx.bezierCurveTo(55,56,54,87,60,86);ctx.bezierCurveTo(65,86,66,56,72,57);ctx.bezierCurveTo(78,57,79,87,86,86);ctx.bezierCurveTo(91,85,90,64,97.5,75);ctx.stroke();
function textFit(s,x,y,w,size,weight){ctx.save();ctx.font=weight+' '+size+'px Arial';ctx.fillStyle='#171d24';ctx.translate(x,y);ctx.scale(w/ctx.measureText(s).width,1);ctx.fillText(s,0,0);ctx.restore()}
textFit('ChronoAI',105,81,96,23,700);textFit('Build for what comes next.',46,107,155,13.7,650);
const texture=new T.CanvasTexture(poster);texture.colorSpace=T.SRGBColorSpace;texture.anisotropy=12;mat.map=texture;mat.emissiveMap=texture;mat.needsUpdate=true;
// A compact wheeled service companion shares the lounge with the published humanoid.
if(!window.serviceBot){
 const chassis=new T.Group();const white=new T.MeshStandardMaterial({color:0xe5edf0,metalness:.45,roughness:.25});const dark=new T.MeshStandardMaterial({color:0x223541,metalness:.55,roughness:.3});const lens=new T.MeshStandardMaterial({color:0x183748,emissive:0x0c5267,roughness:.15});function oval(x,y,z,w,h,d,m){const mesh=new T.Mesh(new T.SphereGeometry(1,36,24),m);mesh.position.set(x,y,z);mesh.scale.set(w,h,d);chassis.add(mesh)}
 oval(0,.245,0,.215,.195,.19,white);oval(0,.175,0,.222,.060,.197,dark);oval(0,.43,0,.095,.115,.10,dark);oval(0,.52,.025,.23,.15,.16,white);oval(0,.528,.136,.18,.089,.057,dark);for(const x of [-.087,.087])oval(x,.543,.183,.034,.021,.012,lens);for(const x of [-.172,.172])for(const z of [-.099,.10])oval(x,.080,z,.059,.084,.08,dark);
 chassis.position.set(2.44,.004,13.29);chassis.rotation.y=.37;v.scene.add(chassis);window.serviceBot=chassis;
}
const art=document.createElement('canvas');art.width=1536;art.height=816;let a=art.getContext('2d');let bg=a.createLinearGradient(0,0,1536,816);bg.addColorStop(0,'#152d46');bg.addColorStop(.53,'#255365');bg.addColorStop(1,'#101f38');a.fillStyle=bg;a.fillRect(0,0,1536,816);
for(let j=0;j<165;j++){a.beginPath();for(let x=0;x<=1540;x+=5){let u=x/1536,y=485+135*Math.sin(6*u+j*.009)+59*Math.sin(10*u-j*.009)+(j-80)*(.35+.68*Math.sin(2.8*u)**2);if(!x)a.moveTo(x,y);else a.lineTo(x,y)}a.strokeStyle='rgba('+Math.round(101+j*.53)+','+Math.round(169+j*.13)+',199,'+(.14+.34*Math.sin(j/165*Math.PI))+')';a.lineWidth=1.1;a.stroke()}
let at=new T.CanvasTexture(art);at.colorSpace=T.SRGBColorSpace;at.anisotropy=12;for(const [,m] of screens){m.material.map=at;m.material.needsUpdate=true}
return 'sign, LED artwork and companion ready';
});
