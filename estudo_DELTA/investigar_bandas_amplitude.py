from pathlib import Path
import csv
import json

import numpy as np
from scipy.signal import welch

PASTA = Path(__file__).resolve().parent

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

def calcular_metricas(sinal):
    sinal = np.asarray(sinal, dtype=float)

    amplitude = float(np.ptp(sinal))

    rms = float(np.sqrt(np.mean(sinal ** 2)))

    frequencias, psd = welch(
        sinal,
        fs=FREQUENCIA,
        nperseg=AMOSTRAS_JANELA
    )

    potencias = {}

    for banda, (minimo, maximo) in BANDAS.items():
        indices = (
            (frequencias >= minimo) &
            (frequencias <= maximo)
        )

        potencias[banda] = float(
            np.trapezoid(psd[indices], frequencias[indices])
        )

    potencia_total = sum(potencias.values())

    potencia_beta_relativa = (
        potencias["beta"] / potencia_total
        if potencia_total > 0
        else 0.0
    )

    return {
        "amplitude_pico_a_pico": amplitude,
        "rms": rms,
        "potencias": potencias,
        "beta_relativa": float(potencia_beta_relativa)
    }

FONTES = {
    "Participante 1": {
        "Vigília": "delta_vigilia.csv",
        "Sono profundo": "delta_sono_profundo.csv",
    },
    "Participante 2": {
        "Vigília": "delta_vigilia_participante2.csv",
        "Sono profundo": "delta_sono_profundo_participante2.csv",
    },
}

FONTES = {
    "Participante 1": {
        "Vigília": "delta_vigilia.csv",
        "Sono profundo": "delta_sono_profundo.csv",
    },
    "Participante 2": {
        "Vigília": "delta_vigilia_participante2.csv",
        "Sono profundo": "delta_sono_profundo_participante2.csv",
    },
}

def analisar_arquivo(arquivo):
    caminho = PASTA / arquivo

    resultados = []
    janela = []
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
                dados = np.asarray(janela, dtype=float).T

                resultados.append({
                    "intervalo": [
                        round(tempo - 29.99, 2),
                        round(tempo + 0.01, 2)
                    ],
                    "estagio_sono": estagio,
                    "metricas": {
                        nome: calcular_metricas(dados[indice])
                        for indice, nome in enumerate(NOMES_CANAIS)
                    }
                })

                janela = []

    return resultados

def main():
    todos_resultados = []

    for participante, estados in FONTES.items():
        for nome_estado, arquivo in estados.items():
            print(f"Analisando {participante} - {nome_estado}...")

            resultados = analisar_arquivo(arquivo)

            for registro in resultados:
                registro["participante"] = participante
                registro["condicao"] = nome_estado

            todos_resultados.extend(resultados)

    destino = PASTA / "investigacao_bandas_amplitude.json"

    with open(destino, "w", encoding="utf-8") as f:
        json.dump(
            todos_resultados,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("\nAnálise concluída!")
    print(f"Total de janelas: {len(todos_resultados)}")
    print(f"Resultado salvo em: {destino}")


if __name__ == "__main__":
    main()

    from pathlib import Path
import json
import numpy as np

PASTA = Path(__file__).resolve().parent

arquivo = PASTA / "investigacao_bandas_amplitude.json"

with open(arquivo, "r", encoding="utf-8") as f:
    dados = json.load(f)

    def calcular_estatisticas(valores):
    return {
        "media": float(np.mean(valores)),
        "mediana": float(np.median(valores)),
        "minimo": float(np.min(valores)),
        "maximo": float(np.max(valores))
    }

def agrupar_dados(dados):
    grupos = {}

    for registro in dados:
        participante = registro["participante"]
        condicao = registro["condicao"]

        for canal, metricas in registro["metricas"].items():
            chave = (participante, condicao, canal)

            if chave not in grupos:
                grupos[chave] = {
                    "rms": [],
                    "amplitude_pico_a_pico": [],
                    "delta": [],
                    "theta": [],
                    "alfa": [],
                    "beta": [],
                    "beta_relativa": []
                }

            for metrica in ["rms", "amplitude_pico_a_pico", "beta_relativa"]:
                grupos[chave][metrica].append(metricas[metrica])

            for banda in ["delta", "theta", "alfa", "beta"]:
                grupos[chave][banda].append(
                    metricas["potencias"][banda]
                )

    return grupos

    def main():
    grupos = agrupar_dados(dados)

    print(f"Total de janelas analisadas: {len(dados)}")
    print(f"Total de grupos: {len(grupos)}")

    for (participante, condicao, canal), metricas in grupos.items():

        print("\n" + "=" * 55)
        print(f"{participante} | {condicao} | {canal}")
        print("=" * 55)

        for nome, valores in metricas.items():

            if nome == "beta_relativa":
                valores = [valor * 100 for valor in valores]
                unidade = "%"
            elif nome in ["rms", "amplitude_pico_a_pico"]:
                unidade = "µV"
            else:
                unidade = "µV²"

            estatisticas = calcular_estatisticas(valores)

            print(f"\n{nome.upper()} ({unidade})")
            print(f"Média:   {estatisticas['media']:.2f}")
            print(f"Mediana: {estatisticas['mediana']:.2f}")
            print(f"Mínimo:  {estatisticas['minimo']:.2f}")
            print(f"Máximo:  {estatisticas['maximo']:.2f}")


if __name__ == "__main__":
    main()