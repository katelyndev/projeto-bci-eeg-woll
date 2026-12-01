
from pathlib import Path
from collections import Counter

import mne

from criterios_qualidade_delta import avaliar_qualidade_delta


PASTA = Path(__file__).resolve().parent

GRAVACOES = {
    "Participante 1": "SC4001E0-PSG.edf",
    "Participante 2": "SC4011E0-PSG.edf",
}

CANAIS = {
    "Fpz-Cz": "EEG Fpz-Cz",
    "Pz-Oz": "EEG Pz-Oz",
}

DURACAO_JANELA = 30


def analisar_participante(nome, arquivo):
    caminho = PASTA / arquivo

    print(f"\n=== {nome.upper()} ===")

    if not caminho.is_file():
        print(f"Arquivo não encontrado: {caminho}")
        return

    raw = mne.io.read_raw_edf(
        str(caminho),
        preload=False,
        verbose=False
    )

    try:
        frequencia = raw.info["sfreq"]
        amostras = int(round(frequencia * DURACAO_JANELA))
        total_janelas = raw.n_times // amostras

        contagem = Counter()
        alertas_por_canal = Counter()

        print(f"Frequência: {frequencia} Hz")
        print(f"Janelas de 30 segundos: {total_janelas}")

        for indice in range(total_janelas):
            inicio = indice * amostras
            fim = inicio + amostras

            dados_por_canal = {}

            for nome_canal, nome_edf in CANAIS.items():
                if nome_edf in raw.ch_names:
                    sinal = raw.get_data(
                        picks=[nome_edf],
                        start=inicio,
                        stop=fim
                    )[0]

                    dados_por_canal[nome_canal] = sinal

            resultado = avaliar_qualidade_delta(
                dados_por_canal
            )

            contagem[resultado["estado"]] += 1

            for problema in resultado["problemas"]:
                chave = (
                    problema["canal"],
                    problema["motivo"]
                )
                alertas_por_canal[chave] += 1

                print(
                    f"ALERTA | "
                    f"{inicio / frequencia:.0f}s-"
                    f"{fim / frequencia:.0f}s | "
                    f"{problema['canal']} | "
                    f"{problema['motivo']}"
                )

        print("\n--- RESUMO ---")
        print("Aceitas:", contagem["aceito"])
        print("Revisar:", contagem["revisar"])
        print("Suspensas:", contagem["suspenso"])

        print("\n--- ALERTAS POR CANAL ---")

        if not alertas_por_canal:
            print("Nenhum alerta identificado.")
        else:
            for (canal, motivo), quantidade in (
                alertas_por_canal.items()
            ):
                print(
                    f"{canal} | {motivo}: {quantidade}"
                )

    finally:
        raw.close()


def main():
    for nome, arquivo in GRAVACOES.items():
        analisar_participante(nome, arquivo)


if __name__ == "__main__":
    main()
