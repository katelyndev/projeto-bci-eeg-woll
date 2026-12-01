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