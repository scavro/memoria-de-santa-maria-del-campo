// Plano del documental y vistas para equipos sin WebGL.
import {chromium} from 'playwright';
import fs from 'node:fs/promises';
import {resolve} from 'node:path';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
const b=await chromium.launch({channel:process.env.CANAL || 'chrome',headless:true,args:['--enable-unsafe-swiftshader']});
const page=await b.newPage({viewport:{width:1920,height:1080}});
page.on('pageerror',err=>console.error(err.message));
page.on('console',m=>{if(m.type()==='error')console.error(m.text())});
try{
  await page.setContent('<style>*{margin:0}canvas{display:block;width:1920px;height:1080px}</style><canvas></canvas>');
  for(const path of ['web/mapas/base.js','web/js/villa.js'])await page.addScriptTag({path:resolve(path)});
  console.log('Triángulos',await page.evaluate(()=>{window.v=abrirVilla(document.querySelector('canvas'),{cine:true});return v.stats()}));
  const frame=async (id,t)=>Buffer.from(await page.evaluate(({id,t})=>{
    if(id==='cine') v.film(t);else v.look(id,false);
    return document.querySelector('canvas').toDataURL('image/jpeg',.965).split(',')[1];
  },{id,t}),'base64');
  if(!process.argv.includes('--solo-video')){
    for(const id of ['general','iglesia','fuente','costana','vega','cordon','plaza','cenital']){
      await fs.writeFile('web/mapas/'+id+'.jpg',await frame(id,0));
    }
    await fs.mkdir('.trabajo/pruebas',{recursive:true});
    for(const i of [0,.5,1])await fs.writeFile('.trabajo/pruebas/cine'+i+'.jpg',await frame('cine',i));
  }
  if(process.argv.includes('--video')||process.argv.includes('--solo-video')){
    const ff=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate','25','-f','image2pipe','-vcodec','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an','-vcodec','libx264','-threads','5','-preset','medium','-crf','15','-movflags','+faststart','video/vista1507.mp4'],{stdio:['pipe','ignore','inherit']});
    const wait=once(ff,'exit');
    for(let i=0;i<200;i++){
      const buf=await frame('cine',i/199);
      if(!ff.stdin.write(buf))await once(ff.stdin,'drain');
      if(i%25===0)console.log(i,'/ 200');
    }
    ff.stdin.end();
    if((await wait)[0]!==0)throw new Error('Error de codificación');
  }
}finally{await b.close()}
