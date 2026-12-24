"""Publica el texto de la película y sus referencias a partir del montaje."""
import json
from pathlib import Path
from planos import PLANOS, ROTULOS, FONDOS
from sonido import CAPITULOS,DURACION
from subtitulos import PIES, marca

RAIZ=Path(__file__).resolve().parents[1]
def leer(nombre):
    return json.loads((RAIZ/'datos'/(nombre+'.json')).read_text(encoding='utf-8'))

FUENTES={fila['id']:fila for libro in ('medievo','moderna','contemporanea') for fila in leer(libro)}
FOTOS=leer('fotografias')
SELECCION=[
    ['med-vinedo','med-origen'],
    ['med-negrillos','med-tributos','mod-corte'],
    ['mod-cordon','mod-cisneros','mod-torre','mod-salas'],
    ['mod-lerma','mod-sal','mod-floridablanca','con-escuelas'],
    ['con-proteccion','con-estepar','con-demografia','con-padron','con-romeria']
]
NOTAS=[
 'El cartulario de Luciano Serrano reproduce en 1907 un resumen de la escritura de 1269. Las puertas y calles que vemos son las de la villa actual. La localización exacta del solar sigue abierta.',
 'La carta de 1335 recoge una petición posterior al traslado de las familias. La escena entre 01:23 y 01:31 interpreta la villa durante la estancia de la corte. El contrato de 1527 menciona un campanario anterior. La maqueta supone que ya existía en 1507. Desconocemos la forma exacta de muchas casas.',
 'La tradición local señala la Casa del Cordón. La documentación de la corte permite situar a Juana en la villa. Las imágenes de la parroquia son de Santa María del Campo, también cuando se menciona la ceremonia de Mahamud.',
 'Interludio de 38 segundos con música y cuatro textos en pantalla. El Censo de la Sal separa las unidades vecinales de las personas. La columna de ganado menor incluye 3.600 cabezas sin precisar su especie. En Floridablanca se leen el total de habitantes y la primera franja de edad. Madoz describe las dotaciones anuales de las dos escuelas.',
 'La Gaceta imprime «Santa María de Campos». Los nombres de las tres víctimas proceden del estudio sobre Estépar. Las fichas documentales permiten nombrarlas, pero por sí solas no acreditan la identificación de sus restos. El cambio entre 1960 y 1970 corresponde a la población de derecho. La cifra de 2026 procede del padrón municipal.'
]

def html_enlace(texto,url):
    return '['+texto+'](<'+url+'>)'

