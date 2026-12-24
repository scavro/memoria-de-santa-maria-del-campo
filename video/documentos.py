"""Recortes de consulta del documental. El montaje usa los PNG ya incluidos."""
from pathlib import Path
import subprocess as sp
from PIL import Image
from io import BytesIO
import argparse

RAIZ = Path(__file__).resolve().parents[1]
FUENTE = RAIZ / '.trabajo' / 'archivo'
DESTINO = RAIZ / 'video' / 'documentos'
# Nombre, PDF, página desde 1, alto rasterizado y caja medida a 1280 px de alto.
# Los realces de lectura se añaden después, durante el montaje.
PAGINAS = [
 ('covarrubias','cov',251,4800,(14,83,775,578)),
 ('sal','sal',136,5060,(44,576,617,959)),
 ('floridablanca','florida',588,5400,(412,10,896,370)),
 ('madoz','madoz',371,6200,(446,756,879,1110)),
 ('gaceta','gaceta1931',2,6400,(297,113,678,404))]

def preparar(fuente=FUENTE):
    DESTINO.mkdir(parents=True,exist_ok=True)
    for nombre,pdf,pag,h,caja in PAGINAS:
        x,y,r,b=[round(i*h/1280) for i in caja]
        args=['/usr/bin/pdftoppm','-scale-to',str(h),'-f',str(pag),'-l',str(pag),
              '-singlefile','-x',str(x),'-y',str(y),'-W',str(r-x),'-H',str(b-y),str(fuente/(pdf+'.pdf'))]
        pagina=Image.open(BytesIO(sp.check_output(args))).convert('RGB')
        pagina.save(DESTINO/(nombre+'.png'),optimize=True)
        print(nombre,pagina.size,flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('fuente',nargs='?',type=Path,default=FUENTE,help='Directorio de los cinco PDF')
    preparar(args.parse_args().fuente)
