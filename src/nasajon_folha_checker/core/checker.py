"""
Módulo principal para verificação de folhas de pagamento.
"""

from typing import List, Dict, Any
import pandas as pd
from datetime import datetime, timedelta
import logging

from .models import FolhaData, AlertData
from ..validators.situations import SituationValidator
from ..data.loader import DataLoader

logger = logging.getLogger(__name__)


class FolhaChecker:
    """
    Classe principal para verificação de folhas de pagamento.
    
    Responsável por carregar dados, aplicar validações e gerar alertas
    para situações incomuns ou erros operacionais.
    """
    
    def __init__(self, data_loader: DataLoader = None):
        """
        Inicializa o verificador de folha.
        
        Args:
            data_loader: Instância do carregador de dados
        """
        self.data_loader = data_loader or DataLoader()
        self.validator = SituationValidator()
        self.alerts: List[AlertData] = []
    
    def carregar_dados(self, fonte: str, **kwargs) -> pd.DataFrame:
        """
        Carrega dados da folha de uma fonte específica.
        
        Args:
            fonte: Tipo da fonte ('csv', 'excel', 'database')
            **kwargs: Parâmetros específicos para cada fonte
            
        Returns:
            DataFrame com os dados carregados
        """
        return self.data_loader.carregar(fonte, **kwargs)
    
    def filtrar_folha_mensal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Filtra apenas dados de folha mensal (tipo_calculo == 'FO').
        
        Args:
            df: DataFrame com todos os dados
            
        Returns:
            DataFrame filtrado
        """
        return df[df['tipo_calculo'] == 'FO'].copy()
    
    def criar_coluna_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cria coluna de data a partir de ano_calculo e mes_calculo.
        
        Args:
            df: DataFrame com colunas ano_calculo e mes_calculo
            
        Returns:
            DataFrame com coluna 'data_calculo' adicionada
        """
        df = df.copy()
        df['data_calculo'] = pd.to_datetime(
            df[['ano_calculo', 'mes_calculo']].rename(
                columns={'ano_calculo': 'year', 'mes_calculo': 'month'}
            ).assign(day=1)
        )
        return df
    
    def verificar_situacoes(self, df: pd.DataFrame) -> List[AlertData]:
        """
        Verifica todas as situações/regras de negócio nos dados.
        
        Args:
            df: DataFrame com dados da folha
            
        Returns:
            Lista de alertas detectados
        """
        self.alerts = []
        
        logger.info("Iniciando verificação de situações...")
        
        # Preparar dados
        df_preparado = self.preparar_dados(df)
        
        # Situação 1: Rubrica de RENDIMENTO que não é paga há mais de 6 meses
        alertas_situacao1 = self.validator.verificar_rubrica_ausente_6_meses(df_preparado)
        self.alerts.extend(alertas_situacao1)
        
        # Situação 2: Variação brusca em rubrica de DESCONTO
        alertas_situacao2 = self.validator.verificar_variacao_brusca_desconto(df_preparado)
        self.alerts.extend(alertas_situacao2)
        
        logger.info(f"Verificação concluída. {len(self.alerts)} alertas detectados.")
        
        return self.alerts
    
    def preparar_dados(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepara os dados para análise.
        
        Args:
            df: DataFrame bruto
            
        Returns:
            DataFrame preparado
        """
        df_prep = df.copy()
        
        # Filtrar apenas folha mensal
        df_prep = self.filtrar_folha_mensal(df_prep)
        
        # Criar coluna de data
        df_prep = self.criar_coluna_data(df_prep)
        
        # Ordenar por colaborador, rubrica e data
        df_prep = df_prep.sort_values([
            'matricula', 'codigo_rubrica', 'data_calculo'
        ])
        
        return df_prep
    
    def executar_verificacao_completa(self, fonte: str, **kwargs) -> List[AlertData]:
        """
        Executa o processo completo de verificação.
        
        Args:
            fonte: Fonte dos dados
            **kwargs: Parâmetros para carregamento
            
        Returns:
            Lista de alertas detectados
        """
        logger.info("Iniciando verificação completa da folha...")
        
        # Carregar dados
        df = self.carregar_dados(fonte, **kwargs)
        logger.info(f"Dados carregados: {len(df)} registros")
        
        # Verificar situações
        alertas = self.verificar_situacoes(df)
        
        logger.info("Verificação completa finalizada.")
        
        return alertas
    
    def obter_resumo_alertas(self) -> Dict[str, Any]:
        """
        Retorna resumo dos alertas detectados.
        
        Returns:
            Dicionário com resumo
        """
        if not self.alerts:
            return {"total": 0, "por_tipo": {}, "por_severidade": {}}
        
        resumo = {
            "total": len(self.alerts),
            "por_tipo": {},
            "por_severidade": {}
        }
        
        for alert in self.alerts:
            # Por tipo
            if alert.tipo_situacao not in resumo["por_tipo"]:
                resumo["por_tipo"][alert.tipo_situacao] = 0
            resumo["por_tipo"][alert.tipo_situacao] += 1
            
            # Por severidade
            if alert.severidade not in resumo["por_severidade"]:
                resumo["por_severidade"][alert.severidade] = 0
            resumo["por_severidade"][alert.severidade] += 1
        
        return resumo
