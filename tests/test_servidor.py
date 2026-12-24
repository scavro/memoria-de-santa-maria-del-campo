import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch

from herramientas.servidor import Peticion, Servidor


class PruebasServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporal = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporal.cleanup)
        raiz = Path(temporal.name)
        cls.video = bytes(range(256)) * 1025
        cls.publicos = {
            "index.html": b"Portada", "archivo/index.html": b"Lectura",
            "web/media/villa.mp4": cls.video, "datos/prueba.json": b"[]",
            "investigacion/origen.md": b"Origen", "licencias/obra.txt": b"Autor",
            "web/vacio": b"", "video/documentos/madoz.png": b"Escuelas",
        }
        cls.privados = [
            "video/guion.py", "video/documentos/nota.png", "video/audio/1.flac",
            ".git/config", ".trabajo/nota", "herramientas/servidor.py",
            "web/.env", "web/media/.trabajo/nota", "web/.git/config", "package.json",
        ]
        for ruta, contenido in {**cls.publicos, **dict.fromkeys(cls.privados, b"oculto")}.items():
            archivo = raiz / ruta
            archivo.parent.mkdir(parents=True, exist_ok=True)
            archivo.write_bytes(contenido)
        (raiz / "web/enlace").symlink_to(raiz / ".git/config")
        (raiz / "web/otro").symlink_to(raiz / ".trabajo", target_is_directory=True)
        silenciar = patch.object(Peticion, "log_message", lambda *args: None)
        silenciar.start()
        cls.addClassCleanup(silenciar.stop)
        cls.servidor = Servidor(0, raiz)
        cls.addClassCleanup(cls.servidor.server_close)
        hilo = threading.Thread(target=cls.servidor.serve_forever, kwargs={"poll_interval": .05})
        hilo.start()
        cls.addClassCleanup(hilo.join)
        cls.addClassCleanup(cls.servidor.shutdown)

    def pedir(self, ruta="/web/media/villa.mp4", metodo="GET", rango=None):
        conexion = HTTPConnection(*self.servidor.server_address, timeout=3)
        try:
            cabeceras = {"Range": rango} if rango is not None else {}
            conexion.request(metodo, ruta, headers=cabeceras)
            respuesta = conexion.getresponse()
            return respuesta.status, respuesta.headers, respuesta.read()
        finally:
            conexion.close()

    def test_solo_local_y_rutas_publicas(self):
        self.assertEqual(self.servidor.server_address[0], "127.0.0.1")
        for ruta, contenido in self.publicos.items():
            with self.subTest(ruta=ruta):
                codigo, cabeceras, cuerpo = self.pedir("/" + ruta + "?revision=1")
                self.assertEqual((codigo, cuerpo), (200, contenido))
                self.assertEqual(int(cabeceras["Content-Length"]), len(contenido))
                self.assertEqual(cabeceras["Accept-Ranges"], "bytes")
        self.assertEqual(self.pedir("/")[2], b"Portada")
        self.assertEqual(self.pedir("/archivo/")[2], b"Lectura")
        self.assertEqual(self.pedir("/archivo")[2], b"Lectura")

    def test_sin_listados_rutas_privadas_ni_enlaces(self):
        for ruta in self.privados + [
                "web/", "web/media/", "investigacion/", "datos", "web/enlace", "web/otro/nota",
                "web/../index.html", "web/%2E%2e/.git/config", "web/%2eenv",
                "web/%2e%2e%2f.trabajo/nota", "web/%5cnota", "web/%00", "web/%fa",
                "http://example.org/index.html"]:
            with self.subTest(ruta=ruta):
                self.assertEqual(self.pedir("/" + ruta)[0], 404)
        self.assertEqual(self.pedir("/.git/config", "HEAD")[0], 404)
        self.assertEqual(self.pedir("/", "POST")[0], 501)

    def test_head(self):
        codigo, cabeceras, cuerpo = self.pedir(metodo="HEAD")
        self.assertEqual((codigo, cuerpo), (200, b""))
        self.assertEqual(cabeceras["Content-Type"], "video/mp4")
        self.assertEqual(int(cabeceras["Content-Length"]), len(self.video))
        codigo, cabeceras, cuerpo = self.pedir(metodo="HEAD", rango="bytes=1-3")
        self.assertEqual((codigo, cuerpo, cabeceras["Content-Length"]), (206, b"", "3"))

    def test_rangos_parciales(self):
        total = len(self.video)
        for rango, inicio, fin in [
                ("0-0", 0, 0), ("24-36", 24, 36), ("234-", 234, total - 1),
                ("-15", total - 15, total - 1), ("10-999999", 10, total - 1),
                ("-999999", 0, total - 1)]:
            with self.subTest(rango=rango):
                codigo, cabeceras, cuerpo = self.pedir(rango="bytes=" + rango)
                self.assertEqual(codigo, 206)
                self.assertEqual(cabeceras["Content-Range"], f"bytes {inicio}-{fin}/{total}")
                self.assertEqual(int(cabeceras["Content-Length"]), fin - inicio + 1)
                self.assertEqual(cuerpo, self.video[inicio:fin + 1])

    def test_rangos_imposibles(self):
        for rango in ["bytes=8-5", "bytes=-0", "bytes=-", "bytes=0-9,15-16",
                      "bytes=foo", "bytes=999999-", "bytes=" + "9" * 5000 + "-"]:
            with self.subTest(rango=rango):
                codigo, cabeceras, cuerpo = self.pedir(rango=rango)
                self.assertEqual((codigo, cuerpo), (416, b""))
                self.assertEqual(cabeceras["Content-Range"], f"bytes */{len(self.video)}")
        self.assertEqual(self.pedir("/web/vacio", rango="bytes=0-")[0], 416)
