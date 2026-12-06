# Interface visual — Sudoku SAT Solver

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

- A aba Resolver inicia com o Sudoku do professor. Digite um dígito de 1 a 9 em cada célula, deixe-a vazia ou use 0 para apagá-la. Pressione Enter ou Tab para confirmar a edição. Valores inválidos são destacados e bloqueiam a resolução até serem corrigidos.
- Carregue um dos cinco exemplos incluídos, limpe o tabuleiro ou restaure o original.
- O editor marca automaticamente em vermelho todas as células envolvidas em repetições diretas. O botão Verificar pistas permite confirmar a ausência de conflitos diretos. Não detectar repetição não prova que exista uma solução.
- Clique em **Resolver**. SAT significa que existe solução; UNSAT significa que a fórmula inteira é insatisfatível. Um erro de entrada ou execução não é UNSAT.
- A aba Resolver mostra os tabuleiros lado a lado em telas largas. O status e o resumo da execução aparecem junto à solução, somente após resolver.
- As pistas ficam em cinza-azulado; valores encontrados pelo solver ficam em azul. Alterar uma pista invalida o resultado anterior.
- Consulte Análise SAT para métricas, contagens, amostras de CNF e as seis verificações independentes. Como funciona apresenta a fundamentação; Sobre apresenta informações acadêmicas.
- O tempo apresentado mede `resolver_sudoku` inteiro: construção da CNF, busca SAT, reconstrução e validação do núcleo quando houver solução. A inspeção da CNF e a renderização ficam fora desse intervalo. Não é o tempo isolado do Glucose4.
- A CNF exibida é gerada novamente pelo mesmo gerador determinístico, com a mesma entrada. As contagens são conferidas contra as retornadas pela resolução. As cláusulas redundantes são mantidas. É possível baixar a fórmula completa em DIMACS.

## Arquivos da interface

| Arquivo | Responsabilidade |
|---|---|
| `app.py` | Interface e controle do estado da sessão |
| `sat_analysis.py` | Integração com o núcleo, tempo, estatísticas, conflitos e validação |
| `assets/style.css` | Identidade visual e adaptação de layout |
| `.streamlit/config.toml` | Tema, servidor local e desativação de telemetria de uso |
| `test_sat_analysis.py` | Testes de integração, métricas e validação |
| `board_editor.py` | Conversão de entradas textuais e coordenadas dos conflitos |
| `test_board_editor.py` | Testes da conversão de dados e dos destaques |
| `test_app.py` | Testes da interface com Streamlit AppTest e Glucose4 |
| `testes_interface_v3_executados.txt` | Saída real dos testes desta versão |
| `testes_interface_executados.txt` | Registro da versão anterior |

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
