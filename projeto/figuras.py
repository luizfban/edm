# Gera as figuras do relatório e dos slides a partir dos CSVs e das amostras.
import csv, glob, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import PIL.Image as Image

P = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(P, 'figuras')
os.makedirs(FIG, exist_ok=True)

SERIES = {  # nome, cor, marcador (a ordem das cores é fixa)
    'edm': ('Heun (original)', '#257de0', 'o'),
    'ab2': ('AB2 em σ (versão 1)', '#f47230', 's'),
    'ab2log': ('AB2 em log σ (versão 2)', '#00b894', 'D'),
    'euler': ('Euler (referência, 1ª ordem)', '#9a9a9a', 'v'),
}

def eixo(ax):
    ax.grid(True, which='major', color='#e6e6e6', lw=0.8)
    ax.grid(False, which='minor')
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)
    for s in ['left', 'bottom']:
        ax.spines[s].set_color('#bbbbbb')
    ax.tick_params(colors='#555', labelsize=10)

def grafico(arquivo, coluna, chaves, ylabel, saida, loglog=False, linha1=False):
    rows = list(csv.DictReader(open(os.path.join(P, arquivo))))
    fig, ax = plt.subplots(figsize=(6.4, 3.7), dpi=220)
    nfes = sorted({int(r['nfe']) for r in rows})
    finais = []
    for key in chaves:
        pts = sorted((int(r['nfe']), float(r[coluna])) for r in rows if r['sampler'] == key)
        if not pts:
            continue
        nome, cor, marc = SERIES[key]
        x, y = zip(*pts)
        ax.plot(x, y, color=cor, lw=2, marker=marc, ms=5.5, label=nome,
                markeredgecolor='white', markeredgewidth=1.1, zorder=3)
        finais.append((y[-1], nome))
    ax.set_yscale('log')
    if linha1:
        ax.axhline(1, color='#555', lw=1, ls='--', zorder=2)
        ax.text(nfes[-1], 1.06, 'referência', fontsize=9, color='#555', ha='right', va='bottom')
        ax.text(nfes[3], 3.0, 'acima de 1, sobra ruído', fontsize=9, color='#777', ha='left')
        ax.text(nfes[3], 0.3, 'abaixo de 1, imagem borrada', fontsize=9, color='#777', ha='left')
        ax.set_yticks([0.25, 0.5, 1, 2, 4, 8])
        ax.set_yticklabels(['0,25', '0,5', '1', '2', '4', '8'])
        ax.minorticks_off()
    if loglog:
        ax.set_xscale('log')
    ax.set_xticks(nfes)
    ax.set_xticklabels([str(n) for n in nfes])
    ax.minorticks_off() if loglog else None
    ax.set_xlabel('NFE (avaliações da rede por imagem)', fontsize=11, color='#333')
    ax.set_ylabel(ylabel, fontsize=11, color='#333')
    eixo(ax)
    ax.legend(frameon=False, fontsize=10, loc='upper right')
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, saida))
    plt.close(fig)

# 1) FID x NFE
if os.path.exists(os.path.join(P, 'resultados.csv')):
    grafico('resultados.csv', 'fid', ['edm', 'ab2', 'ab2log'], 'FID (escala log, 5 mil amostras)', 'fid_nfe.png')
    grafico('resultados.csv', 'fid', ['edm', 'ab2'], 'FID (escala log, 5 mil amostras)', 'fid_nfe_v1.png')

# 2) erro em relação à referência x NFE
if os.path.exists(os.path.join(P, 'erro_trajetoria.csv')):
    grafico('erro_trajetoria.csv', 'rmse', ['euler', 'edm', 'ab2', 'ab2log'],
            'erro RMSE para a referência (0 a 255, log)', 'erro_nfe.png', loglog=True)

# 2b) nível de detalhe relativo à referência
if os.path.exists(os.path.join(P, 'detalhe.csv')):
    grafico('detalhe.csv', 'detalhe', ['edm', 'ab2', 'ab2log'],
            'nível de detalhe (1 = Heun com 35 NFE)', 'detalhe_nfe.png', linha1=True)
    grafico('detalhe.csv', 'detalhe', ['edm', 'ab2'],
            'nível de detalhe (1 = Heun com 35 NFE)', 'detalhe_nfe_v1.png', linha1=True)

