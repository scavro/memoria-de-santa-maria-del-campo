"""Composición tipográfica a 1080p. Se usan las fuentes OFL del sitio."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
import numpy as np

W,H=1920,1080
RAIZ=Path(__file__).resolve().parents[1]
PAPEL='#fff9ed'
DORADO='#f9cd89'
AZUL=(8,18,24)
SERIF='EBGaramond'
CURSIVA='EBGaramond-Italic'
SANS='SourceSans3'
TITULO='CormorantGaramond'
TITULO_I=TITULO+'-Italic'

@lru_cache(None)
def fuente_ttf(nombre):
    # Descomprimir las fuentes variables en memoria, sin instalarlas.
    fuente=TTFont(RAIZ/'web'/'fuentes'/(nombre+'.woff2'))
    fuente.flavor=None
    buf=BytesIO()
    fuente.save(buf)
    return buf.getvalue()

@lru_cache(None)
def tipo(nombre,tamano,peso):
    f=ImageFont.truetype(BytesIO(fuente_ttf(nombre)),tamano)
    f.set_variation_by_axes([peso])
    return f

def texto(d,x,y,letras,tam,estilo=SERIF,peso=500,color=PAPEL,esp=0,centro=False):
    f=tipo(estilo,tam,peso)
    n=(sum(f.getlength(c) for c in letras)+(len(letras)-1)*esp if esp
       else f.getlength(letras))
    if centro: x-=n*.5
    assert x>54 and x+n < W-54, (letras,x,n)
    # Posiciones referidas siempre a la línea base.
    if esp:
        for c in letras:
            d.text((round(x),y),c,font=f,anchor='ls',fill=color)
            x+=f.getlength(c)+esp
    else:
        d.text((round(x),y),letras,font=f,anchor='ls',fill=color)

def hilo(d,x,y,ancho):
    d.line((x,y,x+ancho,y),fill=DORADO,width=2)
    d.polygon([(x-7,y),(x,y-7),(x+7,y),(x,y+7)],fill=DORADO)

def velo(valores,color=AZUL):
    mask=np.broadcast_to(np.uint8(np.clip(valores,0,1)*255),(H,W))
    im=Image.new('RGBA',(W,H),color)
    im.putalpha(Image.fromarray(np.ascontiguousarray(mask)))
    return im

def curva(puntos):
    x,y=zip(*puntos)
    return np.interp(np.arange(H),x,y)[:,None]

X=np.linspace(0,1,W)[None,:]
Y=np.linspace(0,1,H)[:,None]
def cerrar(a):
    s=np.clip(a,0,1)
    return s*s*(3-2*s)

@lru_cache(5)
def placa(clase,cabecera,filas):
    letra=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(letra)
    if clase=='titulo':
        sombra=velo(.12+.72*cerrar((X-.165)/.47)+.10*cerrar((Y-.20)/.64))
        cx=1292
        texto(d,cx,300,filas[0],92,TITULO_I,525,DORADO,centro=True)
        texto(d,cx,456,filas[1],167,TITULO,550,centro=True)
        texto(d,cx,604,filas[2],165,TITULO,540,centro=True)
        texto(d,cx,755,cabecera.upper(),37,SANS,625,DORADO,10,True)
        hilo(d,cx-238,743,98)
        hilo(d,cx+140,743,98)
    elif clase=='aviso':
        sombra=velo(.76*(1-cerrar((X-.185)/.37))*(1-cerrar((Y-.072)/.20)))
        hilo(d,103,112,48)
        texto(d,175,125,cabecera,44,SANS,565,PAPEL)
    elif clase=='pie':
        sombra=velo(.90*curva([(0,0),(375,0),(462,.01),(535,.08),(600,.23),
                              (675,.58),(732,.82),(789,.94),(844,.96),(970,.76),(1080,.63)])*
                    (1-.59*cerrar((X-.405)/.595)))
        if cabecera in ('Gaceta de Madrid','Cartulario de Covarrubias'):
            sombra=velo(curva([(0,0),(455,0),(539,.08),(610,.4),
                                (680,.87),(750,.97),(904,.94),(1080,.82)]))
        hilo(d,119,726,66)
        texto(d,210,739,cabecera.upper(),35,SANS,660,DORADO,3)
        estilo=CURSIVA if '«' in filas[0] else SERIF
        texto(d,111,829,filas[0],74,estilo,500)
    elif clase=='lectura':
        sombra=velo(curva([(0,.05),(228,0),(430,.06),(487,.14),(548,.37),
                            (620,.74),(680,.92),(820,.97),(1080,.98)]))
        hilo(d,120,670,84)
        texto(d,232,684,cabecera.upper(),39,SANS,665,DORADO,3)
        texto(d,110,790,filas[0],86,SERIF,500)
        texto(d,112,877,filas[1],64 if len(filas[1])>48 else 73,SERIF,480)
    elif clase=='memoria':
        sombra=velo(.827+.11*cerrar((Y-.34)/.66))
        texto(d,960,295,cabecera.upper(),39,SANS,605,DORADO,4,True)
        d.line((885,355,1035,355),fill=DORADO,width=2)
        for i,s in enumerate(filas):
            texto(d,960,483+i*122,s,85,SERIF,470,PAPEL,centro=True)
    else:
        raise ValueError(clase)
    return np.asarray(Image.alpha_composite(sombra,letra))

@lru_cache(1)
def creditos():
    sombra=velo(.20+.78*cerrar((X-.023)/.43))
    letra=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(letra)
    x=829
    texto(d,x,154,'Memoria de',62,TITULO_I,555,DORADO)
    texto(d,x-1,244,'Santa María del Campo',91,TITULO,570)
    hilo(d,x+6,310,88)
    titulos=[
       (407,'FOTOGRAFÍA   ·   WIKIMEDIA COMMONS'),
       (630,'RELIEVE, CALLES Y ORTOFOTOS'),
       (804,'ADAPTACIÓN VISUAL   ·   CC BY-SA 4.0')]
    for y,frase in titulos:
        texto(d,x,y,frase,34,SANS,616,DORADO,2)
    lineas=[
      (467,'Luis Rogelio HM   ·   santiago lopez-pastor   ·   Zarateman'),
      (515,'GFreihalter   ·   Naledi999   ·   Rowanwindwhistler'),
      (563,'TurismoRuralArlanza   ·   Elpata33'),
      (684,'© OpenStreetMap contributors   ·   ODbL 1.0'),
      (731,'MDT05 y ortofotos   ·   © IGN   ·   CC BY 4.0 scne.es'),
      (862,'Voz y música generadas con Sound'),
      (910,'scavro.github.io/memoria-de-santa-maria-del-campo/')]
    for y,frase in lineas:
        texto(d,x,y,frase,38 if y==910 else 40,SANS,435)
    return np.asarray(Image.alpha_composite(sombra,letra))

@lru_cache(1)
def vineta():
    return np.asarray(velo(.146*((X-.5)**2*2+(Y-.5)**2*2)**1.68))
