import {chromium} from 'playwright';
import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
const url=process.argv[2]||pathToFileURL(resolve('index.html')).href;
const out='.trabajo/pruebas/';
await fs.mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:process.env.CANAL||'chrome',headless:true,args:['--enable-unsafe-swiftshader']});
const errors=[];
try {
 for(const [w,h] of [[1440,900],[390,844],[320,760],[1024,768]]){
  const p=await browser.newPage({viewport:{width:w,height:h},reducedMotion:'reduce',isMobile:w<600,hasTouch:w<600});
  p.setDefaultTimeout(url.startsWith('https:')?30000:12500);
  p.on('pageerror',e=>{errors.push(e.message);console.log('Error JS',e.message)});
  p.on('response',r=>{if(r.status()>=400)errors.push([r.status(),r.url()])});
  p.on('console',m=>{if(m.type()==='error')console.log('Consola',m.text().slice(0,200))});
  await p.goto(url,{waitUntil:'load',timeout:45000});
  await p.evaluate(()=>document.fonts.ready);
  await p.screenshot({path:out+'inicio'+w+'.jpg',quality:90});
  console.log(w, await p.evaluate(()=>[document.documentElement.scrollWidth,document.querySelectorAll('.epocas button').length,document.querySelectorAll('#biografias details').length]));
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  assert.equal(await p.locator('.epocas button').count(),8);
  if(w===320||w===1024){await p.close();continue}
  await p.locator('.buscar').click();await p.fill('#q','nadaXYZ');assert.equal(await p.locator('.resultado').count(),0);
  await p.click('#limpia');await p.fill('#q','SILOE');
  await p.locator('.resultado').first().click();await p.waitForSelector('#volver:visible');await p.click('#volver');
  assert.equal(await p.inputValue('#q'),'SILOE');await p.keyboard.press('Escape');
  await p.locator('.buscar').click();await p.click('[data-tipo="pares"]');
  assert.equal(await p.locator('.resultado').count(),12);
  await p.click('#mas');assert.equal(await p.locator('.resultado').count(),15);
  await p.fill('#q','pinelo');await p.click('[data-registro="pares-pinelo"]');
  assert.match(await p.textContent('#contenido'),/INDIFERENTE,1961/);
  assert.match(await p.textContent('#contenido'),/pendiente leer/);
  await p.click('#volver');assert.equal(await p.inputValue('#q'),'pinelo');await p.keyboard.press('Escape');
  await p.click('.hitos [data-cap="2"]');assert.match(await p.textContent('#relato'),/Juana/);
  await p.click('#relato [data-ficha="mod-corte"]');assert(await p.locator('#visor .fuente a').count()>0);await p.click('#salir');
  if(w<600){await p.evaluate(()=>scrollTo(0,0));await p.click('#hamb');await p.click('#menu a[href="#villa"]')}
  else await p.click('#menu a[href="#villa"]');
  await p.waitForFunction(()=>window.document.querySelector('.alternativa').hidden || window.document.querySelector('canvas').hidden);
  assert(await p.evaluate(()=>document.querySelector('.alternativa').hidden),'No se inició WebGL');
  await p.screenshot({path:out+'mapa'+w+'.jpg',quality:86});
  for(const id of ['vega','cordon','iglesia','fuente','costana','plaza','cenital','general']){
    await p.click('#lugares [data-parada="'+id+'"]');
    assert(await p.isVisible('#detalle-lugar button'));
  }
  await p.click('[data-orden="ampliar"]');await p.click('[data-orden="cerca"]');await p.keyboard.press('Escape');
  assert.equal(await p.locator('.a-toda').count(),0);
  await p.click('[data-grupo="visitas"]');assert.match(await p.textContent('#biografias'),/Carlos I/);
  await p.click('[data-capa="minuta"]');await p.focus('#posicion');await p.keyboard.press('End');
  assert.equal(await p.inputValue('#posicion'),'100');
  await p.click('[data-serie="padron"]');assert.match(await p.textContent('#lectura'),/489/);
  await p.click('#transcripcion');assert.match(await p.textContent('#contenido'),/Escuderos/);await p.keyboard.press('Escape');
  for (const k of ['sal','floridablanca','madoz','gaceta']){
   await p.click('#galeria [data-imagen="'+k+'"]');
   await p.locator('#amplia img').evaluate(img=>img.decode());
   assert(await p.locator('.credito a').count());
   await p.click('#amplia');assert.equal(await p.getAttribute('#amplia','aria-pressed'),'true');
   await p.click('#contenido [data-ficha]');assert(await p.locator('#visor .fuente a').count()>0);
   await p.click('#salir');
  }
  await p.click('#album');assert.equal(await p.locator('.miniaturas button').count(),45);
  await p.locator('.miniaturas button').first().click();await p.click('#salir');
  await p.click('#fuentes');await p.keyboard.press('Escape');await p.click('#creditos');await p.keyboard.press('Escape');
  if(w===1440){
   await p.click('[data-tiempo="168"]');
   await p.waitForFunction(()=>document.querySelector('video').currentTime>168.02,null,{timeout:35000});
   const video=await p.evaluate(()=>{let v=document.querySelector('video');v.pause();v.textTracks[0].mode='showing';return [v.duration,v.videoWidth,v.videoHeight]});
   console.log('Vídeo',video);assert.equal(video[1],1920);assert(Math.abs(video[0]-272)<.1);
   await p.waitForFunction(()=>document.querySelector('video').textTracks[0].cues?.length>50);
  }
  await p.close();
 }
 assert.deepEqual(errors,[]);
 console.log('Pruebas web correctas');
} finally {await browser.close()}
