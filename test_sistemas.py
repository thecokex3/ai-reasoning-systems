"""Pruebas unitarias de motor y cuestionario. Ejecutar: python -m unittest -v test_sistemas.py"""
import unittest
from unittest.mock import patch
from sistemas_razonamiento import (
    evaluar_sintomas, recomendar_cursos, diagnosticar_hardware, consultar_sintomas, seleccionar
)

class PruebasMotor(unittest.TestCase):
    def test_m1_original(self):
        self.assertEqual([r.codigo for r in evaluar_sintomas({'fiebre', 'tos_seca'}).coincidencias], ['M1'])

    def test_m2_original(self):
        self.assertEqual([r.codigo for r in evaluar_sintomas({'fiebre', 'dolor_cabeza'}).coincidencias], ['M2'])

    def test_reglas_simultaneas(self):
        r = evaluar_sintomas({'fiebre', 'tos_seca', 'dolor_cabeza'})
        self.assertEqual([x.codigo for x in r.coincidencias], ['M1', 'M2'])
        self.assertIn('MODERADO', r.nivel)

    def test_tres_reglas_aumentan_advertencia_didactica(self):
        r = evaluar_sintomas({'fiebre', 'tos_seca', 'dolor_cabeza', 'dolor_garganta'})
        self.assertEqual(len(r.coincidencias), 3)
        self.assertIn('ELEVADO', r.nivel)

    def test_sin_reglas_no_descarta(self):
        r = evaluar_sintomas(set())
        self.assertEqual(r.nivel, 'SIN COINCIDENCIAS')
        self.assertIn('NO descarta', r.recomendacion)

    def test_alarma_urgente_sin_reglas(self):
        self.assertEqual(evaluar_sintomas({'dolor_pecho'}).nivel, 'URGENTE')

    def test_alarma_es_prioritaria_con_reglas(self):
        r = evaluar_sintomas({'fiebre', 'tos_seca', 'dificultad_respirar'})
        self.assertEqual(r.nivel, 'URGENTE')

    def test_reaparicion_fiebre_es_alarma(self):
        self.assertEqual(evaluar_sintomas({'fiebre', 'fiebre_reaparece'}).nivel, 'URGENTE')

    def test_sintoma_desconocido_error(self):
        with self.assertRaises(ValueError):
            evaluar_sintomas({'nada_de_esto'})

    def test_recomienda_dos_reglas_y_ampliacion(self):
        r = recomendar_cursos(6.5, {'ciencias', 'tecnologia'})
        self.assertEqual(r.recomendaciones, ('Cursos avanzados', 'Física', 'Química', 'Programación aplicada'))

    def test_sin_coincidencias_curso_general(self):
        self.assertEqual(recomendar_cursos(4.0, set()).recomendaciones, ('Exploración vocacional inicial',))

    def test_nota_invalida(self):
        with self.assertRaises(ValueError):
            recomendar_cursos(7.5, set())

    def test_hardware_dos_reglas(self):
        r = diagnosticar_hardware({'pantalla_apagada', 'no_responde'})
        self.assertEqual(r.reglas, ('H1', 'H2'))

    def test_hardware_olor_quemado_bloquea_reinicio(self):
        r = diagnosticar_hardware({'olor_quemado', 'no_responde'})
        self.assertIn('H4', r.reglas)
        self.assertNotIn('H2', r.reglas)

    def test_hardware_nulo_consejo(self):
        self.assertIn('No hay regla', diagnosticar_hardware(set()).acciones[0])

    @patch('sistemas_razonamiento.Prompt.ask', return_value='1,3')
    @patch('sistemas_razonamiento.console.print')
    def test_seleccion_agrupada(self, _print, _ask):
        self.assertEqual(seleccionar('test', {'a': 'A', 'b': 'B', 'c': 'C'}), {'a', 'c'})

    @patch('sistemas_razonamiento.seleccionar', side_effect=[{'respiratorios'}, {'tos_seca'}, set()])
    @patch('sistemas_razonamiento.Confirm.ask', return_value=False)
    @patch('sistemas_razonamiento.console.print')
    def test_preguntas_condicionales_omiten_grupos(self, _print, preguntar, seleccionar_mock):
        self.assertEqual(consultar_sintomas(), frozenset({'tos_seca'}))
        self.assertEqual(seleccionar_mock.call_count, 3)
        self.assertEqual(preguntar.call_count, 1)

    @patch('sistemas_razonamiento.seleccionar', side_effect=[set(), set()])
    @patch('sistemas_razonamiento.Confirm.ask')
    @patch('sistemas_razonamiento.console.print')
    def test_alarmas_siempre_se_preguntan(self, _print, preguntar, seleccionar_mock):
        self.assertEqual(consultar_sintomas(), frozenset())
        self.assertEqual(seleccionar_mock.call_count, 2)
        preguntar.assert_not_called()

if __name__ == '__main__':
    unittest.main()
