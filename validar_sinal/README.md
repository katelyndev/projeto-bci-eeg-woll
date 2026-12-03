# Validação de qualidade do sinal

## Objetivo

Verificar janelas do sinal original, antes dos filtros, procurando:

- Canais constantes: todas as amostras do canal na janela são iguais.
- Valores inválidos: presença de NaN ou infinito.

A ausência desses alertas não garante que o sinal esteja livre de outros ruídos.

## Gravação usada nos testes

- Arquivo: `beta_concentracao/S003E01.edf`
- Recorte principal: primeiros 60 segundos.
- Canais: 14, incluindo P8.
- Frequência: 256 Hz.
- Unidade: uV.
- Janelas: 4 segundos, sem sobreposição.

## Função de verificação

Arquivo: `validar_sinal/qualidade.py`

```python
validar_qualidade(dados, nomes_canais)
```

Entrada:
- Matriz de canais × amostras.
- Nomes dos canais na mesma ordem das linhas.

Retorno:
- Lista de alertas com os campos `canal` e `motivo`.
- Motivos possíveis: `canal_constante` ou `valor_invalido`.
- Lista vazia quando nenhum desses problemas é detectado.

Entradas malformadas geram `ValueError`.

## Leitura e preparação das janelas

Arquivo: `validar_sinal/ler_gravacao.py`

A função `preparar_gravacao` recebe três argumentos obrigatórios:

- `arquivo`: caminho da gravação EDF.
- `duracao_segundos`: duração do trecho que será lido.
- `canais`: canais que serão analisados.

Também permite informar `segundos_por_janela`, cujo padrão é 4 segundos.

Cada janela retornada contém:
- `dados`: matriz NumPy de canais × amostras.
- `frequencia_amostragem`: frequência em Hz.
- `nomes_canais`: nomes na ordem das linhas.
- `unidade`: unidade do sinal.
- `inicio` e `fim`: limites da janela em segundos.
- `alertas`: problemas encontrados naquela janela.

O intervalo inclui o início e exclui o limite final. Os tempos são relativos ao recorte analisado.

A função imprime informações de diagnóstico no terminal. Não aplica filtros, não exclui canais e não salva novas gravações.

Somente janelas completas são retornadas. Caso sobre um trecho menor que a duração de uma janela, ele é informado no terminal e não gera uma janela adicional.

## Integração com a regra de qualidade

Arquivo: `validar_sinal/tela/regra_qualidade.py`

A função `decidir_com_qualidade` recebe:
- Os alertas encontrados na janela.
- Os canais necessários para a análise.
- A decisão normal da análise.

Comportamento:
- Sem alertas em canais necessários: mantém a decisão normal.
- Alerta em canal não necessário: mantém a decisão normal.
- Alerta em canal necessário: retorna `suspensa`.

A regra utiliza os alertas já identificados pela função de qualidade; não verifica o sinal diretamente.

## Como executar os testes

Com o ambiente virtual ativado e a partir da raiz do projeto:

```bash
python3 -m validar_sinal.teste_qualidade
python3 -m validar_sinal.teste_retorno
python3 -m validar_sinal.teste_integracao
python3 -m validar_sinal.tela.teste_regra
```

## Resultados verificados

- Identificação de canais constantes.
- Identificação de valores NaN e infinito.
- Lista vazia para sinais sem os problemas verificados.
- Rejeição de entradas inválidas.
- Validação da estrutura retornada por `preparar_gravacao`.
- Identificação de P8 constante nos intervalos de 0–4 e 4–8 segundos da gravação S003E01.
- Integração com a regra: alerta em canal não necessário permite continuar; alerta em canal necessário suspende; janela sem alertas mantém a decisão normal.

Os quatro módulos de testes automatizados foram executados localmente e passaram. 