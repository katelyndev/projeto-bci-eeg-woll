from pathlib import Path
import csv
import numpy as np

PASTA = Path(__file__).resolve().parent

FREQUENCIA = 100
AMOSTRAS_JANELA = 3000

ARQUIVOS = {
    "Participante 1 - Vigília": "delta_vigilia.csv",
    "Participante 1 - Sono profundo": "delta_sono_profundo.csv",
    "Participante 2 - Vigília": "delta_vigilia_participante2.csv",
    "Participante 2 - Sono profundo": "delta_sono_profundo_participante2.csv",
}

for nome, arquivo in ARQUIVOS.items():
    caminho = PASTA / arquivo

    janela = []
    tempo_anterior = None
    estagio_anterior = None

    janelas_completas = 0
    janelas_com_gap = 0
    amostras_descartadas = 0
    interrupcoes = 0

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
                    if not np.isclose(diferenca, 1 / FREQUENCIA, atol=0.001):
                        interrupcoes += 1

                    amostras_descartadas += len(janela)
                    janela = []

            janela.append(tempo)

            tempo_anterior = tempo
            estagio_anterior = estagio

            if len(janela) == AMOSTRAS_JANELA:
                janelas_completas += 1

                diferencas = np.diff(janela)

                if not np.all(
                    np.isclose(diferencas, 1 / FREQUENCIA, atol=0.001)
                ):
                    janelas_com_gap += 1

                janela = []

    amostras_descartadas += len(janela)

    print(f"\n{nome}")
    print(f"  Janelas completas: {janelas_completas}")
    print(f"  Janelas com interrupção interna: {janelas_com_gap}")
    print(f"  Interrupções encontradas: {interrupcoes}")
    print(f"  Amostras fora de janelas completas: {amostras_descartadas}")

print("\nAuditoria temporal finalizada.")
