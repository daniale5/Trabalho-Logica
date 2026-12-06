# Sudoku SAT — Lógica para Computação

Projeto baseado no código de partida do professor Alexandre Arruda. O objetivo é modelar qualquer Sudoku clássico 9×9 como uma fórmula proposicional em Forma Normal Conjuntiva (CNF) e resolvê-lo com um SAT Solver.

## Integrantes

Daniele Araújo Vieira
Larissa Maria Rocha Souza

## Fundamentos e modelagem

Uma variável proposicional `value_matrix_i_matrix_j_quadrant_i_quadrant_j` afirma que determinado valor ocupa determinada posição interna de um quadrante. Os dois dicionários `mapping_to_int` e `mapping_from_int` preservam a nomenclatura e a ordem do código de sala. São 9 × 9 × 9 = 729 variáveis.

Os identificadores positivos representam literais positivos e os negativos, suas negações. Uma lista de inteiros representa uma disjunção; a lista de cláusulas representa sua conjunção. O solver procura um modelo que torne todas as cláusulas verdadeiras.

Usamos P(l,c,v) para indicar que o valor v ocupa a linha l e coluna c, de 1 a 9. A função `literal` traduz essa notação para o mapeamento original usando `divmod`.

Para qualquer grupo de nove literais x1,...,x9, a função `exatamente_um` gera a cláusula (x1 ∨ ... ∨ x9), que exige pelo menos um, e para cada par i<j gera (¬xi ∨ ¬xj), que proíbe dois simultaneamente. A segunda regra resulta de ¬(xi ∧ xj), pela lei de De Morgan. A conjunção das duas exige exatamente um.

| Regra | Grupo de nove literais | Exemplo | Cláusulas |
|---|---|---|---:|
| Células | P(l,c,v), variando v | Uma célula não pode conter 1 e 2 | 2997 |
| Linhas | P(l,c,v), variando c | O 5 aparece uma vez na linha 3 | 2997 |
| Colunas | P(l,c,v), variando l | O 8 aparece uma vez na coluna 5 | 2997 |
| Quadrantes | P(l,c,v), variando as posições do bloco | O 4 aparece uma vez no bloco central | 2997 |
| Pistas | P(l,c,v) para cada valor inicial diferente de zero | P(1,1,5), cláusula [5] | k |

Cada grupo exige 1 + C(9,2) = 37 cláusulas. Há 81 grupos em cada uma das quatro primeiras regras: 4 × 81 × 37 = 11988. Com k pistas, são 11988+k cláusulas geradas. No caso obrigatório, k=30, totalizando 12018 cláusulas (10560 distintas). Algumas cláusulas binárias entre quadrantes e linhas/colunas são redundantes; elas foram mantidas para explicitar a modelagem.

A fórmula contém as regras; o modelo é uma atribuição de verdade que satisfaz a fórmula. A reconstrução usa apenas os identificadores positivos, decodifica os nomes das proposições e obtém 81 valores verdadeiros. A validação verifica todas as cláusulas, pistas, linhas, colunas e quadrantes.

## Tecnologias

- Python 3 (biblioteca padrão e python-sat)
- PySAT / Glucose4: backend principal
- SymPy 1.14.0 / DPLL2: backend alternativo de verificação (opcional)
- unittest: testes automatizados

## Instalação e execução

Em um terminal com Python instalado:

```bash
python -m pip install -r requirements.txt
python sudoku_solver.py
python sudoku_solver.py exemplos/professor.json
python -m unittest -v
```

Um tabuleiro JSON deve conter nove listas com nove inteiros de 0 a 9 (0 representa vazio). O programa retorna SAT com uma solução, UNSAT quando não há solução ou informa erro de entrada para uma matriz malformada. Pistas conflitantes são tratadas como UNSAT. Não é feita a enumeração de todas as soluções nem a verificação de unicidade. O escopo é Sudoku clássico 9×9.

Para usar o backend alternativo:

```bash
python -m pip install -r requirements-verificacao.txt
python sudoku_solver.py --backend sympy
```

Para testar com SymPy, no Linux/macOS:

```bash
SUDOKU_BACKEND=sympy python -m unittest -v
```

