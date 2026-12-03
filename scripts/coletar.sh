#!/usr/bin/env bash
# Grava réplicas, CPU/memória e requests dos pods a cada 5 s (rodar na VM; Ctrl+C para parar).
# Uso: bash scripts/coletar.sh <app> <cenario>
set -u
app=${1:?informe a aplicacao}; cen=${2:?informe o cenario}
kind=$(kubectl get deploy -n poi "$app" >/dev/null 2>&1 && echo deploy || echo sts)
out=resultados/$app/$cen-metricas.csv
mkdir -p "resultados/$app"
echo "epoch,replicas,pod,cpu_m,mem_mi,cpu_request,mem_request" > "$out"
while true; do
  e=$(date +%s)
  r=$(kubectl get "$kind" "$app" -n poi -o jsonpath='{.status.readyReplicas}')
  kubectl top pods -n poi -l app="$app" --no-headers 2>/dev/null | while read -r pod cpu mem; do
    req=$(kubectl get pod "$pod" -n poi -o jsonpath='{.spec.containers[0].resources.requests.cpu},{.spec.containers[0].resources.requests.memory}')
    echo "$e,${r:-0},$pod,${cpu%m},${mem%Mi},$req"
  done | tee -a "$out"
  sleep 5
done
