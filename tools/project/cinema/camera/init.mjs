export default async page=>page.evaluate(async()=>{
 const T=window.T=await import('/cinema-lib/three.module.js'),v=window.shotView;
 window.flowers=await (await import('/v9local/dressing.mjs')).dress(T,v);
 const planes=[];v.scene.traverse(o=>{if(o.isCSS3DObject){let m=o.parent.children.find(x=>x.isMesh);m.material.opacity=1;m.material.premultipliedAlpha=false;m.visible=true;m.material.color.set('#192b38');planes.push([o.element.title,m]);}}); window.screens=planes;
 v.grid.visible=false; v.camera.zoom=1; v.navigation.update=()=>{};v.controls.update=()=>{};v.liveScreens.render=()=>{};v.labels.render=()=>{};v.updateLabels=()=>{};
 v.renderer.setPixelRatio(1);v.renderer.setSize(1920,818,false);v.camera.aspect=1920/818;v.scene.updateMatrixWorld(true);
 window.simplePose=(p,t)=>{window.shotTime=130000+t*1000;let cam=v.camera;v.selectedShot=p.stage||'office';cam.position.fromArray(p.eye);v.controls.target.fromArray(p.aim);cam.up.fromArray(p.up||[0,1,0]);cam.lookAt(v.controls.target);cam.fov=p.fov||50;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);v.frame()};
 return {canvas:[v.renderer.domElement.width,v.renderer.domElement.height],screens:planes.map(([s,m])=>[s,m.geometry.parameters,m.matrixWorld.elements]),map:[...v.environment.map.reference.origin],cameraNear:v.camera.near,sky:Object.keys(v.broadcast)};
});
