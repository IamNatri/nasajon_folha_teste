"""
Validadores para situações específicas na folha de pagamento.
"""

import pandas as pd
from typing import List, Dict, Any
from datetime import datetime, timedelta
import numpy as np
import logging

from ..core.models import AlertData

logger = logging.getLogger(__name__)


class SituationValidator:
    """
    Classe para validar situações específicas na folha de pagamento.
    """
    
    def __init__(self):
        """Inicializa o validador."""
        pass
    
    def verificar_rubrica_ausente_6_meses(self, df: pd.DataFrame) -> List[AlertData]:
        """
        Situação 1: Verifica rubricas de RENDIMENTO que não são pagas há mais de 6 meses
        e voltaram a aparecer no mês atual.
        
        Args:
            df: DataFrame com dados da folha
            
        Returns:
            Lista de alertas para situação 1
        """
        alertas = []
        
        logger.info("Verificando Situação 1: Rubricas de RENDIMENTO ausentes por 6+ meses")
        
        # Filtrar apenas rubricas de RENDIMENTO
        df_rendimento = df[df['tipo_rubrica'] == 'RENDIMENTO'].copy()
        
        if df_rendimento.empty:
            return alertas
        
        # Data do mês atual (assumindo que é o último mês nos dados)
        data_atual = df['data_calculo'].max()
        data_limite = data_atual - pd.DateOffset(months=6)
        
        # Agrupar por colaborador e rubrica
        grupos = df_rendimento.groupby(['matricula', 'codigo_rubrica'])
        
        for (matricula, codigo_rubrica), grupo in grupos:
            # Ordenar por data
            grupo_ordenado = grupo.sort_values('data_calculo')
            
            # Verificar se há registro no mês atual
            tem_mes_atual = (grupo_ordenado['data_calculo'] == data_atual).any()
            
            if tem_mes_atual:
                # Verificar se há gap de 6+ meses
                datas = grupo_ordenado['data_calculo'].sort_values()
                
                # Verificar gaps entre datas consecutivas
                for i in range(1, len(datas)):
                    gap_meses = (datas.iloc[i] - datas.iloc[i-1]).days / 30.44  # aprox. dias por mês
                    
                    if gap_meses >= 6:
                        # Encontrou gap de 6+ meses e retornou no mês atual
                        registro_atual = grupo_ordenado[grupo_ordenado['data_calculo'] == data_atual].iloc[0]
                        
                        alerta = AlertData(
                            tipo_situacao="RUBRICA_AUSENTE_6_MESES",
                            descricao=f"Rubrica {codigo_rubrica} de RENDIMENTO voltou a ser paga após {gap_meses:.1f} meses de ausência",
                            colaborador_nome=registro_atual['nome'],
                            colaborador_matricula=matricula,
                            codigo_rubrica=codigo_rubrica,
                            valor_atual=registro_atual['valor'],
                            valor_anterior=None,
                            variacao_percentual=None,
                            mes_referencia=f"{data_atual.month:02d}/{data_atual.year}",
                            empresa=registro_atual['empresa'],
                            estabelecimento=registro_atual['estabelecimento'],
                            severidade="ALTA",
                            detalhes={
                                "gap_meses": gap_meses,
                                "data_ultima_ocorrencia": datas.iloc[i-1].strftime('%m/%Y'),
                                "data_retorno": data_atual.strftime('%m/%Y')
                            }
                        )
                        alertas.append(alerta)
                        break  # Só precisamos do primeiro gap encontrado
        
        logger.info(f"Situação 1: {len(alertas)} alertas detectados")
        return alertas
    
    def verificar_variacao_brusca_desconto(self, df: pd.DataFrame) -> List[AlertData]:
        """
        Situação 2: Verifica rubricas de DESCONTO com variação brusca (>= 5%).
        
        Args:
            df: DataFrame com dados da folha
            
        Returns:
            Lista de alertas para situação 2
        """
        alertas = []
        
        logger.info("Verificando Situação 2: Variação brusca em rubricas de DESCONTO")
        
        # Filtrar apenas rubricas de DESCONTO
        df_desconto = df[df['tipo_rubrica'] == 'DESCONTO'].copy()
        
        if df_desconto.empty:
            return alertas
        
        # Agrupar por colaborador e rubrica
        grupos = df_desconto.groupby(['matricula', 'codigo_rubrica'])
        
        for (matricula, codigo_rubrica), grupo in grupos:
            # Ordenar por data
            grupo_ordenado = grupo.sort_values('data_calculo')
            
            # Precisamos de pelo menos 2 registros para comparar
            if len(grupo_ordenado) < 2:
                continue
            
            # Calcular variação percentual mês a mês
            grupo_ordenado = grupo_ordenado.copy()
            grupo_ordenado['valor_anterior'] = grupo_ordenado['valor'].shift(1)
            grupo_ordenado['variacao_pct'] = (
                (grupo_ordenado['valor'] - grupo_ordenado['valor_anterior']) / 
                grupo_ordenado['valor_anterior'].abs() * 100
            )
            
            # Verificar variações >= 5%
            variacoes_bruscas = grupo_ordenado[
                grupo_ordenado['variacao_pct'].abs() >= 5
            ]
            
            for _, registro in variacoes_bruscas.iterrows():
                if pd.notna(registro['variacao_pct']):
                    alerta = AlertData(
                        tipo_situacao="VARIACAO_BRUSCA_DESCONTO",
                        descricao=f"Rubrica {codigo_rubrica} de DESCONTO com variação de {registro['variacao_pct']:.1f}%",
                        colaborador_nome=registro['nome'],
                        colaborador_matricula=matricula,
                        codigo_rubrica=codigo_rubrica,
                        valor_atual=registro['valor'],
                        valor_anterior=registro['valor_anterior'],
                        variacao_percentual=registro['variacao_pct'],
                        mes_referencia=f"{registro['data_calculo'].month:02d}/{registro['data_calculo'].year}",
                        empresa=registro['empresa'],
                        estabelecimento=registro['estabelecimento'],
                        severidade=self._determinar_severidade_variacao(registro['variacao_pct']),
                        detalhes={
                            "valor_atual": registro['valor'],
                            "valor_anterior": registro['valor_anterior'],
                            "variacao_absoluta": registro['valor'] - registro['valor_anterior'],
                            "tipo_variacao": "AUMENTO" if registro['variacao_pct'] > 0 else "DIMINUIÇÃO"
                        }
                    )
                    alertas.append(alerta)
        
        logger.info(f"Situação 2: {len(alertas)} alertas detectados")
        return alertas
    
    def _determinar_severidade_variacao(self, variacao_pct: float) -> str:
        """
        Determina a severidade com base no percentual de variação.
        
        Args:
            variacao_pct: Percentual de variação
            
        Returns:
            Nível de severidade
        """
        abs_variacao = abs(variacao_pct)
        
        if abs_variacao >= 20:
            return "ALTA"
        elif abs_variacao >= 10:
            return "MEDIA"
        else:
            return "BAIXA"
    
    def verificar_situacao_customizada(self, df: pd.DataFrame, 
                                     regra: Dict[str, Any]) -> List[AlertData]:
        """
        Permite verificar situações customizadas definidas pelo usuário.
        
        Args:
            df: DataFrame com dados da folha
            regra: Dicionário com definição da regra customizada
            
        Returns:
            Lista de alertas para a regra customizada
        """
        # Implementação futura para regras customizadas
        # Por exemplo: valores fora de faixas esperadas, padrões específicos, etc.
        logger.info("Verificação de regra customizada não implementada ainda")
        return []
