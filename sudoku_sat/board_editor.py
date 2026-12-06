"""Conversão segura de texto digitado no editor; não contém lógica SAT."""

from sat_analysis import detalhes_conflitos, validar_tabuleiro


def textos_do_tabuleiro(tabuleiro):
    validar_tabuleiro(tabuleiro)
    return [["" if v == 0 else str(v) for v in linha] for linha in tabuleiro]


def interpretar_textos(textos):
    """Retorna (matriz ou None, erros por coordenada base zero).

    Vazio e 0 são aceitos como célula vazia. Outros textos, inclusive
    sinais, espaços e dígitos não ASCII, são rejeitados antes do SAT.
    """
    if len(textos) != 9 or any(len(linha) != 9 for linha in textos):
        raise ValueError("O editor deve ter 9 linhas e 9 colunas.")
    erros = {}
    matriz = [[0] * 9 for _ in range(9)]
    for r, linha in enumerate(textos):
        for c, texto in enumerate(linha):
            if texto == "":
                continue
            if isinstance(texto, str) and len(texto) == 1 and texto in "0123456789":
                matriz[r][c] = int(texto)
            else:
                erros[r, c] = (
                    f"L{r+1}C{c+1}: use um dígito de 1 a 9 ou deixe vazio (0 também limpa a célula)."
                )
    return (None if erros else matriz), erros


def destaque_conflitos(tabuleiro):
    detalhes = detalhes_conflitos(tabuleiro)
    return [mensagem for mensagem, _ in detalhes], {
        pos for _, locais in detalhes for pos in locais
    }
