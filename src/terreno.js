/* Plano local en metros, +x este, +z sur. La capa de color es una
   interpretación gráfica, sin asignar usos agrícolas históricos a parcelas. */
import * as T from 'three';
export function azarInicial(seed = 1507) {
  let n = seed;
  return () => (n = (Math.imul(n, 1664525) + 1013904223) >>> 0) / 4294967296;
}

export function interpolar(base) {
  const alt = base.alt;
  return (x,z) => {
    const u = Math.max(0, Math.min(158.9999,(x+795)/10));
    const v = Math.max(0, Math.min(158.9999,(z+795)/10));
    const i = Math.floor(u), j = Math.floor(v), a = u-i, b = v-j;
    const k = j*160+i;
    return (alt[k]*(1-a)+alt[k+1]*a)*(1-b)+(alt[k+160]*(1-a)+alt[k+161]*a)*b;
  };
}

export function dentro(x,z,pts) {
  let flag = false;
  for(let i=0,j=pts.length-1;i<pts.length;j=i++){
    const [u,v] = pts[i], [a,b] = pts[j];
    if ((v>z)!==(b>z) && x<(a-u)*(z-v)/(b-v)+u) flag = !flag;
  }
  return flag;
}

export function labrar(base,altura) {
  const rnd = azarInicial(), pick = a=>a[Math.floor(rnd()*a.length)];
  const map = document.createElement('canvas');
  const dim = 3072;
  map.width = map.height = dim;
  const g = map.getContext('2d',{alpha:false});
  g.translate(dim/2,dim/2);
  g.scale(dim/1600,dim/1600);
  const linea = pts=>{g.beginPath();for(const [x,z] of pts) g.lineTo(x,z)};
  const trazar = (pts,c,w)=>{linea(pts);g.strokeStyle=c;g.lineWidth=w;g.stroke()};
  const tierra = ['#b2a065','#bf9a58','#c3ac6f','#aa9253','#9e9c60','#958c4f','#c6a062','#b5995b','#ad9f65','#c4aa69','#9f8c5a','#d2b776'];
  g.fillStyle='#aa945e';g.fillRect(-800,-800,1600,1600);
  // Fajas sembradas sobre una meseta ondulada.
  g.save();g.rotate(-0.45);
  for(let x=-1200;x<1200;){
    const w=65+rnd()*150;
    let z=-1200, prev=0;
    while(z<1200){
      const h=35+rnd()*105, dy=(rnd()-.5)*36;
      const pol=[[x,z],[x+w,z+prev],[x+w,z+h+dy],[x,z+h]];
      linea(pol);g.closePath();g.fillStyle=pick(tierra);g.fill();
      g.strokeStyle='#75673c';g.lineWidth=0.85;g.stroke();
      g.save();g.clip();g.globalAlpha=.16;g.lineWidth=.55;
      const tipo = rnd()<.5;
      for(let j=0;j<w+h+80;j+=2.1){
        g.strokeStyle=pick(['#514e2e','#fff2c3','#f8eab2']);
        g.beginPath();
        if(tipo){g.moveTo(x,z-24+j);g.lineTo(x+w,z-24+j+dy)}
        else{g.moveTo(x+j,z-24);g.lineTo(x+j+4,z+h+24)}
        g.stroke();
      }
      g.restore();
      z+=h;prev=dy;
    }
    x+=w;
  }
  g.restore();
  linea(base.recinto);g.closePath();g.fillStyle='#bba370';g.fill();
  g.lineCap='round';g.lineJoin='round';
  for(let k=0;k<1100;k++){
    const x=rnd()*550-275,z=rnd()*500-250;
    if(!dentro(x,z,base.recinto)) continue;
    g.save();g.translate(x,z);g.rotate(-.43);
    g.fillStyle=pick(['#968b4c','#a4935d','#b0a062','#ac955a','#b79e65','#bca773','#c3ab73']);
    g.fillRect(-6,-4,7+rnd()*15,4+rnd()*9);g.restore();
  }
  const salidas = [
    [base.centros.vega,[-32,228],[-17,257],[5,329],[22,430],[8,573],[19,717],[38,810]],
    [base.centros.costana,[-236,-53],[-256,-40],[-296,-12],[-380,4],[-422,27],[-564,40],[-810,82]],
    [base.centros.fuente,[225,-168],[254,-189],[303,-242],[418,-317],[587,-465],[810,-654]],
    [[-380,4],[-472,-97],[-538,-149],[-551,-187],[-675,-357],[-835,-455]],
    [[-17,257],[-126,251],[-214,280],[-417,320],[-517,370],[-840,530]],
    [[-17,257],[73,202],[162,138],[212,104],[317,25],[466,-65],[572,-83],[810,-104]]];
  for(const [w,pts] of [...base.caminos,...salidas.map(p=>[5,p])]){
    trazar(pts,'#aa8b5a',w+1.5);trazar(pts,'#d7bd88',w);
    if(w>4) trazar(pts,'#c7ab73',.9);
  }
  for(const [x,z,rx,rz] of [[0,-11,42,37],[0,-51,28,12],[0,42,15,12]]){
    g.beginPath();g.ellipse(x,z,rx,rz,0,0,Math.PI*2);g.fillStyle='#d5bc8a';g.fill();
  }
  // Sombras de contacto de la maqueta.
  for(const [x,z,w,d,a] of base.casas){
    g.save();g.translate(x,z);g.rotate(a);
    for(let i=4;i>=1;i--){
      g.fillStyle='rgba(50,35,16,0.12)';g.fillRect(-w/2-i,-d/2-i,w+2*i,d+2*i);
    }
    g.restore();
  }
  for(let i=0;i<3;i++)trazar([...base.recinto,base.recinto[0]],'rgba(62,46,26,.17)',3+i*2);
  const pix=g.getImageData(0,0,dim,dim);
  for(let i=0;i<pix.data.length;i+=4){
    const n=(rnd()-.5)*25;
    pix.data[i]+=n;pix.data[i+1]+=n;pix.data[i+2]+=n;
  }
  g.putImageData(pix,0,0);
  const texture=new T.CanvasTexture(map);
  texture.colorSpace=T.SRGBColorSpace;
  texture.anisotropy=4;
  const geo=new T.PlaneGeometry(1600,1600,160,160);
  geo.rotateX(-Math.PI/2);
  const pos=geo.attributes.position;
  // Solo fuera del recorte de la villa, prolongar el paisaje hasta la bruma.
  const expand=n=>n+Math.sign(n)*Math.pow(Math.max(Math.abs(n)-650,0)/150,2)*880;
  for(let i=0;i<pos.count;i++){
    const x=expand(pos.getX(i)),z=expand(pos.getZ(i));
    const r=Math.max(Math.abs(x),Math.abs(z));
    const far=Math.min(1,Math.max(0,(r-670)/300));
    const h=altura(x,z)+far*(Math.sin(z/108+x/213)*7+Math.sin(x/61+z/95)*4);
    pos.setXYZ(i,x,h,z);
  }
  geo.computeVertexNormals();
  const mesh=new T.Mesh(geo,new T.MeshLambertMaterial({map:texture}));
  mesh.name='Meseta y caminos';mesh.receiveShadow=true;
  return mesh;
}
