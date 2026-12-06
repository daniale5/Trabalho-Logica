"""Testes de integração Streamlit (AppTest, sem navegador); exigem PySAT real."""
import importlib.util
from pathlib import Path
import unittest

TEM_DEPS = all(importlib.util.find_spec(n) is not None for n in ('streamlit','pysat'))
if TEM_DEPS:
    from streamlit.testing.v1 import AppTest

@unittest.skipUnless(TEM_DEPS, 'Streamlit e python-sat necessários para os testes de interface.')
class AppTests(unittest.TestCase):
    def abrir(self):
        at = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=30).run()
        self.assertFalse(at.exception)
        return at

    def clicar(self, at, key):
        at.button(key=key).click().run()
        self.assertFalse(at.exception)
        return at

    def test_sat_e_estatisticas(self):
        at = self.abrir()
        self.clicar(at,'solve')
        self.assertTrue(any('SAT — solução encontrada' in x.value for x in at.success))
        metricas = {m.label: m.value for m in at.metric}
        for k,v in {'Status':'SAT','Variáveis':'729','Cláusulas geradas':'12018','Pistas iniciais':'30','Vazias inicialmente':'51','Preenchidas pelo SAT':'51','Solver':'Glucose4'}.items():
            self.assertEqual(str(metricas[k]).replace(',','').replace('.','') if k != 'Solver' else metricas[k],v)
        self.assertEqual(len(at.session_state['resultado'].validacao),6)
        self.assertTrue(all(at.session_state['resultado'].validacao.values()))

    def test_unsat_com_e_sem_conflito(self):
        at = self.abrir()
        at.text_input(key='cell_0_2').set_value('5').run()
        self.clicar(at,'check')
        self.assertTrue(any('Conflitos diretos' in x.value for x in at.warning))
        self.clicar(at,'solve')
        self.assertTrue(any('UNSAT' in x.value for x in at.error))
        self.assertTrue(at.session_state['resultado'].conflitos)
        self.clicar(at,'restore')
        at.text_input(key='cell_0_2').set_value('1').run()
        self.clicar(at,'solve')
        self.assertTrue(any('UNSAT' in x.value for x in at.error))
        self.assertFalse(at.session_state['resultado'].conflitos)

    def test_entrada_textual_invalida_bloqueia_resolucao(self):
        at = self.abrir()
        self.clicar(at,'solve')
        at.text_input(key='cell_0_2').set_value('x').run()
        self.assertFalse(at.exception)
        self.assertIsNone(at.session_state['resultado'])
        self.assertTrue(at.button(key='solve').disabled)
        self.assertTrue(any('Entrada inválida' in x.value for x in at.error))
        at.text_input(key='cell_0_2').set_value('10').run()
        self.assertTrue(at.button(key='solve').disabled)
        at.text_input(key='cell_0_2').set_value('').run()
        self.assertFalse(at.button(key='solve').disabled)
        self.clicar(at,'solve')
        self.assertEqual(at.session_state['resultado'].status,'SAT')

    def test_carregar_exemplo_unsat(self):
        at = self.abrir()
        at.selectbox(key='exemplo').select('Sem solução').run()
        self.clicar(at,'load')
        self.clicar(at,'solve')
        self.assertEqual(at.session_state['resultado'].status,'UNSAT')
        self.clicar(at,'restore')
        self.assertEqual(at.selectbox(key='exemplo').value,'Sudoku do professor')
        self.assertIsNone(at.session_state['resultado'])

    def test_edicao_invalida_resultado_e_botoes(self):
        at = self.abrir()
        self.clicar(at,'solve')
        at.text_input(key='cell_0_2').set_value('4').run()
        self.assertIsNone(at.session_state['resultado'])
        self.clicar(at,'clear')
        self.assertTrue(all(at.session_state[f'cell_{r}_{c}']=='' for r in range(9) for c in range(9)))
        at.selectbox(key='exemplo').select('Quase completo').run()
        self.clicar(at,'load')
        self.clicar(at,'solve')
        self.assertEqual(at.session_state['resultado'].preenchidas,2)
        self.clicar(at,'restore')
        self.assertEqual(at.session_state['cell_0_0'],'5')
        self.assertIsNone(at.session_state['resultado'])

if __name__ == '__main__': unittest.main()
