from pathlib import Path
import json
import sys

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA))

from analisar_bandas_eeg import analisar_arquivo

FONTES = {
    "SC4001E0": {
        "nome": "Participante 1",
        "arquivos": {
            "Vigília": "delta_vigilia.csv",
            "Sono profundo": "delta_sono_profundo.csv",
        },
    },
    "SC4011E0": {
        "nome": "Participante 2",
        "arquivos": {
            "Vigília": "delta_vigilia_participante2.csv",
            "Sono profundo": "delta_sono_profundo_participante2.csv",
        },
    },
}

for identificador, participante in FONTES.items():
    janelas = []

    for estagio, arquivo in participante["arquivos"].items():
        registros = analisar_arquivo(
            participante["nome"], estagio, arquivo
        )

        for registro in registros:
            janelas.append({
                "participante": identificador,
                "estagio_sono": estagio,
                "intervalo": registro["intervalo"],
                "potencias": registro["potencias"],
            })

    janelas.sort(key=lambda item: item["intervalo"][0])

    for numero, janela in enumerate(janelas, start=1):
        janela["janela"] = numero

    for anterior, atual in zip(janelas, janelas[1:]):
        if atual["intervalo"][0] < anterior["intervalo"][0]:
            raise ValueError("As janelas não estão em ordem cronológica.")

    destino = PASTA / f"potencias_{identificador}.json"

    with open(destino, "w", encoding="utf-8") as arquivo:
        json.dump(janelas, arquivo, indent=4, ensure_ascii=False)

    print(f"\n{identificador} - {participante['nome']}")
    print(f"Janelas exportadas: {len(janelas)}")
    print(f"Arquivo criado: {destino}")
