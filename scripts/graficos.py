"""Gráficos e tabela-resumo de uma aplicação a partir dos CSVs do k6 e do coletor.
Uso: python3 scripts/graficos.py <app>   (lê resultados/<app>/*-k6.csv[.gz] e *-metricas.csv)
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

CENARIOS = ["base", "hpa-a", "hpa-b", "vpa-a", "vpa-b"]
JANELA = 10  # segundos por ponto
DEPOIS = 150  # segundos mostrados após o fim da carga
UNIDADES = {"": 1, "m": 1e-3, "k": 1e3, "M": 1e6, "G": 1e9, "Ki": 2**10, "Mi": 2**20, "Gi": 2**30}


def quantidade(v):
    n, u = re.fullmatch(r"([\d.]+)([a-zA-Z]*)", str(v)).groups()
    return float(n) * UNIDADES[u]


def arquivo_k6(pasta, cen):
    return next((p for p in (pasta / f"{cen}-k6.csv", pasta / f"{cen}-k6.csv.gz") if p.exists()), None)


def carregar(pasta, cen):
    k6 = pd.read_csv(arquivo_k6(pasta, cen), usecols=["metric_name", "timestamp", "metric_value", "status"])
    t0 = k6.timestamp.min()
    k6["t"] = (k6.timestamp - t0) // JANELA * JANELA
    met = pd.read_csv(pasta / f"{cen}-metricas.csv")
    met["t"] = (met.epoch - t0) // JANELA * JANELA
    met["cpu_req_m"] = met.cpu_request.map(quantidade) * 1000
    met["mem_req_mi"] = met.mem_request.map(quantidade) / 2**20
    fim = k6.t.max() + DEPOIS
    return k6, met[(met.t >= 0) & (met.t <= fim)]


def series(k6, met):
    dur = k6[k6.metric_name == "http_req_duration"]
    reqs = k6[k6.metric_name == "http_reqs"]
    ok = reqs.status == 200
    ts = sorted(reqs.t.unique())
    por_epoch = met.groupby(["t", "epoch"]).agg(
        replicas=("replicas", "first"), cpu=("cpu_m", "sum"), mem=("mem_mi", "sum"),
        cpu_req=("cpu_req_m", "sum"), mem_req=("mem_req_mi", "sum"))
    por_t = por_epoch.groupby("t")
    return {
        "Latência p95 (ms, escala log)": dur.groupby("t").metric_value.quantile(0.95),
        "Vazão com 200 (req/s)": reqs[ok].groupby("t").size().reindex(ts, fill_value=0) / JANELA,
        "Erros (req/s)": reqs[~ok].groupby("t").size().reindex(ts, fill_value=0) / JANELA,
        "Réplicas prontas (mínimo na janela)": por_t.replicas.min(),
        "CPU usada, soma dos pods (millicores)": por_t.cpu.mean(),
        "Memória usada, soma dos pods (MiB)": por_t.mem.mean(),
        "CPU reservada (requests, millicores)": por_t.cpu_req.max(),
        "Memória reservada (requests, MiB)": por_t.mem_req.max(),
    }, dur, ok, met


def main(app):
    pasta = Path("resultados") / app
    cens = [c for c in CENARIOS if arquivo_k6(pasta, c) and (pasta / f"{c}-metricas.csv").exists()]
    fig, eixos = plt.subplots(4, 2, figsize=(14, 15), sharex=True)
    linhas = []
    for cen in cens:
        s, dur, ok, met = series(*carregar(pasta, cen))
        for ax, (titulo, serie) in zip(eixos.flat, s.items()):
            ax.plot(serie.index / 60, serie.values, label=cen)
            ax.set_title(titulo)
        linhas.append({
            "cenario": cen,
            "p50_ms": round(dur.metric_value.median(), 1),
            "p95_ms": round(dur.metric_value.quantile(0.95), 1),
            "req_ok": int(ok.sum()),
            "erros_%": round(100 * (~ok).mean(), 2),
            "replicas_max": int(met.replicas.max()),
            "cpu_media_m": round(met.groupby("epoch").cpu_m.sum().mean(), 1),
            "mem_media_mi": round(met.groupby("epoch").mem_mi.sum().mean(), 1),
            "cpu_req_max_m": round(met.groupby("epoch").cpu_req_m.sum().max()),
            "mem_req_max_mi": round(met.groupby("epoch").mem_req_mi.sum().max()),
        })
    eixos[0][0].set_yscale("log")
    for ax in eixos[-1]:
        ax.set_xlabel("minutos desde o início da carga")
    for ax in eixos.flat:
        ax.grid(alpha=0.3)
    eixos[0][0].legend()
    fig.suptitle(app)
    fig.tight_layout()
    fig.savefig(pasta / f"{app}-graficos.png", dpi=130)
    tabela = pd.DataFrame(linhas)
    tabela.to_csv(pasta / f"{app}-resumo.csv", index=False)
    print(tabela.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
