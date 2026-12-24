'use strict';
const lugares={
 general:['Vista general','La villa y su cerca','Las tres puertas conservadas y la posición del templo orientan el recorrido. La cerca de tapial y mampostería, los cultivos y las casas se han interpretado sobre el relieve y la trama actual. La maqueta no reproduce un plano de 1507.','med-tributos','tejados'],
 vega:['La Vega','Puerta de la Vega','También se conoce como puerta de Negrillos. Ese nombre recuerda a una aldea cuyos vecinos buscaron refugio en Santa María antes de 1335.','med-negrillos','vega'],
 cordon:['Casa del Cordón','La casa que señala la tradición','Un cordón de piedra distingue su fachada. La memoria local sitúa aquí el alojamiento de Juana. La documentación de la corte acredita su paso por la villa sin precisar dónde durmió.','mod-cordon','cordon-fachada'],
 iglesia:['La Asunción','El campanario anterior','En 1527, el contrato de Siloé exigía levantar la nueva torre en el lugar de la que ya existía. Suponemos que el campanario anterior ya se alzaba en 1507. Desconocemos su forma. Compara esta vista con el perfil actual.','mod-torre','perfil'],
 plaza:['La plaza','Un concejo con voz propia','Los acuerdos del concejo se autenticaban con su sello. En 1311, una trenza de algodón sujetaba al pergamino una imagen de cera de la Virgen con el Niño. La plaza se sitúa siguiendo la cartografía actual.','med-sello','plaza'],
 costana:['La Costana','Puerta de la Costana','En el lado de poniente se abre otra de las tres puertas conservadas. La forma de sus defensas en 1507 y la fecha en que desaparecieron algunos emblemas siguen abiertas a estudio.','mod-escudos','muralla'],
 fuente:['La Fuente','Puerta de la Fuente','En el extremo nordeste, una torre protege el paso. La cerca delimitaba la villa y permitía controlar sus accesos. La altura de los muros y los remates son aproximaciones.','con-excursion','fuente'],
 cenital:['Desde arriba','Los caminos de la villa','Desde arriba se distingue la relación de las puertas con las calles. La fotografía aérea de mediados del siglo XX ayuda a leer el contorno, aunque no permite reconstruir las casas medievales una por una.','con-parcelas','campos']
};
const panel=$('#visita'), canvas=$('#lienzo'), estado=$('#estado3d'), fija=$('.alternativa');
let modelo=null,actual='general',listo=false;
poner('#lugares',Object.entries(lugares).map(([k,a])=>'<button data-parada="'+k+'">'+a[0]+'</button>').join(''));
poner('#marcas',Object.keys(lugares).filter(k=>!['general','cenital','plaza'].includes(k)).map(k=>'<button hidden data-parada="'+k+'">'+lugares[k][0]+'</button>').join(''));
function situar(puntos,giro,modo,dist){
  $('.rumbo i').style.transform='rotate('+-giro+'rad)';
  const rects=[];
  for(const p of puntos){
    const b=$('#marcas [data-parada="'+p.id+'"]');if(!b)continue;
    b.hidden=dist<285||!p.visible||p.y<53||p.y>canvas.clientHeight-53||p.x<58||p.x>canvas.clientWidth-63;
    if(b.hidden)continue;
    b.style.left=p.x+'px';b.style.top=p.y-12+'px';
    const r=b.getBoundingClientRect();
    if(rects.some(a=>a.right>r.left-4&&a.left<r.right+4&&a.bottom>r.top-8&&a.top<r.bottom+8))b.hidden=true;
    else rects.push(r);
  }
}
function parada(k){
 actual=k;const [nombre,titulo,texto,id,foto]=lugares[k];
 selGrupo('#lugares',$('#lugares [data-parada="'+k+'"]'));
 poner('#detalle-lugar','<h3>'+titulo+'</h3><div><p>'+texto+'</p><button class="texto-link" data-ficha="'+id+'">Consultar documento '+icon('flecha')+'</button><button class="texto-link" data-imagen="'+foto+'">Ver fotografía '+icon('ojo')+'</button></div>');
 if(modelo)modelo.look(k,!mov.matches);else{fija.src='web/mapas/'+k+'.jpg';fija.alt=titulo}
}
parada(actual);
function alternativa(){
 modelo=null;fija.hidden=false;canvas.hidden=true;$('.marcas').hidden=true;$('.rumbo').hidden=true;
 estado.textContent='Vista sin WebGL. Elige una parada para cambiar de imagen.';
 todos('.mandos button').forEach(b=>b.hidden=b.dataset.orden!=='ampliar');
 parada(actual);
}
function iniciar(){
 if(listo)return;listo=true;
 try{
  if(!window.abrirVilla||!window.VILLA_BASE)throw Error('Datos 3D no disponibles');
  modelo=abrirVilla(canvas,{onMove:situar});modelo.look(actual,false);fija.hidden=true;
  estado.textContent='Arrastra para girar · Usa + y − para acercarte';
  canvas.addEventListener('webglcontextlost',alternativa,{once:true});
 }catch(e){alternativa()}
}
if('IntersectionObserver' in window){
 const observador=new IntersectionObserver(rows=>{if(rows.some(r=>r.isIntersecting)){observador.disconnect();iniciar()}},{rootMargin:'280px'});
 observador.observe(panel);
}else iniciar();
function expandir(){
 const on=panel.classList.toggle('a-toda'),bt=$('[data-orden="ampliar"]');
 bt.setAttribute('aria-pressed',String(on));bt.title=on?'Reducir la vista':'Ampliar la vista';bt.setAttribute('aria-label',bt.title);
 for(const el of todos('header,main>section:not(#villa),footer,#villa .cabecera,#villa .intro,.saltar'))el.inert=on;
 requestAnimationFrame(()=>{modelo?.resize();bt.focus({preventScroll:true});if(!on)panel.scrollIntoView({block:'center'})});
}
const ordenes={ampliar:expandir,cerca:()=>modelo?.step('dist',.78),lejos:()=>modelo?.step('dist',1.28),'giro-izq':()=>modelo?.step('giro',-.33),'giro-der':()=>modelo?.step('giro',.33),volver:()=>parada('general')};
panel.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.parada){parada(b.dataset.parada);if(b.closest('#marcas'))$('#lugares [data-parada="'+actual+'"]').focus({preventScroll:true})}
 if(b.dataset.orden)ordenes[b.dataset.orden]();
});
canvas.onkeydown=e=>{
 const actions={ArrowLeft:ordenes['giro-izq'],ArrowRight:ordenes['giro-der'],ArrowUp:()=>modelo.step('vertical',-.14),ArrowDown:()=>modelo.step('vertical',.14),'+':ordenes.cerca,'=':ordenes.cerca,'-':ordenes.lejos,Home:ordenes.volver};
 if(actions[e.key]){e.preventDefault();actions[e.key]()}
};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&panel.classList.contains('a-toda')&&!visor.open)expandir()});
$('#metodo').onclick=()=>dialogo('La maqueta y sus límites','<p class="prosa">El relieve del IGN y la cartografía de OpenStreetMap sitúan la iglesia y las puertas de la Vega, la Costana y la Fuente. La cerca se ha dibujado entre esas referencias, con ayuda de la vista aérea de 1956–1957.</p><h3>Lo que se ha interpretado</h3><p>Los 472 volúmenes domésticos proceden de una simplificación de construcciones actuales. No equivalen al número de casas que había en 1507. La forma del antiguo campanario, la altura de los muros, las cubiertas y la vegetación son hipótesis visuales.</p><h3>Cómo moverse</h3><p>Arrastra o usa las flechas del teclado con el foco en la maqueta. Los botones + y − controlan la distancia. Elige un lugar para acercarte. Pulsa Inicio para volver a la vista general.</p><p>'+externo(repo+'/blob/main/investigacion/maqueta.md','Consultar el método y las fuentes')+'</p>');
