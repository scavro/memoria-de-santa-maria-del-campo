"""Construye el soporte moderno de la maqueta. Ejecutar desde la raíz."""
from pathlib import Path
import math
import json
import urllib.request
import xml.etree.ElementTree as ET
import hashlib

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

DIR = Path(".trabajo/geo")
DIR.mkdir(exist_ok=True, parents=True)
BASE = Path("web/mapas")
BASE.mkdir(exist_ok=True, parents=True)
URLS = {
    "local.osm": "https://api.openstreetmap.org/api/0.6/map?bbox=-3.982,42.126,-3.968,42.135",
    "relieve.tif": "https://servicios.idee.es/wcs-inspire/mdt?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=Elevacion25830_5&SUBSET=x(418580,420180)&SUBSET=y(4664040,4665640)&FORMAT=image/tiff",
}
for archivo, servicio, capa in (
    ("1956", "/pnoa-historico", "AMS_1956-1957"),
    ("pnoa", "-inspire/pnoa-ma", "OI.OrthoimageCoverage"),
    ("minuta", "/minutas-cartograficas", "Minutas"),
):
    URLS[archivo+".jpg"] = ("https://www.ign.es/wms" + servicio +
        "?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=" + capa +
        "&STYLES=&CRS=EPSG:25830&BBOX=418780,4664440,419980,4665240&WIDTH=2400&HEIGHT=1600&FORMAT=image/jpeg")

