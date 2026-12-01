
from pathlib import Path
import csv
import json
import sys

import numpy as np
from scipy.signal import welch

PASTA = Path(__file__).resolve().parent
RAIZ_PROJETO = PASTA.parent
sys.path.insert(0, str(RAIZ_PROJETO))

from validar_sinal.qualidade import validar_qualidade

FREQUENCIA = 100
DURACAO_JANELA = 30
AMOSTRAS_JANELA = FREQUENCIA * DURACAO_JANELA

CANAIS = ["Fpz-Cz_uV", "Pz-Oz_uV"]
NOMES_CANAIS = ["EEG Fpz-Cz", "EEG Pz-Oz"]

BANDAS = {
    "delta": (0.5, 4.0),
    "theta": (4.0, 8.0),
    "alfa": (8.0, 13.0),
    "beta": (13.0, 30.0),
}

PARTICIPANTES = {
    "Participante 1": {
        "Vigilia": "delta_vigilia.csv",
        "Sono profundo": "delta_sono_profundo.csv",
    },
    "Participante 2": {
        "Vigilia": "delta_vigilia_participante2.csv",
        "Sono profundo": "delta_sono_profundo_participante2.csv",
    },
}


def calcular_potencia_bandas(sinal):
    sinal = np.asarray(sinal, dtype=float)

    frequencias, psd = welch(
        sinal,
        fs=FREQUENCIA,
        nperseg=AMOSTRAS_JANELA
    )

    resultados = {}

    for banda, (minimo, maximo) in BANDAS.items():
        indices = (frequencias >= minimo) & (frequencias <= maximo)

        resultados[banda] = float(
            np.trapezoid(psd[indices], frequencias[indices])
        )

    return resultados


def analisar_arquivo(participante, nome_estado, arquivo):
    caminho = PASTA / arquivo

    if not caminho.is_file():
        print(f"Arquivo não encontrado: {caminho}")
        return []

    resultados = []
    janela = []
    numero_janela = 0
    tempo_anterior = None
    estagio_anterior = None

    with open(caminho, "r", encoding="utf-8-sig", newline="") as f:
        leitor = csv.DictReader(f)

        for linha in leitor:
            tempo = float(linha["tempo_s"])
            estagio = linha["estagio_sono"]

            if tempo_anterior is not None:
                diferenca = tempo - tempo_anterior

                if (
                    not np.isclose(diferenca, 1 / FREQUENCIA, atol=0.001)
                    or estagio != estagio_anterior
                ):
                    janela = []

            janela.append([
                float(linha[CANAIS[0]]),
                float(linha[CANAIS[1]])
            ])

            tempo_anterior = tempo
            estagio_anterior = estagio

            if len(janela) == AMOSTRAS_JANELA:
                numero_janela += 1

                dados = np.asarray(janela, dtype=float).T

                problemas = validar_qualidade(dados, NOMES_CANAIS)

                alertas = [
                    {
                        "canal": problema["canal"],
                        "motivo": problema["motivo"]
                    }
                    for problema in problemas
                ]

                estado = "suspensa" if alertas else "valida"

                registro = {
                    "participante": participante,
                    "janela": numero_janela,
                    "intervalo": [
                        round(tempo - 29.99, 2),
                        round(tempo + 0.01, 2)
                    ],
                    "estado": estado,
                    "alertas": alertas,
                    "necessarios": NOMES_CANAIS,
                    "potencias": []
                }

                if estado == "valida":
                    for indice, nome_canal in enumerate(NOMES_CANAIS):
                        potencias = calcular_potencia_bandas(dados[indice])

                        registro["potencias"].append({
                            "canal": nome_canal,
                            **potencias,
                            "unidade": "uV²"
                        })

                resultados.append(registro)
                janela = []

    print(
        f"{participante} | {nome_estado}: "
        f"{len(resultados)} janelas processadas"
    )

    return resultados


def main():
    todos_resultados = []

    for participante, estados in PARTICIPANTES.items():
        for nome_estado, arquivo in estados.items():
            resultados = analisar_arquivo(
                participante,
                nome_estado,
                arquivo
            )
            todos_resultados.extend(resultados)

    destino = PASTA / "potencias_por_janela.json"

    with open(destino, "w", encoding="utf-8") as f:
        json.dump(
            todos_resultados,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("\nProcessamento concluído!")
    print(f"Total de janelas: {len(todos_resultados)}")
    print(f"JSON gerado em: {destino}")


if __name__ == "__main__":
    main()
