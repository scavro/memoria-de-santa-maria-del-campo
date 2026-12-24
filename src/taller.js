import * as T from 'three';
import {azarInicial, dentro} from './terreno.js';

/* Cada pieza se dibuja en su sistema local. Compactamos todas las caras
   en un único lote por material, incluso en equipos sin GPU dedicada. */
export function levantar(base, y) {
  const pos=[],col=[], cache=new Map();
  const rnd=azarInicial(1269), pick=a=>a[Math.floor(rnd()*a.length)];
  const PI=Math.PI, cs=Math.cos, sn=Math.sin;
  let ox=0,oy=0,oz=0,ang=0,ca=1,sa=0;
  function site(x,z,a,h) {ox=x;oz=z;oy=h??y(x,z);ang=a;ca=cs(a);sa=sn(a)}
  function at(x,h,z,r,func) {
    const saved=[ox,oz,ang,oy];
    site(ox+x*ca-z*sa,oz+x*sa+z*ca,ang+r,oy+h);
    func();site(...saved);
  }
  function v([x,h,z]){pos.push(ox+x*ca-z*sa,oy+h,oz+x*sa+z*ca)}
  function face(color,a,b,c,d){
    if(!cache.has(color))cache.set(color,new T.Color(color));
    const {r,g,b:blue}=cache.get(color);
    v(a);v(b);v(c);col.push(r,g,blue,r,g,blue,r,g,blue);
    if(d){v(a);v(c);v(d);col.push(r,g,blue,r,g,blue,r,g,blue)}
  }
  // Cara superior y cuatro fachadas. La base queda enterrada.
  function box(x,z,w,d,b,t,color,top=color) {
    const x0=x-w/2,x1=x+w/2,z0=z-d/2,z1=z+d/2;
    const A=[x0,t,z0],B=[x1,t,z0],C=[x1,t,z1],D=[x0,t,z1];
    const a=[x0,b,z0],e=[x1,b,z0],f=[x1,b,z1],g=[x0,b,z1];
    face(top,A,D,C,B);
    face(color,a,A,B,e);face(color,e,B,C,f);face(color,f,C,D,g);face(color,g,D,A,a);
  }
  function pane(x,z,w,b,t,color){
    face(color,[x-w/2,b,z],[x+w/2,b,z],[x+w/2,t,z],[x-w/2,t,z])
  }
  function cone(x,z,r,R,b,t,n,color,alt=color) {
    const ring=(i,h,rad)=>[x+rad*cs(2*PI*i/n),h,z+rad*sn(2*PI*i/n)];
    for(let i=0;i<n;i++) {
      const cc=i%3?color:alt;
      const a=ring(i,b,r),b1=ring(i,t,R),c=ring(i+1,t,R),d=ring(i+1,b,r);
      if(R){face(cc,a,b1,c,d);face(color,b1,[x,t,z],c)}
      else face(cc,a,b1,d);
    }
  }
  function tejado(x,z,w,d,b,alto,pared,teja,hip=0) {
    const u=x-w/2,v=x+w/2,l=z-d/2,r=z+d/2,h=b+alto;
    const A=[u+hip,h,z],B=[v-hip,h,z];
    const a=[u,b,l],p=[v,b,l],q=[v,b,r],s=[u,b,r];
    face(teja,A,B,p,a);face(teja,B,A,s,q);
    face(hip?teja:pared,a,s,A);face(hip?teja:pared,q,p,B);
    box(x,z,w-hip*2+.05,.19,h-.015,h+.105,'#965336');
  }
  const clay=['#ac5834','#a05634','#be6840','#b6633a','#9d4c30','#95482e','#c4794a','#a35338','#894932','#b9633b'];
  const walls=['#cfb28a','#d7bb8e','#c2a277','#cfaa78','#e1c79f','#be956d','#b89c7a','#d3c09d','#c39e73','#d4b28c'];
  const dark='#392b23', wood='#644026',rock='#9a8061',sand='#d6b98a',stone='#c3a475', light='#e9cd9f',rust='#a35733';
  function vivienda(w,d,conCordon=false){
    const high=conCordon||rnd()>.47;
    const b=conCordon?7.2:(high?5.4:3.1)+rnd()*.85;
    const mat=conCordon?sand:pick(walls),roof=pick(clay);
    box(0,0,w,d,-2,b,mat);
    box(0,0,w+.12,d+.12,-1.8,.52,rock);
    box(0,0,w+.26,d+.28,b-.22,b,wood);
    tejado(0,0,w+.58,d+.64,b,d*.27,mat,roof,rnd()<.24?d*.32:0);
    if(rnd()<.42){
      const x=w*(rnd()-.5)*.7;
      box(x,.65,.79,.78,b-.01,b+d*.29+.86,stone);
      box(x,.65,.97,.94,b+d*.29+.86,b+d*.29+1.09,rust);
    }
    const timber=high && !conCordon && rnd()<.24;
    for(const dir of [0,PI]){
      at(0,0,0,dir,()=>{
        const front=d/2+.065;
        const door=-w*.23;
        pane(door,front,1.5,-.4,2.38,wood);
        if(timber)pane(0,front+.001,w,2.87,3.1,wood);
        const n=Math.max(2,Math.floor(w/3.2));
        for(let i=0;i<n;i++){
          const x=w*((i+.5)/n-.5);
          if(timber)pane(x+w/n/2-.14,front,.18,2.85,b,wood);
          if(high){
            pane(x,front+.01,.89,b-2.15,b-.91,dark);
            pane(x,front+.013,1.13,b-2.26,b-2.09,rock);
          }
          if(x>.21*w)pane(x,front,.67,1.35,2.17,dark);
        }
        if(conCordon){
          pane(0,front+.02,2.7,-.32,3.35,stone);
          pane(0,front+.03,2.1,-.28,3.06,wood);
          for(const j of [-1,1])box(j*1.6,front+.1,.18,.18,.4,4.05,light);
          box(0,front+.1,3.45,.19,3.89,4.08,light);
          box(0,front+.1,.83,.3,4.15,5.25,rock);
        }
      });
    }
  }
  for(const [x,z,w,d,a] of base.casas){
    site(x,z,a);vivienda(w,d);
  }
  site(...base.centros.cordon,-.36);vivienda(14.1,10.8,true);
  // Dovelas y huecos. El paso central de las puertas está abierto.
  function arco(r,h,z,t,ancho,n=16,baseColor=light){
    for(let i=0;i<n;i++){
      const a=i*PI/n,b=(i+1)*PI/n;
      const p=(j,d,k)=>[d*cs(j),h+d*sn(j),k];
      const c=i%4?baseColor:sand;
      face(c,p(a,r,z),p(a,r+ancho,z),p(b,r+ancho,z),p(b,r,z));
      if(t>0){
        face(rock,p(a,r,z),p(b,r,z),p(b,r,z-t),p(a,r,z-t));
        face(c,p(a,r,z-t),p(a,r+ancho,z-t),p(b,r+ancho,z-t),p(b,r,z-t));
      }
    }
  }
  function ventana(z,w,b,h,mat=dark){
    const r=w/2;
    pane(0,z,w,b,b+h,mat);
    for(let j=0;j<12;j++)face(mat,[0,b+h,z],[r*cs(j*PI/12),b+h+r*sn(j*PI/12),z],[r*cs((j+1)*PI/12),b+h+r*sn((j+1)*PI/12),z]);
    arco(r,b+h,z+.035,0,.12,12);
    for(const s of [-1,1])pane(s*(r+.06),z+.025,.12,b,b+h,light);
    pane(0,z+.04,w+.4,b-.17,b,stone);
  }
  function porton(w,d,h,r){
    const p=(w-2*r)/2;
    for(const s of [-1,1])box(s*(p/2+r),0,p,d,-1.9,h,stone);
    const start=3.0;
    for(let i=0;i<16;i++){
      const x0=r*cs(i*PI/16),x1=r*cs((i+1)*PI/16);
      const h0=start+r*sn(i*PI/16),h1=start+r*sn((i+1)*PI/16);
      for(const f of [-d/2,d/2])face(stone,[x0,h0,f],[x1,h1,f],[x1,h,f],[x0,h,f]);
    }
    arco(r,start,d/2+.06,d+.12,.51);
    for(const r1 of [-1,1]){
      box(r1*(r+.25),0,.52,d+.13,-1.4,start,light);
      for(let j=0;j<3;j++)
        box(r1*(w/2-.21),0,.47,d+.13,j*3,j*3+.4,light);
    }
    box(0,0,w+.32,d+.3,h-.27,h+.08,sand);
    box(0,0,w-.55,d-.55,h,h+.13,rock);
    for(const side of [-1,1]){
      box(0,side*(d/2-.32),w,.64,h,h+.84,stone);
      box(side*(w/2-.32),0,.65,d,h,h+.84,stone);
      for(let k=0;k<=4;k++){
        box((w-1)*(k/4-.5),side*(d/2-.34),1.06,.7,h+.81,h+1.86,sand);
        if(k>0&&k<4)box(side*(w/2-.34),(d-1)*(k/4-.5),.7,1.08,h+.81,h+1.86,sand);
      }
      at(0,0,0,side>0?0:PI,()=>{
        for(const x of [-2.7,2.7])pane(x,d/2+.074,.26,6.65,7.65,dark);
        box(0,d/2+.31,2.2,.72,h-1.6,h+.12,rock);
        for(let i=-1;i<=1;i++)box(i*.74,d/2+.28,.42,.68,h-2.15,h-1.42,sand);
      });
    }
  }
  base.recinto.forEach(([x,z],i)=>{
    const [X,Z]=base.recinto[(i+1)%base.recinto.length];
    const len=Math.hypot(X-x,Z-z),a=Math.atan2(Z-z,X-x);
    const p=[0,10,20].includes(i)?4:0;
    const q=[9,19,base.recinto.length-1].includes(i)?4:0;
    for(let t=p;t<len-q;t+=4){
      const l=Math.min(4,len-q-t);
      site(x+(t+l/2)*cs(a),z+(t+l/2)*sn(a),a);
      box(0,0,l+.08,1.62,-2,1.3,rock);
      box(0,0,l+.07,1.41,1.22,4.38,pick(['#b5996b','#bda074','#bba273']));
      box(0,0,l+.06,1.62,4.34,4.65,'#bf9968');
    }
  });
  for(const [id,a,w,d,h] of [['vega',-.10,9.7,10.8,10.8],['costana',.74,9.6,8.2,9.75],['fuente',.93,9.55,8.4,10.5]]){
    site(...base.centros[id],a);porton(w,d,h,1.96);
  }
  // Asunción. El campanario anterior se propone expresamente como hipótesis.
  site(0,-10,.055, y(.5,-13.9)+.25);
  box(0,-1,50,21,-4,.71,rock);
  box(-2,0,38,19,.52,11.3,sand);
  for(const s of [-1,1]){
    tejado(-2,s*6.92,39,6,11.3,2.45,stone,rust);
    for(let i=-18;i<17;i+=5.5) {
      box(i,s*10,.98,1.55,.1,9.7,stone);
      box(i,s*9.58,.81,1.25,9.7,11.75,sand);
      at(i+2.55,0,s*9.55,s>0?0:PI,()=>ventana(.04,1.03,5.7,3.45));
    }
  }
  box(-2,0,39,9.35,7.8,15.2,sand);
  tejado(-2,0,40,10.55,15.12,3.36,stone,'#ae603d');
  box(8,0,13,28,0,14.7,stone);
  at(8,0,0,PI/2,()=>tejado(0,0,29,13.7,14.71,3.77,sand,'#b66944'));
  for(const s of [1,-1]){
    at(8,0,s*14,s>0?0:PI,()=>{
      for(let j=0;j<4;j++){
        const w=2.15+j*.32;
        arco(w,5,.06+j*.09,.08,.28,20,j%2?sand:light);
        for(const f of [-1,1])box(f*(w+.15),.14+j*.09,.28,.18,.38,5.02,light);
      }
      ventana(.045,4.27,.1,4.9,wood);
      for(let j=0;j<24;j++){
        const a=j*PI/12,b=(j+1)*PI/12;
        const P=(d,c)=>[d*cs(c),11.43+d*sn(c),.13];
        face('#46403a',P(.08,a),P(1.59,a),P(1.59,b),P(.08,b));
        face(light,P(1.59,a),P(1.9,a),P(1.9,b),P(1.59,b));
        if(j%2===0)face(stone,P(.11,a),P(1.58,a),P(1.58,a+.055),P(.11,a+.12));
      }
      for(const f of [-1,1])box(f*5.7,0,1.08,1.73,.11,13.85,light);
    });
  }
  cone(17.5,0,8.59,8.59,.54,13.3,8,sand,stone);
  cone(17.5,0,9,.12,13.3,17.4,8,rust,'#bc734b');
  for(let i=-2;i<=2;i++) {
    const a=i*PI/4;
    at(17.5+8.54*cs(a),0,8.54*sn(a),a,()=>box(.01,0,1.65,1.12,-.54,12.76,light));
  }
  for(let i=-2;i<2;i++) {
    const a=(i+.5)*PI/4;
    at(17.5+7.98*cs(a),0,7.98*sn(a),a-PI/2,()=>ventana(.02,1.22,5.85,5.3));
  }
  at(-22,0,0,0,()=>{
    box(0,0,9,9,-1.22,16.3,stone);
    for(let i=0;i<4;i++) at(0,0,0,i*PI/2,()=>{
      box(0,0,9.28,9.28,15.98,16.58,light);
      for(const v of [-1,1]) {
        box(v*4.03,0,.87,9.47,.5,16.1,sand);
        at(2.03*v,0,0,0,()=>ventana(4.53,.61,9.3,2.41));
      }
      for(const v of [-3.87,0,3.87])box(v,4,.99,1.16,16.3,22.64,sand);
      for(const v of [-1.94,1.94])at(v,0,0,0,()=>{
        arco(1.45,20.68,4.59,1.2,.59,12,sand);
        cone(0,3.88,.8,.42,18.42,19.63,10,'#66513b');
        box(0,3.88,.18,.18,19.45,21.98,wood);
        box(0,4.03,3.08,1.09,22.06,22.73,stone);
      });
    });
    box(0,0,9.61,9.61,22.44,23.01,light);
    tejado(0,0,10.18,10.18,23,4.13,sand,'#944933',4.98);
    box(0,0,.17,.17,26.8,29.3,dark);
    box(0,0,1.53,.18,28.42,28.58,dark);
  });
  // Claustro. Las galerías se completan por analogía para esta vista.
  for(const s of [-1,1]) {
    at(-9,0,-16+s*6.9,0,()=>{
      tejado(0,0,23,4.8,6.8,1.42,stone,rust);
      for(let i=-10;i<=10;i+=2.5)box(i,0,.48,1.1,-.44,6.9,stone);
      box(0,0,22.75,4.7,5.8,6.85,sand);
    });
    at(-9+s*9.5,0,-15.9,PI/2,()=>{
      tejado(0,0,15,4.5,6.7,1.42,stone,rust);
      for(let i=-6;i<=6;i+=2.4)box(i,0,.48,1.1,-.44,6.82,stone);
      box(0,0,15,4.2,5.8,6.82,sand);
    });
  }
  // Árboles de labranza, con troncos, copas y formas de distinta altura.
  function tree(x,z,size){
    site(x,z,0);
    const tall=rnd()<.28;
    const c=pick(['#536039','#6f743c','#3e5537','#717743','#718044','#525e32','#82904d']);
    const h=size*(tall?1.26:.73);
    cone(0,0,.25,.18,-.54,h*.72,5,wood);
    const r=size*(tall?.17:.38);
    cone(0,0,r*.60,r,h*.4,h*.67,7,c);
    cone(0,0,r,.63*r,h*.67,h*.97,7,c);
    cone(0,0,.63*r,0,h*.97,h*1.18,7,c);
  }
  for(let i=0;i<270;i++){
    const x=(rnd()-.5)*1390,z=(rnd()-.5)*1360;
    if(dentro(x,z,base.recinto))continue;
    for(let j=0,n=rnd()*8;j<n;j++)tree(x+5*j+rnd()*3,z-2*j+rnd()*4,5+7*rnd());
  }
  const clear=(x,z)=>base.casas.every(([u,v,w,d])=>(x-u)**2+(z-v)**2>(Math.max(w,d)*.58+2)**2);
  for(let i=0;i<1100;i++){
    const x=rnd()*500-250,z=rnd()*420-210;
    if(Math.hypot(x,z)<43||!dentro(x,z,base.recinto)||!clear(x,z))continue;
    if(base.caminos.some(([,pts])=>pts.slice(1).some(([u,v],k)=>{
        const [a,b]=pts[k],dx=u-a,dz=v-b,f=Math.min(1,Math.max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz||1)));
        return (a+dx*f-x)**2+(b+dz*f-z)**2<18;
    })))continue;
    tree(x,z,4.5+6*rnd());
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(col,3));geo.computeVertexNormals();
  const material=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
  // El mortero y los tejados se dibujan en metros. Se atenúan a distancia
  // para no producir patrones de moiré durante el movimiento de la cámara.
  material.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 parcela;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>','#include <begin_vertex>\nparcela=position;');
    shader.fragmentShader='varying vec3 parcela;\n'+shader.fragmentShader.replace(
      '#include <color_fragment>',`
      #include <color_fragment>
      vec3 n=normalize(cross(dFdx(parcela),dFdy(parcela)));
      float lejos=1.0-smoothstep(0.10,0.65,length(fwidth(parcela)));
      vec3 k=diffuseColor.rgb;
      if(k.r > 0.21 && k.g < k.r * 0.45 && abs(n.y)>.35){
        vec2 lateral=normalize(n.zx*vec2(1.,-1.)+vec2(.0001));
        float fila=parcela.y*5.0;
        float teja=dot(lateral,parcela.xz)*3.95;
        float grano=fract(52.982*fract(dot(floor(vec2(fila,teja)),vec2(0.06711,0.005838))));
        diffuseColor.rgb*=0.92+lejos*(.14*sin(teja*6.283185)+.16*grano-.23*step(.91,fract(fila)));
      }else if(k.r>0.23 && abs(n.y)<.2){
        float hilera=parcela.y*2.35;
        float pieza=(parcela.x+parcela.z)*1.17+mod(floor(hilera),2.)*.5;
        float tono=fract(52.982*fract(dot(floor(vec2(hilera,pieza)),vec2(0.06711,0.005838))));
        float juntas=max(step(.95,fract(hilera)),step(.962,fract(pieza)));
        diffuseColor.rgb*=.965+lejos*(tono*.103-juntas*.14);
      }
    `);
  };
  const mesh=new T.Mesh(geo,material);
  mesh.name='Maqueta interpretativa hacia 1507';mesh.castShadow=mesh.receiveShadow=true;
  return mesh;
}
