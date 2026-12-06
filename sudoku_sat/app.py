"""Interface local de Sudoku SAT. Execute: streamlit run app.py."""

from pathlib import Path
from html import escape
import json
import streamlit as st
from sudoku_solver import TABULEIRO_PROFESSOR, mapping_to_int
from board_editor import textos_do_tabuleiro, interpretar_textos, destaque_conflitos
from sat_analysis import CATEGORIAS, amostras_por_categoria, executar, expressao

BASE = Path(__file__).resolve().parent

st.set_page_config(page_title="Sudoku SAT Solver", page_icon="▦", layout="wide")

st.html(
    "<style>" + (BASE / "assets" / "style.css").read_text(encoding="utf-8") + "</style>"
)

EXEMPLOS = {
    "Sudoku de Entrada": "professor.json",
    "Quase completo": "quase_completo.json",
    "Muitas células vazias": "muitos_vazios.json",
    "Sem solução": "sem_solucao.json",
    "Pistas conflitantes": "conflito.json",
}


def chave(r, c):
    return f"cell_{r}_{c}"


def invalidar():
    st.session_state["resultado"] = None
    st.session_state["erro"] = None
    st.session_state["checagem"] = None


def carregar(tabuleiro):
    for r, linha in enumerate(textos_do_tabuleiro(tabuleiro)):
        for c, texto in enumerate(linha):
            st.session_state[chave(r, c)] = texto
    invalidar()


def restaurar():
    carregar(TABULEIRO_PROFESSOR)
    st.session_state["exemplo"] = "Sudoku de Entrada"


def carregar_exemplo():
    try:
        caminho = BASE / "exemplos" / EXEMPLOS[st.session_state["exemplo"]]
        carregar(json.loads(caminho.read_text(encoding="utf-8")))
    except (OSError, ValueError) as erro:
        invalidar()
        st.session_state["erro"] = ("Entrada inválida", str(erro))


def ler_tabuleiro():
    return interpretar_textos(
        [[st.session_state[chave(r, c)] for c in range(9)] for r in range(9)]
    )


def grade_edicao():
    # Cada linha e célula tem um container identificado, em vez de depender
    # da classe CSS que o Streamlit eventualmente atribui ao widget.
    with st.container(key="editor"):
        for r in range(9):
            with st.container(key=f"row_{r}"):
                for c, coluna in enumerate(st.columns(9, gap=None)):
                    with coluna:
                        with st.container(key=f"slot_{r}_{c}"):
                            st.text_input(
                                f"Linha {r+1}, coluna {c+1}",
                                key=chave(r, c),
                                label_visibility="collapsed",
                                max_chars=2,
                                on_change=invalidar,
                            )


def estilizar_editor(erros, conflitos):
    regras = []
    for r in range(9):
        for c in range(9):
            seletor = f".st-key-editor .st-key-slot_{r}_{c}"
            texto = st.session_state[chave(r, c)]
            cor = "#eef2f7" if texto not in ("", "0") else "#fff"
            tinta = "#22324a"
            if (r, c) in conflitos or (r, c) in erros:
                cor, tinta = "#fee4e2", "#a51f32"
            borda_d = (
                "2px solid #34465d"
                if c in (2, 5)
                else ("0" if c == 8 else "1px solid #d4dae2")
            )
            borda_b = (
                "2px solid #34465d"
                if r in (2, 5)
                else ("0" if r == 8 else "1px solid #d4dae2")
            )
            regras.append(
                f"{seletor}{{--cell-bg:{cor};--cell-ink:{tinta};--cell-right:{borda_d};--cell-bottom:{borda_b};}}"
            )
    st.html("<style>" + "".join(regras) + "</style>")


