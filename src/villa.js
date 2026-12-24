import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {interpolar,labrar} from './terreno.js';
import {levantar} from './taller.js';

// Los fotogramas del documental y la vista interactiva comparten geometría.
window.abrirVilla = function abrirVilla(canvas, {cine=false,onMove=()=>{}}={}) {
  const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:cine});
  renderer.setPixelRatio(cine?1:Math.min(window.devicePixelRatio || 1,1.7));
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFSoftShadowMap;
  const scene=new T.Scene(), camera=new T.PerspectiveCamera(39,1,.65,3000);
  const base=window.VILLA_BASE, y=interpolar(base);
  scene.background=new T.Color('#dfd9c6');
  scene.fog=new T.Fog('#dfd9c6',450,1330);
  const sky=new T.HemisphereLight('#d6e5fc','#d2a985',1.55);scene.add(sky);
  const sol=new T.DirectionalLight('#fff0d6',2.85);
  sol.position.set(-400,344,202);sol.castShadow=true;
  const s=sol.shadow;
  s.mapSize.set(cine?4096:2048,cine?4096:2048);
  Object.assign(s.camera,{left:-344,right:344,top:330,bottom:-330,near:80,far:1150});
  s.camera.updateProjectionMatrix();s.normalBias=.19;s.bias=-.00015;
  scene.add(sol,sol.target);
  const terrain=labrar(base,y), villa=levantar(base,y);
  scene.add(terrain,villa);
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.needsUpdate=true;
  const orbit=new OrbitControls(camera,canvas);
  orbit.minPolarAngle=.04;orbit.maxPolarAngle=Math.PI*.455;
  orbit.minDistance=24;orbit.maxDistance=885;
  orbit.enablePan=true;orbit.screenSpacePanning=false;orbit.zoomSpeed=.8;
  orbit.enableDamping=false;orbit.maxTargetRadius=330;orbit.cursor.set(0,25,0);
  const stops={
    general:[0,0,8,465,457,138],
    iglesia:[0,-10,11,91,51,-37],
    cordon:[-54,100,4,43,23,17],
    fuente:[206.6,-155.3,4,-42,24,44],
    costana:[-226.7,-59.1,4,43,23,-47],
    vega:[-35,213.5,4,54,23,8],
    plaza:[2,-48,6,-65,38,33],
    cenital:[0,0,0,31,703,0]
  };
  const labels=[['iglesia',-13,-10,32],['cordon',-54,100,13],['vega',-35,213,15],['fuente',207,-155,15],['costana',-227,-59,15],['plaza',2,-51,9]];
  let moving=0,rotation=0, width=0,height=0, dead=false,mode='general';
  function draw(){
    if(dead||!width||!height)return;
    renderer.render(scene,camera);
    if(cine)return;
    const points=labels.map(([id,x,z,h])=>{
      const v=new T.Vector3(x,y(x,z)+h,z).project(camera);
      return {id,x:(v.x+1)*width/2,y:(1-v.y)*height/2,visible:Math.abs(v.z)<1};
    });
    onMove(points,orbit.getAzimuthalAngle(),mode,orbit.getDistance());
  }
  function resize(w,h){
    width=Math.round(w||canvas.clientWidth);height=Math.round(h||canvas.clientHeight);
    if(!width||!height)return;
    renderer.setSize(width,height,false);
    camera.aspect=width/height;
    camera.fov=cine?36:camera.aspect<1?51:39;
    camera.updateProjectionMatrix();
    draw();
  }
  function stop(){
    cancelAnimationFrame(moving);moving=0;
    cancelAnimationFrame(rotation);rotation=0;
  }
  function look(id,animate=true) {
    stop();mode=id;
    const [x,z,h,d,up,dx]=stops[id];
    let fact=!cine&&camera.aspect<1.17&&id==='general'?1.12:1;
    const target=new T.Vector3(x,y(x,z)+h,z);
    const off=new T.Vector3(dx,up,d).multiplyScalar(fact);
    const from=orbit.target.clone();
    const A=new T.Spherical().setFromVector3(camera.position.clone().sub(from));
    const B=new T.Spherical().setFromVector3(off);
    let delta=B.theta-A.theta;
    delta-=Math.round(delta/(Math.PI*2))*Math.PI*2;
    const start=performance.now();
    const tick=now=>{
      const t=animate?Math.min(1,(now-start)/930):1;
      const e=t*t*(3-2*t);
      orbit.target.lerpVectors(from,target,e);
      camera.position.setFromSphericalCoords(A.radius+(B.radius-A.radius)*e+Math.sin(Math.PI*e)*Math.min(70,from.distanceTo(target)*.29),A.phi+(B.phi-A.phi)*e,A.theta+delta*e).add(orbit.target);
      camera.lookAt(orbit.target);orbit.update();draw();
      if(t<1)moving=requestAnimationFrame(tick);
    };
    tick(start);
  }
  function step(axis,value){
    stop();
    const s=new T.Spherical().setFromVector3(camera.position.clone().sub(orbit.target));
    if(axis==='dist')s.radius*=value;
    if(axis==='giro')s.theta+=value;
    if(axis==='vertical')s.phi+=value;
    camera.position.setFromSpherical(s).add(orbit.target);
    orbit.update();draw();
  }
  function film(t){
    stop();
    camera.position.set(-102+188*t,145-47*t,278-134*t);
    camera.lookAt(-4+4*t,33+4*t,-12);
    draw();
  }
  function spin(){
    stop(); let last=performance.now();
    const loop=t=>{
      const vec=camera.position.clone().sub(orbit.target);
      vec.applyAxisAngle(new T.Vector3(0,1,0),Math.min(60,t-last)*.00014);
      camera.position.copy(orbit.target).add(vec);last=t;
      orbit.update();
      rotation=requestAnimationFrame(loop);
    };
    rotation=requestAnimationFrame(loop);
  }
  if(!cine){
    orbit.addEventListener('change',draw);
    orbit.addEventListener('start',stop);
  }
  const obs=new ResizeObserver(()=>{if(!cine)resize()});
  if(!cine)obs.observe(canvas);
  resize(cine?1920:null,cine?1080:null);look('general',false);
  function close(){
    dead=true;stop();obs.disconnect();orbit.dispose();
    terrain.geometry.dispose();terrain.material.map.dispose();terrain.material.dispose();
    villa.geometry.dispose();villa.material.dispose();sol.shadow.dispose();renderer.dispose();
  }
  return {look,step,spin,stop,film,resize,close,draw,stats:()=>renderer.info.render.triangles};
};
