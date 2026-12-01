from pathlib import Path
import csv
import numpy as np
from scipy.signal import welch
from validar_sinal.qualidade import validar_qualidade
import matplotlib.pyplot as plt

pasta = Path(__file__).resolve().parent

FREQUENCIA = 100
DURACAO_JANELA = 30
AMOSTRAS_JANELA = FREQUENCIA * DURACAO_JANELA
INICIO_EVENTO = 13
FIM_EVENTO = 16
INICIO_SEGUNDO_ANALISE = 18
FIM_SEGUNDO_ANALISE = 21

CANAIS = ["Fpz-Cz_uV", "Pz-Oz_uV"]

ARQUIVOS = {
    "Vigilia": pasta / "delta_vigilia.csv",
    "Sono profundo": pasta / "delta_sono_profundo.csv"
}

def calcular_potencia_muscular(sinal):

    frequencias, densidade = welch(
        sinal,
        fs=FREQUENCIA,
        nperseg=FREQUENCIA * 2
    )

    faixa_muscular = (
        (frequencias >= 20) &
        (frequencias <= 40)
    )

    potencia = np.trapezoid(
        densidade[faixa_muscular],
        frequencias[faixa_muscular]
    )

    return potencia

def calcular_espectro(sinal):

    frequencias, densidade = welch(
        sinal,
        fs=FREQUENCIA,
        nperseg=FREQUENCIA * 2
    )

    return frequencias, densidade


def comparar_trechos(dados):

    duracao_trecho = 3
    amostras_trecho = duracao_trecho * FREQUENCIA

    print("\n=== COMPARAÇÃO DOS TRECHOS DE 3 SEGUNDOS ===")

    for indice, canal in enumerate(CANAIS):

        print(f"\nCanal: {canal}")

        potencias = []

        # Analisa o evento exato de 13 a 16 segundos
        inicio_evento = INICIO_EVENTO * FREQUENCIA
        fim_evento = FIM_EVENTO * FREQUENCIA

        trecho_evento = dados[
            inicio_evento:fim_evento,
            indice
        ]

        inicio_segundo = INICIO_SEGUNDO_ANALISE * FREQUENCIA
        fim_segundo = FIM_SEGUNDO_ANALISE * FREQUENCIA

        trecho_segundo = dados[
            inicio_segundo:fim_segundo,
            indice
        ]

        potencia_evento = calcular_potencia_muscular(
            trecho_evento
        )

        potencia_segundo = calcular_potencia_muscular(
            trecho_segundo
        )

        plt.figure(figsize=(12, 4))

        tempo_trecho = np.arange(
            len(trecho_evento)
        ) / FREQUENCIA

        plt.plot(
            tempo_trecho,
            trecho_evento,
            label="Evento (13–16s)"
        )

        plt.plot(
            tempo_trecho,
            trecho_segundo,
            label="Segundo trecho (18–21s)"
        )

        plt.title(f"Comparação dos sinais - {canal}")
        plt.xlabel("Tempo relativo (segundos)")
        plt.ylabel("Amplitude (µV)")
        plt.legend()
        plt.grid()
        plt.tight_layout()
        plt.show()

        print(
            f"Segundo trecho (18-21s): {potencia_segundo:.4f} µV²"
        )

        print(
            f"Evento (13-16s): {potencia_evento:.4f} µV²"
        )

        # Analisa os outros trechos de 3 segundos
        for inicio in range(0, DURACAO_JANELA, duracao_trecho):

            fim = inicio + duracao_trecho

            if inicio == 12 or inicio == 15:
                continue

            inicio_amostra = inicio * FREQUENCIA
            fim_amostra = inicio_amostra + amostras_trecho

            trecho = dados[
                inicio_amostra:fim_amostra,
                indice
            ]

            potencia = calcular_potencia_muscular(trecho)

            potencias.append(potencia)

            print(
                f"Trecho {inicio:02d}-{fim:02d}s: "
                f"{potencia:.4f} µV²"
            )

        mediana_referencia = np.median(potencias)

        print(
            f"Mediana dos outros trechos: "
            f"{mediana_referencia:.4f} µV²"
        )

        fator_comparacao = potencia_evento / mediana_referencia

        print(
            f"Evento em relação à mediana: "
            f"{fator_comparacao:.2f} vezes"
        )


