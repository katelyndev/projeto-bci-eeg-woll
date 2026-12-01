
from pathlib import Path
import json
import numpy as np

PASTA = Path(__file__).resolve().parent

arquivo = PASTA / "cruzamento_qualidade_potencias.json"

with open(arquivo, "r", encoding="utf-8") as f:
    dados = json.load(f)

grupos = {}

for registro in dados:
    participante = registro["participante"]
    condicao = registro["condicao"]

    for canal, metricas in registro["metricas"].items():
        chave = (participante, condicao, canal)

        if chave not in grupos:
            grupos[chave] = []

        amplitude = metricas["amplitude_pico_a_pico"]
        grupos[chave].append(amplitude)

for (participante, condicao, canal), valores in grupos.items():
    valores = np.array(valores)

    print("\n" + "=" * 55)
    print(f"{participante} | {condicao} | {canal}")
    print("=" * 55)

    print(f"Quantidade de janelas: {len(valores)}")
    print(f"Média: {np.mean(valores):.2f} µV")
    print(f"Mediana: {np.median(valores):.2f} µV")
    print(f"Percentil 90: {np.percentile(valores, 90):.2f} µV")
    print(f"Percentil 95: {np.percentile(valores, 95):.2f} µV")
    print(f"Percentil 99: {np.percentile(valores, 99):.2f} µV")
    print(f"Máximo: {np.max(valores):.2f} µV")
