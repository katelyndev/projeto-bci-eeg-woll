
# Importa a função que queremos testar.
from validar_sinal.tela.regra_qualidade import decidir_com_qualidade


# Caso 1: sem alertas, a decisão normal deve ser mantida.
resultado = decidir_com_qualidade([], ["F3"], "focado")
assert resultado == "focado"


# Caso 2: alerta em um canal que não é necessário.
alertas = [{"canal": "P8", "motivo": "canal_constante"}]
resultado = decidir_com_qualidade(alertas, ["F3"], "focado")
assert resultado == "focado"


# Caso 3: canal necessário com sinal constante.
alertas = [{"canal": "F3", "motivo": "canal_constante"}]
resultado = decidir_com_qualidade(alertas, ["F3"], "focado")
assert resultado == "suspensa"


# Caso 4: canal necessário com valor inválido.
alertas = [{"canal": "F3", "motivo": "valor_invalido"}]
resultado = decidir_com_qualidade(alertas, ["F3"], "relaxado")
assert resultado == "suspensa"


# Caso 5: vários alertas, mas apenas um canal necessário.
alertas = [
    {"canal": "P8", "motivo": "canal_constante"},
    {"canal": "F3", "motivo": "valor_invalido"}
]
resultado = decidir_com_qualidade(alertas, ["F3"], "focado")
assert resultado == "suspensa"


print("Todos os 5 testes da regra de qualidade passaram!")
