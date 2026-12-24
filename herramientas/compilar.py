#!/usr/bin/env python3
"""Valida las fuentes locales y genera las dos ediciones del archivo."""

import argparse
import json
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import urlsplit


RAIZ = Path(__file__).resolve().parents[1]
PERIODOS = {
    "medievo": "Edad Media",
    "moderna": "Edad Moderna",
    "contemporanea": "Edad Contemporánea",
}
SERIES = {"censo": "Censo", "padron": "Padrón"}
CERTEZAS = {"documentado", "interpretación", "tradición"}
ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def exigir(condicion, ruta, mensaje):
    if not condicion:
        raise ValueError(f"{ruta} · {mensaje}")


def objeto_unico(pares):
    resultado = {}
    for clave, valor in pares:
        exigir(clave not in resultado, clave, "clave duplicada en el JSON")
        resultado[clave] = valor
    return resultado


def leer(raiz, nombre):
    ruta = raiz / "datos" / f"{nombre}.json"
    if nombre in {"personas", "catalogo"} and not ruta.exists():
        return []
    try:
        return json.loads(ruta.read_text(encoding="utf-8"), object_pairs_hook=objeto_unico)
    except ValueError as error:
        raise ValueError(f"{ruta.name} · {error}") from error


def campos(objeto, ruta, textos, otros=""):
    exigir(isinstance(objeto, dict), ruta, "se esperaba un objeto")
    claves = set(textos.split()) | set(otros.split())
    exigir(claves == objeto.keys(), ruta,
           f"revisar campos ausentes o desconocidos {sorted(claves ^ objeto.keys())}")
    for clave in textos.split():
        valor = objeto[clave]
        exigir(isinstance(valor, str) and valor.strip() and "\0" not in valor,
               f"{ruta}.{clave}", "se esperaba texto no vacío")


def lista(valor, ruta, opcional=False):
    exigir(isinstance(valor, list) and (valor or opcional), ruta, "se esperaba una lista válida")
    return enumerate(valor, 1)


def entero(valor, ruta, minimo=1, maximo=2**53-1):
    exigir(type(valor) is int and minimo <= valor <= maximo, ruta, "entero fuera de rango")


def url(valor, ruta):
    try:
        partes = urlsplit(valor)
        valido = (partes.scheme in {"http", "https"} and partes.hostname
                  and partes.username is None and partes.port != 0
                  and not re.search(r'[\s\x00-\x1f\x7f<>"\\]|%(?![\da-fA-F]{2})', valor)
                  and re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?"
                                   r"(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+",
                                   partes.hostname.encode("idna").decode("ascii")))
    except ValueError:
        valido = False
    exigir(valido, ruta, "URL HTTP o HTTPS inválida")


