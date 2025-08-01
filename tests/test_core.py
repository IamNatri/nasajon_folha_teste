"""
Testes para o módulo core.
"""

import unittest
import pandas as pd
from datetime import datetime
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from nasajon_folha_checker.core.checker import FolhaChecker
from nasajon_folha_checker.core.models import AlertData, FolhaData


class TestFolhaChecker(unittest.TestCase):
    """Testes para a classe FolhaChecker."""
    
    def setUp(self):
        """Configuração inicial dos testes."""
        self.checker = FolhaChecker()
        
        # Dados de teste
        self.dados_teste = pd.DataFrame([
            {
                'nome': 'João Silva',
                'matricula': '001',
                'cpf': '12345678901',
                'sexo': 'M',
                'cargo': 'Analista',
                'cargo_nivel': 'Pleno',
                'dataadmissao': '2020/01/01',
                'datarescisao': '',
                'datanascimento': '1990/01/01',
                'ge': 'GE001',
                'empresa': 'EMP001',
                'estabelecimento': 'EST001',
                'lotacao': 'LOT001',
                'departamento': 'DEP001',
                'tipo_rubrica': 'RENDIMENTO',
                'ordem_rubrica': 1,
                'codigo_rubrica': '001',
                'valor': 5000.0,
                'quantidade': 1.0,
                'tipo_calculo': 'FO',
                'ano_calculo': 2024,
                'mes_calculo': 8
            }
        ])
    
    def test_filtrar_folha_mensal(self):
        """Testa filtro de folha mensal."""
        # Adicionar dados não-FO
        dados_com_ferias = self.dados_teste.copy()
        dados_com_ferias.loc[len(dados_com_ferias)] = dados_com_ferias.iloc[0].copy()
        dados_com_ferias.loc[1, 'tipo_calculo'] = 'FE'
        
        resultado = self.checker.filtrar_folha_mensal(dados_com_ferias)
        
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado.iloc[0]['tipo_calculo'], 'FO')
    
    def test_criar_coluna_data(self):
        """Testa criação de coluna de data."""
        resultado = self.checker.criar_coluna_data(self.dados_teste)
        
        self.assertIn('data_calculo', resultado.columns)
        self.assertEqual(
            resultado.iloc[0]['data_calculo'],
            pd.Timestamp('2024-08-01')
        )
    
    def test_preparar_dados(self):
        """Testa preparação dos dados."""
        resultado = self.checker.preparar_dados(self.dados_teste)
        
        self.assertIn('data_calculo', resultado.columns)
        self.assertEqual(len(resultado), 1)


class TestAlertData(unittest.TestCase):
    """Testes para a classe AlertData."""
    
    def test_criacao_alerta(self):
        """Testa criação de um alerta."""
        alerta = AlertData(
            tipo_situacao="TESTE",
            descricao="Alerta de teste",
            colaborador_nome="João Silva",
            colaborador_matricula="001",
            codigo_rubrica="001",
            valor_atual=5000.0,
            valor_anterior=4500.0,
            variacao_percentual=11.1,
            mes_referencia="08/2024",
            empresa="EMP001",
            estabelecimento="EST001",
            severidade="MEDIA",
            detalhes={}
        )
        
        self.assertEqual(alerta.tipo_situacao, "TESTE")
        self.assertEqual(alerta.colaborador_nome, "João Silva")
        self.assertEqual(alerta.variacao_percentual, 11.1)


if __name__ == '__main__':
    unittest.main()
