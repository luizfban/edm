# Projeto final - Modelos Generativos para Imagens (UFMG)

Reprodução do EDM com o checkpoint oficial do CIFAR-10 (incondicional) e troca do sampler de Heun por um
Adams-Bashforth de 2ª ordem (`--sampler=ab2` em `generate.py`), que usa 1 avaliação da rede por passo.

Rodado num Mac M4 Pro (MPS), com PyTorch 2.15 e Python 3.12.

```
N=5000 ./projeto/rodar_experimentos.sh "edm:3 ab2:5 edm:5 ab2:9 edm:18 ab2:35"
python projeto/figuras.py 9
```

Os resultados estão em `resultados.csv` (FID com 5 mil amostras e as mesmas sementes nos dois samplers).
