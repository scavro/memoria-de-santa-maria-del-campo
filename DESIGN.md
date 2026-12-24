---
version: alpha
name: Memoria de Santa María del Campo
colors:
  tinta: "#17282d"
  noche: "#122329"
  papel: "#f7f5ed"
  trigo: "#eac98a"
  bronce: "#78501b"
  primary: "#25565b"
typography:
  titulo:
    fontFamily: "Cormorant Garamond, Georgia, serif"
  lectura:
    fontFamily: "EB Garamond, Georgia, serif"
  interfaz:
    fontFamily: "Source Sans 3, Arial, sans-serif"
spacing:
  unidad: "8px"
  espacio: "24px"
rounded:
  boton: "4px"
components:
  portada:
    backgroundColor: "{colors.noche}"
    textColor: "{colors.papel}"
  accion:
    backgroundColor: "{colors.trigo}"
    textColor: "{colors.noche}"
  enlace:
    backgroundColor: "{colors.papel}"
    textColor: "{colors.bronce}"
  seleccion:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.papel}"
  lectura:
    backgroundColor: "{colors.papel}"
    textColor: "{colors.tinta}"
---

## Overview

Historia pública para vecinos, familias, docentes y lectores curiosos. Una vista en penumbra del caserío al atardecer da paso a un libro ilustrado. La silueta de la Asunción distingue el paisaje de hoy de la maqueta de 1507. Las tres puertas sirven de hilo entre el signo de la cabecera y el paseo. Cada fecha de la portada abre un capítulo.

## Colors

La tinta azul verdosa se toma de las nubes y la luz del trigo destaca las acciones sobre fondo oscuro. En el papel, los enlaces son de bronce o verde oscuro. La disponibilidad de evidencia se comunica mediante palabras. El archivo y el documental prescinden de códigos de color para distinguir un hecho de una hipótesis.

## Typography

Cormorant Garamond para nombres y grandes títulos. EB Garamond para lectura y Source Sans 3 para mandos y pies de foto. Los ficheros locales reducen los saltos de composición.

## Layout

La vista inicial combina las letras en el tercio izquierdo, la torre a la derecha y una línea horizontal navegable junto al borde inferior. Al bajar, alternan doble página de texto e imagen, paisaje inmersivo y atlas. El texto se limita a unas 64 letras por línea. En pantallas estrechas los módulos se disponen en una columna y el botón de menú da acceso a toda la navegación.

## Elevation & Depth

La profundidad la aportan el paisaje y la perspectiva de la maqueta. Fondos planos en la lectura. Sombra reservada para la ventana de consulta y los rótulos del mapa.

## Shapes

Remates de cuatro píxeles en acciones. Círculos para las lentes, los iconos y los mandos de cámara. Una marca romboidal orienta el recorrido temporal.

## Components

Los tokens de `web/css/estilo.css` son la referencia de implementación. Cada clave de color, tipografía, radio y espacio de esta ficha coincide con la variable CSS del mismo nombre. La vista de lectura independiente usa solo familias del sistema. Teclado, foco visible, movimiento reducido, orden de lectura semántico y alternativa al arrastre se aplican a todos los controles.

## Do's and Don'ts

Un documento debe tener procedencia y un dibujo debe poder distinguirse de una fotografía. No rotular una fecha como fundación si solo prueba que la población existía. No presentar la maqueta como copia arqueológica.
