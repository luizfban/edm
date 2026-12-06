# Mede o nível de detalhe (energia do laplaciano) das imagens geradas, relativo ao Heun com 35 NFE.
# Acima de 1 sobra ruído, abaixo de 1 a imagem está mais suave (borrada) que a referência.
# Uso: python projeto/detalhe.py PASTA_AMOSTRAS SAIDA.csv
import csv, glob, os, sys
import numpy as np
import PIL.Image as Image

pasta, saida = sys.argv[1], sys.argv[2]

def energia(sub, n=2000):
    fs = sorted(glob.glob(os.path.join(pasta, sub, '*', '*.png')))[:n]
    x = np.stack([np.asarray(Image.open(f), dtype=np.float32) for f in fs])
    lap = 4 * x[:, 1:-1, 1:-1] - x[:, :-2, 1:-1] - x[:, 2:, 1:-1] - x[:, 1:-1, :-2] - x[:, 1:-1, 2:]
    return float(np.sqrt((lap ** 2).mean()))

ref = energia('edm-nfe35')
with open(saida, 'w') as f:
    w = csv.writer(f)
    w.writerow(['sampler', 'nfe', 'detalhe'])
    for s in ['edm', 'ab2', 'ab2log']:
        for nfe in [5, 7, 9, 13, 19, 35]:
            if os.path.isdir(os.path.join(pasta, f'{s}-nfe{nfe}')):
                w.writerow([s, nfe, f'{energia(f"{s}-nfe{nfe}") / ref:.3f}'])
print('ok')
