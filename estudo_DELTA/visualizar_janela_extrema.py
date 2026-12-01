
import csv
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

PASTA = Path(__file__).resolve().parent

ARQUIVO = PASTA / "delta_vigilia_participante2.csv"

INICIO = 57072.0
FIM = 57077.0

tempos = []
fpz_cz = []
pz_oz = []

# Extrai somente os 30 segundos desejados
with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
    leitor = csv.DictReader(arquivo)

    for linha in leitor:
        tempo = float(linha["tempo_s"])

        if INICIO <= tempo < FIM:
            tempos.append(tempo)
            fpz_cz.append(float(linha["Fpz-Cz_uV"]))
            pz_oz.append(float(linha["Pz-Oz_uV"]))

if not tempos:
    raise ValueError("Nenhuma amostra encontrada nesse intervalo.")

# Converte os dados para arrays
tempos = np.array(tempos)
fpz_cz = np.array(fpz_cz)
pz_oz = np.array(pz_oz)

print(f"Intervalo: {INICIO} a {FIM} segundos")
print(f"Quantidade de amostras: {len(tempos)}")

print("\nCanal Fpz-Cz:")
print(f"Mínimo: {np.min(fpz_cz):.2f} µV")
print(f"Máximo: {np.max(fpz_cz):.2f} µV")
print(f"Amplitude pico a pico: {np.ptp(fpz_cz):.2f} µV")

print("\nCanal Pz-Oz:")
print(f"Mínimo: {np.min(pz_oz):.2f} µV")
print(f"Máximo: {np.max(pz_oz):.2f} µV")
print(f"Amplitude pico a pico: {np.ptp(pz_oz):.2f} µV")

print("\nCanal Pz-Oz:")
print(f"Mínimo: {np.min(pz_oz):.2f} µV")
print(f"Máximo: {np.max(pz_oz):.2f} µV")
print(f"Amplitude pico a pico: {np.ptp(pz_oz):.2f} µV")

# Investiga a relação entre os dois canais
correlacao = np.corrcoef(fpz_cz, pz_oz)[0, 1]

print("\nAnálise conjunta dos canais:")
print(f"Correlação entre Fpz-Cz e Pz-Oz: {correlacao:.4f}")

# Identifica os momentos de maior e menor amplitude
indice_max_fpz = np.argmax(fpz_cz)
indice_min_fpz = np.argmin(fpz_cz)

print("\nExtremos do canal Fpz-Cz:")
print(f"Maior valor: {fpz_cz[indice_max_fpz]:.2f} µV "
      f"em {tempos[indice_max_fpz]:.2f} s")
print(f"Menor valor: {fpz_cz[indice_min_fpz]:.2f} µV "
      f"em {tempos[indice_min_fpz]:.2f} s")

# Cria os gráficos

# Cria os gráficos
fig, eixos = plt.subplots(2, 1, figsize=(14, 8), sharex=True)

eixos[0].plot(tempos, fpz_cz, linewidth=0.7)
eixos[0].set_title("EEG - Canal Fpz-Cz")
eixos[0].set_ylabel("Amplitude (µV)")
eixos[0].grid(True)

eixos[1].plot(tempos, pz_oz, linewidth=0.7)
eixos[1].set_title("EEG - Canal Pz-Oz")
eixos[1].set_xlabel("Tempo (segundos)")
eixos[1].set_ylabel("Amplitude (µV)")
eixos[1].grid(True)

fig.suptitle("Investigação da janela extrema - Participante 2")
plt.tight_layout()
plt.show()
