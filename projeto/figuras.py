# Gera o gráfico FID x NFE e as grades de amostras usadas no relatório.
import csv, glob, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import PIL.Image as Image

P = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(P, 'figuras')
os.makedirs(FIG, exist_ok=True)

# Resultados
rows = list(csv.DictReader(open(os.path.join(P, 'resultados.csv'))))
series = {'edm': ('Heun (EDM original)', '#257de0', 'o'), 'ab2': ('AB2 (modificação)', '#f47230', 's')}
fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=200)
for key, (nome, cor, marc) in series.items():
    pts = sorted((int(r['nfe']), float(r['fid'])) for r in rows if r['sampler'] == key)
    if not pts:
        continue
    x, y = zip(*pts)
    ax.plot(x, y, color=cor, lw=2, marker=marc, ms=6, label=nome,
            markeredgecolor='white', markeredgewidth=1.2)
    ax.annotate(nome, (x[-1], y[-1]), xytext=(6, -8 if key == 'edm' else 8),
                textcoords='offset points', fontsize=8, color='#333', va='center')
ax.set_yscale('log')
ax.set_xlabel('NFE (avaliações da rede por imagem)', fontsize=9, color='#333')
ax.set_ylabel('FID (escala log, 5 mil amostras)', fontsize=9, color='#333')
ax.set_xticks(sorted({int(r['nfe']) for r in rows}))
ax.grid(True, which='major', color='#e6e6e6', lw=0.8)
ax.grid(False, which='minor')
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
for s in ['left', 'bottom']:
    ax.spines[s].set_color('#bbbbbb')
ax.tick_params(colors='#555', labelsize=8)
ax.legend(frameon=False, fontsize=8, loc='upper right')
ax.set_xlim(right=max(int(r['nfe']) for r in rows) * 1.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, 'fid_nfe.png'))

# Grades 6x6 com as mesmas sementes
def grade(pasta, nome, n=6):
    fs = sorted(glob.glob(os.path.join(P, 'amostras', pasta, '*', '*.png')))[:n * n]
    g = Image.new('RGB', (32 * n + (n - 1), 32 * n + (n - 1)), 'white')
    for i, f in enumerate(fs):
        g.paste(Image.open(f), ((i % n) * 33, (i // n) * 33))
    g.resize((g.width * 4, g.height * 4), Image.NEAREST).save(os.path.join(FIG, nome))

for nfe in sys.argv[1:] or ['9', '35']:
    for s in ['edm', 'ab2']:
        if glob.glob(os.path.join(P, 'amostras', f'{s}-nfe{nfe}')):
            grade(f'{s}-nfe{nfe}', f'grade_{s}_nfe{nfe}.png')
print('ok')
