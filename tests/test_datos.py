import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from herramientas import compilar


class Lectura(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.enlaces = []
        self.texto = []
        self.etiquetas = []

    def handle_starttag(self, etiqueta, atributos):
        self.etiquetas.append(etiqueta)
        for clave, valor in atributos:
            if clave == "id":
                self.ids.append(valor)
            if clave == "href":
                self.enlaces.append(valor)

    def handle_data(self, datos):
        self.texto.append(datos)


class PruebasEdiciones(unittest.TestCase):
    def test_ediciones_actualizadas_y_equivalentes(self):
        archivo = compilar.compilar(comprobar=True)
        raiz = compilar.RAIZ
        js = (raiz / "web/js/datos.js").read_text(encoding="utf-8")
        self.assertTrue(js.startswith("window.ARCHIVO = ") and js.endswith(";\n"))
        self.assertEqual(json.loads(js.split(" = ", 1)[1][:-2]), archivo)
        lectura = Lectura()
        lectura.feed((raiz / "archivo/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("script", lectura.etiquetas)
        ids = set(lectura.ids)
        self.assertEqual(len(ids), len(lectura.ids))
        for href in lectura.enlaces:
            if href.startswith("#"):
                self.assertIn(href[1:], ids)
        for ficha in archivo["episodios"] + archivo["personas"]:
            self.assertIn(ficha["id"], ids)
            self.assertIn(ficha["texto"], lectura.texto)
            for fuente in ficha.get("fuentes", []):
                self.assertIn(fuente["url"], lectura.enlaces)
                self.assertIn(fuente["titulo"], lectura.texto)
                self.assertIn(fuente["localizador"], "".join(lectura.texto))
        for registro in archivo["catalogo"]:
            self.assertIn(registro["id"], ids)
            self.assertIn(registro["url"], lectura.enlaces)
            self.assertIn(registro["signatura"], lectura.texto)
            self.assertIn(registro["texto"], lectura.texto)
        for fila in archivo["poblacion"]:
            self.assertIn(f'{fila["serie"]}-{fila["anio"]}', ids)
            self.assertIn(fila["fuente"], lectura.enlaces)
        for clave, foto in archivo["fotografias"].items():
            self.assertIn("foto-" + clave, ids)
            self.assertIn(foto["fuente"], lectura.enlaces)
            self.assertIn(foto["urlLicencia"], lectura.enlaces)


    def test_inventario_y_signaturas(self):
        inventario = (compilar.RAIZ / "investigacion/inventario.md").read_text(encoding="utf-8")
        registros = compilar.datos()["catalogo"]
        self.assertGreater(len(registros), 0)
        enlaces = {r["url"] for r in registros}
        self.assertEqual(len(enlaces), len(registros))
        for episodio in compilar.datos()["episodios"]:
            for f in episodio["fuentes"]:
                if "pares.cultura.gob.es/ParesBusquedas20/catalogo/description/" in f["url"]:
                    self.assertIn(f["url"], enlaces)
        for r in registros:
            self.assertIn(r["signatura"].partition(", apartado ")[0], inventario)
            self.assertIn(r["url"], inventario)
            self.assertIn(r["titulo"], inventario)
            self.assertIn(r["texto"], inventario)

    def test_subtitulos_sin_conexion(self):
        web = compilar.RAIZ / "web"
        cadena = (web / "js/subtitulos.js").read_text(encoding="utf-8").strip()
        self.assertTrue(cadena.startswith("window.SUBTITULOS=") and cadena.endswith(";"))
        vtt = (web / "media/villa.vtt").read_text(encoding="utf-8")
        self.assertEqual(json.loads(cadena.split("=", 1)[1][:-1]), vtt)


class PruebasValidacion(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        (self.raiz / "datos").mkdir()
        (self.raiz / "web/imagenes").mkdir(parents=True)
        (self.raiz / "web/imagenes/torre.webp").write_bytes(b"foto")
        self.url = "https://example.org/doc?a=1&b=2#page=1"
        self.ficha = dict(id="inicio-villa", fecha="1200", anio=1200, titulo="La villa",
                          texto="Texto <script> & «documento»", certeza="documentado",
                          fuentes=[dict(titulo="Documento", url=self.url, localizador="p. 1")])
        self.persona = dict(id="vecina", nombre="Isabel", rol="Vecina", texto="Una vecina.",
                            episodios=["inicio-villa"])
        self.fila = dict(anio=2021, habitantes=5, fuente=self.url, serie="censo")
        self.foto = dict(id=1, titulo="Torre", autor="Autora", fecha="2000-01-01",
                         licencia="CC0", urlLicencia=self.url, fuente=self.url)
        self.guardar("medievo", [self.ficha, dict(self.ficha, id="zeta"),
                                 dict(self.ficha, id="alfa", anio=1100)])
        self.guardar("moderna", [dict(self.ficha, id="torre", anio=1500)])
        self.guardar("contemporanea", [dict(self.ficha, id="hoy", anio=2000)])
        self.guardar("poblacion", [self.fila, dict(self.fila, serie="padron")])
        self.guardar("fotografias", {"torre": self.foto})

    def guardar(self, nombre, valor):
        (self.raiz / "datos" / f"{nombre}.json").write_text(json.dumps(valor), encoding="utf-8")

    def test_catalogo_rechaza_enlaces_ajenos_y_duplicados(self):
        entrada = dict(id="pares-paloma", fecha="1786", titulo="Título", texto="Casa.",
                       archivo="Valladolid", signatura="CAJA 335,1", tipo="Ficha",
                       url="https://pares.cultura.gob.es/ParesBusquedas20/catalogo/description/2582947")
        for cambio in (dict(url=self.url), dict(id="torre"), dict(tipo="Original"), dict(signatura="")):
            with self.subTest(cambio=cambio):
                self.guardar("catalogo", [dict(entrada, **cambio)])
                with self.assertRaises(ValueError):
                    compilar.datos(self.raiz)

    def test_orden_estable_personas_opcionales_y_escapado(self):
        archivo = compilar.compilar(self.raiz)
        self.assertEqual(archivo["personas"], [])
        self.assertEqual([e["id"] for e in archivo["episodios"]],
                         ["alfa", "inicio-villa", "zeta", "torre", "hoy"])
        self.assertEqual(archivo["episodios"][3]["periodo"], "moderna")
        self.guardar("personas", [self.persona])
        with self.assertRaisesRegex(ValueError, "regenera"):
            compilar.compilar(self.raiz, comprobar=True)
        archivo = compilar.compilar(self.raiz)
        self.assertEqual(archivo["personas"], [self.persona])
        html = (self.raiz / "archivo/index.html").read_text(encoding="utf-8")
        self.assertIn('href="#inicio-villa"', html)
        self.assertIn("&lt;script&gt; &amp;", html)
        self.assertIn("a=1&amp;b=2", html)
        self.assertNotIn("<script>", compilar.javascript(archivo))
        compilar.compilar(self.raiz, comprobar=True)

    def test_rechaza_fichas_erroneas_sin_sobrescribir(self):
        compilar.compilar(self.raiz)
        salida = self.raiz / "web/js/datos.js"
        original = salida.read_bytes()
        for cambios in [dict(anio=True), dict(anio=0), dict(anio="1200"), dict(titulo=" "),
                        dict(certeza="quizá"), dict(id="hoy"), dict(id="../fuga"),
                        dict(fuentes=[]), dict(fuentes=[{"url": self.url}]), dict(extra=1)]:
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                self.guardar("medievo", [dict(self.ficha, **cambios)])
                compilar.compilar(self.raiz)
        self.assertEqual(salida.read_bytes(), original)

    def test_url_invalida(self):
        for url in ["javascript:x", "file:///etc/hosts", "//example.org", "https://",
                    "https://example.org:70000", "https://user@example.org", "https://a.org/%xy",
                    "https://a.org/a b", "https://a.org/\n", "https://a.org/\\otro"]:
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "URL"):
                self.guardar("poblacion", [dict(self.fila, fuente=url)])
                compilar.datos(self.raiz)

    def test_referencias_invalidas(self):
        for cambios in [dict(id="torre"), dict(episodios=[]), dict(episodios=["falta"]),
                        dict(episodios=["torre", "torre"])]:
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                self.guardar("personas", [dict(self.persona, **cambios)])
                compilar.datos(self.raiz)

    def test_serie_duplicada(self):
        self.guardar("poblacion", [self.fila, self.fila])
        with self.assertRaisesRegex(ValueError, "duplicado"):
            compilar.datos(self.raiz)

    def test_fotografia_ausente_y_claves_duplicadas(self):
        self.guardar("fotografias", {"falta": self.foto})
        with self.assertRaisesRegex(ValueError, "falta.webp"):
            compilar.datos(self.raiz)
        (self.raiz / "datos/fotografias.json").write_text('{"a":1,"a":2}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "clave duplicada"):
            compilar.datos(self.raiz)