def grade_resultado(resultado=None):
    html = [
        '<div class="sat-board" role="grid" aria-label="'
        + ("Sudoku resolvido" if resultado else "Sem solução exibida")
        + '">'
    ]
    for r in range(9):
        for c in range(9):
            pista = bool(resultado and resultado.original[r][c])
            v = resultado.solucao[r][c] if resultado else ""
            html.append(
                f'<div role="gridcell" aria-label="Linha {r+1}, coluna {c+1}: {v or "vazia"}" class="sat-cell {"clue" if pista else ""}">{v}</div>'
            )
    html.append("</div>")
    st.html("".join(html))


def rodar_solver(tabuleiro):
    invalidar()
    try:
        with st.spinner("Resolvendo com Glucose4…"):
            st.session_state["resultado"] = executar(tabuleiro, backend="glucose")
    except ValueError as erro:
        st.session_state["erro"] = ("Entrada inválida", str(erro))
    except ImportError as erro:
        st.session_state["erro"] = (
            "Dependência ausente",
            f"{erro}. Instale requirements.txt no ambiente virtual.",
        )
    except Exception as erro:
        st.session_state["erro"] = (
            "Erro de execução",
            f"{type(erro).__name__}: {erro}",
        )


def mostrar_status(resultado):
    if resultado is None:
        return
    if resultado.status == "SAT":
        st.success("SAT — solução encontrada e validada.")
    else:
        st.error("UNSAT — as pistas não permitem uma solução válida.")
        if not resultado.conflitos:
            st.caption(
                "Não há repetição direta entre as pistas; a fórmula completa é insatisfatível."
            )


def metricas(resultado):
    for grupo in [
        [
            ("Status", resultado.status),
            ("Variáveis", resultado.variaveis),
            ("Cláusulas geradas", len(resultado.clausulas)),
            ("Tempo total", f"{resultado.segundos*1000:.2f} ms"),
        ],
        [
            ("Pistas iniciais", resultado.pistas),
            ("Vazias inicialmente", resultado.vazias),
            ("Preenchidas pelo SAT", resultado.preenchidas),
            ("Solver", resultado.solver),
        ],
    ]:
        for coluna, (rotulo, valor) in zip(st.columns(4), grupo):
            coluna.metric(rotulo, valor)
    st.caption(
        "Tempo de resolver_sudoku: geração da CNF, resolução, reconstrução e validação do núcleo; exclui a interface e a inspeção posterior da CNF."
    )


def numero(valor):
    return f"{valor:,}".replace(",", ".")


def distribuicao(resultado):
    maior = max(resultado.contagens.values(), default=1) or 1
    linhas = [
        '<div class="cnf-list" role="table" aria-label="Cláusulas por categoria">'
    ]
    for k, v in resultado.contagens.items():
        linhas.append(
            f'<div class="cnf-row" role="row"><span role="cell">{escape(CATEGORIAS[k])}</span><div class="cnf-track" aria-hidden="true"><i style="width:{v/maior*100:.3f}%"></i></div><strong role="cell">{numero(v)}</strong></div>'
        )
    linhas.append("</div>")
    st.html("".join(linhas))


def validacoes(resultado):
    labels = {
        "celulas": "Todas as células preenchidas",
        "dominio": "Valores inteiros de 1 a 9",
        "linhas": "Linhas sem repetição",
        "colunas": "Colunas sem repetição",
        "quadrantes": "Quadrantes sem repetição",
        "pistas": "Pistas originais preservadas",
    }
    ok = sum(bool(resultado.validacao[k]) for k in labels)
    st.markdown(f"**{ok} de {len(labels)} verificações aprovadas**")
    html = ['<div class="checks" role="list">']
    for k, label in labels.items():
        passou = resultado.validacao[k]
        html.append(
            f'<div class="check-row" role="listitem"><span>{escape(label)}</span><strong class="{"pass" if passou else "fail"}">{"✓  OK" if passou else "✗  Falha"}</strong></div>'
        )
    html.append("</div>")
    st.html("".join(html))
    st.caption(
        "O núcleo também verifica a satisfação das cláusulas pelo modelo retornado."
    )


if "resultado" not in st.session_state:
    carregar(TABULEIRO_PROFESSOR)

