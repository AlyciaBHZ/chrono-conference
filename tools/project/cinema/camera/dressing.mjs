// Executed in the capture tab. Reuse the published Flower Town basket and floral shapes.
export async function snapshot(space, address = location, request = fetch) {
 const path = '/api/public/spaces/' + encodeURIComponent(space);
 const share = new URLSearchParams(address.hash.replace(/^#/, '')).get('share');
 const get = async (url, options) => {
  const response = await request(url, options);
  if (!response.ok) throw Error(`Snapshot request for ${space} returned HTTP ${response.status}`);
  return response.json();
 };
 if (!share) return get(path + '/snapshot');
 const universe = address.pathname.match(/\/s\/([^/]+)/)?.[1];
 if (!universe) throw Error('Share URL has no universe');
 const query = 'universe=' + encodeURIComponent(universe);
 const options = {headers: {Authorization: 'Share ' + share}};
 const {seq} = await get(path + '/head?' + query, options);
 if (!Number.isSafeInteger(seq) || seq < 0) throw Error('Invalid snapshot sequence for ' + space);
 return get(path + '/snapshot?' + query + '&seq=' + seq, options);
}

export async function dress(T,v){
 const member=v.content.children.find(g=>g.name.endsWith('/flower-town'));
 const source=member?.children.find(g=>g.userData.entities?.some(x=>x.entity?.entityId==='cashier-basket'));
 if(!source)throw Error('Flower Town sample basket unavailable');
 const [shop,lobby]=await Promise.all(['flower-town','chronoai-lobby'].map(space=>snapshot(space)));
 const anchors=lobby.anchors.filter(a=>/^basket-\d\d$/.test(a.anchorId));
 if(anchors.length!==18)throw Error('Basket placements '+anchors.length);
 const flowers=shop.entities.filter(e=>['rose-white','rose-pink','hydrangea-blue','hydrangea-lilac','hydrangea-pink'].includes(e.id)).map(e=>{
  const group=new T.Group();
  for(const s of e.body.shape.children){
   if(s.material?.opacity&&s.material.opacity<1)continue;
   const geom=s.type==='lathe'?new T.LatheGeometry(s.profile.map(p=>new T.Vector2(...p)),12):new T.CylinderGeometry(s.type==='cone'?0:(s.radiusTop||s.radius),s.radius,s.height,12);
   const rgb=s.material.color;const mat=new T.MeshStandardMaterial({color:new T.Color('rgb('+rgb.join(',')+')'),roughness:.84});
   const mesh=new T.Mesh(geom,mat);mesh.position.fromArray(s.transform?.position||[0,0,0]);if(s.type!=='lathe')mesh.position.y+=s.height/2;group.add(mesh);
  }return group;
 });
 const all=new T.Group();v.scene.add(all);
 anchors.forEach((a,i)=>{
  const group=new T.Group();group.position.fromArray(a.position);group.position.y+=.012;all.add(group);
  const basket=source.clone(true);basket.position.set(0,0,0);basket.rotation.y=i*.7;basket.scale.setScalar(1.36);group.add(basket);
  for(let k=0;k<5;k++){const f=flowers[(i+k*2)%flowers.length].clone(true);
   f.position.set(k?Math.cos(k*1.57)*.12:0,.13,k?Math.sin(k*1.57)*.12:0);f.scale.setScalar(k?.86:1.14);f.rotation.y=i+k;group.add(f)}
 });
 return all;
}
