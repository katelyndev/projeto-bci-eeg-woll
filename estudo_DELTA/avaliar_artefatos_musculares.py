from pathlib import Path
import csv
import numpy as np
from scipy.signal import welch
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from validar_sinal.qualidade import validar_qualidade

pasta = Path(__file__).resolve().parent

FREQUENCIA = 100

DURACAO_TRECHO = 3
AMOSTRAS_TRECHO = FREQUENCIA * DURACAO_TRECHO

FREQUENCIA_MINIMA = 20
FREQUENCIA_MAXIMA = 40

CANAIS = ["Fpz-Cz_uV", "Pz-Oz_uV"]

ARQUIVOS = {
    "Vigília": pasta / "delta_vigilia.csv",
    "Sono profundo": pasta / "delta_sono_profundo.csv"
}



def recuperar_trecho(arquivo, canal, tempo_inicio):
    sinal = []
    ultimo_tempo = None
    estagio_inicial = None

    with open(arquivo, "r", newline="") as arquivo_csv:
        leitor = csv.DictReader(arquivo_csv)

        for linha in leitor:
            tempo = float(linha["tempo_s"])
            estagio = linha["estagio_sono"]

            if not sinal:
                if abs(tempo - tempo_inicio) > 0.001:
                    continue

                estagio_inicial = estagio

            else:
                if (
                    abs((tempo - ultimo_tempo) - 1 / FREQUENCIA) > 0.001
                    or estagio != estagio_inicial
                ):
                    raise ValueError(
                        f"Interrupção ao recuperar trecho iniciado em {tempo_inicio}"
                    )

            sinal.append(float(linha[canal]))
            ultimo_tempo = tempo

            if len(sinal) == AMOSTRAS_TRECHO:
                break

    if len(sinal) != AMOSTRAS_TRECHO:
        raise ValueError(
            f"Não foi possível recuperar o trecho iniciado em {tempo_inicio}"
        )

    return np.array(sinal)


def plotar_amplitude(sinal, canal, nome_trecho, tempo_inicio):
    tempos = np.arange(len(sinal)) / FREQUENCIA

    plt.figure(figsize=(12, 4))
    plt.plot(tempos, sinal)

    plt.title(
        f"{canal} - {nome_trecho} "
        f"(início em {tempo_inicio:.2f}s)"
    )
    plt.xlabel("Tempo (s)")
    plt.ylabel("Amplitude (µV)")
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def calcular_metricas_amplitude(sinal):
    amplitude_pico_a_pico = np.max(sinal) - np.min(sinal)

    rms = np.sqrt(np.mean(sinal ** 2))

    return {
        "amplitude_pico_a_pico": amplitude_pico_a_pico,
        "rms": rms
    }



def calcular_potencia(sinal):
    frequencias, densidade = welch(
        sinal,
        fs=FREQUENCIA,
        nperseg=FREQUENCIA * 2
    )

    faixa_interesse = (
        (frequencias >= FREQUENCIA_MINIMA) &
        (frequencias <= FREQUENCIA_MAXIMA)
    )

    potencia = np.trapezoid(
        densidade[faixa_interesse],
        frequencias[faixa_interesse]
    )

    return potencia




def analisar_trechos(sinal):
    resultados = []

    quantidade_trechos = len(sinal) // AMOSTRAS_TRECHO

    for i in range(quantidade_trechos):
        inicio = i * AMOSTRAS_TRECHO
        fim = inicio + AMOSTRAS_TRECHO

        trecho = sinal[inicio:fim]

        potencia = calcular_potencia(trecho)

        resultados.append(potencia)

    return resultados




def calcular_referencia(resultados):
    mediana = np.median(resultados)

    desvios = np.abs(resultados - mediana)

    mad = np.median(desvios)

    return mediana, mad




def calcular_limite(mediana, mad, k=3):
    limite = mediana + (k * 1.4826 * mad)

    return limite





