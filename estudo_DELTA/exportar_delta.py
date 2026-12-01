
from pathlib import Path
import json

from analisar_delta import analisar_arquivo, ARQUIVOS, CANAIS

pasta = Path(__file__).resolve().parent
destino = pasta / "frontend_delta" / "dados_delta.json"

dados = {}

for estado, caminho in ARQUIVOS.items():
    resultados = analisar_arquivo(estado, caminho)

    dados[estado] = {}

    for canal in CANAIS:
        dados[estado][canal] = [
            round(float(valor), 4)
            for valor in resultados[canal]
        ]

destino.parent.mkdir(parents=True, exist_ok=True)

with open(destino, "w", encoding="utf-8") as arquivo:
    json.dump(dados, arquivo, indent=4, ensure_ascii=False)

print("\nArquivo JSON criado com sucesso!")
print("Local:", destino)
