# Atualização V3 — Interface compacta

Extraia este ZIP na raiz do projeto V2 e substitua somente os arquivos fornecidos. Não apague `.git`, `.venv`, seu README principal ou seus arquivos de autoria. O README_INTERFACE.md contém as instruções atualizadas; incorpore-as ao README principal preservando os nomes dos integrantes.

- Cabeçalho simples, quatro abas, controles curtos.
- Editor com containers identificados por linha e célula, grade CSS contínua, alinhada à solução.
- Métricas e validação na aba Análise SAT, sem gráfico e tabela duplicados.
- Sem novas dependências; solver, análise SAT, editor lógico e testes preservados.

No PowerShell: `.\.venv\Scripts\Activate.ps1` na raiz, depois `$env:SUDOKU_BACKEND = "glucose"`, `python -m unittest -v`, `python -m streamlit run app.py`.

A prévia de layout foi testada em Chromium com HTML representativo da estrutura dos widgets, não com o servidor Streamlit. Em 1200 px os dois tabuleiros mediram 440 × 440 px; em 390 px mediram 354 × 354 px. A renderização final ainda precisa ser validada no navegador do usuário. A interface usa exclusivamente Glucose4.
