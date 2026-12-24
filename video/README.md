# Memoria de Santa María del Campo

[Película](../web/media/villa.mp4) · [Subtítulos](../web/media/villa.vtt) · [Portada](../web/media/portada-video.webp) · [Guion, bibliografía y créditos](guion.md)

La película dura 4 minutos y 32 segundos. Los seis capítulos están incluidos en el MP4. El archivo WebVTT acompaña a la película en el reproductor web. La transcripción con los rótulos del interludio y los nombres en pantalla está en el guion.

| Inicio | Capítulo |
|---|---|
| 00:00 | Una viña y un solar |
| 00:56 | De Negrillos a la corte |
| 01:52 | La casa y la torre |
| 02:48 | La villa en las cuentas |
| 03:26 | Nombres y ausencias |
| 04:22 | Créditos |

## Reconstrucción local

Ejecuta estos comandos desde la raíz del proyecto en Linux. Reutilizan las imágenes, las fuentes tipográficas, el vuelo 3D, los recortes y las seis pistas FLAC del proyecto. Todo el montaje se puede hacer sin conexión.

```sh
python3 video/sonido.py
python3 video/montaje.py
python3 video/guion.py
python3 video/verificar.py
```

La primera orden mezcla las grabaciones existentes a 48 kHz y guarda el AAC en `.trabajo/montaje/mezcla.m4a`. Puede omitirse si ya está disponible. El montaje sustituye las tres entregas en `web/media/`. La tercera orden actualiza el guion a partir de los tiempos, los textos y los registros de `datos/`. La comprobación final deja su informe y las sumas SHA-256 en `.trabajo/montaje/verificacion.json`.

Herramientas utilizadas en la edición de referencia

- Python 3.11.2 con NumPy 2.4.6, Pillow 9.4.0 con soporte de WebP y RAQM, fontTools 4.38.0 y Brotli 1.0.9.
- FFmpeg y ffprobe 5.1.9 con libx264 y el codificador AAC de FFmpeg.
- G++ 12.2, C++17 y vectores de GCC para el remuestreo de la cámara. El proceso de montaje compila la biblioteca en el directorio de trabajo y usa tres procesos en paralelo.

Se pueden esperar pequeñas diferencias de píxeles y de tamaño al cambiar las versiones de las herramientas o el procesador. Los tiempos se fijan en la escala de 25 imágenes por segundo.

## Ajustes de edición

[planos.py](planos.py) contiene los 38 planos, sus trayectorias, los fundidos, los rótulos y las coordenadas del subrayado de cada documento. [camara.cpp](camara.cpp) aplica la interpolación bicúbica. [rotulos.py](rotulos.py) compone la tipografía a 1920 × 1080 con las mismas fuentes variables del sitio. [subtitulos.py](subtitulos.py) contiene los 62 intervalos de texto y crea también la tabla de capítulos.

Para revisar las composiciones, se pueden generar hojas de contacto o solicitar fotogramas concretos en segundos. La primera orden actualiza también la portada y los subtítulos. La segunda actualiza los subtítulos y produce únicamente las imágenes de control indicadas.

```sh
python3 video/montaje.py --muestras
python3 video/montaje.py --fotograma 4 34 85.4 120 182 194 204 218 258 267
```

Los cuatro tramos de codificación comienzan en 0, 83, 91 y 168 segundos. Cada uno tiene un límite de tasa propio. Así se reserva capacidad para el paralaje de las calles de 1507. Si se modifica el último tramo y se conservan los otros tres en la caché, se puede recodificar solo esa parte y volver a unir la película.

```sh
python3 video/montaje.py --tramo 168
python3 video/montaje.py --unir
python3 video/guion.py
python3 video/verificar.py
```

Si el cambio afecta a un fundido que cruza un límite de tramo, hay que reconstruir ambos tramos. La unión copia el vídeo y el audio sin otra compresión. El MP4 contiene H.264 progresivo, formato de píxel YUV 4:2:0, color BT.709 y audio AAC estéreo. La cabecera se coloca al principio para facilitar la reproducción web.

## Material de partida

- Los recortes de [documentos](documentos/) están ya preparados. Para volver a obtenerlos, [documentos.py](documentos.py) admite como argumento la carpeta de los PDF originales y usa pdftoppm de Poppler. Espera los nombres `cov.pdf`, `sal.pdf`, `florida.pdf`, `madoz.pdf` y `gaceta1931.pdf`, en ese orden. Las ediciones y páginas están identificadas en el [guion](guion.md).
- Las fotos proceden de [web/imagenes](../web/imagenes/) y las dos ortofotos de [web/mapas](../web/mapas/). El movimiento durante el fundido entre las vistas aéreas usa la misma escala y coordenadas en ambas.
- [vista1507.mp4](vista1507.mp4) conserva el vuelo de ocho segundos. Quien tenga el entorno 3D del proyecto y Chrome puede regenerarlo con `npm run build:3d` y `node herramientas/vuelo.mjs --solo-video`. En el documental ocupa los fotogramas 2075 a 2274, contando desde cero.
- [sonido.py](sonido.py) une las pistas existentes. Retira una repetición de la tercera voz y conserva la música durante esa pausa. El cuarto capítulo transcurre con música y textos durante 38 segundos. La mezcla de referencia mide −18 LUFS integrados y −1,6 dBTP de pico real.

## Control de calidad

[verificar.py](verificar.py) comprueba el tamaño inferior a 96 MB, los 6.800 tiempos de presentación consecutivos, las duraciones, el índice de capítulos y sus fotogramas clave, la posición de la cabecera, los subtítulos, la portada y la concordancia del guion. Si se conserva la mezcla AAC, compara el contenido y los tiempos de cada paquete. La verificación del vuelo compara cada imagen con su equivalente y con las adyacentes, sobre una reducción de luminancia que excluye el rótulo. Finalmente decodifica de principio a fin las pistas de imagen y sonido.
