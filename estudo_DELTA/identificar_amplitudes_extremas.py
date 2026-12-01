
from pathlib import Path
import json
import numpy as np

PASTA = Path(__file__).resolve().parent
ARQUIVO = PASTA / "cruzamento_qualidade_potencias.json"

with open(ARQUIVO, "r", encoding="utf-8") as f:
    dados = json.load(f)

grupos = {}

for registro in dados:
    participante = registro["participante"]
    condicao = registro["condicao"]

    for canal, metricas in registro["metricas"].items():
        chave = (participante, condicao, canal)

        if chave not in grupos:
            grupos[chave] = []

        grupos[chave].append({
            "intervalo": registro["intervalo"],
            "amplitude": metricas["amplitude_pico_a_pico"],
            "estado": registro["qualidade"]["estado"]
        })

for (participante, condicao, canal), registros in grupos.items():

    amplitudes = np.array([
        r["amplitude"] for r in registros
    ])

    p95 = np.percentile(amplitudes, 95)
    p99 = np.percentile(amplitudes, 99)

    acima_p95 = [
        r for r in registros if r["amplitude"] > p95
    ]

    acima_p99 = [
        r for r in registros if r["amplitude"] > p99
    ]

    print("\n" + "=" * 55)
    print(f"{participante} | {condicao} | {canal}")
    print("=" * 55)

    print(f"Total de janelas: {len(registros)}")
    print(f"Percentil 95: {p95:.2f} µV")
    print(f"Janelas acima do P95: {len(acima_p95)} "
          f"({len(acima_p95)/len(registros)*100:.2f}%)")

    print(f"Percentil 99: {p99:.2f} µV")
    print(f"Janelas acima do P99: {len(acima_p99)} "
          f"({len(acima_p99)/len(registros)*100:.2f}%)")

    print(f"Janelas acima do P99 aceitas: "
          f"{sum(r['estado'] == 'aceito' for r in acima_p99)}")

    print("\nPrimeiras 5 janelas acima do P99:")

    for r in acima_p99[:5]:
        print(
            f"Intervalo: {r['intervalo']} | "
            f"Amplitude: {r['amplitude']:.2f} µV | "
            f"Qualidade: {r['estado']}"
        )