def datos(raiz=RAIZ):
    ids = {"inicio", "indice", "lectura", "personas", "catalogo", "poblacion", "fotografias", *PERIODOS}

    def registrar(clave, ruta):
        exigir(ID.fullmatch(clave), ruta, f"identificador inválido {clave!r}")
        exigir(clave not in ids, ruta, f"identificador duplicado o reservado {clave!r}")
        ids.add(clave)

    episodios = []
    for periodo in PERIODOS:
        for i, ficha in lista(leer(raiz, periodo), periodo):
            ruta = f"{periodo}.json[{i}]"
            campos(ficha, ruta, "id fecha titulo texto certeza", "anio fuentes")
            registrar(ficha["id"], ruta)
            entero(ficha["anio"], ruta + ".anio", maximo=9999)
            exigir(ficha["certeza"] in CERTEZAS, ruta, "grado de certeza desconocido")
            for j, fuente in lista(ficha["fuentes"], ruta + ".fuentes"):
                sitio = f"{ruta}.fuentes[{j}]"
                campos(fuente, sitio, "titulo url localizador")
                url(fuente["url"], sitio)
            episodios.append(dict(ficha, periodo=periodo))
    episodios.sort(key=lambda ficha: ficha["anio"])  # sort conserva el orden en empates.

    poblacion = leer(raiz, "poblacion")
    for i, fila in lista(poblacion, "poblacion"):
        ruta = f"poblacion.json[{i}]"
        campos(fila, ruta, "fuente serie", "anio habitantes")
        entero(fila["anio"], ruta + ".anio", maximo=9999)
        entero(fila["habitantes"], ruta + ".habitantes", minimo=0)
        exigir(fila["serie"] in SERIES, ruta, "serie desconocida")
        registrar(f'{fila["serie"]}-{fila["anio"]}', ruta)
        url(fila["fuente"], ruta)

    fotos = leer(raiz, "fotografias")
    exigir(isinstance(fotos, dict) and fotos, "fotografias.json", "se esperaba un catálogo")
    originales = set()
    for clave, foto in fotos.items():
        ruta = f"fotografias.json.{clave}"
        exigir(ID.fullmatch(clave), ruta, "clave de fotografía inválida")
        registrar("foto-" + clave, ruta)
        campos(foto, ruta, "autor titulo licencia urlLicencia fuente fecha", "id")
        entero(foto["id"], ruta + ".id")
        exigir(foto["id"] not in originales, ruta, "id de fotografía duplicado")
        originales.add(foto["id"])
        for campo in ("fuente", "urlLicencia"):
            url(foto[campo], ruta + "." + campo)
        imagen = raiz / "web" / "imagenes" / f"{clave}.webp"
        exigir(imagen.is_file() and imagen.stat().st_size > 0, ruta, f"falta {imagen.name}")

    personas = leer(raiz, "personas")
    referencias = {ep["id"] for ep in episodios}
    for i, persona in lista(personas, "personas", opcional=True):
        ruta = f"personas.json[{i}]"
        campos(persona, ruta, "id nombre rol texto", "episodios grupo" if "grupo" in persona else "episodios")
        exigir(persona.get("grupo", "villa") in ("villa", "visitas", "arte"), ruta, "grupo desconocido")
        registrar(persona["id"], ruta)
        vistas = set()
        for _, ref in lista(persona["episodios"], ruta + ".episodios"):
            exigir(isinstance(ref, str) and ref in referencias, ruta, f"episodio inexistente {ref!r}")
            exigir(ref not in vistas, ruta, f"episodio repetido {ref!r}")
            vistas.add(ref)

    catalogo = leer(raiz, "catalogo")
    for i, registro in lista(catalogo, "catalogo", opcional=True):
        ruta = f"catalogo.json[{i}]"
        campos(registro, ruta, "id fecha titulo texto archivo signatura url tipo")
        registrar(registro["id"], ruta)
        exigir(registro["tipo"] in ("Lista", "Ficha"), ruta, "tipo de referencia desconocido")
        url(registro["url"], ruta)
        exigir(registro["url"].startswith("https://pares.cultura.gob.es/ParesBusquedas20/catalogo/"),
               ruta, "se requiere el enlace al catálogo de PARES")
    return dict(episodios=episodios, poblacion=poblacion, fotografias=fotos,
                personas=personas, catalogo=catalogo)


def javascript(archivo):
    literal = json.dumps(archivo, ensure_ascii=False, indent=2, allow_nan=False)
    literal = literal.replace("<", r"\u003c").replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    return f"window.ARCHIVO = {literal};\n"


