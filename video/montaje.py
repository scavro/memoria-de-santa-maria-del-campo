"""Montaje local en castellano. Ejecutar python3 video/montaje.py desde la raíz."""
import argparse
import ctypes as C
from functools import lru_cache
import json
from pathlib import Path
import subprocess as sp
import time
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from planos import PLANOS, FONDOS, DOCUMENTOS, SUBRAYADOS, ROTULOS
from rotulos import W, H, placa, creditos, vineta
from sonido import CAPITULOS, DURACION, CACHE
from subtitulos import MEDIA, escribir

BASE = Path(__file__).resolve().parent
RAIZ = BASE.parent
FPS=25
NEGRO = np.zeros((H,W,4),dtype=np.uint8)
PUNTERO=C.c_void_p
I=C.c_int
D=C.c_double
F=C.c_float
CAM=None

def iniciar():
    global CAM
    escribir()
    so=CACHE/'encuadre.so'
    sp.run(['g++','-std=c++17','-O3','-march=native','-fPIC','-shared',
            str(BASE/'camara.cpp'),'-o',str(so)],check=True)
    CAM=C.CDLL(str(so))
    for nombre, tipos in [
            ('encuadre',[PUNTERO,I,I,PUNTERO,I,I,D,D,D]),
            ('fundir',[PUNTERO,PUNTERO,I,F]),('sobre',[PUNTERO,PUNTERO,I,F]),
            ('marcar',[PUNTERO,I,I,D,D,D,D,F])]:
        fn=getattr(CAM,nombre)
        fn.argtypes=tipos
        fn.restype=None

def rampa(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)

def mezclar(f,otro,t,alfa=True):
    if t>0:
        operacion=CAM.sobre if alfa else CAM.fundir
        operacion(f.ctypes.data,otro.ctypes.data,W*H,t)

@lru_cache(4)
def origen(n):
    nombre=FONDOS.get(n,n)
    if n in DOCUMENTOS:
        ruta=BASE/'documentos'/(n+'.png')
    elif n in ('pnoa','1956'):
        ruta=RAIZ/'web'/'mapas'/(n+'.jpg')
    else:
        ruta=RAIZ/'web'/'imagenes'/(nombre+'.webp')
    with Image.open(ruta) as fuente:
        im=fuente.convert('RGB')
    if n in ('sal','floridablanca','gaceta'):
        im=ImageOps.colorize(im.convert('L'),(19,24,24),(234,224,202))
    elif n=='memoria':
        im=ImageOps.colorize(im.convert('L'),(4,8,11),(178,152,125))
        im=im.filter(ImageFilter.GaussianBlur(radius=2.8))
    elif n!='1956' and n not in DOCUMENTOS:
        sat={'noche':.85,'portico':.77,'perfil':.89,'torre':.92,'boveda':.78,
             'casas':.75,'vegalado':.77,'luz':.77,'pueblo':.72,'campos':.89}
        im=ImageEnhance.Color(im).enhance(sat.get(n,.84))
        # Negros ligeramente fríos, piedra cálida y blancos de cielo protegidos.
        curvas=[]
        for c in [(6,53,133,204,251),(9,52,128,199,247),(12,53,124,191,238)]:
            curvas+=np.interp(np.arange(256),[0,55,128,198,255],c).round().astype(int).tolist()
        im=im.point(curvas)
    if im.width>2050 and n not in DOCUMENTOS:
        im=im.filter(ImageFilter.GaussianBlur(radius=.44))
    return np.ascontiguousarray(im.convert('RGBA'))

class Vuelo:
    """Lectura secuencial del plano 3D. No se repiten ni interpolan fotogramas."""
    def __init__(self):
        self.p=None
        self.indice=-1

    def leer(self,i):
        if self.p is None or self.indice+1 != i:
            if self.p is not None:
                self.p.stdout.close()
                self.p.wait()
            assert 0<=i<200
            self.p=sp.Popen(['ffmpeg','-loglevel','error','-ss',str(i/FPS),'-i',str(BASE/'vista1507.mp4'),
                          '-an','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=full',
                          '-pix_fmt','rgba','-f','rawvideo','-'],stdout=sp.PIPE)
        self.indice=i
        raw=self.p.stdout.read(W*H*4)
        assert len(raw)==W*H*4
        if i==199:
            assert self.p.stdout.read()==b'' and self.p.wait()==0
            self.p=None
        return np.frombuffer(raw,'u1').reshape(H,W,4).copy()

    def cerrar(self):
        if self.p:
            self.p.terminate()
            self.p.communicate()
            self.p=None

