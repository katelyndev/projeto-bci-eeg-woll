
from pathlib import Path
from collections import Counter
import json
import warnings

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


def converter_json(valor):
    """Converte valores NumPy para tipos aceitos pelo JSON."""
    if hasattr(valor, "item"):
        return valor.item()

    raise TypeError(
        f"Tipo não serializável: {type(valor).__name__}"
    )


def analisar_participante(nome, arquivo):
    caminho = PASTA / arquivo

    if not caminho.is_file():
        raise FileNotFoundError(
            f"Gravação não encontrada: {caminho}"
        )

    # Captura os avisos do MNE sem ocultá-los
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")

        raw = mne.io.read_raw_edf(
            str(caminho),
            preload=False,
            verbose=False
        )

    try:
        frequencia = float(raw.info["sfreq"])
        amostras = int(round(frequencia * DURACAO_JANELA))
        total_janelas = raw.n_times // amostras

        janelas = []
        contagem = Counter()

        for indice in range(total_janelas):
            inicio = indice * amostras
            fim = inicio + amostras

            dados_por_canal = {}

            for canal, nome_edf in CANAIS.items():
                if nome_edf in raw.ch_names:
                    sinal = raw.get_data(
                        picks=[nome_edf],
                        start=inicio,
                        stop=fim
                    )[0]

                    dados_por_canal[canal] = sinal

            resultado = avaliar_qualidade_delta(
                dados_por_canal
            )

            contagem[resultado["estado"]] += 1

            janelas.append({
                "inicio_s": round(inicio / frequencia, 2),
                "fim_s": round(fim / frequencia, 2),
                "estado": resultado["estado"],
                "tipo_analise": resultado["tipo_analise"],
                "canais_validos": resultado["canais_validos"],
                "problemas": resultado["problemas"]
            })

        return {
            "gravacao": arquivo,
            "frequencia_hz": frequencia,
            "duracao_janela_s": DURACAO_JANELA,
            "resumo": {
                "total": int(total_janelas),
                "aceitas": int(contagem["aceito"]),
                "revisar": int(contagem["revisar"]),
                "suspensas": int(contagem["suspenso"])
            },
            "avisos_leitura": [
                str(aviso.message) for aviso in avisos
            ],
            "janelas": janelas
        }

    finally:
        raw.close()


def main():
    resultado_final = {
        "analise": "qualidade_delta",
        "criterios": [
            "canal_ausente",
            "formato_invalido",
            "valor_invalido",
            "canal_constante"
        ],
        "participantes": {}
    }

    for participante, arquivo in GRAVACOES.items():
        print(f"Analisando {participante}...")

        resultado = analisar_participante(
            participante, arquivo
        )

        resultado_final["participantes"][
            participante
        ] = resultado

        resumo = resultado["resumo"]

        print(
            f"  Aceitas: {resumo['aceitas']} | "
            f"Revisar: {resumo['revisar']} | "
            f"Suspensas: {resumo['suspensas']}"
        )

    destino = PASTA / "resultado_qualidade_delta.json"

    with destino.open("w", encoding="utf-8") as arquivo:
        json.dump(
            resultado_final,
            arquivo,
            ensure_ascii=False,
            indent=2,
            default=converter_json
        )

    print(f"\nJSON gerado com sucesso: {destino}")


if __name__ == "__main__":
    main()