# 3) diagrama dos passos com 9 NFE, eixo em sigma^(1/7) como no EDM
def tsteps(n, rho=7, smin=0.002, smax=80):
    i = np.arange(n)
    t = (smax ** (1 / rho) + i / (n - 1) * (smin ** (1 / rho) - smax ** (1 / rho))) ** rho
    return np.append(t, 0)

fig, ax = plt.subplots(figsize=(7.2, 2.3), dpi=220)
pos = lambda s: s ** (1 / 7)
linhas = [('Heun, 5 passos', '#257de0', tsteps(5), True),
          ('AB2 (versões 1 e 2), 9 passos', '#00b894', tsteps(9), False)]
for k, (nome, cor, t, heun) in enumerate(linhas):
    y = 1 - k
    ax.plot([pos(t[0]), pos(t[-1])], [y, y], color='#cccccc', lw=1, zorder=1)
    for i in range(len(t) - 1):
        a, b = pos(t[i]), pos(t[i + 1])
        ax.annotate('', xy=(b, y), xytext=(a, y), arrowprops=dict(arrowstyle='-|>', color=cor, lw=1.6, shrinkA=4, shrinkB=4))
        ax.plot(a, y, 'o', color=cor, ms=7, markeredgecolor='white', zorder=3)
        if heun and i < len(t) - 2:
            ax.plot(b, y + 0.18, 'o', color=cor, ms=5.5, markerfacecolor='white', markeredgewidth=1.5, zorder=3)
    ax.text(pos(80) + 0.05, y + 0.32, nome, fontsize=8.5, color='#333', ha='left')
ax.plot([], [], 'o', color='#555', ms=6, label='avaliação da rede no início do passo')
ax.plot([], [], 'o', color='#555', ms=5, markerfacecolor='white', markeredgewidth=1.5, label='avaliação extra do Heun (correção)')
ticks = [80, 10, 1, 0.1, 0.01, 0]
ax.set_xticks([pos(s) for s in ticks])
ax.set_xticklabels(['80', '10', '1', '0,1', '0,01', '0'])
ax.set_xlim(pos(80) + 0.1, -0.1)
ax.set_ylim(-0.6, 1.7)
ax.set_yticks([])
ax.set_xlabel('nível de ruído σ (do ruído puro até a imagem)', fontsize=8.5, color='#333')
for s in ['top', 'right', 'left']:
    ax.spines[s].set_visible(False)
ax.spines['bottom'].set_color('#bbbbbb')
ax.tick_params(colors='#555', labelsize=10)
ax.legend(frameon=False, fontsize=7.5, loc='lower right', bbox_to_anchor=(1, -0.05), ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, 'passos.png'))
plt.close(fig)

# 4) grades 6x6 com as mesmas sementes
def grade(pasta, nome, n=6):
    fs = sorted(glob.glob(os.path.join(P, 'amostras', pasta, '*', '*.png')))[:n * n]
    g = Image.new('RGB', (32 * n + (n - 1), 32 * n + (n - 1)), 'white')
    for i, f in enumerate(fs):
        g.paste(Image.open(f), ((i % n) * 33, (i // n) * 33))
    g.resize((g.width * 4, g.height * 4), Image.NEAREST).save(os.path.join(FIG, nome))

# faixa da capa: 12 imagens do baseline com 35 NFE
fs = sorted(glob.glob(os.path.join(P, 'amostras', 'edm-nfe35', '000000', '*.png')))[:12]
if fs:
    f = Image.new('RGB', (12 * 32 + 11 * 3, 32), 'white')
    for i, a in enumerate(fs):
        f.paste(Image.open(a), (i * 35, 0))
    f.resize((f.width * 4, f.height * 4), Image.NEAREST).save(os.path.join(FIG, 'faixa.png'))

for nfe in sys.argv[1:] or ['9', '35']:
    for s in ['edm', 'ab2', 'ab2log']:
        if glob.glob(os.path.join(P, 'amostras', f'{s}-nfe{nfe}')):
            grade(f'{s}-nfe{nfe}', f'grade_{s}_nfe{nfe}.png')
print('ok')
