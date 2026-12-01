
import numpy as np

from criterios_qualidade_delta import avaliar_qualidade_delta

# Criar sinais simulados de 30 segundos
frequencia = 100
tempo = np.arange(0, 30, 1 / frequencia)

sinal_fpz = 50 * np.sin(2 * np.pi * 2 * tempo)
sinal_pz = 30 * np.sin(2 * np.pi * 2 * tempo)

# Quatro situações para testar a validação
cenarios = {
    "1 - Dois canais validos": {
        "Fpz-Cz": sinal_fpz,
        "Pz-Oz": sinal_pz
    },

    "2 - Apenas Fpz-Cz valido": {
        "Fpz-Cz": sinal_fpz
    },

    "3 - Apenas Pz-Oz valido": {
        "Pz-Oz": sinal_pz
    },

    "4 - Nenhum canal valido": {
        "Fpz-Cz": np.zeros(len(tempo)),
        "Pz-Oz": np.full(len(tempo), np.nan)
    }
}

estados_esperados = [
    "aceito",
    "revisar",
    "revisar",
    "suspenso"
]

for (nome, dados), esperado in zip(
    cenarios.items(),
    estados_esperados
):
    resultado = avaliar_qualidade_delta(dados)

    print(f"\n=== {nome} ===")
    print("Estado:", resultado["estado"])
    print("Tipo de analise:", resultado["tipo_analise"])
    print("Canais validos:", resultado["canais_validos"])
    print("Problemas:", resultado["problemas"])

    assert resultado["estado"] == esperado, (
        f"Erro no teste: {nome}"
    )

print("\nTODOS OS TESTES PASSARAM!")