def analisar_arquivo(nome_estado, caminho):

    print(f"\n=== {nome_estado.upper()} ===")

    resultados = {
        canal: [] for canal in CANAIS
    }

    maiores_janelas = {
        canal: [] for canal in CANAIS
    }

    janela = []
    total_janelas = 0
    dados_janela_203 = None
    ultimo_tempo = None
    ultimo_estagio = None

    with open(caminho, "r", newline="") as arquivo:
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

            ultimo_tempo = tempo
            ultimo_estagio = estagio

            if not janela:
                inicio_janela = tempo

            janela.append([
                float(linha[canal])
                for canal in CANAIS
            ])

            if len(janela) == AMOSTRAS_JANELA:

                dados = np.asarray(janela)

                if nome_estado == "Sono profundo" and total_janelas + 1 == 203:
                    dados_janela_203 = (
                        dados.copy(),
                        inicio_janela
                    )

                problemas = validar_qualidade(dados.T, CANAIS)

                canais_com_problema = {
                    problema["canal"]
                    for problema in problemas
                }

                for indice, canal in enumerate(CANAIS):

                    if canal in canais_com_problema:
                        continue

                    sinal = dados[:, indice]

                    potencia = calcular_potencia_muscular(sinal)

                    resultados[canal].append(potencia)

                    maiores_janelas[canal].append(
                        (potencia, total_janelas + 1, inicio_janela)
                    )

                total_janelas += 1

                janela = []

    print(f"Janelas completas analisadas: {total_janelas}")

    for canal in CANAIS:
        valores = resultados[canal]

        if valores:
            print(f"\nCanal: {canal}")
            print(f"Janelas aproveitadas: {len(valores)}")
            print(f"Potência média (20–40 Hz): {np.mean(valores):.4f} µV²")
            print(f"Potência mediana (20–40 Hz): {np.median(valores):.4f} µV²")
            print(f"Percentil 95 (20–40 Hz): {np.percentile(valores, 95):.4f} µV²")
            maiores = sorted(
                maiores_janelas[canal],
                reverse=True
            )[:5]

            print("Cinco maiores potências:")

            for potencia, numero_janela, tempo_inicio in maiores:
                print(
                    f"Janela {numero_janela} "
                    f"(início: {tempo_inicio:.2f}s): "
                    f"{potencia:.4f} µV²"
                )

    if dados_janela_203 is not None:

        dados, tempo_inicio = dados_janela_203

        comparar_trechos(dados)

        inicio_amostra = INICIO_EVENTO * FREQUENCIA
        fim_amostra = FIM_EVENTO * FREQUENCIA

        sinal_evento = dados[
            inicio_amostra:fim_amostra,
            :
        ]

        tempo = (
            np.arange(len(dados)) / FREQUENCIA
        )

        for indice, canal in enumerate(CANAIS):

            plt.figure(figsize=(12, 4))

            plt.plot(
                tempo,
                dados[:, indice]
            )

            plt.title(
                f"{nome_estado} - {canal} - Janela 203"
            )

            plt.xlabel("Tempo (segundos)")
            plt.ylabel("Amplitude (µV)")
            plt.grid()
            plt.tight_layout()
            plt.show()

            inicio_segundo = INICIO_SEGUNDO_ANALISE * FREQUENCIA
            fim_segundo = FIM_SEGUNDO_ANALISE * FREQUENCIA

            sinal_segundo = dados[
                inicio_segundo:fim_segundo,
                indice
            ]

            frequencias_evento, potencia_evento = calcular_espectro(
                sinal_evento[:, indice]
            )

            frequencias_segundo, potencia_segundo = calcular_espectro(
                sinal_segundo
            )

            plt.figure(figsize=(10, 5))

            plt.semilogy(
                frequencias_segundo,
                potencia_segundo,
                label="Referência (18–21s)"
            )

            plt.semilogy(
                frequencias_evento,
                potencia_evento,
                label="Trecho de 13 a 16 segundos"
            )

            plt.title(f"Comparação espectral - {canal}")
            plt.xlabel("Frequência (Hz)")
            plt.ylabel("Densidade espectral (µV²/Hz)")
            plt.legend()
            plt.grid()
            plt.tight_layout()
            plt.show()

    return resultados


resultados_vigilia = analisar_arquivo(
    "Vigília",
    ARQUIVOS["Vigilia"]
)

resultados_sono = analisar_arquivo(
    "Sono profundo",
    ARQUIVOS["Sono profundo"]
)