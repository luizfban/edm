# Mede o erro de cada sampler em relação a uma solução de referência da ODE
# (Heun com 256 passos). Mesmas sementes e mesmo ruído inicial para todos.
# Uso, na raiz do repositório: python projeto/erro_trajetoria.py REDE.pkl SAIDA.csv
import csv, os, pickle, sys
import torch
sys.argv, args = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import generate as g
import dnnlib

rede, saida = args[0], args[1]
with dnnlib.util.open_url(rede) as f:
    net = pickle.load(f)['ema'].to(g.DEVICE)

torch.manual_seed(0)
lat = torch.randn([250, 3, 32, 32], device=g.DEVICE)

def euler(net, lat, num_steps):
    return g.ablation_sampler(net, lat, num_steps=num_steps, solver='euler')

ref = g.edm_sampler(net, lat, num_steps=256)
samplers = {
    'euler': (euler, lambda n: n),               # 1 NFE por passo
    'edm': (g.edm_sampler, lambda n: (n + 1) // 2),  # Heun: NFE = 2*passos - 1
    'ab2': (g.ab2_sampler, lambda n: n),
    'ab2log': (g.ab2log_sampler, lambda n: n),
}
with open(saida, 'w') as f:
    w = csv.writer(f)
    w.writerow(['sampler', 'nfe', 'rmse'])
    for nfe in [5, 7, 9, 13, 19, 35]:
        for nome, (fn, passos) in samplers.items():
            x = fn(net, lat, num_steps=passos(nfe))
            # RMSE em níveis de cinza (0 a 255)
            rmse = ((x - ref) * 127.5).pow(2).mean(dim=[1, 2, 3]).sqrt().mean().item()
            w.writerow([nome, nfe, f'{rmse:.3f}'])
            print(nome, nfe, f'{rmse:.3f}', flush=True)
