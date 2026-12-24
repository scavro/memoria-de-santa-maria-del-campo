#!/usr/bin/env python3
"""Previsualiza el sitio estático en la dirección local 127.0.0.1."""

import argparse
import mimetypes
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote


RAIZ = Path(__file__).resolve().parents[1]
PUBLICAS = {"archivo", "web", "datos", "investigacion", "licencias"}


def recurso(raiz, solicitud):
    """Solo acepta rutas públicas concretas, nunca directorios ni enlaces."""
    try:
        ruta = unquote(solicitud.partition("?")[0], errors="strict")
    except UnicodeError:
        return None
    ruta = {"/": "/index.html", "/archivo/": "/archivo/index.html",
            "/archivo": "/archivo/index.html"}.get(ruta, ruta)
    if not ruta.startswith("/") or re.search(r"[\\\x00-\x1f\x7f]", ruta):
        return None
    partes = ruta[1:].split("/")
    recorte = (len(partes) == 3 and partes[:2] == ["video", "documentos"]
               and partes[2] in {"madoz.png", "floridablanca.png", "gaceta.png", "sal.png"})
    if not recorte and partes != ["index.html"] and (len(partes) < 2 or partes[0] not in PUBLICAS):
        return None
    archivo = raiz
    for parte in partes:
        if not parte or parte.startswith("."):
            return None
        archivo = archivo / parte
        if archivo.is_symlink():
            return None
    return archivo if archivo.is_file() else None


def intervalo(valor, total):
    """Devuelve los extremos inclusivos de una petición de un único rango."""
    coincidencia = re.fullmatch(r"bytes=(\d{0,20})-(\d{0,20})", valor.strip(), re.I)
    if not coincidencia or not total:
        raise ValueError
    primero, ultimo = coincidencia.groups()
    if primero:
        inicio = int(primero)
        fin = min(int(ultimo), total - 1) if ultimo else total - 1
    elif ultimo:
        inicio = max(0, total - int(ultimo))
        fin = total - 1
    else:
        raise ValueError
    if inicio > fin:
        raise ValueError
    return inicio, fin


class Peticion(BaseHTTPRequestHandler):
    def do_GET(self):
        self.servir(cuerpo=True)

    def do_HEAD(self):
        self.servir(cuerpo=False)

    def servir(self, cuerpo):
        try:
            ruta = recurso(self.server.raiz, self.path)
            if ruta is None:
                self.send_error(404)
                return
            fichero = ruta.open("rb")
        except OSError:
            self.send_error(404)
            return
        with fichero:
            total = fichero.seek(0, 2)
            inicio, fin = 0, total - 1
            rangos = self.headers.get_all("Range", [])
            if rangos:
                try:
                    inicio, fin = intervalo(",".join(rangos), total)
                except ValueError:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{total}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {inicio}-{fin}/{total}")
            else:
                self.send_response(200)
            tipo = mimetypes.guess_type(ruta.name)[0] or "application/octet-stream"
            if tipo.startswith("text/") or tipo in {"application/javascript", "application/json"}:
                tipo += "; charset=utf-8"
            pendientes = fin - inicio + 1
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(pendientes))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if cuerpo:
                fichero.seek(inicio)
                try:
                    while pendientes:
                        bloque = fichero.read(min(128 * 1024, pendientes))
                        if not bloque:
                            break
                        self.wfile.write(bloque)
                        pendientes -= len(bloque)
                except (BrokenPipeError, ConnectionResetError):
                    pass  # El reproductor ha saltado a otro punto del vídeo.


class Servidor(ThreadingHTTPServer):
    def __init__(self, puerto=8732, raiz=RAIZ):
        self.raiz = raiz.resolve()
        super().__init__(("127.0.0.1", puerto), Peticion)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group()
    opciones.add_argument("puerto", type=int, nargs="?", help="por defecto, 8732")
    opciones.add_argument("--port", "--puerto", type=int, dest="alternativo")
    args = parser.parse_args()
    puerto = args.puerto if args.puerto is not None else args.alternativo
    if puerto is None:
        puerto = 8732
    if not 0 <= puerto <= 65535:
        parser.error("el puerto debe estar entre 0 y 65535")
    try:
        with Servidor(puerto) as servidor:
            print(f"http://127.0.0.1:{servidor.server_port}/", flush=True)
            servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    except OSError as error:
        sys.exit(f"No se pudo iniciar el servidor local · {error}")


if __name__ == "__main__":
    main()
