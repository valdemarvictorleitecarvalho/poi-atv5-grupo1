#!/usr/bin/env bash
# Volta a aplicação ao estado do manifesto entre um cenário e outro (rodar na VM).
# Uso: bash scripts/resetar.sh <cpu-bound|memory-bound|io-bound>
set -euo pipefail
app=${1:?informe a aplicacao}
kind=$(kubectl get deploy -n poi "$app" >/dev/null 2>&1 && echo deploy || echo sts)
kubectl delete hpa,vpa -n poi -l app="$app" --ignore-not-found
kubectl delete vpacheckpoint -n poi --all --ignore-not-found
kubectl rollout restart deploy vpa-recommender -n kube-system
kubectl apply -f "k8s/$app.yaml"
kubectl rollout restart "$kind/$app" -n poi
kubectl rollout status "$kind/$app" -n poi
kubectl get pods -n poi -l app="$app" -o custom-columns=POD:.metadata.name,REQ:.spec.containers[0].resources.requests