for key, url in URLS.items():
    path = DIR / key
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent":"Memoria/1.0 (https://github.com/scavro/memoria-de-santa-maria-del-campo)"})
        with urllib.request.urlopen(req, timeout=70) as r:
            path.write_bytes(r.read())
    if key.endswith(".jpg"):
        if Image.open(path).size != (2400,1600):
            raise ValueError(f"Dimensión inesperada en {path}")
        (BASE / key).write_bytes(path.read_bytes())

# x crece al este, z al sur. Coordenadas relativas UTM 30N ETRS89.
proj = Transformer.from_crs(4326,25830,always_xy=True)
ox, oy = 419380, 4664840
def pos(n):
    x,y = proj.transform(float(n.get("lon")),float(n.get("lat")))
    return (x-ox,oy-y)

xml = ET.parse(DIR / "local.osm")
nodes = {n.get("id"):pos(n) for n in xml.findall("node")}
ways = {w.get("id"): [nodes[n.get("ref")] for n in w.findall("nd")] for w in xml.findall("way")}
def pts(ps):
    return [[round(x,1),round(z,1)] for x,z in ps]

ids = {"costana":"452289827", "vega":"453374981", "fuente":"455705133", "cordon":"489937968", "iglesia":"232807467", "patio":"232807468"}
landmarks = {key:Polygon(ways[i]).buffer(0) for key,i in ids.items()}
centros = {k:pts([v.centroid.coords[0]])[0] for k,v in landmarks.items()}
# El contorno es una hipótesis de lectura del parcelario, las tres puertas
# y el vuelo de mediados del siglo XX. No es un levantamiento de la muralla.
recinto = [centros['costana'],[-216,-81],[-195,-101],[-157,-123],[-102,-148],[-41,-176],[32,-214],[84,-233],[114,-222],[174,-190],centros['fuente'],[237,-117],[264,-72],[263,-43],[246,3],[209,48],[183,75],[142,101],[83,138],[34,172],centros['vega'],[-83,209],[-117,199],[-154,170],[-189,135],[-216,95],[-236,53],[-251,7],[-247,-22]]
area = Polygon(recinto)
interior = area.buffer(-4)
obstaculos = unary_union([p.buffer(2.2) for p in landmarks.values()])
caminos, solares = [], []
for way in xml.findall("way"):
    i = way.get("id")
    if i in ids.values():
        continue
    attrs = {t.get("k"):t.get("v") for t in way.findall("tag")}
    val = ways[i]
    if len(val)<2:
        continue
    if "highway" in attrs and attrs.get("area")!="yes" and attrs["highway"] in {"residential","living_street","service","pedestrian","unclassified","track","footway","path","tertiary","secondary"}:
        line = LineString(val).intersection(area.buffer(-1))
        if line.is_empty or line.length < 4:
            continue
        for sect in getattr(line,"geoms",[line]):
            if sect.geom_type != "LineString": continue
            caminos.append([3.5 if attrs["highway"] in {"footway","path","track","service"} else 5.2,pts(sect.simplify(1.05).coords)])
    if not attrs.get("building") or len(val)<4 or attrs.get("building") in {"ruins","roof","warehouse","industrial","school","church","chapel","retail"}:
        continue
    poly = Polygon(val).buffer(0)
    if not 19 < poly.area < 480 or not interior.contains(poly.centroid) or poly.intersects(obstaculos):
        continue
    # El rectángulo orientado recoge solo posición, eje y anchura.
    rect = poly.minimum_rotated_rectangle
    coords = list(rect.exterior.coords)
    a,b,c = coords[:3]
    if math.dist(a,b)<math.dist(b,c):
        a,b,c = coords[1:4]
    l,d = math.dist(a,b), math.dist(b,c)
    if d < 3.2 or poly.area/rect.area<.51:
        continue
    angle = math.atan2(b[1]-a[1],b[0]-a[0])
    x,z = rect.centroid.coords[0]
    ratio = min(.945,math.sqrt(poly.area/rect.area)*.955)
    l,d = min(l*ratio,19),min(d*ratio,10)
    r = Polygon([(x+math.cos(angle)*u-math.sin(angle)*v,z+math.cos(angle)*v+math.sin(angle)*u) for u,v in
                 [(-l/2,-d/2),(l/2,-d/2),(l/2,d/2),(-l/2,d/2)]])
    if not interior.contains(r) or r.intersects(obstaculos):continue
    solares.append(([round(x,1),round(z,1),round(l,1),round(d,1),round(angle,4)],r))

# Evitar cruces de las cubiertas generadas y conservar patios.
solar_ok, panel = [], []
for row,poly in sorted(solares,key=lambda it:-it[1].area):
    if any(p.intersects(poly) and p.intersection(poly).area>1 for p in panel): continue
    solar_ok.append(row)
    panel.append(poly)

mdt = np.array(Image.open(DIR / "relieve.tif"),dtype=float)
assert mdt.shape==(320,320) and 720<mdt.min()<mdt.max()<920
# Promedio local de 2×2 píxeles. La rejilla pasa a 10 m, y el origen
# del primer centro es -795,-795. El cero vertical del modelo son 800 m.
alt = (mdt.reshape(160,2,160,2).mean(axis=(1,3))-800).flatten().tolist()
geo = dict(centros=centros,recinto=recinto,casas=solar_ok,caminos=caminos,alt=alt)
metodo = {"origen":[ox,oy],"sistema":"ETRS89 / UTM 30N (EPSG:25830)","fecha_consulta":"2026-12-23",
          "atribucion":"© OpenStreetMap contributors, ODbL 1.0. MDT05, minutas y ortofotos CC BY 4.0 scne.es.",
          "entidades":ids, "fuentes":{k:{"url":v,"sha256":hashlib.sha256((DIR/k).read_bytes()).hexdigest()} for k,v in URLS.items()}}
(BASE/'procedencia.json').write_text(json.dumps(metodo,ensure_ascii=False,indent=2)+'\n')
(BASE/'base.js').write_text('// © OpenStreetMap contributors · ODbL 1.0 | MDT05 CC BY 4.0 scne.es\nwindow.VILLA_BASE='+json.dumps(geo,separators=(',',':'))+';\n')
print(f"{len(solar_ok)} volúmenes domésticos, {len(caminos)} tramos. Centros {centros}.")
# Dibujo técnico auxiliar para auditar el encaje.
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-320 -275 640 550" width="1152" height="990"><rect x="-320" y="-275" width="640" height="550" fill="#faf6ed"/>']
def points(seq):
    return " ".join(f"{a:.2f},{b:.2f}" for a,b in seq)
for ancho,ps in caminos:
    svg.append(f'<polyline points="{points(ps)}" stroke="#dac69d" stroke-width="{ancho}" fill="none"/>')
for p in panel:
    svg.append(f'<polygon points="{points(p.exterior.coords)}" fill="#85543c"/>')
for p in landmarks.values():
    svg.append(f'<polygon points="{points(p.exterior.coords)}" fill="#16706c"/>')
svg.append(f'<polygon points="{points(recinto)}" fill="none" stroke="#8f161e" stroke-width="2"/></svg>')
(DIR/'encaje.svg').write_text(''.join(svg))