No PowerShell do Windows:

```powershell
$env:SUDOKU_BACKEND = 'sympy'
python -m unittest -v
Remove-Item Env:SUDOKU_BACKEND
```

## Entrada e saída do caso obrigatório

Entrada transcrita do PDF da atividade:

```text
5 3 0 | 0 7 0 | 0 0 0
6 0 0 | 1 9 5 | 0 0 0
0 9 8 | 0 0 0 | 0 6 0
8 0 0 | 0 6 0 | 0 0 3
4 0 0 | 8 0 3 | 0 0 1
7 0 0 | 0 2 0 | 0 0 6
0 6 0 | 0 0 0 | 2 8 0
0 0 0 | 4 1 9 | 0 0 5
0 0 0 | 0 8 0 | 0 7 9
```

Saída validada pelo backend SymPy:

```text
5 3 4 | 6 7 8 | 9 1 2
6 7 2 | 1 9 5 | 3 4 8
1 9 8 | 3 4 2 | 5 6 7
8 5 9 | 7 6 1 | 4 2 3
4 2 6 | 8 5 3 | 7 9 1
7 1 3 | 9 2 4 | 8 5 6
9 6 1 | 5 3 7 | 2 8 4
2 8 7 | 4 1 9 | 6 3 5
3 4 5 | 2 8 6 | 1 7 9
```

# Interface visual 

A aplicação Streamlit acrescenta um editor de Sudoku 9×9, resolução via Glucose4, análise da CNF e validação independente do tabuleiro. O núcleo `sudoku_solver.py` e os oito testes originais foram preservados integralmente. Não há API externa, serviço pago ou execução em nuvem. Após a instalação, tudo funciona localmente.

## Windows 11 / Visual Studio Code

1. Abra o VS Code e selecione **Arquivo > Abrir Pasta**, escolhendo a pasta que contém `app.py` e `sudoku_solver.py` (não uma pasta acima dela).
2. Abra **Terminal > Novo Terminal** (PowerShell). Confira que o Python está instalado:

```powershell
py --version
```

Recomenda-se Python 3.11 ou 3.12 de 64 bits. Se `py` não for reconhecido, use `python` ou instale Python e reabra o VS Code.

3. Crie o ambiente virtual (se já existir, não é preciso recriá-lo), ative-o e instale as dependências:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

No VS Code, use `Ctrl+Shift+P` > **Python: Select Interpreter** > `.venv\Scripts\python.exe` para selecionar o ambiente.

4. Execute os testes com Glucose4:

```powershell
$env:SUDOKU_BACKEND = 'glucose'
python -m unittest -v
```

Há 27 testes registrados (8 originais, 8 da integração SAT, 6 do editor e 5 de interface). O resultado esperado com as dependências instaladas é `OK`, sem falhas nem testes ignorados. Isso é uma expectativa a confirmar localmente, não um resultado de execução já obtido com Glucose4 nesta versão.

5. Inicie a interface:

```powershell
streamlit run app.py
```

Abra `http://localhost:8501` no navegador, ou use o endereço indicado no terminal. Encerre o servidor com `Ctrl+C`.

## Como utilizar

- A aba Resolver inicia com o Sudoku de Entrada. Digite um dígito de 1 a 9 em cada célula, deixe-a vazia ou use 0 para apagá-la. Pressione Enter ou Tab para confirmar a edição. Valores inválidos são destacados e bloqueiam a resolução até serem corrigidos.
- Carregue um dos cinco exemplos incluídos, limpe o tabuleiro ou restaure o original.
- O editor marca automaticamente em vermelho todas as células envolvidas em repetições diretas. O botão Verificar pistas permite confirmar a ausência de conflitos diretos. Não detectar repetição não prova que exista uma solução.
- Clique em **Resolver**. SAT significa que existe solução; UNSAT significa que a fórmula inteira é insatisfatível. Um erro de entrada ou execução não é UNSAT.
- A aba Resolver mostra os tabuleiros lado a lado em telas largas. O status e o resumo da execução aparecem junto à solução, somente após resolver.
- As pistas ficam em cinza-azulado; valores encontrados pelo solver ficam em azul. Alterar uma pista invalida o resultado anterior.
- Consulte Análise SAT para métricas, contagens, amostras de CNF e as seis verificações independentes. Como funciona apresenta a fundamentação; Sobre apresenta informações acadêmicas.
- O tempo apresentado mede `resolver_sudoku` inteiro: construção da CNF, busca SAT, reconstrução e validação do núcleo quando houver solução. A inspeção da CNF e a renderização ficam fora desse intervalo. Não é o tempo isolado do Glucose4.
- A CNF exibida é gerada novamente pelo mesmo gerador determinístico, com a mesma entrada. As contagens são conferidas contra as retornadas pela resolução. As cláusulas redundantes são mantidas. É possível baixar a fórmula completa em DIMACS.