vuelo=Vuelo()

def camara(plano,t):
    a,n,ini,fin,entrada,_=PLANOS[plano]
    if n=='vista1507':
        return vuelo.leer(round((t-83)*FPS))
    if plano+1<len(PLANOS):
        b=PLANOS[plano+1][0]+PLANOS[plano+1][4]*.5
    else: b=DURACION
    a-=entrada*.5
    if n in ('pnoa','1956'):
        # Igual proyección y mismo encuadre en el fundido temporal.
        a,b=224.22,238.96
        ini,fin=(.962,.5,.456),(.731,.572,.424)
    img=origen(n)
    ih,iw=img.shape[:2]
    # Se interpola el tamaño del campo y su origen en píxeles de la fuente.
    # Así cualquier punto de la imagen sigue un recorrido suave incluso si la
    # cámara avanza y se desplaza a la vez.
    def caja(k):
        ancho=min(iw-6,(ih-6)*W/H)*k[0]
        return (3+(iw-6-ancho)*k[1],3+(ih-6-ancho*H/W)*k[2],ancho/W)
    u=(t-a)/(b-a)
    u=.64*u+.36*rampa(u)
    x,y,s=[v+(w-v)*u for v,w in zip(caja(ini),caja(fin))]
    f=np.empty_like(NEGRO)
    CAM.encuadre(img.ctypes.data,iw,ih,f.ctypes.data,W,H,x,y,s)
    for iz,arr,der,aba,inicio,trazo,fin in SUBRAYADOS.get(n,()):
        if inicio<t<fin:
            r=iz+(der-iz)*rampa((t-inicio)/(trazo-inicio))
            CAM.marcar(f.ctypes.data,W,H,(iz*iw-x)/s,(arr*ih-y)/s,(r*iw-x)/s,
                       (aba*ih-y)/s,.86*rampa((fin-t)/.52))
    if n=='creditos':
        mezclar(f,creditos(),1)
    return f

def imagen(indice,letras=True):
    t=indice/FPS
    # Límites de transición calculados sobre un único reloj de 25 Hz.
    p=max(i for i,pl in enumerate(PLANOS) if pl[0]-.5*pl[4] <= t)
    a,n,_,_,dur,_=PLANOS[p]
    if dur and t < a+dur*.5:
        f=camara(p-1,t)
        mezclar(f,camara(p,t),rampa((t-a)/dur+.5),False)
    else:
        f=camara(p,t)
    if n!='vista1507':
        mezclar(f,vineta(),1.)
    if letras:
        for clase,ini,fin,cabecera,filas in ROTULOS:
            if ini<=t<fin:
                d=.79 if clase in ('titulo','memoria') else .46
                k=1 if (clase=='aviso' and ini==83) else rampa(min(t-ini,fin-t)/d)
                mezclar(f,placa(clase,cabecera,filas),k)
        if t<.9 or t>270.8:
            mezclar(f,NEGRO,1-rampa(min(t/.90,(271.96-t)/1.16)),False)
    return f

def fotograma(t,letras=True):
    return Image.fromarray(imagen(round(t*FPS),letras)[:,:,:3])

def portada():
    fotograma(257.60,False).save(MEDIA/'portada-video.webp',quality=90,method=6)

