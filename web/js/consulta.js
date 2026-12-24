'use strict';
const visor=$('#visor'), contenido=$('#contenido'), pila=[];
function dialogo(titulo,html,clase=''){
 if(visor.open){
   pila.push({foco:document.activeElement,titulo:$('#tit-visor').textContent,clase:visor.className,scroll:visor.scrollTop,nodos:[...contenido.childNodes]});
   contenido.replaceChildren();
 }
 visor.className=clase;$('#volver').hidden=!pila.length;
 $('#tit-visor').textContent=titulo;contenido.innerHTML=html;
 if(!visor.open)visor.showModal();
 visor.scrollTop=0;$('#tit-visor').focus({preventScroll:true});
}
$('#volver').onclick=()=>{
 const p=pila.pop();if(!p){visor.close();return}
 contenido.replaceChildren(...p.nodos);visor.className=p.clase;
 $('#tit-visor').textContent=p.titulo;$('#volver').hidden=!pila.length;
 p.foco?.focus({preventScroll:true});visor.scrollTop=p.scroll;
};
$('#salir').onclick=()=>visor.close();
visor.addEventListener('close',()=>{pila.length=0;contenido.replaceChildren()});
visor.addEventListener('click',e=>{if(e.target===visor){const r=visor.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)visor.close()}});
function verFicha(id){
 const f=ficha(id);if(!f)return;
 const conexion=personas.filter(p=>p.episodios.includes(id));
 const registros=catalogo.filter(r=>f.fuentes.some(fu=>fu.url===r.url));
 const pagina=impresos[id];
 dialogo(f.titulo,'<p class="relato-fecha">'+esc(f.fecha)+' · '+esc(f.certeza)+'</p><p class="prosa">'+esc(f.texto)+'</p>'+
   (pagina?'<button class="boton tinta" data-imagen="'+pagina+'">'+icon('ojo')+' Ver la página impresa</button>':'')+
   (registros.length?'<h3>Referencia de catálogo</h3><p>Esta referencia procede de una descripción de archivo. Queda por cotejar el original.</p>'+registros.map(r=>'<button class="resultado" data-registro="'+esc(r.id)+'">'+esc(r.signatura)+icon('flecha')+'</button>').join(''):'')+
   '<h3>Fuentes</h3>'+f.fuentes.map(v=>'<div class="fuente">'+externo(v.url,v.titulo)+'<small>'+esc(v.localizador)+'</small></div>').join('')+
   (conexion.length?'<h3>Personas relacionadas</h3>'+conexion.map(p=>'<button class="resultado" data-persona="'+p.id+'">'+esc(p.nombre)+icon('flecha')+'</button>').join(''):'')+
   '<p class="fuente"><a href="archivo/index.html#'+id+'">Abrir en la edición de lectura</a></p>');
}
function verRegistro(id){
 const r=catalogo.find(x=>x.id===id);if(!r)return;
 const relatos=episodios.filter(e=>e.fuentes.some(f=>f.url===r.url));
 dialogo(r.titulo,'<p class="relato-fecha">'+esc(r.fecha)+' · Referencia de catálogo</p><p class="prosa">'+esc(r.texto)+'</p>'+
   '<h3>'+esc(r.archivo)+'</h3><div class="fuente">'+externo(r.url,r.signatura)+'<small>'+esc(r.tipo)+' del Portal de Archivos Españoles · Ministerio de Cultura</small></div>'+
   (relatos.length?'<h3>Leer la historia</h3><div class="fichas">'+relatos.map(e=>enlaceFicha(e.id)).join('')+'</div>':'')+
   '<p>Se ha consultado la descripción indexada. Queda pendiente leer el documento original. Si el portal limita el acceso, busca por la signatura en el archivo indicado.</p>'+
   '<p class="fuente"><a href="archivo/index.html#'+id+'">Abrir en la edición de lectura</a></p>');
}
function verPersona(id){
 const p=personas.find(n=>n.id===id);if(!p)return;
 dialogo(p.nombre,'<p class="relato-fecha">'+esc(p.rol)+'</p><p class="prosa">'+esc(p.texto)+'</p><h3>Episodios y fuentes</h3><div class="fichas">'+p.episodios.map(enlaceFicha).join('')+'</div>');
}
function credito(k){
 const f=fotografias[k];
 if(recortes[k]){
  const id=Object.keys(impresos).find(id=>impresos[id]===k);
  const [,pista,marca]=recortes[k];
  const fuente=ficha(id).fuentes.find(f=>f.url.includes(marca));
  return 'Detalle de la edición impresa. '+esc(pista)+' '+externo(fuente.url,fuente.titulo)+'.';
 }
 if(f)return externo(f.fuente,f.titulo)+' · '+esc(f.autor)+' · '+externo(f.urlLicencia||f.fuente,f.licencia)+'. Versión WebP redimensionada para la web.';
 if(k==='portada')return 'Ilustración digital de la villa actual creada con IA para este proyecto. La composición toma como referencia las fotografías de '+externo(fotografias.perfil.fuente,fotografias.perfil.autor)+' y '+externo(fotografias.tejados.fuente,fotografias.tejados.autor)+'. '+externo('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')+' · '+externo(repo+'/blob/main/investigacion/portada.md','Ficha de creación');
 if(k.startsWith('cov')){
   const num=k.slice(3);
   return 'Luciano Serrano, <i>Cartulario del Infantado de Covarrubias</i> (1907). '+(num==='251'?'Documento LXV, p. 111.':num==='297'?'Documento CXXII, p. 157.':'Portada.')+' Digitalización de la edición impresa, distinta del pergamino medieval. '+externo('https://archive.org/download/cartulariodelinf02serr/cartulariodelinf02serr.pdf#page='+num,'Internet Archive')+'.';
 }
 return 'Instituto Geográfico Nacional y Sistema Cartográfico Nacional · '+externo('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' scne.es · <a href="web/mapas/procedencia.json">Fuente cartográfica</a>';
}
function verImagen(k,mapa=false){
 const titulo=mapa?capas[k][1]:recortes[k]?.[0]||nombresFoto[k]||fotografias[k]?.titulo;
 const articulo=Object.keys(impresos).find(id=>impresos[id]===k);
 const url=mapa?'web/mapas/'+k+'.jpg':rutaFoto(k);
 dialogo(titulo,'<button id="amplia" aria-label="Cambiar ampliación" aria-pressed="false"><img src="'+url+'" alt="'+esc(titulo)+'"></button><p class="credito">'+credito(k)+'</p><p class="nota">Pulsa sobre la imagen para cambiar el aumento o <a href="'+url+'" target="_blank" rel="noopener">ábrela en otra pestaña</a>.</p>'+(articulo?'<button class="texto-link" data-ficha="'+articulo+'">Leer el relato y sus fuentes '+icon('flecha')+'</button>':''),'imagen');
 $('#amplia').onclick=e=>{
   const b=e.currentTarget,grande=b.classList.toggle('grande');
   b.setAttribute('aria-pressed',String(grande));
   if(grande)b.scrollLeft=(b.scrollWidth-b.clientWidth)/2;
 };
}
$('#album').onclick=()=>dialogo('Fotografías de la villa','<div class="miniaturas">'+Object.keys(fotografias).map(k=>'<button data-imagen="'+esc(k)+'"><img loading="lazy" src="'+rutaFoto(k)+'" alt=""><span>'+esc(nombresFoto[k]||fotografias[k].titulo)+'</span></button>').join('')+'</div>','imagen');
const normal=s=>s.toLocaleLowerCase('es').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const items=[
 ...episodios.map(f=>({tipo:'ficha',categoria:f.periodo,id:f.id,titulo:f.titulo,meta:f.fecha+' · '+f.certeza,texto:f.texto,otros:f.fuentes.map(s=>s.titulo+' '+s.localizador).join(' ')})),
 ...personas.map(p=>({tipo:'persona',categoria:'personas',id:p.id,titulo:p.nombre,meta:p.rol,texto:p.texto})),
 ...catalogo.map(r=>({tipo:'registro',categoria:'pares',id:r.id,titulo:r.titulo,meta:r.fecha+' · PARES · Catálogo',texto:r.texto,otros:r.archivo+' '+r.signatura})),
 ...Object.entries(fotografias).map(([k,f])=>({tipo:'imagen',categoria:'fotos',id:k,titulo:nombresFoto[k]||f.titulo,meta:'Fotografía · '+f.autor,texto:f.titulo}))
];
for(const item of items)item.indice=normal([item.titulo,item.meta,item.texto,item.otros].join(' '));
function buscador(){
 dialogo('Buscar en el archivo','<div class="campo">'+icon('lupa')+'<input autocomplete="off" type="text" inputmode="search" aria-label="Palabras, años, lugares o personas" id="q" placeholder="Prueba con Juana, 1269 o Escuderos"><button aria-label="Borrar búsqueda" id="limpia" hidden>'+icon('cerrar')+'</button></div><div class="filtros" id="tipos" role="group" aria-label="Filtrar el archivo">'+
    Object.entries({todos:'Todo',medievo:'Edad Media',moderna:'Edad Moderna',contemporanea:'Edad Contemporánea',personas:'Personas',pares:'PARES',fotos:'Fotos'}).map(([k,n])=>'<button data-tipo="'+k+'" aria-pressed="'+(k==='todos')+'">'+n+'</button>').join('')+
    '</div><p role="status" id="cuantos" class="nota"></p><div id="resultados"></div><button id="mas" class="mas">Mostrar más</button>','busqueda');
 const q=$('#q'),mas=$('#mas');
 let tipo='todos',resultados=[],num=0;
 function pagina(){
   const frag=resultados.slice(num,num+12);num+=frag.length;
   $('#resultados').insertAdjacentHTML('beforeend',frag.map(r=>'<button class="resultado" data-'+r.tipo+'="'+esc(r.id)+'"><span><small>'+esc(r.meta)+'</small><b>'+esc(r.titulo)+'</b><span class="extracto">'+esc(r.texto.length<140?r.texto:r.texto.slice(0,136).trim()+'…')+'</span></span>'+icon('flecha')+'</button>').join(''));
   mas.hidden=num>=resultados.length;
 }
 function filtrar(){
   const term=normal(q.value.trim()),palabras=term.split(/\s+/);
   $('#limpia').hidden=!q.value;
   resultados=items.filter(r=>(tipo==='todos'||tipo===r.categoria)&&palabras.every(p=>r.indice.includes(p)));
   if(term)resultados.sort((a,b)=>Number(normal(b.titulo).includes(term))-Number(normal(a.titulo).includes(term)));
   num=0;poner('#resultados','');pagina();
   $('#cuantos').textContent=resultados.length?resultados.length+(resultados.length===1?' resultado':' resultados'):'Sin coincidencias. Prueba otro término o elige «Todo».';
 }
 q.oninput=filtrar;mas.onclick=()=>{const n=num;pagina();todos('#resultados button')[n]?.focus()};
 $('#limpia').onclick=()=>{q.value='';filtrar();q.focus()};
 todos('#tipos button').forEach(b=>b.onclick=()=>{tipo=b.dataset.tipo;selGrupo('#tipos',b);filtrar()});
 filtrar();q.focus();
}
const fuenteTexto='<p class="prosa">En 1269 podemos situar con seguridad un intercambio de tierras en la villa. La mención de un camino en los fueros de Palenzuela y el topónimo Campo en 1078 requieren cautela. No hemos encontrado un fundador acreditado.</p>'+
 '<p>La edición distingue el documento original, su copia, la transcripción impresa y la ficha de catálogo. Cada episodio identifica el grado de certeza y enlaza las referencias por página, signatura o registro.</p>'+
 '<h3>Signaturas en PARES</h3><p>El buscador reúne también descripciones de expedientes de Simancas, Indias, la Chancillería de Valladolid y el Archivo Histórico de la Nobleza. <a href="archivo/index.html#catalogo">Consultar las signaturas</a>.</p><h3>Cuadernos de investigación</h3><ul>'+[['medievo','Los orígenes y la Edad Media'],['moderna','La corte, la iglesia y las familias'],['contemporanea','De las escuelas a la memoria reciente'],['inventario','Inventario de archivos y expedientes'],['maqueta','Cómo se ha interpretado la villa de 1507']].map(([k,n])=>'<li>'+externo(repo+'/blob/main/investigacion/'+k+'.md',n)+'</li>').join('')+'</ul>'+
 '<h3>Qué queda abierto</h3><p>Un catálogo permite localizar una pieza aunque no muestre sus folios. Hay fondos municipales y parroquiales sin consulta digital completa. Las fichas de '+externo('https://censoarchivos.cultura.gob.es/CensoGuia/archivodetail.htm?id=26787','Archivo Municipal')+' y '+externo('https://censoarchivos.cultura.gob.es/CensoGuia/archivodetail.htm?id=26788','Archivo Parroquial')+' son puntos de partida.</p>'+
 '<p>Algunos portales limitan las descargas o exigen una sesión. Si un enlace falla, busca por el identificador de la referencia. '+externo(repo+'/blob/main/control/contraste.md','Consultar la revisión histórica')+'.</p>';
$('#fuentes').onclick=()=>dialogo('Archivos y método',fuenteTexto);
$('#creditos').onclick=()=>dialogo('Créditos y licencias','<p class="prosa">Memoria de Santa María del Campo es un proyecto independiente de historia local, elaborado con asistencia de inteligencia artificial. Edición de diciembre de 2026.</p><h3>Imágenes y facsímiles</h3><p>'+credito('portada')+'</p><p>Las fotos proceden de Wikimedia Commons. Cada imagen de la galería enlaza la obra, su autor y licencia original. '+externo('archivo/index.html#fotografias','Ver todos los créditos')+'.</p><p>'+credito('cov251')+'</p><h3>Cartografía y modelo</h3><p>Calles y edificios © '+externo('https://www.openstreetmap.org/copyright/es','colaboradores de OpenStreetMap')+', ODbL 1.0. Relieve MDT05 y ortofotos del IGN, CC BY 4.0 scne.es. Motor '+externo('licencias/Three-MIT.txt','Three.js')+'.</p><h3>Documental</h3><p>Voz sintética original y música instrumental generadas con Sound. El capítulo de los censos se presenta con música y textos en pantalla. '+externo(repo+'/blob/main/video/guion.md','Guion y créditos por plano')+'.</p><h3>Tipografías</h3><p>'+['Cormorant Garamond','EB Garamond','Source Sans 3'].map(n=>externo('licencias/'+n.toLowerCase().replaceAll(' ','')+'-OFL.txt',n)).join(' · ')+' · SIL Open Font License.</p>');
$('#transcripcion').onclick=()=>{
 const cu=window.SUBTITULOS.split(/\r?\n\r?\n/).slice(1).map(block=>{
   const [times,...lines]=block.split(/\r?\n/);const a=times.split(' ')[0].split(':').map(Number);
   return [3600*a[0]+60*a[1]+a[2],lines.join(' ')];
 });
 const textos=['En 1610 la Corona vendió la jurisdicción de Santa María al duque de Lerma.','Censo de la Sal de 1631. 370 vecinos y 1.299 personas. El ganado también contaba en el reparto.','En el censo de Floridablanca de 1787, de las 1.203 personas, 237 no habían cumplido siete años.','Dos escuelas de primeras letras en 1846. La dotación del maestro era de 2.000 reales anuales y la de la maestra, de 500.'];
 dialogo('Transcripción',escenas.map(([s,t],i)=>{
   const tx=cu.filter(c=>c[0]>=s-.2&&c[0]<(escenas[i+1]?.[0]??273)-.2).map(c=>c[1]).join(' ');
   return '<h3><button class="minuto" data-tiempo="'+s+'">'+stamp(s)+'</button>'+esc(t)+'</h3><div class="prosa"><p>'+esc(tx)+'</p>'+(i===3?'<p>'+textos.join(' ')+'</p>':'')+'</div>';
 }).join('')+'<p>'+externo(repo+'/blob/main/video/guion.md','Guion técnico, fuentes y rótulos')+'</p>');
};
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 const d=b.dataset;
 if('buscar' in d)buscador();
 else if(d.ficha)verFicha(d.ficha);
 else if(d.registro)verRegistro(d.registro);
 else if(d.persona)verPersona(d.persona);
 else if(d.imagen)verImagen(d.imagen);
 else if(d.mapa)verImagen(d.mapa,true);
 else if('tiempo' in d)reproducir(+d.tiempo);
});