## Solução de problemas

| Erro | Como corrigir |
|---|---|
| `Activate.ps1` bloqueado | Use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e ative novamente (só nesta sessão), ou use os comandos diretos abaixo. |
| `streamlit` não reconhecido | `python -m streamlit run app.py` |
| `No module named pysat` ou `streamlit` | Ative `.venv`, rode `python -m pip install -r requirements.txt` e confira o interpretador selecionado. |
| Instalação de PySAT falha | Confira a versão/arquitetura do Python e tente um ambiente com Python 3.11/3.12 de 64 bits. Copie a mensagem completa se persistir. |
| Arquivo `app.py` não encontrado | Verifique `Get-Location` e `Get-ChildItem`; abra a pasta correta. |
| Porta 8501 ocupada | `python -m streamlit run app.py --server.port 8502` |
| Testes ignorados (`skipped`) | Instale Streamlit e python-sat; confirme com `python -m pip show streamlit python-sat`. |

Alternativa sem ativar o ambiente (não precisa alterar a política de execução):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Evidências e limitações

Na versão 3, a interface foi redesenhada sem alterar o núcleo SAT, a integração ou os testes anteriores. Consulte o registro `testes_interface_v3_executados.txt`. O Glucose4 continua obrigatório na aplicação; SymPy é usado somente nos testes explícitos. A geometria CSS foi conferida em Chromium com uma estrutura HTML representativa do Streamlit, não com o Streamlit em execução. A interface real e os cinco testes AppTest precisam ser confirmados no Windows. A edição usa Enter/Tab e não verifica unicidade.

O ambiente de desenvolvimento não disponibilizou a instalação de python-sat. Os oito testes foram efetivamente executados com SymPy 1.14.0, incluindo o tabuleiro do professor, tabuleiro quase completo, tabuleiro com 80 vazios, UNSAT com e sem conflito imediato, entradas inválidas, mapeamento e contagens. Consulte `testes_executados.txt`. A mesma CNF é encaminhada ao Glucose4 pelo backend principal; execute os testes com ele antes da entrega para verificar essa integração. Nenhuma alegação de execução do Glucose4 é feita aqui.

## Arquivos

- `sudoku_solver.py`: implementação e interface de terminal
- `test_sudoku.py`: testes automatizados
- `requirements.txt`: dependência principal
- `requirements-verificacao.txt`: dependência alternativa
- `exemplos/`: matrizes de entrada
- `testes_executados.txt`: registro dos testes efetivamente realizados
- `roteiro_video.md`: roteiro de estudo e apresentação

| Arquivo da interface 

- `app.py`: Interface e controle do estado da sessão 
- `sat_analysis.py`: Integração com o núcleo, tempo, estatísticas, conflitos e validação 
- `assets/style.css`: Identidade visual e adaptação de layout 
- `.streamlit/config.toml`: Tema, servidor local e desativação de telemetria de uso 
- `test_sat_analysis.py`: Testes de integração, métricas e validação 
- `board_editor.py`: Conversão de entradas textuais e coordenadas dos conflitos 
- `test_board_editor.py`: Testes da conversão de dados e dos destaques 
- `test_app.py`: Testes da interface com Streamlit AppTest e Glucose4 
- `testes_interface_v3_executados.txt`: Saída real dos testes desta versão 
- `testes_interface_executados.txt`: Registro da versão anterior 
