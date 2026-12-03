"""Gráficos e tabela-resumo de uma aplicação a partir dos CSVs do k6 e do coletor.
Uso: python3 scripts/graficos.py <app>   (lê resultados/<app>/*-k6.csv e *-metricas.csv)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

CENARIOS = ["base", "hpa-a", "hpa-b", "vpa-a", "vpa-b"]
JANELA = 10  # segundos por ponto


def carregar(pasta, cen):
    k6 = pd.read_csv(pasta / f"{cen}-k6.csv", usecols=["metric_name", "timestamp", "metric_value", "status"])
    t0 = k6.timestamp.min()
    k6["t"] = (k6.timestamp - t0) // JANELA * JANELA
    met = pd.read_csv(pasta / f"{cen}-metricas.csv")
    met["t"] = (met.epoch - t0) // JANELA * JANELA
    return k6, met[met.t >= 0]


def series(k6, met):
    dur = k6[k6.metric_name == "http_req_duration"]
    reqs = k6[k6.metric_name == "http_reqs"]
    ok = reqs.status == 200
    ts = sorted(reqs.t.unique())
    por_t = met.groupby(["t", "epoch"]).agg(replicas=("replicas", "first"), cpu=("cpu_m", "sum"), mem=("mem_mi", "sum"))
    return {
        "Latência p95 (ms)": dur.groupby("t").metric_value.quantile(0.95),
        "Vazão com 200 (req/s)": reqs[ok].groupby("t").size().reindex(ts, fill_value=0) / JANELA,
        "Erros (req/s)": reqs[~ok].groupby("t").size().reindex(ts, fill_value=0) / JANELA,
        "Réplicas prontas": por_t.groupby("t").replicas.mean(),
        "CPU total (millicores)": por_t.groupby("t").cpu.mean(),
        "Memória total (MiB)": por_t.groupby("t").mem.mean(),
    }, dur, reqs, ok, met


def main(app):
    pasta = Path("resultados") / app
    cens = [c for c in CENARIOS if (pasta / f"{c}-k6.csv").exists() and (pasta / f"{c}-metricas.csv").exists()]
    fig, eixos = plt.subplots(3, 2, figsize=(14, 12), sharex=True)
    linhas = []
    for cen in cens:
        s, dur, reqs, ok, met = series(*carregar(pasta, cen))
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
        })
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
