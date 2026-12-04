# Tela de qualidade e estado das janelas

## Objetivo

Documentar os arquivos responsáveis por gerar os dados de entrada da tela e apresentar o estado das janelas de uma gravação.

## Geração das janelas

Arquivo: `gerar_janelas_reais.py`

O script utiliza a leitura e a verificação de qualidade do módulo `validar_sinal` para preparar as janelas e gerar um arquivo JSON.

O arquivo de saída utilizado nos testes é:

`tela/janelas_reais.json`

As janelas são exportadas inicialmente com estado `aguardando`, pois ainda não há uma análise ligada a esse pipeline.

## Estrutura dos dados

O JSON contém os registros das janelas, incluindo informações como:

- Identificação da janela.
- Intervalo de tempo.
- Canais analisados.
- Alertas encontrados.
- Estado da janela.

Os dados são preparados para consumo pela interface.

## Interface

Arquivos principais:

- `index.html`: estrutura da página.
- `style.css`: estilos da interface.
- `script.js`: carregamento dos dados e atualização da visualização.

A interface apresenta as janelas e seus estados, permitindo acompanhar os resultados da validação.

## Regra de decisão

Arquivo: `regra_qualidade.py`

A função `decidir_com_qualidade` integra os alertas de qualidade à decisão da análise:

- Alerta em canal necessário: retorna `suspensa`.
- Alerta somente em canal não necessário: mantém a decisão normal.
- Sem alertas: mantém a decisão normal.

## Testes da regra

Para executar os testes a partir da raiz do projeto, com o ambiente virtual ativado:

```bash
python3 -m validar_sinal.tela.teste_regra
```

O teste verifica situações sem alertas, alertas em canais necessários e não necessários e múltiplos alertas.