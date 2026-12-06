export default page=>page.evaluate(()=>{
const obj=shotView.content.getObjectByName('rb.glazing-z15.38-1');
const mat=obj.material[1].clone();obj.material[1]=mat;
const draw=window.originalSimplePose??window.simplePose;window.originalSimplePose=draw;
window.simplePose=(p,t)=>{let distance=Math.abs(p.eye[2]-(15.05+.026*p.eye[0]));let f=Math.max(0,Math.min(1,(distance-.40)/2.35));mat.opacity=.085*f*f*(3-2*f);return draw(p,t)};return 'glass calibrated';
});
