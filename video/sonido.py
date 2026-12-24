"""Mezcla local a 48 kHz. No genera voz ni música. Requiere NumPy y FFmpeg."""
from pathlib import Path
import subprocess as sp
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.trabajo' / 'montaje'
AUDIO = ROOT / 'video' / 'audio'
SR = 48000
DURACION = 272
LOCUCIONES = [(1, 0), (2, 56), (3, 112), (5, 206)]
CAPITULOS = [(0,'Una viña y un solar'), (56,'De Negrillos a la corte'), (112,'La casa y la torre'),
             (168,'La villa en las cuentas'), (206,'Nombres y ausencias'), (262,'Créditos')]

def leer(pista):
    raw = sp.check_output(['ffmpeg','-v','error','-i',str(AUDIO/(pista+'.flac')),
                           '-vn','-ar',str(SR),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw, '<f4').reshape(-1, 2).copy()

def rampa(x, puntos):
    # Ganancias en dB. Curvas de coseno con derivada nula en los extremos.
    for (a, v), (b, w) in zip(puntos, puntos[1:]):
        ia = round(a*SR)
        ib = min(round(b*SR),len(x))
        if ib <= ia:
            continue
        curva = (1 - np.cos(np.linspace(0, np.pi, ib-ia, endpoint=False, dtype='f'))) * .5
        x[ia:ib] *= (10**((v+(w-v)*curva)*.05))[:,None]

def nivel_musica(x, pts):
    # Se analiza la energía estéreo a ambos lados de cada punto. La corrección
    # sigue la dinámica lenta de la interpretación, con un tope en los silencios.
    bloques = x.reshape(-1,SR//4,2)
    energia = (bloques**2).mean(axis=(1,2))
    nucleo = np.hanning(55)
    local = np.convolve(np.pad(energia,27,mode='edge'),nucleo/nucleo.sum(),mode='valid')
    base = np.clip(-40.0 - 10*np.log10(1.e-10+local),-7,8)
    base = np.convolve(np.pad(base,10,mode='edge'),np.hanning(21)/10,mode='valid')
    for i, g in enumerate(base):
        h = base[min(i+1,len(base)-1)]
        bloques[i] *= 10**(np.linspace(g,h,SR//4,endpoint=False,dtype='f')[:,None]/20)
    rampa(x,pts)

def mezclar():
    CACHE.mkdir(parents=True,exist_ok=True)
    master = np.zeros((SR*DURACION,2),dtype='f')
    # La música respira en la proyección de 1507, el interludio y los créditos.
    x = leer('musica2')
    nivel_musica(x,[(0,-55),(.12,15),(1.2,15),(2.3,9),(81.8,9),(83.1,12),
                   (85,9),(119,9),(120.3,13),(122.1,13),(123.2,9),(136,9),(141.9,-80)])
    master[:len(x)] = x
    x = leer('musica1')
    nivel_musica(x,[(0,-60),(.22,9),(29,9),(31.6,17.5),(67.2,17.5),(69,9),
                  (75.7,9),(77.2,3.8),(86,3.8),(88.8,9),(122.9,9),(125.1,17.5),(131.7,17.5),(135,-55)])
    inicio=137*SR
    master[inicio:] += x[:len(master)-inicio]
    del x
    for parte, inicio in LOCUCIONES:
        voz = leer('voz'+str(parte))
        assert len(voz)==56*SR
        if parte==3:
            # Tras «Un cordón tallado en la piedra» se repite el final de la
            # frase y se traba la locución. La pausa se cubre solo con música.
            rampa(voz,[(0,0),(7.49,0),(7.65,-100),(10.61,-100),(10.71,0),(56,0)])
            voz[round(7.65*SR):round(10.61*SR)] = 0
        g={1:8.7,2:8.5,3:9.4,5:9.5}[parte]
        rampa(voz,[(0,-100),(.12,g),(55.55,g),(56,-100)])
        master[inicio*SR:(inicio+56)*SR]+=voz
    # Solo se limita el último margen de pico, sin comprimir las frases.
    v=np.abs(master)
    idx=v>.71
    master[idx]=np.sign(master[idx])*(.71+.07*np.tanh((v[idx]-.71)/.07))
    print('Muestras limitadas',idx.sum(),'de',master.size,'| Pico',round(float(20*np.log10(np.max(np.abs(master)))),2),'dBFS')
    sp.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-',
            '-map_metadata','-1','-c:a','aac','-b:a','160k','-movflags','+faststart',str(CACHE/'mezcla.m4a')],
           input=master.tobytes(),check=True)

if __name__=='__main__':
    mezclar()
