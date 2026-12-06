import os
import unittest
from copy import deepcopy
from unittest.mock import patch
from sudoku_solver import TABULEIRO_PROFESSOR
from test_sudoku import ESPERADO
from sat_analysis import (executar, conflitos_diretos, validar_tabuleiro,
                          validar_solucao, amostras_por_categoria, expressao)

BACKEND = os.getenv('SUDOKU_BACKEND', 'glucose')

class AnalysisTests(unittest.TestCase):
    def test_professor_estatisticas_e_validacao(self):
        board = deepcopy(TABULEIRO_PROFESSOR)
        res = executar(board, BACKEND)
        self.assertEqual(res.status, 'SAT')
        self.assertEqual(res.solucao, ESPERADO)
        self.assertEqual(res.original, board)
        self.assertEqual(board, TABULEIRO_PROFESSOR)
        self.assertEqual((res.variaveis, len(res.clausulas), res.distintas), (729,12018,10560))
        self.assertEqual((res.pistas,res.vazias,res.preenchidas),(30,51,51))
        self.assertEqual(res.solver, 'Glucose4' if BACKEND == 'glucose' else 'SymPy / DPLL2')
        self.assertGreaterEqual(res.segundos, 0)
        self.assertEqual(len(res.validacao),6)
        self.assertTrue(all(res.validacao.values()))
        amostras = dict(amostras_por_categoria(res))
        self.assertEqual(amostras['celulas'][0], list(range(1,10)))
        self.assertEqual(amostras['pistas'][0], [5])
        self.assertEqual(expressao([-1,2]), '¬P[1_1_1_1_1] ∨ P[2_1_1_1_1]')

    def test_quase_completo(self):
        board = deepcopy(ESPERADO); board[0][0] = board[8][8] = 0
        res = executar(board,BACKEND)
        self.assertEqual((res.status,res.pistas,res.vazias,res.preenchidas),('SAT',79,2,2))
        self.assertEqual(res.solucao,ESPERADO)
        self.assertEqual(len(res.clausulas),11988+79)

    def test_muitos_vazios(self):
        board = [[0]*9 for _ in range(9)]; board[0][0]=5
        res = executar(board,BACKEND)
        self.assertEqual((res.status,res.pistas,res.preenchidas),('SAT',1,80))
        self.assertTrue(all(res.validacao.values()))

    def test_unsat_sem_conflito(self):
        board = deepcopy(TABULEIRO_PROFESSOR); board[0][2]=1
        res = executar(board,BACKEND)
        self.assertEqual(res.status,'UNSAT')
        self.assertIsNone(res.solucao)
        self.assertEqual(res.conflitos,[])
        self.assertEqual(res.preenchidas,0)
        self.assertEqual(res.validacao,{})
        self.assertEqual(len(res.clausulas),12019)

    def test_unsat_conflito(self):
        board = deepcopy(TABULEIRO_PROFESSOR); board[0][2]=5
        res = executar(board,BACKEND)
        self.assertEqual(res.status,'UNSAT')
        self.assertTrue(any('Linha 1' in x for x in res.conflitos))
        self.assertTrue(any('Quadrante' in x for x in res.conflitos))

    def test_invalido_nao_chama_solver(self):
        with patch('sat_analysis.core.resolver_sudoku') as solver:
            board = [[0]*9 for _ in range(9)]; board[1][2]=10
            with self.assertRaisesRegex(ValueError,'Linha 2, coluna 3'):
                executar(board,BACKEND)
            solver.assert_not_called()
        for board in ([[0]*9]*8, [[0]*8]*9, [[True]*9]*9):
            with self.assertRaises(ValueError): validar_tabuleiro(board)

    def test_validacao_detecta_alteracao(self):
        sol = deepcopy(ESPERADO); sol[0][0]=0
        checks = validar_solucao(TABULEIRO_PROFESSOR,sol)
        self.assertFalse(checks['celulas']); self.assertFalse(checks['dominio'])
        self.assertFalse(checks['pistas']); self.assertFalse(checks['linhas'])
        self.assertFalse(checks['colunas']); self.assertFalse(checks['quadrantes'])

    def test_conflito_coluna(self):
        board = [[0]*9 for _ in range(9)]; board[0][0]=board[4][0]=7
        self.assertEqual(conflitos_diretos(board),['Coluna 1: número 7 repetido em L1C1, L5C1.'])

if __name__ == '__main__': unittest.main()
