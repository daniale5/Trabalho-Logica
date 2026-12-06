# Atualização V2 — interface compacta

1. Encerre o Streamlit no terminal do VS Code com Ctrl+C.
2. Extraia o conteúdo do ZIP de atualização diretamente na pasta existente do projeto (onde está sudoku_solver.py). Aceite a substituição de app.py, sat_analysis.py, test_app.py, assets/style.css e README_INTERFACE.md. Não exclua outros arquivos nem .git.
3. Ative o ambiente virtual existente: `.\.venv\Scripts\Activate.ps1`.
4. Execute `$env:SUDOKU_BACKEND = 'glucose'` e `python -m unittest -v`.
5. Execute `python -m streamlit run app.py` e acesse http://localhost:8501.

Nenhuma dependência nova. Se necessário, execute `python -m pip install -r requirements.txt`.

Verificações manuais: digite uma pista e pressione Enter/Tab; tente digitar 10 ou uma letra e observe o bloqueio; crie uma repetição na primeira linha e observe o destaque; restaure o original e resolva; carregue o exemplo Sem solução e confirme UNSAT; verifique os indicadores e as abas de análise e validação. Teste em janela estreita. A versão 2 ainda não foi executada no navegador do ambiente de geração.
