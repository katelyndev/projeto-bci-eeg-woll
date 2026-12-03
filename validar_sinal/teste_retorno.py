
# Importa a função responsável por preparar a gravação EEG.
from validar_sinal.ler_gravacao import preparar_gravacao


# Define o arquivo EDF que já utilizamos nos testes anteriores.
arquivo = "beta_concentracao/S003E01.edf"

# Vamos analisar apenas os primeiros 8 segundos.
duracao_segundos = 8

# Informa os canais que serão analisados.
canais = [
    "AF3", "F7", "F3", "FC5", "T7", "P7", "O1",
    "O2", "P8", "T8", "FC6", "F4", "F8", "AF4"
]

# Executa a preparação da gravação com os argumentos obrigatórios.
janelas = preparar_gravacao(
    arquivo=arquivo,
    duracao_segundos=duracao_segundos,
    canais=canais
)

# Confirma que a função retornou uma lista com janelas.
assert isinstance(janelas, list)
assert len(janelas) == 2

# Pega a primeira janela para verificar sua estrutura.
primeira_janela = janelas[0]

# Confere se todos os campos esperados estão presentes.
campos_esperados = [
    "dados",
    "frequencia_amostragem",
    "nomes_canais",
    "unidade",
    "inicio",
    "fim",
    "alertas"
]

for campo in campos_esperados:
    assert campo in primeira_janela, f"Campo ausente: {campo}"

# Confirma que os dados possuem duas dimensões: canais e amostras.
assert primeira_janela["dados"].ndim == 2

# Confirma o intervalo da primeira janela.
assert primeira_janela["inicio"] == 0
assert primeira_janela["fim"] == 4

print("O retorno de preparar_gravacao foi validado!")
