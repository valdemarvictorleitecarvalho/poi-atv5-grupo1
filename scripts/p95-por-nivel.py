"""p50 e p95 por nível de carga em cada cenário. Uso: python3 scripts/p95-por-nivel.py <app>"""
import sys
from pathlib import Path
import pandas as pd

NIVEIS = {"nível 1": (15, 75), "nível 2": (90, 150), "nível 3": (165, 225)}  # segundos desde o início da carga
pasta = Path("resultados") / sys.argv[1]
for cen in ["base", "hpa-a", "hpa-b", "vpa-a", "vpa-b"]:
    arq = next((p for p in (pasta / f"{cen}-k6.csv", pasta / f"{cen}-k6.csv.gz") if p.exists()), None)
    if not arq:
        continue
    d = pd.read_csv(arq, usecols=["metric_name", "timestamp", "metric_value"])
    d = d[d.metric_name == "http_req_duration"]
    t = d.timestamp - d.timestamp.min()
    partes = []
    for nome, (a, b) in NIVEIS.items():
        s = d.metric_value[(t >= a) & (t < b)]
        partes.append(f"{nome}: p50={s.quantile(.5):.0f} p95={s.quantile(.95):.0f} ms")
    print(f"{cen:6} | " + " | ".join(partes))