def carregar_dados(arquivo):
    dados = {
        canal: {
            "potencias": [],
            "amplitudes": [],
            "rms": [],
            "tempos": [],
            "alertas": []
        }
        for canal in CANAIS
    }

    trechos = {canal: [] for canal in CANAIS}

    inicio_trecho = {canal: None for canal in CANAIS}
    trechos_descartados = 0
    quebras_detectadas = 0
    ultimo_tempo = None
    ultimo_estagio = None

    with open(arquivo, "r", newline="") as arquivo_csv:
        leitor = csv.DictReader(arquivo_csv)

        for linha in leitor:
            tempo = float(linha["tempo_s"])
            estagio = linha["estagio_sono"]

            if ultimo_tempo is not None:
                diferenca = tempo - ultimo_tempo

                if (
                    abs(diferenca - 1 / FREQUENCIA) > 0.001
                    or estagio != ultimo_estagio
                ):

                    quebras_detectadas += 1
                    
                    if any(trechos[canal] for canal in CANAIS):
                        trechos_descartados += 1

                    for canal in CANAIS:
                        trechos[canal].clear()
                        inicio_trecho[canal] = None

            for canal in CANAIS:
                if inicio_trecho[canal] is None:
                    inicio_trecho[canal] = tempo

            for canal in CANAIS:
                trechos[canal].append(float(linha[canal]))

                if len(trechos[canal]) == AMOSTRAS_TRECHO:
                    sinal = np.array(trechos[canal])

                    # Verifica se o trecho apresenta algum alerta de qualidade
                    alertas = validar_qualidade(sinal.reshape(1, -1), [canal])

                    # Evita calcular métricas em trechos com valores inválidos
                    if np.all(np.isfinite(sinal)):
                        potencia = calcular_potencia(sinal)
                        metricas = calcular_metricas_amplitude(sinal)

                    else:
                        potencia = np.nan
                        metricas = {
                            "amplitude_pico_a_pico": np.nan,
                            "rms": np.nan
                        }

                    dados[canal]["potencias"].append(potencia)
                    dados[canal]["amplitudes"].append(metricas["amplitude_pico_a_pico"])
                    dados[canal]["rms"].append(metricas["rms"])
                    dados[canal]["tempos"].append(inicio_trecho[canal])
                    dados[canal]["alertas"].append(alertas)
                    
                    trechos[canal].clear()
                    inicio_trecho[canal] = None

            ultimo_tempo = tempo
            ultimo_estagio = estagio

    for canal in CANAIS:
        print(
            f"{canal}: {len(dados[canal]['potencias'])} trechos completos"
        )


    if any(trechos[canal] for canal in CANAIS):
        trechos_descartados += 1
    print(f"Trechos descartados: {trechos_descartados}")
    print(f"Quebras detectadas: {quebras_detectadas}")
    
    return dados


def analisar_canal(potencias, amplitudes, rms, tempos, alertas):
    resultados = np.array(potencias, dtype=float)
    resultados_amplitude = np.array(amplitudes, dtype=float)
    resultados_rms = np.array(rms, dtype=float)

    # Identifica quais trechos possuem métricas válidas
    validos = (
        np.isfinite(resultados)
        & np.isfinite(resultados_amplitude)
        & np.isfinite(resultados_rms)
    )

    # Inicializa as referências e os limites
    mediana = mad = limite = np.nan
    mediana_amplitude = mad_amplitude = limite_amplitude = np.nan
    mediana_rms = mad_rms = limite_rms = np.nan

    # Calcula as referências e os limites das três métricas
    if np.any(validos):
        mediana, mad = calcular_referencia(resultados[validos])
        limite = calcular_limite(mediana, mad)

        mediana_amplitude, mad_amplitude = calcular_referencia(
            resultados_amplitude[validos]
        )
        limite_amplitude = calcular_limite(
            mediana_amplitude, mad_amplitude
        )

        mediana_rms, mad_rms = calcular_referencia(
            resultados_rms[validos]
        )
        limite_rms = calcular_limite(
            mediana_rms, mad_rms
        )

    # Inicializa as classificações
    suspeitos = np.zeros(len(resultados), dtype=bool)
    suspeitos_amplitude = np.zeros(len(resultados), dtype=bool)
    suspeitos_rms = np.zeros(len(resultados), dtype=bool)

    # Classifica os trechos válidos em cada métrica
    if np.any(validos):
        suspeitos[validos] = resultados[validos] > limite

        suspeitos_amplitude[validos] = (
            resultados_amplitude[validos] > limite_amplitude
        )

        suspeitos_rms[validos] = (
            resultados_rms[validos] > limite_rms
        )

    return {
        "potencias": resultados,
        "tempos": np.array(tempos),
        "mediana": mediana,
        "mad": mad,
        "limite": limite,
        "suspeitos": suspeitos,
        "mediana_amplitude": mediana_amplitude,
        "mad_amplitude": mad_amplitude,
        "limite_amplitude": limite_amplitude,
        "suspeitos_amplitude": suspeitos_amplitude,
        "mediana_rms": mediana_rms,
        "mad_rms": mad_rms,
        "limite_rms": limite_rms,
        "suspeitos_rms": suspeitos_rms,
        "validos": validos,
        "amplitudes": resultados_amplitude,
        "rms": resultados_rms,
        "alertas": alertas
    }


def analisar_arquivo(arquivo):
    dados = carregar_dados(arquivo)

    resultados = {}

    for canal in CANAIS:
        potencias = dados[canal]["potencias"]
        amplitudes = dados[canal]["amplitudes"]
        rms = dados[canal]["rms"]
        tempos = dados[canal]["tempos"]
        alertas = dados[canal]["alertas"]

        resultados[canal] = analisar_canal(
            potencias,
            amplitudes,
            rms,
            tempos,
            alertas
        )

    return resultados




