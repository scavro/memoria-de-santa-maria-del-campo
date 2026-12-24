# Memoria de Santa María del Campo

[Visitar la villa](https://scavro.github.io/memoria-de-santa-maria-del-campo/) · [Recorrer 1507 en 3D](https://scavro.github.io/memoria-de-santa-maria-del-campo/#villa) · [Ver el documental](https://scavro.github.io/memoria-de-santa-maria-del-campo/#documental) · [Leer o imprimir la historia](https://scavro.github.io/memoria-de-santa-maria-del-campo/archivo/)

[![Ilustración del perfil actual de Santa María del Campo al atardecer](web/imagenes/portada.webp)](https://scavro.github.io/memoria-de-santa-maria-del-campo/)

El 18 de febrero de 1269, Juan Martín cambió una viña por un solar. Para situar la parcela, el [resumen de la escritura](https://scavro.github.io/memoria-de-santa-maria-del-campo/archivo/#med-vinedo) menciona a quienes vivían enfrente. A partir de detalles como este, el proyecto reconstruye la historia de una villa de Burgos, de sus vecinos y de las personas que pasaron por ella.

La investigación sigue abierta. No se ha identificado una carta fundacional, un año de fundación ni un fundador. El nombre «Campo» en una escritura de 1078 admite varias localizaciones. La [investigación medieval](investigacion/medievo.md) explica por qué las primeras menciones requieren cautela.

## Recorridos

- **Historia.** Ocho capítulos y 65 episodios con referencias precisas. El buscador admite nombres, lugares, fechas y signaturas. Prueba «Negrillos», «Cisneros», «maestra» o «Retortillo».
- **Villa en 1507.** Ocho vistas enlazan documentos y fotografías con la maqueta. Puedes mover la cámara con las flechas, acercarte con + y volver a la vista general con Inicio. Sin WebGL se muestran imágenes de las mismas paradas.
- **Personajes.** 24 fichas individuales y colectivas sobre habitantes, visitantes y artistas. Cada perfil lleva a los episodios que documentan su relación con la villa.
- **Territorio.** Comparación de la vista aérea de 1956–1957 con una ortofoto reciente y una minuta cartográfica. Las 47 observaciones demográficas distinguen censo y padrón.
- **Documental.** Seis capítulos en 4 min 32 s, a 1920 × 1080 y 25 fotogramas por segundo. Incluye locución femenina sintética en castellano, música original, rótulos, [subtítulos](web/media/villa.vtt) y [guion con referencias por plano](video/guion.md). De 02:48 a 03:26 se leen documentos y cifras con música, sin voz.
- **Archivo.** 45 fotografías acreditadas, seis páginas o recortes ampliables y quince referencias de PARES. Siete se relacionan con episodios de los cuadernos medieval y moderno. Los registros de catálogo se presentan por separado y explican qué queda por cotejar en los originales.

## Fuentes y decisiones

| Cuaderno | Contenido |
| --- | --- |
| [Edad Media](investigacion/medievo.md) | Orígenes, propiedades, sello del concejo, behetrías y crónicas reales. |
| [Edad Moderna](investigacion/moderna.md) | La corte de 1507, la iglesia, los oficios y la jurisdicción de la villa. |
| [Época contemporánea](investigacion/contemporanea.md) | Escuelas, población, patrimonio, guerra, dictadura y vida local. |
| [Inventario de archivos](investigacion/inventario.md) | Signaturas, descripciones accesibles, archivos municipal y parroquial y límites de la consulta. |
| [Revisión de fuentes](control/contraste.md) | Cotejos de impresos y series, discrepancias y preguntas abiertas. |
| [Pruebas, correcciones y dudas abiertas](control/entrega.md) | Controles de la web y de la película, errores resueltos y consultas pendientes. |
| [Maqueta y cartografía](investigacion/maqueta.md) | Posiciones observadas, hipótesis de reconstrucción, proyección y procedencia. |

El paso de la corte por la villa está documentado. La identificación de la Casa del Cordón como alojamiento de Juana pertenece a la tradición local. La torre renacentista se contrató en 1527. Se ha supuesto un campanario anterior para representar 1507. Los 472 volúmenes domésticos se basan en la trama actual. El número de casas y el trazado exacto de la cerca en aquel año se desconocen.

La selección de archivos es ampliable. Las fichas indican qué se ha podido leer en facsímil, qué procede de ediciones o estudios y qué solo se conoce por una descripción. Si falla un portal, la referencia conserva el autor, la signatura, la página o el pasaje que ayuda a buscarlo de nuevo.

## Abrir la copia local

Descarga y descomprime el repositorio completo o clónalo. Con la carpeta intacta, abre [index.html](index.html) en un navegador reciente. La [edición de lectura](archivo/index.html) funciona sin JavaScript. Los enlaces a los archivos externos necesitan conexión.

También se puede usar el servidor local de Python 3, con soporte de peticiones por tramos para el vídeo.

```sh
python3 herramientas/servidor.py --port 8732
```

Abre [127.0.0.1:8732](http://127.0.0.1:8732/). La web pública se sirve desde la raíz de la rama `main` en GitHub Pages. Se publican los recursos ya compilados. El buscador, la lectura de las fichas y la cámara funcionan en el navegador.

## Editar y verificar

El [manual de datos](herramientas/DATOS.md) recoge los campos admitidos. Después de editar `datos/`, regenera la edición de lectura y la base del buscador. Para esta parte basta Python 3.

```sh
python3 herramientas/compilar.py
python3 herramientas/compilar.py --comprobar
python3 -m unittest discover -s tests
```

Para compilar Three.js y probar el conjunto hacen falta Node.js, npm, Python 3 y Chrome. Las pruebas utilizan Playwright y axe-core. La variable `CANAL` permite elegir otro canal de Chromium instalado, siempre que disponga de los códecs necesarios.

```sh
npm ci --ignore-scripts
npm run build
npm test
```

Las pruebas comprueban enlaces entre registros, subtítulos locales, navegación, búsqueda, vídeo, accesibilidad automática y vistas con y sin WebGL. Se pueden repetir en la edición pública.

```sh
node tests/web.mjs https://scavro.github.io/memoria-de-santa-maria-del-campo/
node tests/accesibilidad.mjs https://scavro.github.io/memoria-de-santa-maria-del-campo/
```

- El código de la maqueta reside en [src](src/). [vuelo.mjs](herramientas/vuelo.mjs) genera las ocho vistas y, con `--solo-video`, el vuelo del documental. La [base cartográfica](web/mapas/base.js) está incluida. Volver a consultar las fuentes externas con [geografia.py](herramientas/geografia.py) puede incorporar cambios posteriores en el territorio.
- El [manual de montaje](video/README.md) explica cómo reproducir la película desde los materiales incluidos y comprobar los fotogramas, el audio y los capítulos. La [verificación](video/verificar.py) requiere las herramientas de edición allí descritas.
- Los informes temporales, las descargas completas de consulta y los datos privados de generación quedan fuera del repositorio. Los materiales de montaje, el código, los créditos y las referencias documentales están incluidos.

## Autorías y reutilización

Proyecto independiente de divulgación histórica, elaborado con asistencia de inteligencia artificial. El [Ayuntamiento de Santa María del Campo](https://www.santamariadelcampo.es/inicio) es una de las fuentes consultadas.

- Cada fotografía conserva su autor y licencia en el [inventario fotográfico](datos/fotografias.json). Las copias WebP se adaptaron al tamaño de la página. La [ilustración de portada](investigacion/portada.md) representa el perfil actual y se ofrece bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Los datos de calles y edificios y su base derivada proceden de los [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright/es) y se distribuyen bajo ODbL 1.0. Relieve, ortofotos y minuta del IGN, CC BY 4.0 scne.es. Véase la [procedencia cartográfica](web/mapas/procedencia.json).
- La música y la locución originales se generaron con Sound. El [guion](video/guion.md) identifica los materiales visuales de cada plano.
- [Licencias de Three.js y de las tipografías](licencias/). Cada fuente externa conserva sus propias condiciones de uso.
