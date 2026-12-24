import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';

const base = new URL(process.argv[2] || pathToFileURL(resolve('index.html')));
const browser = await chromium.launch({channel:process.env.CANAL || 'chrome',args:['--disable-webgl']});
const incidencias = [];
async function comprobar(p, estado) {
  const fallos = await p.evaluate(async () => {
    const {violations} = await axe.run(document, {runOnly:{type:'tag',
      values:['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice']}});
    return violations.map(v=>[v.id, v.nodes.map(n => n.target), v.nodes[0].failureSummary]);
  });
  if(fallos.length) incidencias.push([estado, p.viewportSize().width, fallos]);
  assert(await p.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1),estado);
}
try {
  for (const width of [1400,375]) {
    const p = await browser.newPage({viewport:{width,height:820},reducedMotion:'reduce'});
    p.setDefaultTimeout(25000);
    p.on('pageerror', e => incidencias.push(e.message));
    await p.goto(base.href);
    await p.addScriptTag({path:'node_modules/axe-core/axe.min.js'});
    await comprobar(p, 'Inicio');
    await p.click('.buscar');
    assert(await p.locator('#q').evaluate(e => e === document.activeElement));
    await comprobar(p, 'Buscador');
    await p.fill('#q','Retortillo');await p.click('[data-registro="pares-retortillo"]');
    await comprobar(p, 'Ficha de catálogo');
    await p.keyboard.press('Escape');
    await p.locator('#villa').scrollIntoViewIfNeeded();
    await p.waitForSelector('canvas[hidden]',{state:'attached'});
    assert.match(await p.textContent('#estado3d'),/sin WebGL/);
    assert.equal(await p.locator('.mandos button:visible').count(),1);
    const paradas = p.locator('#lugares button');
    assert.equal(await paradas.count(),8);
    for(const parada of await paradas.all()){
      await parada.click();
      const etiqueta = await parada.getAttribute('data-parada');
      const imagen = p.locator('.alternativa');
      await imagen.evaluate(img=>img.decode());
      assert.equal(await imagen.getAttribute('src'),'web/mapas/'+etiqueta+'.jpg');
      assert(await imagen.isVisible());
      assert.equal(await parada.getAttribute('aria-pressed'),'true');
    }
    await comprobar(p, 'Ocho vistas sin WebGL');
    await p.goto(new URL('archivo/index.html#catalogo',base).href);
    await p.addScriptTag({path:'node_modules/axe-core/axe.min.js'});
    await comprobar(p,'Lectura');
    assert.equal(await p.locator('#catalogo article').count(),15);
    await p.close();
    console.log(width,'px · teclado, catálogo, vistas sin WebGL y edición de lectura');
  }
  assert.deepEqual(incidencias,[]);
  console.log('Sin incidencias en los controles automáticos de accesibilidad');
} finally { await browser.close(); }
