
from pathlib import Path
import numpy as np
import mne

PASTA = Path(__file__).resolve().parent

GRAVACOES = {
    "Participante 1": "SC4001E0-PSG.edf",
    "Participante 2": "SC4011E0-PSG.edf",
}

CANAIS = ["EEG Fpz-Cz", "EEG Pz-Oz"]
DURACAO_JANELA = 30


def investigar_participante(nome, arquivo):
    print(f"\n=== {nome.upper()} ===")

    caminho = PASTA / arquivo

    if not caminho.exists():
        print("Arquivo não encontrado:", caminho)
        return

    raw = mne.io.read_raw_edf(
        str(caminho),
        preload=False,
        verbose=False
    )

    try:
        frequencia = raw.info["sfreq"]
        amostras = int(DURACAO_JANELA * frequencia)
        total_janelas = raw.n_times // amostras

        for canal in CANAIS:
            if canal not in raw.ch_names:
                print(f"Canal não encontrado: {canal}")
                continue

            amplitudes = []

            for indice in range(total_janelas):
                inicio = indice * amostras
                fim = inicio + amostras

                dados = raw.get_data(
                    picks=[canal],
                    start=inicio,
                    stop=fim
                )[0] * 1e6  # Converter volts para microvolts

                if not np.all(np.isfinite(dados)):
                    continue

                amplitude_pico_a_pico = np.ptp(dados)
                amplitudes.append(amplitude_pico_a_pico)

            amplitudes = np.asarray(amplitudes)

            if amplitudes.size == 0:
                print(f"{canal}: nenhuma janela válida")
                continue

            mediana = np.median(amplitudes)
            percentil_95 = np.percentile(amplitudes, 95)
            maxima = np.max(amplitudes)

            print(f"\nCanal: {canal}")
            print(f"Janelas avaliadas: {len(amplitudes)}")
            print(f"Amplitude mediana: {mediana:.2f} µV")
            print(f"Percentil 95: {percentil_95:.2f} µV")
            print(f"Maior amplitude: {maxima:.2f} µV")

            indices_elevados = np.where(
                amplitudes > percentil_95
            )[0]

            print(
                "Janelas acima do percentil 95:",
                len(indices_elevados)
            )

    finally:
        raw.close()


for nome, arquivo in GRAVACOES.items():
    investigar_participante(nome, arquivo)
