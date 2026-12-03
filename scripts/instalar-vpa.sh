#!/usr/bin/env bash
# Instala o Vertical Pod Autoscaler 1.8 no cluster (rodar na VM, uma vez).
set -euo pipefail
[ -d ~/autoscaler ] || git clone --depth 1 -b vpa-release-1.8 https://github.com/kubernetes/autoscaler.git ~/autoscaler
cd ~/autoscaler/vertical-pod-autoscaler
./hack/vpa-up.sh
kubectl rollout status deploy -n kube-system vpa-recommender vpa-updater vpa-admission-controller
kubectl get pods -n kube-system | grep vpa
