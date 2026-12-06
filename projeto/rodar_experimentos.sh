#!/bin/bash
# Gera N imagens por configuração (mesmas sementes) e calcula o FID.
# Uso, na raiz do repositório:  N=5000 ./projeto/rodar_experimentos.sh "edm:5 ab2:9"   (sampler:passos)
set -e
NET=${NET:-https://nvlabs-fi-cdn.nvidia.com/edm/pretrained/edm-cifar10-32x32-uncond-vp.pkl}
REF=${REF:-https://nvlabs-fi-cdn.nvidia.com/edm/fid-refs/cifar10-32x32.npz}
N=${N:-5000}
OUT=projeto/amostras
[ -f projeto/resultados.csv ] || echo "sampler,passos,nfe,fid,tempo_s" > projeto/resultados.csv
for cfg in $1; do
  s=${cfg%%:*}; k=${cfg##*:}
  if [ "$s" = "edm" ]; then nfe=$((2*k-1)); else nfe=$k; fi
  t0=$(date +%s)
  python generate.py --network=$NET --outdir=$OUT/$s-nfe$nfe --seeds=0-$((N-1)) --subdirs --batch=500 --sampler=$s --steps=$k
  t1=$(date +%s)
  fid=$(python fid.py calc --images=$OUT/$s-nfe$nfe --ref=$REF --num=$N --batch=250 | tail -1)
  echo "$s,$k,$nfe,$fid,$((t1-t0))" >> projeto/resultados.csv
  echo ">> $s passos=$k NFE=$nfe FID=$fid"
done