def exibir_resultados(nome_arquivo, resultados, arquivo):
    print(f"\n=== {nome_arquivo} ===")

    for canal, analise in resultados.items():
        quantidade = len(analise["potencias"])
        quantidade_suspeitos = np.sum(analise["suspeitos"])
        quantidade_validos = np.sum(analise["validos"])
        quantidade_invalidos = quantidade - quantidade_validos

        # Identifica os trechos que possuem alertas de qualidade
        com_alerta = np.array([
            len(alertas) > 0
            for alertas in analise["alertas"]
        ])

        validos = analise["validos"]
        suspeitos = analise["suspeitos"]

        # Comparação entre suspeitas e alertas
        suspeitos_com_alerta = np.sum(suspeitos & com_alerta & validos)
        suspeitos_sem_alerta = np.sum(suspeitos & ~com_alerta & validos)

        demais_com_alerta = np.sum(~suspeitos & com_alerta & validos)
        demais_sem_alerta = np.sum(~suspeitos & ~com_alerta & validos)

        quantidade_com_alerta = np.sum(com_alerta)

        print(f"\nCanal: {canal}")
        print(f"Trechos analisados: {quantidade}")
        print(f"Trechos válidos: {quantidade_validos}")
        print(f"Trechos inválidos: {quantidade_invalidos}")
        print(f"Trechos com alertas: {quantidade_com_alerta}")
        print("\nRelação entre suspeitas e alertas:")
        print(f"Suspeitos com alerta: {suspeitos_com_alerta}")
        print(f"Suspeitos sem alerta: {suspeitos_sem_alerta}")
        print(f"Demais trechos com alerta: {demais_com_alerta}")
        print(f"Demais trechos sem alerta: {demais_sem_alerta}")
        print(f"Mediana: {analise['mediana']:.4f}")
        print(f"MAD: {analise['mad']:.4f}")
        print(f"Limite: {analise['limite']:.4f}")
        print(f"Trechos suspeitos: {quantidade_suspeitos}")
        # Resultados das métricas de amplitude e RMS
        suspeitos_potencia = analise["suspeitos"]
        suspeitos_amplitude = analise["suspeitos_amplitude"]
        suspeitos_rms = analise["suspeitos_rms"]
        validos = analise["validos"]

        total_validos = np.sum(validos)

        print("\n--- Limites das métricas ---")

        print(
            f"Amplitude: mediana={analise['mediana_amplitude']:.4f} | "
            f"MAD={analise['mad_amplitude']:.4f} | "
            f"limite={analise['limite_amplitude']:.4f}"
        )

        print(
            f"RMS: mediana={analise['mediana_rms']:.4f} | "
            f"MAD={analise['mad_rms']:.4f} | "
            f"limite={analise['limite_rms']:.4f}"
        )

        print("\n--- Trechos suspeitos por métrica ---")
        print(f"Potência: {np.sum(suspeitos_potencia & validos)}")
        print(f"Amplitude: {np.sum(suspeitos_amplitude & validos)}")
        print(f"RMS: {np.sum(suspeitos_rms & validos)}")

        print("\n--- Sobreposição entre métricas ---")
        print(
            "Potência + amplitude: "
            f"{np.sum(suspeitos_potencia & suspeitos_amplitude & validos)}"
        )
        print(
            "Potência + RMS: "
            f"{np.sum(suspeitos_potencia & suspeitos_rms & validos)}"
        )
        print(
            "Amplitude + RMS: "
            f"{np.sum(suspeitos_amplitude & suspeitos_rms & validos)}"
        )
        print(
            "As três métricas simultaneamente: "
            f"{np.sum(suspeitos_potencia & suspeitos_amplitude & suspeitos_rms & validos)}"
        )

        # Comparação entre estratégias de combinação
        pelo_menos_uma = (
            suspeitos_potencia
            | suspeitos_amplitude
            | suspeitos_rms
        ) & validos

        pelo_menos_duas = (
            (
                suspeitos_potencia.astype(int)
                + suspeitos_amplitude.astype(int)
                + suspeitos_rms.astype(int)
            ) >= 2
        ) & validos

        todas = (
            suspeitos_potencia
            & suspeitos_amplitude
            & suspeitos_rms
            & validos
        )

        print("\n--- Comparação das estratégias ---")
        print(f"Pelo menos uma métrica: {np.sum(pelo_menos_uma)}")
        print(f"Pelo menos duas métricas: {np.sum(pelo_menos_duas)}")
        print(f"As três métricas: {np.sum(todas)}")

        potencias = analise["potencias"]
        tempos = analise["tempos"]
        # Correlação entre potência e amplitude pico a pico
        correlacao_amplitude, p_amplitude = spearmanr(
            analise["potencias"],
            analise["amplitudes"]
        )

        # Correlação entre potência e RMS
        correlacao_rms, p_rms = spearmanr(
            analise["potencias"],
            analise["rms"]
        )

        print("\nCorrelações de Spearman:")

        print(
            f"Potência x Amplitude: "
            f"rho={correlacao_amplitude:.4f} | "
            f"p-valor={p_amplitude:.4e}"
        )

        print(
            f"Potência x RMS: "
            f"rho={correlacao_rms:.4f} | "
            f"p-valor={p_rms:.4e}"
        )

        # Comparação entre trechos suspeitos e demais trechos
        print("\nComparação entre os grupos:")

        for nome_metrica, valores in [
            ("Amplitude pico a pico", analise["amplitudes"]),
            ("RMS", analise["rms"])
        ]:
            suspeitos = valores[analise["suspeitos"]]
            demais = valores[~analise["suspeitos"]]

            print(f"\n{nome_metrica}:")

            print(
                f"Suspeitos: mediana={np.median(suspeitos):.4f} | "
                f"Q1={np.percentile(suspeitos, 25):.4f} | "
                f"Q3={np.percentile(suspeitos, 75):.4f}"
            )

            print(
                f"Demais: mediana={np.median(demais):.4f} | "
                f"Q1={np.percentile(demais, 25):.4f} | "
                f"Q3={np.percentile(demais, 75):.4f}"
            )

        # Trecho de referência: potência mais próxima da mediana
        indice_referencia = np.argmin(
            np.abs(potencias - analise["mediana"])
        )

        # Índices dos trechos acima do limite
        indices_suspeitos = np.where(analise["suspeitos"])[0]

        if len(indices_suspeitos) > 0:
            # Suspeito moderado: mais próximo do limite
            indice_moderado = indices_suspeitos[
                np.argmin(potencias[indices_suspeitos])
            ]

            # Suspeito extremo: maior potência
            indice_extremo = indices_suspeitos[
                np.argmax(potencias[indices_suspeitos])
            ]

            print("\nTrechos selecionados:")

            for nome, indice in [
                ("Referência", indice_referencia),
                ("Suspeito moderado", indice_moderado),
                ("Suspeito extremo", indice_extremo)
            ]:

                sinal = recuperar_trecho(
                    arquivo,
                    canal,
                    tempos[indice]
                )

                plotar_amplitude(
                    sinal,
                    canal,
                    nome,
                    tempos[indice]
                )

                metricas = calcular_metricas_amplitude(sinal)

                print(
                    f"Amplitude pico a pico: "
                    f"{metricas['amplitude_pico_a_pico']:.4f} µV"
                )

                print(
                    f"RMS: {metricas['rms']:.4f} µV"
                )
                
                print(
                    f"{nome}: tempo={tempos[indice]:.2f}s | "
                    f"potência={potencias[indice]:.4f}"
                )


