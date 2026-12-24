"""Transcripción revisada contra la mezcla a 48 kHz y cortes de capítulo.

Tiempos absolutos, en segundos. Esos tiempos ya descuentan la locución
duplicada de la casa del Cordón. No se precisa un servicio de transcripción.
"""
from pathlib import Path
import json
from sonido import CAPITULOS, DURACION, CACHE

RAIZ = Path(__file__).resolve().parents[1]
MEDIA = RAIZ / 'web' / 'media'
# Cada «|» indica un cambio de línea. La voz se deja en dos líneas como máximo.
PIES = [
(0, 1.37, '[Música instrumental]'),
(1.46, 3.99, 'Desde los campos de Burgos,'),
(4.22, 7.30, 'lo primero que se ve es la torre.'),
(7.62, 12.22, 'Pero cuando la reina Juana|llegó a Santa María del Campo,'),
(12.41, 15.51, 'esta torre aún no existía.'),
(16.14, 18.93, 'Para conocer el pueblo que encontró,'),
(19.11, 22.88, 'hay que empezar|por algo mucho más pequeño.'),
(23.37, 26.35, 'Una viña y un solar.'),
(27.08, 31.12, 'El 18 de febrero de 1269,'),
(31.52, 36.87, 'Juan Martín cambió su viña|por un solar en la villa.'),
(37.40, 39.47, 'Para saber dónde estaba,'),
(39.69, 43.81, 'bastaba con decir|quién vivía enfrente.'),
(44.60, 50.03, 'La escritura nos deja entrar|en una calle que ya tenía vecinos.'),
(50.63, 55.35, 'Quién fundó el pueblo y cuándo|sigue siendo una incógnita.'),
(56.40, 58.14, 'En el siglo XIV,'),
(58.29, 62.67, 'varias familias de Negrillos|buscaron refugio aquí.'),
(63.06, 66.32, 'Una carta del obispo|recoge las violencias'),
(66.38, 69.04, 'que las obligaron a dejar su aldea.'),
(69.43, 72.36, 'Y un libro de cuentas nos dice'),
(72.42, 76.15, 'lo que Santa María pagaba|cada año a su señor.'),
(76.63, 81.89, 'Treinta cargas de cebada|y diez de trigo.'),
(82.65, 85.55, 'Ahora, imaginemos estas calles'),
(85.61, 88.43, 'en septiembre de 1507.'),
(88.85, 92.70, 'La reina Juana de Castilla|llega con el cortejo'),
(92.76, 96.39, 'que acompaña el féretro|de su esposo, Felipe.'),
(97.18, 100.20, 'Su padre, Fernando el Católico,'),
(100.27, 103.65, 'recibe aquí las peticiones|de varias ciudades.'),
(104.05, 106.98, 'Mientras la corte guarda luto,'),
(107.24, 110.81, 'los asuntos del reino siguen su curso.'),
(112.27, 116.32, 'Hay una casa|que los vecinos señalan todavía.'),
(116.68, 119.42, 'Un cordón tallado en la piedra.'),
(122.83, 126.36, 'La tradición sitúa aquí|el alojamiento de Juana.'),
(126.53, 129.47, 'Los documentos no precisan la casa.'),
(130.10, 133.76, 'De Cisneros conservamos otra pista.'),
(134.18, 137.93, 'Desde la villa escribió|al cabildo de Toledo.'),
(138.39, 143.95, 'El capelo de cardenal|lo recibió muy cerca, en Mahamud.'),
(144.45, 147.88, 'Veinte años después, Diego de Siloé'),
(147.95, 151.22, 'contrató la obra de una torre nueva.'),
(151.60, 154.34, 'El acuerdo decía dónde levantarla.'),
(154.58, 157.53, 'Justo en el lugar del viejo campanario.'),
(158.07, 161.10, 'Juan de Salas continuó la obra,'),
(161.17, 166.71, 'y hubo que rehacer todo un cuerpo|para darle más altura.'),
(168.10, 171.25, '[Interludio instrumental]'),
(206.24, 208.64, 'En 1931,'),
(208.78, 212.82, 'la iglesia fue declarada|monumento histórico-artístico.'),
(213.07, 214.75, 'Cinco años después,'),
(214.81, 217.87, 'entre las víctimas|de la represión franquista'),
(217.93, 220.37, 'en el monte de Estépar,'),
(220.48, 223.55, 'figuran tres hombres|nacidos en la villa.'),
(224.81, 227.49, 'En estas fotografías tomadas|desde el aire'),
(227.55, 230.34, 'se distinguen las eras y los caminos.'),
(230.68, 233.03, 'Lo que cuesta ver son las ausencias.'),
(233.09, 235.42, 'Durante los años sesenta,'),
(235.49, 238.49, 'el municipio perdió casi un tercio|de su población.'),
(238.77, 241.59, 'Al comenzar 2026,'),
(241.81, 246.56, 'el padrón contaba 489 personas.'),
(246.96, 250.10, 'Cada septiembre,|la romería de Escuderos'),
(250.16, 253.92, 'sigue reuniendo a familias|de toda la comarca.'),
(254.36, 257.23, 'Y al volver, desde el camino,'),
(257.29, 260.47, 'se ve otra vez la torre.'),
(262.30, 265.12, '[Música instrumental]'),
(269.10, 271.81, '[La música se desvanece]'),
]

def marca(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}'

def escribir():
    MEDIA.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    vtt = 'WEBVTT\n\n'
    anterior=0
    for a,b,frase in PIES:
        assert anterior <= a < b <= DURACION and 1 <= b-a <= 7
        assert frase.count('|') <= 1 and max(map(len,frase.split('|'))) <= 40, frase
        assert len(frase) / (b-a) < 18.5, (frase,len(frase)/(b-a))
        vtt+=f'{marca(a)} --> {marca(b)}\n'+frase.replace('|','\n')+'\n\n'
        anterior=b
    (MEDIA/'villa.vtt').write_text(vtt,encoding='utf-8')
    # Al abrir la página desde el disco, el navegador puede bloquear la pista VTT local.
    (MEDIA.parent/'js'/'subtitulos.js').write_text(
        'window.SUBTITULOS=' + json.dumps(vtt,ensure_ascii=False) + ';\n', encoding='utf-8')
    meta=';FFMETADATA1\ntitle=Memoria de Santa María del Campo\n'
    meta+='comment=https://scavro.github.io/memoria-de-santa-maria-del-campo/\n'
    for i,(inicio,titulo) in enumerate(CAPITULOS):
        fin=CAPITULOS[i+1][0] if i+1<len(CAPITULOS) else DURACION
        meta+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={1000*inicio}\nEND={1000*fin}\ntitle={titulo}\n'
    (CACHE/'capitulos.txt').write_text(meta,encoding='utf-8')

if __name__ == '__main__':
    escribir()