def muestras():
    grupos=[
      [4,11.8,18,24,33,40,47,53,59,66,73,79],
      [87,94,100,107,114,119,125,133,141,148,154,161],
      [165,173,179.5,184,190.5,194,200,204,209,211,217.5,226.5],
      [229,232,235,243,249,252.5,258,267]]
    for i,tiempos in enumerate(grupos):
        hoja=Image.new('RGB',(1416,400*((len(tiempos)+1)//2)),(19,20,20))
        for j,t in enumerate(tiempos):
            foto=fotograma(t)
            hoja.paste(foto.resize((704,396),Image.Resampling.LANCZOS),(j%2*708,j//2*400))
            foto.save(CACHE/f'control-{t}.jpg',quality=92)
        hoja.save(CACHE/f'muestra-{i}.jpg',quality=92)
        print('Hoja',i,flush=True)
    vuelo.cerrar()

# Los planos con movimiento de paralaje del vuelo reciben más tasa de bits.
# Los límites coinciden con fotogramas enteros. El audio se añade una sola vez.
TRAMOS = [(0,83,2250), (83,91,7600), (91,168,2250), (168,272,2250)]

def tramo(limites):
    ini,fin,tasa=limites
    pista=CACHE/f'cine-{ini:03}.mp4'
    kfs=','.join(str(a-ini) for a,_ in CAPITULOS if ini<=a<fin)
    filtros='scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1'
    cmd=['ffmpeg','-hide_banner','-y','-loglevel','error','-filter_threads','2',
         '-f','rawvideo','-pix_fmt','rgba','-s:v',f'{W}x{H}','-framerate',str(FPS),'-i','-',
         '-an','-vf',filtros,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-c:v','libx264','-preset','medium','-profile:v','high','-level','4.1',
         '-threads','4','-g','125','-crf','16','-maxrate',str(tasa)+'k','-bufsize','10000k',
         '-x264-params','rc-lookahead=65:aq-mode=3:ref=4:subme=8:me=umh:bframes=4',
         '-map_metadata','-1']
    if kfs: cmd+=['-force_key_frames',kfs]
    proc=sp.Popen(cmd+[str(pista)],stdin=sp.PIPE)
    reloj=time.monotonic()
    try:
        for i in range(ini*FPS,fin*FPS):
            proc.stdin.write(memoryview(imagen(i)))
            if (i+1)%250==0:
                ritmo=(i+1-ini*FPS)/(time.monotonic()-reloj)
                print(f'Tramo {ini}–{fin} s. Segundo {(i+1)//FPS}, {ritmo:.1f} fps',flush=True)
    finally:
        proc.stdin.close()
        resultado=proc.wait()
    if resultado: raise RuntimeError(f'Codificación fallida en {ini} s')
    print('Tramo terminado',pista.name,pista.stat().st_size,flush=True)
    return pista

def unir():
    destino=CACHE/'villa.mp4'
    pistas=[CACHE/f'cine-{ini:03}.mp4' for ini,_,_ in TRAMOS]
    lista=CACHE/'fragmentos.txt'
    lista.write_text(''.join(f"file {p.name}\n" for p in pistas))
    for pista,(a,b,_) in zip(pistas,TRAMOS):
        datos=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                                'stream=duration,nb_frames','-of','json',str(pista)])
        video=json.loads(datos)['streams'][0]
        assert int(video['nb_frames'])==(b-a)*FPS and float(video['duration'])==b-a
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-i',str(lista),
            '-i',str(CACHE/'mezcla.m4a'),'-f','ffmetadata','-i',str(CACHE/'capitulos.txt'),
            '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
            '-metadata:s:a:0','language=spa','-metadata:s:v:0','language=spa',
            '-movflags','+faststart','-c','copy',str(destino)],check=True)
    assert destino.stat().st_size<96_000_000, 'Se excede el presupuesto de entrega'
    destino.replace(MEDIA/'villa.mp4')
    print('Película montada', MEDIA/'villa.mp4', flush=True)

def producir(solo=None):
    if not (CACHE/'mezcla.m4a').is_file():
        raise FileNotFoundError('Prepara la mezcla de los FLAC mediante python3 video/sonido.py')
    if solo is not None:
        tramo(next(v for v in TRAMOS if v[0]==solo))
    else:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(3) as grupo:
            grupo.map(tramo,[TRAMOS[i] for i in [3,0,1,2]])
        unir()

def main():
    analizador=argparse.ArgumentParser(description=__doc__)
    analizador.add_argument('--muestras',action='store_true',help='Solo pruebas tipográficas y de encuadre')
    analizador.add_argument('--fotograma',type=float,nargs='+',help='Segundos de los fotogramas de prueba')
    analizador.add_argument('--tramo',type=int,choices=[t[0] for t in TRAMOS],
                           help='Rehacer solo el tramo que empieza en el segundo indicado')
    analizador.add_argument('--unir',action='store_true',help='Usar los cuatro tramos ya renderizados')
    args=analizador.parse_args()
    iniciar()
    if args.fotograma:
        for t in args.fotograma:
            fotograma(t).save(CACHE/f'control-{t}.jpg',quality=95)
        vuelo.cerrar()
    else:
        portada()
        if args.muestras: muestras()
        elif args.unir: unir()
        else: producir(args.tramo)

if __name__=='__main__': main()