CABECERA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Santa María del Campo · Archivo histórico de la villa</title>
<style>
* { box-sizing: border-box }
html { background: #f7f5ed; color: #17282d; scroll-padding-top: 1.5rem }
body { max-width: 48rem; margin: auto; padding: 2rem clamp(1rem, 5vw, 3rem);
       font: 1.16rem/1.65 Georgia, serif; overflow-wrap: anywhere }
a { color: #78501b; text-underline-offset: .16em }
a:hover { text-decoration-thickness: .14em }
a:focus-visible { outline: 3px solid currentColor; outline-offset: .2em }
h1,h2,h3 { font-weight: normal; line-height: 1.15; text-wrap: balance; margin: .4em 0 }
h1 { font-size: clamp(2.5rem, 9vw, 4.7rem); letter-spacing: -.04em }
h2 { font-size: 2.2rem }
h3 { font-size: 1.7rem }
nav, .meta, .fuentes, .volver, table, .fotos { font: 1rem/1.55 system-ui, sans-serif }
.meta { color: #78501b; font-weight: 600; margin-bottom: .4rem }
nav { border-block: 1px solid #78501b; padding: 1rem 0 }
nav ol { margin: 0; columns: 2 14rem }
section { margin: 4rem 0 }
article { padding-block: 1.8rem; border-bottom: 1px solid #c8c0ab }
article p { margin: .9em 0; white-space: pre-line }
article:target, tr:target, .fotos li:target { background: #f1e8d2; outline: 2px solid #78501b; outline-offset: .45rem }
ol, ul { padding-left: 1.4em }
li { margin-block: .4em }
.fotos li { margin-bottom: 1em }
.fuentes strong { font-weight: 600 }
.fuentes ol { margin-top: .2rem }
.volver { display: inline-block; margin-block: 1rem }
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums }
caption { text-align: left; padding-block: 1em }
th,td { border-bottom: 1px solid #c8c0ab; text-align: left; padding: .3rem .1rem }
td:last-child, th:last-child { text-align: right }
@page { margin: 18mm }
@media print {
  html, body { color: black; background: white; max-width: none; padding: 0 }
  body { font: 11pt/1.4 Georgia, serif }
  nav, .volver, .ayuda { display: none }
  h1 { font-size: 32pt }
  h2 { font-size: 21pt }
  h3 { font-size: 16pt }
  section { break-before: page; margin: 0 }
  header + main section:first-child { break-before: auto; margin-top: 1.5em }
  article { padding-block: .6em }
  article, li, tr { break-inside: avoid }
  h2, h3, .meta { break-after: avoid }
  .meta, .fuentes, table, .fotos { font-size: 9pt }
  a { color: inherit; text-decoration: none }
  .fuentes a::after, .fotos a::after { content: " (" attr(href) ")"; font-size: 8pt }
  article:target, tr:target, .fotos li:target { background: white; outline: none }
}
</style>
</head>
<body>
<header id="inicio">
<a class="volver" href="../index.html">Volver a la portada</a>
<p class="meta">Burgos · Archivo histórico</p>
<h1>Santa María del Campo</h1>
<p>La historia de la villa se lee aquí a través de sus documentos, sus edificios
y la memoria de sus vecinos. Cada ficha distingue los hechos documentados,
las interpretaciones y las tradiciones. Las referencias al pie indican dónde
comprobar cada lectura.</p>
<p class="ayuda">Para buscar un nombre o una fecha usa <kbd>Ctrl</kbd> + <kbd>F</kbd>
o <kbd>⌘</kbd> + <kbd>F</kbd>. Puedes imprimir el archivo completo desde el navegador.</p>
<nav aria-label="Índice del archivo" id="indice"><ol>"""


def enlace(destino, titulo):
    return f'<a href="{escape(destino)}">{escape(titulo)}</a>'


def ficha_html(ficha):
    yield f'<article id="{ficha["id"]}">'
    yield f'<p class="meta">{escape(ficha["fecha"])} · {escape(ficha["certeza"].capitalize())}</p>'
    yield f'<h3>{escape(ficha["titulo"])}</h3>'
    yield f'<p>{escape(ficha["texto"])}</p>'
    yield '<div class="fuentes"><strong>Fuentes</strong><ol>'
    for fuente in ficha["fuentes"]:
        cita = enlace(fuente["url"], fuente["titulo"])
        yield f'<li>{cita}. {escape(fuente["localizador"])}</li>'
    yield '</ol></div></article>'


def contenido(archivo):
    yield CABECERA
    indice = PERIODOS.copy()
    if archivo["personas"]:
        indice["personas"] = "Personas"
    if archivo["catalogo"]:
        indice["catalogo"] = "Signaturas en PARES"
    indice.update(poblacion="Población", fotografias="Créditos fotográficos")
    for clave, titulo in indice.items():
        yield f'<li>{enlace("#" + clave, titulo)}</li>'
    yield '</ol></nav></header><main id="lectura">'
    fin = '<a class="volver" href="#indice">Volver al índice</a></section>'
    episodios = {f["id"]: f for f in archivo["episodios"]}
    for periodo, titulo in PERIODOS.items():
        yield f'<section id="{periodo}"><h2>{titulo}</h2>'
        for ficha in episodios.values():
            if ficha["periodo"] == periodo:
                yield from ficha_html(ficha)
        yield fin
    if archivo["personas"]:
        yield '<section id="personas"><h2>Personas</h2>'
        for persona in archivo["personas"]:
            yield f'<article id="{persona["id"]}"><h3>{escape(persona["nombre"])}</h3>'
            yield f'<p class="meta">{escape(persona["rol"])}</p>'
            yield f'<p>{escape(persona["texto"])}</p>'
            yield '<div class="fuentes"><strong>Episodios y fuentes</strong><ul>'
            for ref in persona["episodios"]:
                yield f'<li>{enlace("#" + ref, episodios[ref]["titulo"])}</li>'
            yield '</ul></div></article>'
        yield fin

    if archivo["catalogo"]:
        yield '<section id="catalogo"><h2>Signaturas en PARES</h2>'
        yield ('<p>El Portal de Archivos Españoles del Ministerio de Cultura permite localizar '
               'estos expedientes. Aquí resumimos las descripciones indexadas de fichas y listas. '
               'Queda pendiente la lectura de los documentos originales.</p>')
        for registro in archivo["catalogo"]:
            yield f'<article id="{registro["id"]}"><p class="meta">{escape(registro["fecha"])} · Catálogo</p>'
            yield f'<h3>{escape(registro["titulo"])}</h3><p>{escape(registro["texto"])}</p>'
            cita = enlace(registro["url"], registro["signatura"])
            yield (f'<p class="fuentes">{escape(registro["archivo"])} · {cita} · '
                   f'{escape(registro["tipo"])} de PARES</p></article>')
        yield fin

    yield """<section id="poblacion"><h2>Población</h2>
<p>El censo y el padrón miden la población del municipio con métodos distintos.
Cuando coinciden en un año, cada cifra ocupa una fila. La de 1842 procede
de la matrícula catastral y debe leerse con cautela. El padrón de 1996
corresponde al 1 de mayo. Desde 1998 la referencia es el 1 de enero.</p>
<table><caption>Santa María del Campo · INE 09350</caption>
<thead><tr><th scope="col">Año</th><th scope="col">Serie y fuente</th>
<th scope="col">Habitantes</th></tr></thead><tbody>"""
    for fila in sorted(archivo["poblacion"], key=lambda f: f["anio"]):
        serie, anio = fila["serie"], fila["anio"]
        fuente = enlace(fila["fuente"], SERIES[serie])
        yield (f'<tr id="{serie}-{anio}"><th scope="row">{anio}</th>'
               f'<td>{fuente}</td><td>{fila["habitantes"]}</td></tr>')
    yield '</tbody></table>'
    yield fin

    yield """<section id="fotografias"><h2>Créditos fotográficos</h2>
<p>Cada título enlaza al original. Las copias para la web se han convertido
a WebP. La licencia de cada obra figura junto al nombre de su autor.</p>
<ol class="fotos">"""
    for clave, foto in archivo["fotografias"].items():
        titulo = enlace(foto["fuente"], foto["titulo"])
        licencia = enlace(foto["urlLicencia"], foto["licencia"])
        yield (f'<li id="foto-{clave}">{titulo}<br>{escape(foto["autor"])} · '
               f'{escape(foto["fecha"])} · {licencia}</li>')
    yield '</ol>'
    yield fin
    yield '</main></body></html>\n'


def compilar(raiz=RAIZ, comprobar=False):
    archivo = datos(raiz)
    salidas = {
        raiz / "web/js/datos.js": javascript(archivo),
        raiz / "archivo/index.html": "\n".join(contenido(archivo)),
    }
    for ruta, texto in salidas.items():
        octetos = texto.encode("utf-8")
        if comprobar:
            exigir(ruta.is_file() and ruta.read_bytes() == octetos, ruta, "regenera este fichero")
        else:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(octetos)
    return archivo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comprobar", action="store_true", help="verificar las salidas sin escribir")
    try:
        resultado = compilar(comprobar=parser.parse_args().comprobar)
    except (ValueError, OSError) as error:
        sys.exit(f"Error en el archivo · {error}")
    print(" · ".join(f"{nombre} ({len(filas)})" for nombre, filas in resultado.items()))
