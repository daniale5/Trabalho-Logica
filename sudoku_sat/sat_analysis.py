"""Integração da interface com o núcleo SAT original; nenhuma regra é reimplementada."""

from copy import deepcopy
from dataclasses import dataclass
from time import perf_counter
import sudoku_solver as core

CATEGORIAS = {
    "celulas": "Células",
    "linhas": "Linhas",
    "colunas": "Colunas",
    "quadrantes": "Quadrantes",
    "pistas": "Pistas iniciais",
}


def validar_tabuleiro(tabuleiro):
    """Complementa as mensagens de entrada do núcleo com coordenadas."""
    try:
        core.validar_entrada(tabuleiro)
    except ValueError:
        if not isinstance(tabuleiro, (list, tuple)) or len(tabuleiro) != 9:
            raise ValueError("O tabuleiro precisa de exatamente 9 linhas.") from None
        for l, linha in enumerate(tabuleiro, 1):
            if not isinstance(linha, (list, tuple)) or len(linha) != 9:
                raise ValueError(
                    f"A linha {l} precisa de exatamente 9 células."
                ) from None
            for c, v in enumerate(linha, 1):
                if type(v) is not int or not 0 <= v <= 9:
                    raise ValueError(
                        f"Linha {l}, coluna {c}: use um inteiro de 0 a 9 (0 = vazio)."
                    ) from None
        raise


def detalhes_conflitos(tabuleiro):
    """Retorna a mensagem e as coordenadas (base zero) de cada repetição direta."""
    validar_tabuleiro(tabuleiro)
    grupos = [(f"Linha {i+1}", [(i, j) for j in range(9)]) for i in range(9)]
    grupos += [(f"Coluna {j+1}", [(i, j) for i in range(9)]) for j in range(9)]
    grupos += [
        (
            f"Quadrante ({i//3+1}, {j//3+1})",
            [(r, c) for r in range(i, i + 3) for c in range(j, j + 3)],
        )
        for i in (0, 3, 6)
        for j in (0, 3, 6)
    ]
    conflitos = []
    for nome, coords in grupos:
        posicoes = {}
        for r, c in coords:
            v = tabuleiro[r][c]
            if v:
                posicoes.setdefault(v, []).append((r + 1, c + 1))
        for v, locais in posicoes.items():
            if len(locais) > 1:
                mensagem = (
                    f"{nome}: número {v} repetido em "
                    + ", ".join(f"L{r}C{c}" for r, c in locais)
                    + "."
                )
                conflitos.append((mensagem, [(r - 1, c - 1) for r, c in locais]))
    return conflitos


def conflitos_diretos(tabuleiro):
    return [mensagem for mensagem, _ in detalhes_conflitos(tabuleiro)]


def validar_solucao(original, solucao):
    validar_tabuleiro(original)
    try:
        core.validar_entrada(solucao)
    except ValueError:
        return dict(
            celulas=False,
            dominio=False,
            linhas=False,
            colunas=False,
            quadrantes=False,
            pistas=False,
        )
    regras = core.verificar_solucao(original, solucao)
    return {
        "celulas": all(v != 0 for linha in solucao for v in linha),
        "dominio": all(
            type(v) is int and 1 <= v <= 9 for linha in solucao for v in linha
        ),
        **regras,
    }


@dataclass
class Execucao:
    original: list
    solucao: list | None
    status: str
    solver: str
    segundos: float
    variaveis: int
    clausulas: list
    contagens: dict
    distintas: int
    pistas: int
    vazias: int
    preenchidas: int
    validacao: dict
    conflitos: list


def executar(tabuleiro, backend="glucose"):
    """Mede resolver_sudoku inteiro (CNF, SAT, reconstrução e validação do núcleo).

    A CNF é reconstruída pelo mesmo gerador determinístico para inspeção, fora do tempo.
    O backend alternativo é aceito para testes explícitos, nunca como fallback da interface.
    """
    validar_tabuleiro(tabuleiro)
    original = deepcopy(tabuleiro)
    inicio = perf_counter()
    solucao, contagens = core.resolver_sudoku(original, backend=backend)
    segundos = perf_counter() - inicio
    clausulas, contagens_inspecao = core.construir_formula(original)
    if contagens != contagens_inspecao or sum(contagens.values()) != len(clausulas):
        raise RuntimeError("As estatísticas não correspondem à fórmula construída.")
    validacao = validar_solucao(original, solucao) if solucao is not None else {}
    if solucao is not None and not all(validacao.values()):
        raise RuntimeError(
            "O tabuleiro reconstruído não passou na validação independente."
        )
    pistas = sum(v != 0 for linha in original for v in linha)
    preenchidas = (
        sum(
            original[r][c] == 0 and solucao[r][c] != 0
            for r in range(9)
            for c in range(9)
        )
        if solucao is not None
        else 0
    )
    return Execucao(
        original,
        solucao,
        "SAT" if solucao is not None else "UNSAT",
        {"glucose": "Glucose4", "sympy": "SymPy / DPLL2"}[backend],
        segundos,
        len(core.mapping_to_int),
        clausulas,
        contagens,
        len({tuple(sorted(c)) for c in clausulas}),
        pistas,
        81 - pistas,
        preenchidas,
        validacao,
        conflitos_diretos(original),
    )


def amostras_por_categoria(execucao, limite=3):
    inicio = 0
    for nome, quantidade in execucao.contagens.items():
        yield nome, execucao.clausulas[inicio : inicio + min(limite, quantidade)]
        inicio += quantidade


def expressao(clausula):
    return " ∨ ".join(
        ("¬" if lit < 0 else "") + "P[" + core.mapping_from_int[abs(lit)] + "]"
        for lit in clausula
    )
