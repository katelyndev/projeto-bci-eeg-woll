
from pathlib import Path
import csv
import numpy as np
from scipy.signal import welch

PASTA = Path(__file__).resolve().parent

FREQUENCIA = 100
DURACAO_JANELA = 30
AMOSTRAS = FREQUENCIA * DURACAO_JANELA

CANAIS = ["Fpz-Cz_uV", "Pz-Oz_uV"]

ARQUIVOS = {
    "Participante 1": {
        "Vigilia": "delta_vigilia.csv",
        "Sono profundo": "delta_sono_profundo.csv",
    },
    "Participante 2": {
        "Vigilia": "delta_vigilia_participante2.csv",
        "Sono profundo": "delta_sono_profundo_participante2.csv",
    },
}


def calcular_potencia_delta(sinal):
    frequencias, psd = welch(
        sinal,
        fs=FREQUENCIA,
        nperseg=AMOSTRAS
    )

    faixa = (frequencias >= 0.5) & (frequencias <= 4.0)

    return np.trapezoid(psd[faixa], frequencias[faixa])


def analisar_arquivo(caminho):
    resultados = {canal: [] for canal in CANAIS}

    if not caminho.is_file():
        print(f"Arquivo não encontrado: {caminho}")
        return resultados

    janela = []
    ultimo_tempo = None
    ultimo_estagio = None

    with caminho.open("r", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)

        for linha in leitor:
            tempo = float(linha["tempo_s"])
            estagio = linha["estagio_sono"]

            if ultimo_tempo is not None:
                diferenca = tempo - ultimo_tempo

                if (
                    abs(diferenca - 1 / FREQUENCIA) > 0.001
                    or estagio != ultimo_estagio
                ):
                    janela = []

            janela.append([
                float(linha[canal]) for canal in CANAIS
            ])

            ultimo_tempo = tempo
            ultimo_estagio = estagio

            if len(janela) == AMOSTRAS:
                dados = np.asarray(janela, dtype=float)

                for indice, canal in enumerate(CANAIS):
                    sinal = dados[:, indice]

                    if not np.all(np.isfinite(sinal)):
                        continue

                    amplitude = np.ptp(sinal)
                    potencia = calcular_potencia_delta(sinal)

                    resultados[canal].append(
                        (amplitude, potencia)
                    )

                janela = []

    return resultados


def mostrar_resultados(nome, dados):
    print(f"\n=== {nome.upper()} ===")

    for canal in CANAIS:
        print(f"\nCanal: {canal}")

        for estado, resultados in dados.items():
            valores = np.asarray(
                resultados[canal],
                dtype=float
            )

            if valores.size == 0:
                print(f"{estado}: sem janelas válidas")
                continue

            amplitudes = valores[:, 0]
            potencias = valores[:, 1]

            correlacao = (
                np.corrcoef(amplitudes, potencias)[0, 1]
                if len(valores) > 1
                and np.std(amplitudes) > 0
                and np.std(potencias) > 0
                else np.nan
            )

            print(f"\n  Estado: {estado}")
            print(f"  Janelas: {len(valores)}")
            print(
                f"  Amplitude mediana: "
                f"{np.median(amplitudes):.2f} µV"
            )
            print(
                f"  Amplitude máxima: "
                f"{np.max(amplitudes):.2f} µV"
            )
            print(
                f"  Potência Delta média: "
                f"{np.mean(potencias):.2f} µV²"
            )
            print(
                f"  Correlação amplitude/Delta: "
                f"{correlacao:.3f}"
            )


def main():
    for participante, arquivos in ARQUIVOS.items():
        dados = {}

        for estado, nome_arquivo in arquivos.items():
            dados[estado] = analisar_arquivo(
                PASTA / nome_arquivo
            )

        mostrar_resultados(participante, dados)


if __name__ == "__main__":
    main()