st.html("""
<div class="brand">
    <div class="brand-name">
        <span class="brand-icon" aria-hidden="true"></span>
        <div class="brand-title">Sudoku <span>SAT</span></div>
    </div>
    <span class="brand-note">Lógica para Computação</span>
</div>
""")

principal, analise, teoria, sobre = st.tabs(
    ["Resolver", "Análise SAT", "Como funciona", "Sobre"]
)
with principal:
    with st.container(key="toolbar"):
        a, b, c, d = st.columns([3, 1, 1, 1], vertical_alignment="center")
        a.selectbox(
            "Exemplo para carregar",
            list(EXEMPLOS),
            key="exemplo",
            label_visibility="collapsed",
        )
        b.button(
            "Carregar", key="load", on_click=carregar_exemplo, use_container_width=True
        )
        c.button(
            "Limpar",
            key="clear",
            on_click=carregar,
            args=([[0] * 9 for _ in range(9)],),
            use_container_width=True,
        )
        d.button(
            "Restaurar", key="restore", on_click=restaurar, use_container_width=True
        )
    with st.container(key="workspace"):
        esquerda, direita = st.columns(2, gap="large")
        with esquerda:
            with st.container(key="left_board"):
                st.markdown("### Tabuleiro")
                grade_edicao()
                tabuleiro, erros_celulas = ler_tabuleiro()
                mensagens, conflitos = (
                    destaque_conflitos(tabuleiro)
                    if tabuleiro is not None
                    else ([], set())
                )
                estilizar_editor(erros_celulas, conflitos)
                n = (
                    sum(v != 0 for linha in tabuleiro for v in linha)
                    if tabuleiro is not None
                    else None
                )
                st.caption(
                    f"{n} pistas · {81-n} vazias"
                    if n is not None
                    else "Corrija os valores inválidos."
                )
                a, b = st.columns([1, 1])
                if a.button(
                    "Resolver",
                    key="solve",
                    type="primary",
                    use_container_width=True,
                    disabled=bool(erros_celulas),
                ):
                    rodar_solver(tabuleiro)
                if b.button(
                    "Verificar pistas",
                    key="check",
                    use_container_width=True,
                    disabled=bool(erros_celulas),
                ):
                    st.session_state["checagem"] = mensagens
                if erros_celulas:
                    st.error("Entrada inválida — " + "; ".join(erros_celulas.values()))
                elif conflitos:
                    st.warning("Conflitos diretos — " + "; ".join(mensagens))
                if (
                    st.session_state["checagem"] is not None
                    and not st.session_state["checagem"]
                ):
                    st.success(
                        "Nenhum conflito direto. Isso não garante que exista solução."
                    )
                resultado = st.session_state["resultado"]
                erro = st.session_state["erro"]
                if erros_celulas:
                    erro = (
                        "Entrada inválida",
                        "Corrija as células sinalizadas antes de resolver.",
                    )
                if erro and not erros_celulas:
                    st.error(f"{erro[0]} — {erro[1]}")
        with direita:
            with st.container(key="right_board"):
                st.markdown("### Solução")
                grade_resultado(
                    resultado if resultado and resultado.solucao is not None else None
                )
                if resultado and resultado.solucao is not None:
                    st.html(
                        '<div class="legend"><span><i class="legend-clue"></i>Pistas</span><span><i class="legend-found"></i>Valores encontrados</span></div>'
                    )
                else:
                    st.caption(
                        "Sem solução exibida." if resultado else "Aguardando resolução."
                    )
                mostrar_status(resultado)
                if resultado:
                    st.caption(
                        f"{resultado.solver} · {resultado.segundos*1000:.2f} ms · {numero(len(resultado.clausulas))} cláusulas"
                    )
    st.caption(
        "Digite de 1 a 9. Use 0 ou deixe em branco para apagar. Enter ou Tab confirma a edição. Alterar uma pista descarta o resultado anterior."
    )

