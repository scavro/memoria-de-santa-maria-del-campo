'use strict';
const $=sel=>document.querySelector(sel);
const todos=sel=>[...document.querySelectorAll(sel)];
const {episodios,poblacion,personas,fotografias,catalogo=[]}=window.ARCHIVO;
const ficha=id=>episodios.find(x=>x.id===id);
const icon=(name,cl='')=>'<svg aria-hidden="true" class="'+cl+'"><use href="#'+name+'"/></svg>';
const esc=s=>String(s??'').replace(/[<>"'&]/g,k=>({'<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;','&':'&amp;'}[k]));
const repo='https://github.com/scavro/memoria-de-santa-maria-del-campo';
const externo=(url,t)=>'<a target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">'+esc(t)+'</a>';
const formatoNumero=new Intl.NumberFormat('es-ES',{useGrouping:'always'});
const numero=n=>formatoNumero.format(n);
const mov=matchMedia('(prefers-reduced-motion: reduce)');
const poner=(id,txt)=>{ $(id).innerHTML=txt; };
const impresos={'med-vinedo':'cov251','med-sello':'cov297','mod-sal':'sal','mod-floridablanca':'floridablanca','con-escuelas':'madoz','con-proteccion':'gaceta'};
const recortes={
 sal:['Censo de la Sal de 1631','P. 132, segunda fila. Distingue los 370 vecinos de las 1.299 personas.','#page=136'],
 floridablanca:['Censo de Floridablanca de 1787','P. 2348. En la columna 902 figuran 1.203 personas, 588 varones y 615 mujeres.','#page=588'],
 madoz:['El diccionario de Madoz en 1846','Tomo V, p. 367. En la columna derecha se detallan las dotaciones de las dos escuelas.','/page/367/'],
 gaceta:['La iglesia en la Gaceta de Madrid','4 de junio de 1931, p. 1182. Busca «Santa María de Campos» bajo el encabezamiento de Burgos.','#page=2']
};
const rutaFoto=k=>recortes[k]?'video/documentos/'+k+'.png':'web/imagenes/'+k+(k.startsWith('cov')?'.jpg':'.webp');
const selGrupo=(id,bt)=>todos(id+' button').forEach(b=>b.setAttribute('aria-pressed',String(b===bt)));
function menu(on){
  $('#menu').classList.toggle('abierto',on);$('#hamb').setAttribute('aria-expanded',on);
  $('#hamb').setAttribute('aria-label',on?'Cerrar menú':'Abrir menú');
}
$('#hamb').onclick=()=>menu(!$('#menu').classList.contains('abierto'));
addEventListener('keydown',e=>{if(e.key==='Escape'&&$('#menu').classList.contains('abierto')){menu(false);$('#hamb').focus()}});
document.addEventListener('click',e=>{if(!e.target.closest('#hamb'))menu(false)});
$('#menu').addEventListener('focusout',e=>{if(e.relatedTarget&&!e.relatedTarget.closest('.barra'))menu(false)});

const nombresFoto={
  portada:'La villa actual al atardecer',cov11:'Cartulario del Infantado de Covarrubias',cov251:'El trueque de 1269',cov297:'El sello de 1311',
  noche:'La Asunción al anochecer',muralla:'Puerta de la cerca',calle:'Calle de la villa',torre:'La torre desde la escalinata',arco:'Puerta fortificada',puente:'Puente de Escuderos',escuderos:'El antiguo convento de Escuderos',tejados:'Tejados hacia el oeste',perfil:'La Asunción sobre el caserío',cordon:'El cordón tallado en piedra','cordon-fachada':'Portada de la Casa del Cordón',vega:'Arco de la Vega',fuente:'Arco de la Fuente',plazuela:'Esquina de una casa de piedra',campos:'Horizonte de tierras de cultivo',iglesia:'Escalinata y torre',pueblo:'La torre al fondo de la calle',casas:'Casas y entramados de madera',cabecera:'Cabecera de la Asunción',boveda:'Nervios de la bóveda',retablo:'Pintura en la iglesia',coro:'Sillería del coro',fiesta:'Banderines sobre la calle',madera:'Relieve en madera',pila:'Pila de piedra',roseton:'Portada y rosetón',ayuntamiento:'Ayuntamiento de la villa',patio:'El templo entre los árboles',arcos:'Arcos bajo la iglesia',vegalado:'Vista lateral del arco de la Vega',portico:'El pórtico de la torre',relieve:'Detalle del cuerpo de la torre',plaza:'Frente del Ayuntamiento',claustro:'Arquería de piedra',ventanas:'Vanos de la torre',campanas:'El campanario',senda:'Calle a contraluz',piedra:'La iglesia al fondo',luz:'Bóveda de la iglesia',torrefrente:'Vista frontal de la torre',detalle:'Talla de piedra',tallado:'Detalle escultórico',costana:'Una de las puertas de la villa',silleria:'Detalle de la sillería',caserios:'Caserío y torre'
};
const capitulos=[
  ['Orígenes','Siglos X y XI','¿Quién fundó Santa María?','tejados','La villa y los campos hacia poniente',
  'En los documentos más antiguos, un nombre puede ser una pista y también una trampa. En una donación de 1078 al monasterio de San Millán aparece un lugar llamado Campo. Hay razones para buscarlo aquí, pero otros lugares de la misma escritura nos llevan hacia la Bureba.',
  'El fuero de Palenzuela ofrece otra pista. Describe un camino hacia Santa María del Campo cerca de Negrillos. La fecha del texto se discute. Por ahora no conocemos una carta de fundación ni el nombre de una persona que fundara la villa.',
  ['med-origen','med-camino','med-campo']],
  ['1269','Siglos XIII a XV','Una viña por un solar','cov251','Documento LXV · Edición de 1907, página 111',
  'El 18 de febrero de 1269, Juan Martín entregó al cabildo de Covarrubias una viña junto al camino de Alberiza. A cambio recibió un solar. Para localizarlo bastaba con decir quién vivía enfrente. Por fin vemos a Santa María del Campo habitada y con nombre completo.',
  'En 1311 el concejo sellaba sus acuerdos con una imagen de la Virgen y el Niño. Años después llegaron vecinos de Negrillos que huían de la violencia. En 1352 el pueblo figura como behetría, una comunidad cuyos hombres podían intervenir en la elección de su señor.',
  ['med-vinedo','med-sello','med-negrillos','med-tributos','med-haro','med-juan-ii','med-hermandad']],
  ['1507','Septiembre de 1507','Una corte de luto','cordon-fachada','Portada que la tradición asocia con la reina',
  'Juana de Castilla llegó con los restos de su esposo, Felipe I. Mientras el cortejo se detenía, la villa fue también lugar de gobierno. El 15 de septiembre, enviados de Toledo, Córdoba y Granada presentaron sus peticiones a Fernando el Católico.',
  'El día 20, Cisneros escribió desde aquí al cabildo de Toledo. La ceremonia en que recibió el capelo de cardenal tuvo lugar en la vecina Mahamud. Los mayores del pueblo señalaban la Casa del Cordón como alojamiento de Juana. Los documentos de la corte consultados no identifican la casa.',
  ['mod-corte','mod-cordon','mod-cisneros','mod-sobrecarta','mod-carlos','mod-carlos1523']],
  ['1527','Del gótico al Renacimiento','La torre que cambió el horizonte','torre','La torre de la Asunción, vista desde las escaleras',
  'La iglesia ya tenía campanas cuando el concejo y los clérigos eligieron el dibujo de Diego de Siloé. Fernando Aguado, vecino de la villa, hizo una oferta más baja. El 16 de diciembre de 1527, Siloé contrató la obra en el mismo sitio que ocupaba el campanario anterior.',
  'Juan de Salas tomó el relevo. Cuando la torre estaba casi concluida, los promotores quisieron más altura y en 1534 se acordó rehacer el tercer cuerpo. El remate que hoy vemos pertenece a otra intervención del siglo XVIII.',
  ['med-bovedas','mod-torre','mod-salas','mod-remate','mod-mecenas','mod-pulpito']],
  ['1610','Siglos XVII y XVIII','El precio de gobernar la villa','casas','Casas de la villa y entramados de madera',
  'Durante siglos, los vecinos defendieron sus derechos de gobierno frente a Burgos. Santa María llegó a encabezar las behetrías orientales de Castilla la Vieja. En 1610 la Corona vendió la jurisdicción al duque de Lerma.',
  'Las cuentas ponen personas junto a esas decisiones. En 1631 el reparto de la sal registró 370 vecinos y 1.299 personas. El vecino de una cuenta fiscal podía representar a una familia entera. Un siglo y medio más tarde, el censo de Floridablanca permite contar hasta los niños menores de siete años.',
  ['med-privilegios','mod-escribanos','mod-lerma','mod-escudos','mod-sal','mod-floridablanca','mod-reloj']],
  ['1846','El siglo XIX','Dos escuelas en la misma villa','plaza','La plaza y el Ayuntamiento en una fotografía actual',
  'El diccionario de Pascual Madoz describe una población de unas trescientas casas, asentadas en una loma. En 1846 sus lectores podían saber que había un hospital para enfermos pobres y dos escuelas de primeras letras.',
  'La dotación anual era de dos mil reales para el maestro y quinientos para la maestra. Madoz contaba un centenar de niños y apenas unas pocas niñas. Ya en 1763, Pedro Mahamud Aguado había dispuesto en su testamento que se premiara a las alumnas más aplicadas.',
  ['mod-testamento','con-mahamud','con-matricula','con-escuelas','con-molinos','con-escuela1934','con-premios1944']],
  ['Siglo XX','De 1920 a 1985','Lo que cuentan las ausencias','piedra','Una de las calles que suben a la iglesia',
  'En 1931 la iglesia fue declarada monumento histórico-artístico. La Gaceta la incluyó bajo Burgos con el nombre de «Santa María de Campos». Cinco años después, tres hombres nacidos en la villa figuran entre las víctimas de la represión franquista en el monte de Estépar.',
  'Las fotografías aéreas muestran caminos, eras y huertas antes de la concentración parcelaria. Entre 1960 y 1970 el municipio perdió 390 habitantes. En esa misma década llegó bajo confinamiento Gregorio Peces-Barba. En 1985 regresó para visitar a quienes lo acogieron.',
  ['con-excursion','con-proteccion','con-estepar','con-parcelas','con-destierro','con-vuelta']],
  ['Hoy','Siglo XXI','El pueblo que se reúne','escuderos','La ermita de Escuderos y su entorno',
  'En el escudo aprobado en el año 2000, tres torreones recuerdan las puertas de la cerca. En la biblioteca se hacen deberes y se juega al ajedrez. La música de la coral Mahasan une a Santa María y Mahamud en la representación de la llegada de Juana.',
  'El padrón de 1 de enero de 2026 registró 489 personas en el municipio. Cada septiembre, la romería de Escuderos vuelve a reunir a familias de los pueblos de la comarca. Un recuento de habitantes solo recoge una parte de quienes siguen vinculados a este lugar.',
  ['con-simbolos','con-lectura','con-mahasan','con-romeria','con-padron']]
];
let cap=0;
function enlaceFicha(id){
  const f=ficha(id);if(!f)return '';
  return '<button data-ficha="'+id+'"><span><small>'+esc(f.fecha)+'</small>'+esc(f.titulo)+'</span>'+icon('flecha')+'</button>';
}
function leer(n){
  cap=Math.max(0,Math.min(7,n));
  const [fecha,lapso,titulo,foto,pie,a,b,ids]=capitulos[cap];
  poner('#relato','<figure><button data-imagen="'+foto+'" aria-label="Ampliar imagen y ver su procedencia"><img loading="lazy" class="'+(foto.startsWith('cov')?'pagina':'')+'" src="'+rutaFoto(foto)+'" alt="'+esc(pie)+'"><span class="abrirfoto">'+icon('ampliar')+'</span></button><figcaption>'+esc(pie)+' · <button data-imagen="'+foto+'">Procedencia</button></figcaption></figure><div><p class="relato-fecha">'+esc(lapso)+'</p><h3>'+esc(titulo)+'</h3><div class="prosa"><p>'+a+'</p><p>'+b+'</p></div><div class="fichas">'+ids.map(enlaceFicha).join('')+'</div></div>');
  todos('.epocas button').forEach((bt,i)=>bt.setAttribute('aria-pressed',String(i===cap)));
  todos('.hitos a').forEach((bt,i)=>{if(i===cap)bt.setAttribute('aria-current','true');else bt.removeAttribute('aria-current')});
  $('#retro').disabled=cap===0;$('#avance').disabled=cap===7;
  $('#cuenta').textContent='Capítulo '+(cap+1)+' de 8';
}
poner('#epocas',capitulos.map((c,i)=>'<button data-cap="'+i+'">'+c[0]+'</button>').join(''));
function irCap(n,ir=true){
  leer(n);
  if(location.hash!=='#historia')history.pushState(null,'','#historia');
  if(ir)$('#historia').scrollIntoView();
}
todos('[data-cap]').forEach(bt=>bt.onclick=e=>{e.preventDefault();irCap(+bt.dataset.cap,bt.tagName==='A')});
$('#retro').onclick=()=>irCap(cap-1);$('#avance').onclick=()=>irCap(cap+1);leer(0);
function biografias(bt){
  selGrupo('#f-personas',bt);
  poner('#biografias',personas.filter(p=>(p.grupo||'villa')===bt.dataset.grupo).map((p,i)=>'<details name="bio" class="bio" '+(!i?'open':'')+'><summary>'+esc(p.nombre)+'</summary><p class="rol">'+esc(p.rol)+'</p><p>'+esc(p.texto)+'</p>'+p.episodios.map(id=>'<button class="texto-link" data-ficha="'+id+'">'+esc(ficha(id).fecha)+' · Consultar ficha</button>').join('')+'</details>').join(''));
}
todos('#f-personas button').forEach(b=>b.onclick=()=>biografias(b));biografias($('#f-personas button'));

const capas={'1956':['1956–1957','Vuelo americano, serie B · 1956–1957'],'minuta':['Minuta','Minuta cartográfica del IGN'],'pnoa':['PNOA reciente','Ortofoto del PNOA de máxima actualidad']};
const actualizarCorte=()=>{
  const pos=$('#posicion').value;
  $('#comparar').style.setProperty('--split',pos+'%');
  $('#posicion').setAttribute('aria-valuetext',pos+' % de imagen histórica y '+(100-pos)+' % reciente');
  $('#antes').style.visibility=pos<22?'hidden':'visible';
  $('#antes+span').style.visibility=pos>77?'hidden':'visible';
};
$('#posicion').oninput=actualizarCorte;actualizarCorte();
todos('#capas button').forEach(bt=>bt.onclick=()=>{
  const k=bt.dataset.capa;selGrupo('#capas',bt);
  $('#antigua').src='web/mapas/'+k+'.jpg';$('#antigua').alt=capas[k][1];$('#antes').textContent=capas[k][0];
  $('.pie-mapa button').dataset.mapa=k;$('#posicion').value=50;actualizarCorte();
});
let serie=[];
function mostrarDato(i){
  const n=serie[i];$('#dato').value=i;$('#lectura').textContent=n.anio+' · '+numero(n.habitantes)+' habitantes';
  $('#dato').setAttribute('aria-valuetext',$('#lectura').textContent);
  todos('#grafico button').forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
}
function cambiarSerie(bt){
  selGrupo('#series',bt);serie=poblacion.filter(f=>f.serie===bt.dataset.serie).sort((a,b)=>a.anio-b.anio);
  const max=Math.max(...serie.map(x=>x.habitantes));
  poner('#grafico',serie.map((d,i)=>'<button title="'+d.anio+' · '+numero(d.habitantes)+' habitantes" aria-label="'+d.anio+', '+d.habitantes+' habitantes" tabindex="-1" data-idx="'+i+'"><i style="height:'+(d.habitantes/max)*100+'%"></i></button>').join(''));
  $('#dato').max=serie.length-1;
  $('#nota-serie').textContent=(bt.dataset.serie==='censo'?'Población de derecho. El recuento de 1842 es menos preciso.':'Padrón al 1 de enero, salvo el de 1996, a 1 de mayo.')+' Una barra por dato disponible, con intervalos desiguales. Fuente: INE.';
  $('#grafico').onclick=e=>{const b=e.target.closest('button');if(b)mostrarDato(+b.dataset.idx)};
  mostrarDato(serie.length-1);
}
$('#dato').oninput=e=>mostrarDato(+e.target.value);
todos('#series button').forEach(bt=>bt.onclick=()=>cambiarSerie(bt));cambiarSerie($('#series button'));
const escenas=[[0,'Una viña y un solar'],[56,'De Negrillos a la corte'],[112,'La casa y la torre'],[168,'La villa en las cuentas'],[206,'Nombres y ausencias'],[262,'Créditos']];
const stamp=s=>[Math.floor(s/60),Math.floor(s%60)].map(n=>String(n).padStart(2,'0')).join(':');
const peli=$('#pelicula');
poner('#escenas',escenas.map(([s,t])=>'<li><button data-tiempo="'+s+'"><span>'+stamp(s)+'</span>'+t+'</button></li>').join(''));
function reproducir(t){
  if(visor.open)visor.close();
  peli.currentTime=t;
  peli.play().catch(()=>{$('#fallovideo').textContent='Pulsa el botón de reproducción del vídeo para continuar.'});
  peli.scrollIntoView({block:'center'});
}
peli.ontimeupdate=()=>todos('#escenas button').forEach((b,i)=>b.setAttribute('aria-current',String(+b.dataset.tiempo<=peli.currentTime&&(!escenas[i+1]||peli.currentTime<escenas[i+1][0]))));
peli.onplaying=()=>$('#fallovideo').textContent='';
peli.onerror=()=>poner('#fallovideo','No se pudo abrir la película. <a href="web/media/villa.mp4">Abrir el MP4</a>.');
if(location.protocol==='file:'&&window.SUBTITULOS){
  peli.querySelector('track').src=URL.createObjectURL(new Blob([window.SUBTITULOS],{type:'text/vtt'}));
}
const destacados=[['cov251','1269 · Una viña por un solar','Cartulario de Covarrubias'],['cov297','1311 · El sello del concejo','Cartulario de Covarrubias'],['cordon','1507 · La casa de la tradición','Detalle del cordón de piedra'],['boveda','Bajo las bóvedas','Interior de la Asunción'],
 ['sal','1631 · El reparto de la sal','Censo de la Sal'],['floridablanca','1787 · La columna 902','Censo de Floridablanca'],
 ['madoz','1846 · Las dos escuelas','Diccionario de Madoz'],['gaceta','1931 · Un monumento protegido','Gaceta de Madrid']];
poner('#galeria',destacados.map(([k,a,b])=>'<button data-imagen="'+k+'"><img loading="lazy" alt="" src="'+rutaFoto(k)+'"><span>'+a+'</span><small>'+b+'</small></button>').join(''));
