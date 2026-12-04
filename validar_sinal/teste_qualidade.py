
# Importa o NumPy para criar os sinais de teste.
import numpy as np

# Importa a função que identifica problemas de qualidade.
from validar_sinal.qualidade import validar_qualidade


# Define os nomes dos canais utilizados nos testes.
nomes_canais = ["F3", "P8", "F4"]


# TESTE 1: identifica um canal constante e outro com valor inválido.
dados = np.array([
    [1.0, 2.0, 3.0, 2.0],
    [5.0, 5.0, 5.0, 5.0],
    [1.0, np.nan, 2.0, 3.0]
])

problemas = validar_qualidade(dados, nomes_canais)

# Confirma os canais e os motivos identificados.
assert problemas == [
    {"canal": "P8", "motivo": "canal_constante"},
    {"canal": "F4", "motivo": "valor_invalido"}
]


# TESTE 2: sinais normais não devem gerar alertas.
dados_normais = np.array([
    [1.0, 2.0, 3.0, 2.0],
    [5.0, 6.0, 5.0, 4.0],
    [1.0, 3.0, 2.0, 3.0]
])

resultado = validar_qualidade(dados_normais, nomes_canais)

assert resultado == []


# TESTE 3: identifica valores infinitos.
dados_infinito = np.array([
    [1.0, np.inf, 3.0, 2.0]
])

resultado = validar_qualidade(dados_infinito, ["F3"])

assert resultado == [
    {"canal": "F3", "motivo": "valor_invalido"}
]


# TESTE 4: identifica valores NaN.
dados_nan = np.array([
    [1.0, np.nan, 3.0, 2.0]
])

resultado = validar_qualidade(dados_nan, ["F3"])

assert resultado == [
    {"canal": "F3", "motivo": "valor_invalido"}
]


# TESTE 5: rejeita quantidade incorreta de nomes de canais.
try:
    validar_qualidade(
        np.array([[1.0, 2.0], [3.0, 4.0]]),
        ["F3"]
    )
except ValueError:
    pass
else:
    raise AssertionError("A quantidade incorreta de canais foi aceita.")


# TESTE 6: rejeita janelas sem amostras.
try:
    validar_qualidade(np.empty((1, 0)), ["F3"])
except ValueError:
    pass
else:
    raise AssertionError("A janela vazia foi aceita.")


# TESTE 7: rejeita dados em uma dimensão.
try:
    validar_qualidade(np.array([1.0, 2.0, 3.0]), ["F3"])
except ValueError:
    pass
else:
    raise AssertionError("Os dados em uma dimensão foram aceitos.")


print("Todos os 7 testes de qualidade passaram!")
