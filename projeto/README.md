# Projeto final - Modelos Generativos para Imagens (UFMG)

Reprodução do EDM com o checkpoint oficial do CIFAR-10 (incondicional) e troca do sampler de Heun
(2 avaliações da rede por passo) por métodos multistep de 2ª ordem (1 avaliação por passo), em `generate.py`:

- `--sampler=ab2`: versão 1, Adams-Bashforth 2 direto na derivada da ODE
- `--sampler=ab2log`: versão 2, AB2 em log(sigma) só sobre a saída da rede (DPM-Solver++ 2M)

Rodado num Mac M4 Pro (MPS), com PyTorch 2.15 e Python 3.12.

```
N=5000 ./projeto/rodar_experimentos.sh "edm:5 ab2:9 ab2log:9"      # FID, sampler:passos
python projeto/erro_trajetoria.py REDE.pkl projeto/erro_trajetoria.csv  # erro contra a referência
python projeto/detalhe.py projeto/amostras projeto/detalhe.csv         # nível de detalhe
python projeto/figuras.py 9
```

Resultados em `resultados.csv` (FID com 5 mil amostras e as mesmas sementes), `erro_trajetoria.csv` e `detalhe.csv`.
