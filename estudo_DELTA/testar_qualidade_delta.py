
from pathlib import Path
import sys

import mne

# Localização das pastas do projeto
PASTA_ATUAL = Path(__file__).resolve().parent
RAIZ_PROJETO = PASTA_ATUAL.parent

# Permite importar o código do Pedro
sys.path.insert(0, str(RAIZ_PROJETO))

from validar_sinal.qualidade import validar_qualidade

# Gravações dos dois participantes
GRAVACOES = {
    "Participante 1": "SC4001E0-PSG.edf",
    "Participante 2": "SC4011E0-PSG.edf",
}

CANAIS = ["EEG Fpz-Cz", "EEG Pz-Oz"]
DURACAO_JANELA = 30  # segundos


def analisar_participante(nome, arquivo):
    caminho = PASTA_ATUAL / arquivo

    print(f"\n{'=' * 55}")
    print(f"Analisando: {nome}")
    print(f"Arquivo: {arquivo}")

    if not caminho.is_file():
        print("ERRO: gravação não encontrada.")
        return

    raw = mne.io.read_raw_edf(
        str(caminho),
        preload=False,
        verbose=False
    )

    try:
        frequencia = raw.info["sfreq"]
        nomes_disponiveis = raw.ch_names

        canais_encontrados = [
            canal for canal in CANAIS
            if canal in nomes_disponiveis
        ]

        if not canais_encontrados:
            print("ERRO: nenhum canal EEG esperado foi encontrado.")
            print("Canais disponíveis:", nomes_disponiveis)
            return

        amostras_janela = int(round(DURACAO_JANELA * frequencia))
        total_janelas = raw.n_times // amostras_janela

        print(f"Frequência: {frequencia} Hz")
        print(f"Canais: {canais_encontrados}")
        print(f"Janelas completas: {total_janelas}")

        total_alertas = 0
        janelas_com_alerta = 0

        for indice in range(total_janelas):
            inicio = indice * amostras_janela
            fim = inicio + amostras_janela

            # Formato: canais x amostras
            dados = raw.get_data(
                picks=canais_encontrados,
                start=inicio,
                stop=fim
            )

            problemas = validar_qualidade(
                dados,
                canais_encontrados
            )

            if problemas:
                janelas_com_alerta += 1
                total_alertas += len(problemas)

                tempo_inicio = inicio / frequencia
                tempo_fim = fim / frequencia

                print(
                    f"\nAlerta entre "
                    f"{tempo_inicio:.0f}s e {tempo_fim:.0f}s:"
                )

                for problema in problemas:
                    print(
                        f"  Canal: {problema['canal']} | "
                        f"Motivo: {problema['motivo']}"
                    )

        print(f"\nResultado de {nome}:")
        print(f"Janelas analisadas: {total_janelas}")
        print(f"Janelas com alerta: {janelas_com_alerta}")
        print(f"Total de alertas: {total_alertas}")

        if total_alertas == 0:
            print("Nenhum problema detectado pelos critérios atuais.")

    finally:
        raw.close()


def main():
    for nome, arquivo in GRAVACOES.items():
        analisar_participante(nome, arquivo)


if __name__ == "__main__":
    main()
