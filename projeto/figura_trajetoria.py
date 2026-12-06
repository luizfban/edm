# Mostra a trajetória do ruído até a imagem (Heun, 18 passos) para algumas sementes.
# Uso, na raiz do repositório: python projeto/figura_trajetoria.py REDE.pkl SAIDA.png
import os, pickle, sys
import numpy as np
import torch
import PIL.Image as Image
sys.argv, args = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import generate as g
import dnnlib

with dnnlib.util.open_url(args[0]) as f:
    net = pickle.load(f)['ema'].to(g.DEVICE)

sementes = [3, 4, 9, 26, 31]
lat = torch.stack([torch.randn([3, 32, 32], generator=torch.Generator().manual_seed(s)) for s in sementes]).to(g.DEVICE)

# Heun do EDM, guardando x depois de cada passo
n, rho, smin, smax = 18, 7, 0.002, 80
i = torch.arange(n, dtype=g.FLOAT, device=g.DEVICE)
ts = (smax ** (1 / rho) + i / (n - 1) * (smin ** (1 / rho) - smax ** (1 / rho))) ** rho
ts = torch.cat([net.round_sigma(ts), torch.zeros_like(ts[:1])])
x = lat.to(g.FLOAT) * ts[0]
estados = [(ts[0].item(), x)]
for k in range(n):
    tc, tn = ts[k], ts[k + 1]
    d = (x - net(x, tc).to(g.FLOAT)) / tc
    xn = x + (tn - tc) * d
    if k < n - 1:
        d2 = (xn - net(xn, tn).to(g.FLOAT)) / tn
        xn = x + (tn - tc) * (0.5 * d + 0.5 * d2)
    x = xn
    estados.append((tn.item(), x))

# colunas: sigma perto de 80, 5, 2,5, 1,2, 0,6, 0,2 e 0
alvos = [80, 5, 2.5, 1.2, 0.6, 0.2, 0]
cols = [min(estados, key=lambda e: abs(e[0] - a)) for a in alvos]
S, gap = 32 * 4, 8
img = Image.new('RGB', (len(cols) * S + (len(cols) - 1) * gap, len(sementes) * S + (len(sementes) - 1) * gap), 'white')
for c, (sig, xs) in enumerate(cols):
    v = (xs / np.sqrt(1 + sig ** 2)).clamp(-1, 1)  # escala só para visualizar
    v = ((v + 1) * 127.5).round().to(torch.uint8).permute(0, 2, 3, 1).cpu().numpy()
    for r in range(len(sementes)):
        im = Image.fromarray(v[r]).resize((S, S), Image.NEAREST)
        img.paste(im, (c * (S + gap), r * (S + gap)))
img.save(args[1])
print('sigmas:', [round(c[0], 3) for c in cols])
