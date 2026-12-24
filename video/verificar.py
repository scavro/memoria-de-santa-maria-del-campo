"""Verificación local de vídeo, audio y subtítulos, sin red ni recodificación."""
from pathlib import Path
import hashlib
import json
import struct
import subprocess as sp
import numpy as np
from PIL import Image

from sonido import CAPITULOS,DURACION,CACHE
from subtitulos import PIES,marca,MEDIA
from guion import componer
from planos import PLANOS

BASE=Path(__file__).resolve().parent
PELICULA=MEDIA/'villa.mp4'

def sondear(f,*args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(f)]))

def cajas():
    nombres=[]
    with PELICULA.open('rb') as archivo:
        while cabecera:=archivo.read(8):
            n,c=struct.unpack('>I4s',cabecera)
            assert n>=8
            nombres.append(c.decode('ascii'))
            archivo.seek(n-8,1)
    assert nombres.index('moov')<nombres.index('mdat')
    return nombres

def audio(f):
    return sondear(f,'-select_streams','a:0','-show_packets','-show_entries',
        'packet=pts,dts,duration,size,data_hash','-show_data_hash','SHA256')['packets']

def vuelo(f,inicio):
    # Se excluye la zona del rótulo. Submuestreo por área de la luminancia.
    args=['ffmpeg','-loglevel','error','-xerror','-ss',str(inicio),'-i',str(f),'-an',
          '-frames:v','200','-vf','crop=1920:756:0:324,scale=480:189:flags=area',
          '-pix_fmt','gray','-f','rawvideo','-']
    return np.frombuffer(sp.check_output(args),'u1').reshape(200,189,480).astype('i2')

def verificar():
    tam=PELICULA.stat().st_size
    assert tam<96_000_000 and len(PLANOS)>0
    info=sondear(PELICULA,'-show_streams','-show_chapters','-show_format')
    v,a=info['streams'][:2]
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'])==('h264',1920,1080,'yuv420p')
    assert (v['r_frame_rate'],v['avg_frame_rate'],v['nb_frames'])==('25/1','25/1','6800')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2)
    assert all(float(z['duration'])==DURACION for z in [a,v,info['format']])
    caps=info['chapters']
    assert [(float(c['start_time']),c['tags']['title']) for c in caps]==CAPITULOS
    assert [float(c['end_time']) for c in caps]==[t for t,_ in CAPITULOS[1:]]+[DURACION]
    paquetes=sondear(PELICULA,'-select_streams','v:0','-show_packets','-show_entries',
                     'packet=pts_time,duration_time,flags')['packets']
    assert len(paquetes)==DURACION*25
    assert sorted(float(d['pts_time']) for d in paquetes)==[i/25 for i in range(DURACION*25)]
    assert all(float(d['duration_time'])==.04 for d in paquetes)
    claves={float(d['pts_time']) for d in paquetes if 'K' in d['flags']}
    assert all(t in claves for t,_ in CAPITULOS)
    informe={'bytes':tam,'cajas_mp4':cajas(),'fotogramas':len(paquetes),
             'planos':len(PLANOS),'segundos':DURACION,'capitulos':len(caps)}
    texto=(MEDIA/'villa.vtt').read_text(encoding='utf-8')
    assert texto=='WEBVTT\n\n'+''.join(
        f'{marca(a)} --> {marca(b)}\n'+s.replace('|','\n')+'\n\n' for a,b,s in PIES)
    assert all(ini<fin<=prox for (ini,fin,_),(prox,_,_) in zip(PIES,PIES[1:]))
    assert (BASE/'guion.md').read_text(encoding='utf-8')==componer()
    with Image.open(MEDIA/'portada-video.webp') as im:
        im.load()
        assert im.size==(1920,1080)
    informe['subtitulos']=len(PIES)
    mezcla=CACHE/'mezcla.m4a'
    if mezcla.is_file():
        paquetes_aac=audio(PELICULA)
        assert audio(mezcla)==paquetes_aac, 'La mezcla AAC o sus tiempos han cambiado'
        informe['paquetes_aac_identicos']=len(paquetes_aac)
    fuente=vuelo(BASE/'vista1507.mp4',0)
    pelicula=vuelo(PELICULA,83)
    dist=lambda x,y:np.abs(x-y).mean((1,2))
    error=dist(fuente,pelicula)
    assert error.max()<5
    assert np.all(error[1:]<dist(fuente[:-1],pelicula[1:]))
    assert np.all(error[:-1]<dist(fuente[1:],pelicula[:-1]))
    informe['fotogramas_1507_concordantes']=len(error)
    informe['error_medio_luminancia_1507']=round(float(error.mean()),3)
    print(json.dumps(informe,ensure_ascii=False),flush=True)
    # Decodificación íntegra en modo estricto.
    sp.run(['ffmpeg','-loglevel','error','-xerror','-err_detect','explode','-i',str(PELICULA),
            '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    informe['decodificacion_completa']=True
    informe['sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in
                       [PELICULA, MEDIA/'portada-video.webp',MEDIA/'villa.vtt']}
    CACHE.mkdir(parents=True,exist_ok=True)
    datos=json.dumps(informe,ensure_ascii=False,indent=2)+'\n'
    (CACHE/'verificacion.json').write_text(datos,encoding='utf-8')
    print(datos)

if __name__=='__main__': verificar()
