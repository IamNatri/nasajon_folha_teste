"""
Carregador de dados para diferentes fontes.
"""

import pandas as pd
from typing import Union, Dict, Any
from sqlalchemy import create_engine
import logging

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Classe responsável por carregar dados de diferentes fontes.
    """
    
    def __init__(self):
        """Inicializa o carregador de dados."""
        self.engine = None
    
    def carregar(self, fonte: str, **kwargs) -> pd.DataFrame:
        """
        Carrega dados de uma fonte específica.
        
        Args:
            fonte: Tipo da fonte ('csv', 'excel', 'database')
            **kwargs: Parâmetros específicos para cada fonte
            
        Returns:
            DataFrame com os dados carregados
        """
        if fonte == 'csv':
            return self._carregar_csv(**kwargs)
        elif fonte == 'excel':
            return self._carregar_excel(**kwargs)
        elif fonte == 'database':
            return self._carregar_database(**kwargs)
        else:
            raise ValueError(f"Fonte não suportada: {fonte}")
    
    def _carregar_csv(self, caminho: str, **kwargs) -> pd.DataFrame:
        """
        Carrega dados de arquivo CSV.
        
        Args:
            caminho: Caminho para o arquivo CSV
            **kwargs: Parâmetros para pd.read_csv
            
        Returns:
            DataFrame com os dados
        """
        logger.info(f"Carregando dados do CSV: {caminho}")
        
        # Parâmetros padrão
        params = {
            'encoding': 'utf-8',
            'sep': ',',
            'low_memory': False
        }
        params.update(kwargs)
        
        df = pd.read_csv(caminho, **params)
        
        # Validar colunas obrigatórias
        self._validar_colunas(df)
        
        return df
    
    def _carregar_excel(self, caminho: str, **kwargs) -> pd.DataFrame:
        """
        Carrega dados de arquivo Excel.
        
        Args:
            caminho: Caminho para o arquivo Excel
            **kwargs: Parâmetros para pd.read_excel
            
        Returns:
            DataFrame com os dados
        """
        logger.info(f"Carregando dados do Excel: {caminho}")
        
        df = pd.read_excel(caminho, **kwargs)
        
        # Validar colunas obrigatórias
        self._validar_colunas(df)
        
        return df
    
    def _carregar_database(self, connection_string: str, query: str = None, 
                          table: str = None, **kwargs) -> pd.DataFrame:
        """
        Carrega dados de banco de dados.
        
        Args:
            connection_string: String de conexão com o banco
            query: Query SQL customizada
            table: Nome da tabela (se não usar query)
            **kwargs: Parâmetros adicionais
            
        Returns:
            DataFrame com os dados
        """
        logger.info("Carregando dados do banco de dados")
        
        self.engine = create_engine(connection_string)
        
        if query:
            df = pd.read_sql(query, self.engine, **kwargs)
        elif table:
            df = pd.read_sql_table(table, self.engine, **kwargs)
        else:
            raise ValueError("Deve fornecer 'query' ou 'table'")
        
        # Validar colunas obrigatórias
        self._validar_colunas(df)
        
        return df
    
    def _validar_colunas(self, df: pd.DataFrame) -> None:
        """
        Valida se o DataFrame possui as colunas obrigatórias.
        
        Args:
            df: DataFrame a ser validado
            
        Raises:
            ValueError: Se alguma coluna obrigatória estiver ausente
        """
        colunas_obrigatorias = [
            'nome', 'matricula', 'cpf', 'sexo', 'cargo', 'cargo_nivel',
            'dataadmissao', 'datanascimento', 'ge', 'empresa', 'estabelecimento',
            'lotacao', 'departamento', 'tipo_rubrica', 'ordem_rubrica',
            'codigo_rubrica', 'valor', 'quantidade', 'tipo_calculo',
            'ano_calculo', 'mes_calculo'
        ]
        
        colunas_faltantes = [col for col in colunas_obrigatorias if col not in df.columns]
        
        if colunas_faltantes:
            raise ValueError(f"Colunas obrigatórias ausentes: {colunas_faltantes}")
        
        logger.info(f"Validação de colunas concluída. {len(df)} registros carregados.")
    
    def carregar_historico(self, fonte: str, meses: int = 12, **kwargs) -> pd.DataFrame:
        """
        Carrega histórico de dados dos últimos N meses.
        
        Args:
            fonte: Fonte dos dados
            meses: Número de meses de histórico
            **kwargs: Parâmetros específicos
            
        Returns:
            DataFrame com histórico
        """
        df = self.carregar(fonte, **kwargs)
        
        # Filtrar últimos N meses
        df['data_calculo'] = pd.to_datetime(
            df[['ano_calculo', 'mes_calculo']].assign(day=1)
        )
        
        data_limite = pd.Timestamp.now() - pd.DateOffset(months=meses)
        df_filtrado = df[df['data_calculo'] >= data_limite]
        
        logger.info(f"Histórico carregado: {len(df_filtrado)} registros dos últimos {meses} meses")
        
        return df_filtrado
