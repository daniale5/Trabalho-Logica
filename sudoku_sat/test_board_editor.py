import unittest
from copy import deepcopy
from board_editor import textos_do_tabuleiro, interpretar_textos, destaque_conflitos
from sudoku_solver import TABULEIRO_PROFESSOR


class EditorTests(unittest.TestCase):
    def test_round_trip(self):
        textos = textos_do_tabuleiro(TABULEIRO_PROFESSOR)
        self.assertEqual(textos[0][:3], ['5','3',''])
        self.assertEqual(interpretar_textos(textos), (TABULEIRO_PROFESSOR, {}))

    def test_zero_e_vazio(self):
        textos = [['']*9 for _ in range(9)]
        textos[0][0] = '0'; textos[8][8] = '9'
        tabuleiro, erros = interpretar_textos(textos)
        self.assertFalse(erros)
        self.assertEqual(sum(map(sum,tabuleiro)),9)

    def test_invalidos(self):
        for texto in ['10','x','-1','1.0','²','９',' 1',' ',None,True]:
            with self.subTest(texto=texto):
                textos = [['']*9 for _ in range(9)]
                textos[2][3] = texto
                tabuleiro, erros = interpretar_textos(textos)
                self.assertIsNone(tabuleiro)
                self.assertIn('L3C4',erros[2,3])

    def test_dimensoes(self):
        for textos in ([['']*9]*8, [['']*8]*9):
            with self.assertRaises(ValueError): interpretar_textos(textos)

    def test_destaque_conflitos(self):
        tab = deepcopy(TABULEIRO_PROFESSOR)
        tab[0][2] = 5
        mensagens, coords = destaque_conflitos(tab)
        self.assertEqual(coords,{(0,0),(0,2)})
        self.assertTrue(any('Linha 1' in m for m in mensagens))
        self.assertTrue(any('Quadrante' in m for m in mensagens))

    def test_sem_conflito_direto(self):
        tab = deepcopy(TABULEIRO_PROFESSOR); tab[0][2] = 1
        self.assertEqual(destaque_conflitos(tab), ([],set()))

if __name__ == '__main__': unittest.main()
