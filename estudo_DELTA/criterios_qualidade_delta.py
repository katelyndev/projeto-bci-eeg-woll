
import numpy as np


CANAIS_ESPERADOS = ["Fpz-Cz", "Pz-Oz"]


def avaliar_qualidade_delta(dados_por_canal):
    """
    Avalia quais canais EEG podem ser utilizados.

    Entrada:
        Dicionário com os sinais de cada canal.
        Exemplo:
        {
            "Fpz-Cz": np.array([...]),
            "Pz-Oz": np.array([...])
        }

    Saída:
        Dicionário com o estado da análise,
        canais válidos e problemas encontrados.
    """

    canais_validos = []
    problemas = []

    for canal in CANAIS_ESPERADOS:

        if canal not in dados_por_canal:
            problemas.append({
                "canal": canal,
                "motivo": "canal_ausente"
            })
            continue

        try:
            sinal = np.asarray(
                dados_por_canal[canal],
                dtype=float
            )
        except (TypeError, ValueError):
            problemas.append({
                "canal": canal,
                "motivo": "valor_invalido"
            })
            continue

        if sinal.ndim != 1 or sinal.size == 0:
            problemas.append({
                "canal": canal,
                "motivo": "formato_invalido"
            })
            continue

        if not np.all(np.isfinite(sinal)):
            problemas.append({
                "canal": canal,
                "motivo": "valor_invalido"
            })
            continue

        if np.all(sinal == sinal[0]):
            problemas.append({
                "canal": canal,
                "motivo": "canal_constante"
            })
            continue

        canais_validos.append(canal)

    if len(canais_validos) == 2:
        estado = "aceito"
        tipo_analise = "completa"

    elif len(canais_validos) == 1:
        estado = "revisar"
        tipo_analise = "parcial"

    else:
        estado = "suspenso"
        tipo_analise = "indisponivel"

    return {
        "estado": estado,
        "tipo_analise": tipo_analise,
        "canais_validos": canais_validos,
        "problemas": problemas
    }