with analise:
    st.subheader("Análise da resolução")
    if resultado is None:
        st.info(
            f"{erro[0]} — {erro[1]}"
            if erro
            else "Resolva um tabuleiro para consultar os dados da execução."
        )
        st.caption(
            f"{len(mapping_to_int)} variáveis proposicionais na modelagem 9 × 9."
        )
    else:
        metricas(resultado)
        st.markdown("### Estrutura da fórmula CNF")
        st.caption(
            f"{numero(resultado.distintas)} cláusulas distintas · {numero(len(resultado.clausulas)-resultado.distintas)} ocorrências redundantes preservadas."
        )
        distribuicao(resultado)
        with st.expander("Exemplos de cláusulas"):
            st.caption(
                "Amostras do gerador original, reconstruídas deterministicamente com a entrada da execução."
            )
            for nome, amostras in amostras_por_categoria(resultado):
                st.markdown(f"**{CATEGORIAS[nome]}**")
                if not amostras:
                    st.caption("Nenhuma cláusula neste grupo.")
                for clausula in amostras:
                    st.code(str(clausula) + "\n" + expressao(clausula), language="text")
        dimacs = (
            f"p cnf {resultado.variaveis} {len(resultado.clausulas)}\n"
            + "\n".join(" ".join(map(str, c)) + " 0" for c in resultado.clausulas)
            + "\n"
        )
        st.download_button("Baixar CNF (.cnf)", dimacs, "sudoku.cnf", "text/plain")
        st.markdown("### Validação da solução")
        if resultado.solucao is not None:
            validacoes(resultado)
        else:
            st.caption("UNSAT: não há tabuleiro solucionado para validar.")

with teoria:
    st.subheader("Do Sudoku à lógica proposicional")
    st.markdown(
        """**Representação.** Uma proposição P(l,c,v) afirma que o valor v ocupa a linha l e coluna c. Cada uma das 81 células admite nove valores, totalizando 729 variáveis booleanas. Os dois dicionários originais convertem símbolos em inteiros e vice-versa.

**Restrições.** Cada célula recebe exatamente um número. Cada dígito aparece exatamente uma vez em cada linha, coluna e quadrante. Cada grupo de nove possibilidades gera uma cláusula de existência e 36 cláusulas binárias de exclusividade."""
    )
    st.latex(
        r"(x_1\lor\cdots\lor x_9)\land\bigwedge_{1\leq i<j\leq9}(\neg x_i\lor\neg x_j)"
    )
    st.markdown(
        "**Forma Normal Conjuntiva.** A CNF é uma conjunção de cláusulas, e cada cláusula é uma disjunção de literais. São 81 grupos × 37 cláusulas por categoria. As pistas acrescentam cláusulas unitárias positivas."
    )
    st.code(
        "[1, 2, 3, 4, 5, 6, 7, 8, 9]  # Pelo menos um valor na primeira célula\n[-1, -2]  # Proíbe 1 e 2 simultaneamente\n[5]       # Pista: primeira célula contém 5",
        language="python",
    )
    st.markdown(
        """**Resolução.** O Glucose4 busca uma atribuição que satisfaça toda a CNF. SAT significa que existe uma solução; UNSAT, que não existe.

**Reconstrução.** Os literais positivos do modelo são decodificados pelo mapeamento inverso. A grade reconstruída é verificada independentemente das cláusulas."""
    )
    st.caption(
        "A implementação conserva as cláusulas redundantes para tornar a associação entre as regras e a modelagem explícita."
    )

with sobre:
    st.subheader("Sobre o projeto")
    st.write(
        "Projeto acadêmico de Lógica para Computação, baseado na modelagem inicial do professor Alexandre Arruda."
    )
    st.markdown("**Tecnologias** · Python, Streamlit, PySAT / Glucose4 e unittest.")
    st.write(
        "O núcleo SAT permanece separado da interface. O projeto funciona localmente e encontra uma solução, sem verificar unicidade. SymPy é um backend opcional para linha de comando e testes."
    )
