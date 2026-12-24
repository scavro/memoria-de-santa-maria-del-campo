# Verificación de la edición de diciembre de 2026

[Web pública](https://scavro.github.io/memoria-de-santa-maria-del-campo/) · [Edición de lectura](https://scavro.github.io/memoria-de-santa-maria-del-campo/archivo/) · [Contraste de fuentes](contraste.md)

## Qué se comprobó

| Parte | Comprobación | Resultado |
| --- | --- | --- |
| Datos | `python3 herramientas/compilar.py --comprobar` | Las fuentes locales se corresponden con la edición de lectura y con los datos del buscador. Se incluyen 65 episodios, 24 perfiles, 47 registros de población, 45 fotografías y 15 referencias de catálogo. |
| Integridad y servidor | `python3 -m unittest discover -s tests` | 15 pruebas superadas. Se comprueban enlaces entre datos, identificadores, signaturas, subtítulos locales y entrega de vídeo por tramos. |
| Navegación | `node tests/web.mjs` | Pruebas a 1440, 1024, 390 y 320 píxeles de ancho en Chrome. En 1440 y 390 se comprueban buscador, regreso a los resultados, ocho cámaras, fichas, galería, cambios de mapa y población. En 1440 se verifica además la reproducción, el salto y la pista de texto. |
| Accesibilidad | `node tests/accesibilidad.mjs` | Se desactivó WebGL y se abrieron ocho vistas en dos tamaños. Se comprobó el foco por teclado y se ejecutó axe-core en portada, buscador, ficha, visita y lectura. No se detectaron infracciones automáticas en las reglas probadas. |
| Documental | `python3 video/verificar.py` | Decodificación completa, 6.800 fotogramas, 38 planos, 6 capítulos y 62 intervalos de subtítulos. Se comprobó el orden de los 200 fotogramas del vuelo y la coincidencia de 12.751 paquetes de audio con la mezcla. |
| Distribución | Comprobaciones de HTTP y comparación binaria | El reproductor de GitHub Pages admite solicitudes parciales. Se descargó la película publicada y se cotejó con el original de la edición. |

El [informe de la película](pelicula.json) incluye el tamaño en bytes y la huella SHA-256 de los archivos. El [manual](../README.md) explica cómo repetir las pruebas. Las dimensiones móviles se simularon en Chrome. No se han probado todos los teléfonos, lectores de pantalla o navegadores.

## Correcciones tras la revisión

- Las fechas de una carta de Enrique II en el catálogo y de un privilegio en una edición difieren en un año. Se conservan las dos referencias sin identificarlas entre sí.
- La estancia de la corte se cuenta a partir de testimonios fechados en septiembre de 1507. Se evita dar un día exacto de salida. El alojamiento de Juana en la Casa del Cordón está rotulado como tradición.
- Se corrigió el rótulo de la película de 03:16. El diccionario de Madoz acredita dotaciones escolares. Para demostrar el cobro efectivo harían falta cuentas o recibos.
- Se conserva la grafía de la Gaceta de 1931 al citar la declaración monumental. El descenso de población entre 1960 y 1970 se explica sin atribuirlo a una sola causa.
- Se retiró la precarga de fuentes que provocaba advertencias de origen al abrir la web desde el disco. Las tipografías siguen incluidas y se sirven mediante la hoja de estilo.
- El cuarto tramo de voz no se pudo generar. En la edición final, del minuto 02:48 al 03:26, se leen los documentos con rótulos y música. Se eliminó una repetición de la tercera locución. La transcripción web contiene los datos de las cuatro cartelas.

## Preguntas abiertas

1. ¿A qué lugar corresponde «Campo» en la donación de 1078? ¿Cuándo se incorporó al fuero de Palenzuela la cláusula del camino? El [cuaderno medieval](../investigacion/medievo.md) estudia ambas pistas.
2. ¿Puede acreditarse algún alojamiento de la corte y precisarse la traza de la cerca anterior a 1527? La [maqueta](../investigacion/maqueta.md) expone las decisiones de reconstrucción.
3. ¿Se conservan actas, cuentas o matrículas que permitan identificar a las alumnas premiadas por la fundación de Pedro Mahamud Aguado? Faltan la escritura original y las relaciones de pago.
4. ¿Qué añaden el fondo municipal, el parroquial y las respuestas del Catastro de Ensenada? Los [datos de archivo](../investigacion/inventario.md) orientan la consulta. La petición al [portal del Catastro de Ensenada](https://pares.cultura.gob.es/catastro/servlets/ServletController?accion=0&ini=0&mapas=0&tipo=0) devolvió HTTP 403. No se han deducido cifras de esa consulta.

Durante la revisión algunos portales devolvieron errores 403, 429 o 503. Una restricción de acceso tampoco demuestra la inexistencia del documento. Los registros de PARES del inventario se basan en descripciones indexadas y requieren cotejo de los originales. Las pruebas informáticas verifican estructura y navegación. Cada afirmación histórica se debe valorar según el documento o estudio citado.
