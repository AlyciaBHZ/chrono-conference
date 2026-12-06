export function surface(T,src,{dayMap,wide,clouds,regional},R){
 const scene=new T.Group();
 const mat=src.material.clone(); const un=mat.uniforms;un.satellite={value:dayMap};un.wideMap={value:wide};un.cloudMap={value:clouds};un.detailMap={value:regional};un.holo={value:0};un.lowAir={value:1};const decl='uniform sampler2D satellite,detailMap,wideMap,cloudMap;uniform float holo,lowAir;';
 mat.fragmentShader=decl+mat.fragmentShader.replace('gl_FragColor=vec4(color,1.);',`
 vec3 surface=texture2D(satellite,chart).rgb;
 float lat=(chart.y-.5)*3.14159265;
 vec2 merc=vec2(chart.x,(1.-log(tan(.78539816+.5*lat))/3.14159265)*.5);
 vec2 major=(merc-vec2(.734375,.4375))/.109375;vec2 bMajor=min(major,1.-major);surface=mix(surface,texture2D(wideMap,vec2(major.x,1.-major.y)).rgb,smoothstep(0.,.22,min(bMajor.x,bMajor.y)));
 vec2 reg=(merc-vec2(.783203125,.4921875))/.009765625;
 vec2 border=min(reg,1.-reg);
 surface=mix(surface,texture2D(detailMap,vec2(reg.x,1.-reg.y)).rgb,smoothstep(0.,.32,min(border.x,border.y)));
 float cloud=texture2D(cloudMap,chart).r;surface=mix(surface,vec3(.75,.79,.82),.61*cloud*(1.-lowAir*.86));
 float mu=clamp(dot(normal,normalize(eye)),0.,1.);
 vec3 airBase=mix(vec3(.11,.22,.34),vec3(.34,.48,.58),lowAir);
 vec3 terrain=surface*(1.09+.19*daylight)+vec3(.009,.015,.018);
 terrain=mix(terrain,airBase,.12+.74*pow(1.-mu,5.));
 terrain+=vec3(.15,.32,.55)*pow(1.-mu,19.);
 gl_FragColor=vec4(mix(terrain,color,holo),1.);`);
 const globe=new T.Mesh(new T.SphereGeometry(1,560,420),mat);globe.scale.copy(src.scale).multiplyScalar(1/R);globe.quaternion.copy(src.getWorldQuaternion(new T.Quaternion()));scene.add(globe);
return {globe,un};
}