def componer():
    texto=['# Memoria de Santa María del Campo',
       'Burgos · Documental en castellano · 4 min 32 s · 1920 × 1080 · 25 fotogramas por segundo',
       '[Ver la película](../web/media/villa.mp4) · [Subtítulos en castellano](../web/media/villa.vtt) · [Explorar la villa](https://scavro.github.io/memoria-de-santa-maria-del-campo/)',
       'Una torre se ve desde lejos. La primera puerta de esta historia, en cambio, solo podemos imaginarla por los nombres de quienes vivían enfrente. De la viña de Juan Martín al padrón de 2026, seguimos la vida de Santa María del Campo en los documentos que dejaron sus vecinos.',
       '## Guion y fuentes']
    for i,(inicio,cap) in enumerate(CAPITULOS[:-1]):
        fin=CAPITULOS[i+1][0]
        texto.append(f'### {marca(inicio)[3:8]} · {cap}')
        locuciones=[s.replace('|',' ') for a,b,s in PIES if inicio<=a<fin and not s.startswith('[')]
        if locuciones:
            texto.append(' '.join(locuciones))
        texto.append('**En pantalla**')
        texto.append('\n'.join(f'- {marca(a)[3:8]} · '+cabecera+(' · '+(' · ' if clase=='memoria' else ' ').join(filas) if filas else '')
                for clase,a,b,cabecera,filas in sorted(ROTULOS, key=lambda x:x[1]) if inicio<=a<fin))
        texto.append(NOTAS[i])
        texto.append('**Referencias del capítulo**')
        fuentes=[]
        for clave in SELECCION[i]:
            for f in FUENTES[clave]['fuentes']:
                linea='- '+html_enlace(f['titulo'],f['url'])+' · '+f['localizador'].replace('Comprobar el orden de las columnas de ganado.', 'La columna de ganado menor precede a la de ganado mayor.').rstrip('.')+'.'
                if linea not in fuentes: fuentes.append(linea)
        texto.append('\n'.join(fuentes))
    texto.extend(['### 04:22 · Créditos',
        'La banda sonora combina cuatro locuciones y dos piezas instrumentales generadas para este proyecto con Sound. El montaje usa las seis pistas FLAC de [audio](audio/). La pausa tras «Un cordón tallado en la piedra» conserva la música mientras se ve el relieve de la fachada.',
        'El título y los textos emplean Cormorant Garamond, EB Garamond y Source Sans 3. Sus licencias SIL Open Font License acompañan a las [fuentes del proyecto](../licencias/).',
        '## Imágenes y atribuciones',
        'La adaptación visual de las fotografías y la portada del vídeo se distribuyen bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es). El montaje adapta el encuadre y el color, añade movimiento, fundidos y rótulos. Cada original conserva la licencia indicada en la tabla. Los enlaces llevan a las fichas de Wikimedia Commons.',
        'Cada tiempo señala el centro del cambio de plano. En los fundidos hay imágenes compartidas a ambos lados de ese instante.'])
    lineas=['| Tiempo | Imagen | Fotografía original | Autoría | Licencia |','|---|---|---|---|---|']
    for t,n,_,_,_,detalle in PLANOS:
        nombre=FONDOS.get(n,n)
        if nombre not in FOTOS: continue
        dato=FOTOS[nombre]
        original=html_enlace(dato['titulo'],dato['fuente'])
        licencia=html_enlace(dato['licencia'],dato['urlLicencia'])
        lineas.append(f"| {marca(t)[3:11]} | {detalle} | {original} | {dato['autor']} | {licencia} |")
    texto.append('\n'.join(lineas))
    texto.extend(['La portada del vídeo corresponde al plano nocturno de Naledi999 en el segundo 257,60.',
        '### Cartografía y reconstrucción',
        'La [vista de 1507](vista1507.mp4) dura ocho segundos. El movimiento de cámara y la geometría se prepararon con el modelo del proyecto en Three.js. El volumen de la iglesia y de las casas es una interpretación. Las calles conservadas hoy sirven de referencia para imaginar el caserío.',
        '- Calles y edificios de referencia © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).\n- Relieve MDT05 y ortofotos © [Instituto Geográfico Nacional](https://www.ign.es/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es) [scne.es](https://www.scne.es/). El Vuelo Americano, serie B de 1956–1957 y el PNOA se muestran dentro del mismo rectángulo en ETRS89 / UTM 30N. El [registro cartográfico](../web/mapas/procedencia.json) conserva las consultas y las huellas de los archivos.',
        '### Ediciones impresas',
        'Los cinco [recortes](documentos/) proceden de las ediciones enlazadas en cada capítulo. Se ha realzado la línea de lectura y ajustado el color de las páginas. El texto y los números de las páginas se mantienen.',
        '- **00:27** · Luciano Serrano, *Cartulario del Infantado de Covarrubias*, 1907, documento LXV, p. 111.\n- **02:56** · INE, *Censo de la Sal de 1631*, tomo II, p. 132, fol. 229v.\n- **03:06** · INE, *Censo de Floridablanca de 1787*, tomo III A, p. 2348, cuadro 3, columna 902.\n- **03:16** · Pascual Madoz, *Diccionario geográfico-estadístico-histórico de España*, tomo V, 1846, p. 367.\n- **03:26** · *Gaceta de Madrid*, 4 de junio de 1931, n.º 155, p. 1182.',
        '[Cómo reconstruir y comprobar la edición](README.md)'])
    return '\n\n'.join(texto)+'\n'

if __name__=='__main__':
    (RAIZ/'video'/'guion.md').write_text(componer(),encoding='utf-8')