def plotar_relacao_metricas(nome_arquivo, resultados):
    for canal, analise in resultados.items():
        potencias = analise["potencias"]
        amplitudes = analise["amplitudes"]
        rms = analise["rms"]
        suspeitos = analise["suspeitos"]

        # Gráfico: potência x amplitude pico a pico
        plt.figure(figsize=(10, 6))

        plt.scatter(
            potencias[~suspeitos],
            amplitudes[~suspeitos],
            alpha=0.4,
            label="Demais trechos"
        )

        plt.scatter(
            potencias[suspeitos],
            amplitudes[suspeitos],
            alpha=0.6,
            label="Trechos suspeitos"
        )

        plt.xlabel("Potência 20–40 Hz")
        plt.ylabel("Amplitude pico a pico (µV)")
        plt.title(f"{nome_arquivo} - {canal}: Potência x Amplitude")
        plt.legend()
        plt.grid()
        plt.show()

        # Gráfico: potência x RMS
        plt.figure(figsize=(10, 6))

        plt.scatter(
            potencias[~suspeitos],
            rms[~suspeitos],
            alpha=0.4,
            label="Demais trechos"
        )

        plt.scatter(
            potencias[suspeitos],
            rms[suspeitos],
            alpha=0.6,
            label="Trechos suspeitos"
        )

        plt.xlabel("Potência 20–40 Hz")
        plt.ylabel("RMS (µV)")
        plt.title(f"{nome_arquivo} - {canal}: Potência x RMS")
        plt.legend()
        plt.grid()
        plt.show()


if __name__ == "__main__":
    for nome, arquivo in ARQUIVOS.items():
        resultados = analisar_arquivo(arquivo)
        exibir_resultados(nome, resultados, arquivo)
        plotar_relacao_metricas(nome, resultados)
