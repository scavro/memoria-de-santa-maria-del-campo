# La villa hacia 1507

## Qué se puede situar sobre el mapa

La maqueta utiliza el [relieve del IGN](https://servicios.idee.es/wcs-inspire/mdt?service=WCS&request=GetCapabilities) y la posición actual del templo, el claustro, la casa y las tres puertas en [OpenStreetMap](https://www.openstreetmap.org/#map=17/42.1315/-3.9755). Se ha partido de un rectángulo de 1.600 metros de lado en ETRS89 / UTM 30N centrado en 419380 E y 4664840 N. Se promedian grupos de cuatro muestras del MDT05 para una malla de diez metros. El relieve fuera del área central se prolonga y se difumina con fin escénico.

La comparación fotográfica sitúa el [vuelo americano B](https://pnoa.ign.es/pnoa-imagen/fotogramas-y-ortofotos-historicas) de 1956–1957 y el mosaico de máxima actualidad de PNOA en la misma ventana de 1.200 por 800 metros. Las imágenes pueden presentar desplazamientos locales. La fecha de consulta del mosaico no equivale a la de toma de cada fotograma. La minuta del IGN es una tercera representación, a otra escala y con generalizaciones propias de la cartografía.

## Qué se ha interpretado

- El [Ayuntamiento describe una cerca de mampostería y tapial](https://www.santamariadelcampo.es/lugares-de-interes/arcos-y-muralla). Se han unido las tres puertas, conservadas con cambios, con un trazado hipotético apoyado en el perímetro visible en la fotografía aérea. No se conoce aquí la ubicación de cada lienzo, la altura precisa ni el estado de cada almena en 1507.
- El [contrato transcrito por Luciano Huidobro](https://riubu.ubu.es/server/api/core/bitstreams/adf98686-76b1-4813-a0c5-8f188d51c792/content#page=8) sitúa la futura torre donde se alzaba un campanario anterior en 1527. Se ha dibujado un campanario de planta cuadrada, con cubierta de teja y vanos para las campanas. Su forma y altura son conjeturales. La datación de partes de la nave, las bóvedas, la portada, el claustro y sus añadidos se debe considerar por separado. El dibujo sintetiza sus volúmenes y completa partes desaparecidas.
- La [Casa del Cordón](https://www.santamariadelcampo.es/lugares-de-interes/casa-del-cordon) representa una tradición local. El testimonio oral y la inscripción de la visita en la memoria del pueblo son valiosos. Los documentos consultados no permiten identificar una estancia concreta de la reina ni reproducir con fiabilidad toda la fachada en 1507.
- La trama toma la orientación de vías y huellas contemporáneas. Se descartan naves industriales y otras construcciones modernas reconocibles. Los 472 volúmenes domésticos resultantes no son un censo. Los tejados, ventanas, patios, colores, cultivos y árboles son decisiones plásticas. Tampoco se conoce el itinerario exacto que siguió la comitiva dentro de la villa.
- Las coordenadas de las puertas son las de su planta actual. No deben usarse el dibujo o las distancias para deslindes, recorridos accesibles ni intervenciones sobre el terreno.

## Procedencia y reproducción

[Inventario geográfico con URL, identificadores y huellas digitales](../web/mapas/procedencia.json). [Base derivada](../web/mapas/base.js), [preparación de la base](../herramientas/geografia.py), [geometría](../src/taller.js), [relieve](../src/terreno.js), [vista y cámara](../src/villa.js), [render del vuelo](../herramientas/vuelo.mjs).

Datos de calles y edificios © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright/es) bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). La base derivada de estos datos se distribuye bajo la misma licencia. MDT05, Minutas y ortofotos PNOA y vuelo americano serie B, IGN y Sistema Cartográfico Nacional, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) [scne.es](https://www.scne.es/). Se han extraído encuadres locales y reducido la resolución del modelo de elevaciones. La adaptación artística del modelo se ofrece con atribución a estas fuentes. Motor [Three.js](../licencias/Three-MIT.txt).
