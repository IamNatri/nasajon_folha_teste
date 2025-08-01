"""
Testes para o módulo de validadores.
"""

import unittest
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from nasajon_folha_checker.validators.situations import SituationValidator


class TestSituationValidator(unittest.TestCase):
    """Testes para a classe SituationValidator."""
    
    def setUp(self):
        """Configuração inicial dos testes."""
        self.validator = SituationValidator()
    
    def test_determinar_severidade_variacao(self):
        """Testa determinação de severidade."""
        # Teste variações diferentes
        self.assertEqual(self.validator._determinar_severidade_variacao(5.0), "BAIXA")
        self.assertEqual(self.validator._determinar_severidade_variacao(15.0), "MEDIA")
        self.assertEqual(self.validator._determinar_severidade_variacao(25.0), "ALTA")
        self.assertEqual(self.validator._determinar_severidade_variacao(-25.0), "ALTA")


if __name__ == '__main__':
    unittest.main()
