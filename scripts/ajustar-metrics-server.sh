#!/usr/bin/env bash
# Faz o metrics-server coletar a cada 15 s (o addon do Minikube vem com 60 s), para o HPA reagir mais rápido (rodar na VM).
set -euo pipefail
kubectl -n kube-system get deploy metrics-server -o yaml \
  | sed 's/--metric-resolution=60s/--metric-resolution=15s/g' \
  | kubectl apply -f -
kubectl -n kube-system rollout status deploy metrics-server
kubectl -n kube-system get deploy metrics-server -o jsonpath='{.spec.template.spec.containers[0].args}'; echo
