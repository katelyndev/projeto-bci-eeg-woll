
from pathlib import Path
import json
from collections import Counter

PASTA = Path(__file__).resolve().parent

ARQUIVO_QUALIDADE = PASTA / "resultado_qualidade_delta.json"
ARQUIVO_BANDAS = PASTA / "investigacao_bandas_amplitude.json"
ARQUIVO_SAIDA = PASTA / "cruzamento_qualidade_potencias.json"


def carregar_json(caminho):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def cruzar_dados(qualidade, bandas):
    resultado = []
    indice_qualidade = {}

    for participante, dados in qualidade["participantes"].items():
        for janela in dados["janelas"]:
            chave = (
                participante,
                janela["inicio_s"],
                janela["fim_s"]
            )
            indice_qualidade[chave] = janela

    for registro in bandas:
        participante = registro["participante"]
        inicio, fim = registro["intervalo"]

        chave = (participante, inicio, fim)

        if chave not in indice_qualidade:
            raise ValueError(
                f"Janela sem correspondência: {chave}"
            )

        janela_qualidade = indice_qualidade[chave]

        resultado.append({
            "participante": participante,
            "intervalo": registro["intervalo"],
            "condicao": registro["condicao"],
            "qualidade": {
                "estado": janela_qualidade["estado"],
                "tipo_analise": janela_qualidade["tipo_analise"],
                "canais_validos": janela_qualidade["canais_validos"],
                "problemas": janela_qualidade["problemas"]
            },
            "metricas": registro["metricas"]
        })

    return resultado


def main():
    qualidade = carregar_json(ARQUIVO_QUALIDADE)
    bandas = carregar_json(ARQUIVO_BANDAS)

    resultado = cruzar_dados(qualidade, bandas)

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
        json.dump(
            resultado,
            arquivo,
            indent=4,
            ensure_ascii=False
        )

    estados = Counter(
        registro["qualidade"]["estado"]
        for registro in resultado
    )

    print("CRUZAMENTO CONCLUÍDO")
    print(f"Total de janelas: {len(resultado)}")
    print(f"Estados de qualidade: {dict(estados)}")
    print(
        "Janelas com problemas:",
        sum(bool(r["qualidade"]["problemas"]) for r in resultado)
    )
    print(f"Arquivo gerado: {ARQUIVO_SAIDA.name}")


if __name__ == "__main__":
    main()
    