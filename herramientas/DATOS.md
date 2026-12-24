# Cómo editar el archivo histórico

Las fuentes de las dos ediciones están en `datos/`. Los ficheros JSON y los textos
generados usan UTF-8. Para editar, compilar y probar estos datos basta la biblioteca
estándar de Python 3. Las órdenes siguientes se ejecutan desde la raíz del proyecto.

## Preparar una revisión

1. Corrige el JSON de origen. Conserva los identificadores publicados para que los
   enlaces a las fichas sigan funcionando.
2. Ejecuta `python3 herramientas/compilar.py`. Si una ficha falla la validación,
   corrige el campo indicado. El primer registro de una lista lleva el número 1.
3. Abre `archivo/index.html` para leer, buscar o imprimir sin JavaScript. Por ejemplo,
   `archivo/index.html#mod-corte` lleva al viaje de la corte en 1507.
4. Comprueba los cambios antes de incorporar las dos salidas al sitio.

```sh
python3 herramientas/compilar.py --comprobar
python3 -m unittest discover -s tests -p 'test_*.py'
```

La opción `--comprobar` compara las dos salidas byte a byte con una compilación en
memoria. Falla si falta un archivo o si los datos han cambiado desde la última
compilación. Las pruebas del servidor abren un puerto temporal en el propio equipo.

## Fichas y referencias

Los identificadores empiezan por una letra minúscula de la a a la z. Admiten
letras de ese alfabeto, dígitos y guiones sencillos entre palabras. Cada ancla de
la edición de lectura es única. Las fechas visibles son texto libre para respetar
las dataciones aproximadas o discutidas. El campo `anio` es un entero entre 1 y
9999 que permite ordenar la colección.

| Fichero en `datos/` | Contenido |
| --- | --- |
| `medievo.json`, `moderna.json`, `contemporanea.json` | Cada uno contiene una lista de episodios con `id`, `fecha`, `anio`, `titulo`, `texto`, `certeza` y `fuentes`. |
| `personas.json` | Lista opcional. Cada persona tiene `id`, `nombre`, `rol`, `texto` y una lista `episodios` con uno o más identificadores existentes, sin repetir. El campo opcional `grupo` admite `villa` (por defecto), `visitas` o `arte`. Si falta el fichero, se usa una lista vacía. |
| `catalogo.json` | Descripciones de PARES con `id`, `fecha`, `titulo`, `texto`, `archivo`, `signatura`, `url` y `tipo` (Ficha o Lista). Se mantienen aparte de los episodios. Actualiza también [el inventario](../investigacion/inventario.md) al revisar las referencias. |
| `poblacion.json` | Lista de registros con `anio`, `habitantes` (entero no negativo), `fuente` (URL) y `serie` (`censo` o `padron`). Se admite un registro por serie y año. Cada fila tiene su ancla, por ejemplo `#padron-2021`. |
| `fotografias.json` | Objeto cuyas claves corresponden a los nombres de las imágenes en `web/imagenes/` sin la extensión `.webp`. Cada valor contiene `autor`, `titulo`, `licencia`, `urlLicencia`, `fuente` (URL), `fecha` e `id` numérico único. Una clave como `torre` se cita con `#foto-torre`. |

El grado de certeza se consigna como `documentado`, `interpretación` o `tradición`.
Cada episodio requiere al menos una fuente. Su `titulo` identifica la obra, `url`
enlaza al documento y `localizador` precisa una página, signatura o pasaje.
El programa comprueba la estructura de las URL HTTP y HTTPS sin acceder a ellas.
El contenido del documento, los derechos y la correspondencia entre fuente
y relato requieren revisión editorial.

## Dos ediciones a partir de los mismos datos

- `web/js/datos.js` define `window.ARCHIVO` con `episodios`, `poblacion`,
  `fotografias`, `catalogo` y `personas`. Cada episodio recibe el `periodo` del nombre de
  su archivo. Se ordenan por `anio` y, en caso de empate, conservan el orden
  de entrada. La portada puede cargar el guion mediante una ruta relativa al
  abrirse con doble clic, sin peticiones de red a los JSON.
- `archivo/index.html` contiene los capítulos, personas, referencias, registros
  de población y créditos fotográficos en una sola página. Los enlaces a fuentes
  externas necesitan conexión. La lectura local y la impresión funcionan sin red.

## Previsualización local

```sh
python3 herramientas/servidor.py
```

Abre [la portada](http://127.0.0.1:8732/) o [la edición de lectura](http://127.0.0.1:8732/archivo/).
Para elegir otro puerto usa `python3 herramientas/servidor.py 8800` o pasa
`--port 8800`. Con `0` el sistema elige un puerto libre y se imprime la dirección
completa. Detén el proceso con Ctrl+C.

Solo se sirve en `127.0.0.1`. La raíz entrega `index.html`. Las carpetas públicas
son `archivo/`, `web/`, `datos/`, `investigacion/` y `licencias/`. Se excluyen
los listados, las rutas ocultas y los enlaces simbólicos. El servidor admite GET,
HEAD y un intervalo de bytes por solicitud de vídeo. Las peticiones parciales
válidas reciben el código 206 y los intervalos imposibles reciben el 416.
Esta previsualización local no configura los permisos del alojamiento público.
