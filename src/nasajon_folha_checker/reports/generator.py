"""
Gerador de relatórios para os alertas detectados.
"""

import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime
import xlsxwriter
from pathlib import Path
import logging

from ..core.models import AlertData

logger = logging.getLogger(__name__)


class ReportGenerator:
    """
    Classe para geração de relatórios dos alertas detectados.
    """
    
    def __init__(self):
        """Inicializa o gerador de relatórios."""
        pass
    
    def gerar_relatorio_excel(self, alertas: List[AlertData], 
                             caminho_saida: str) -> str:
        """
        Gera relatório em Excel com os alertas detectados.
        
        Args:
            alertas: Lista de alertas a serem incluídos no relatório
            caminho_saida: Caminho para salvar o arquivo Excel
            
        Returns:
            Caminho do arquivo gerado
        """
        logger.info(f"Gerando relatório Excel: {caminho_saida}")
        
        if not alertas:
            logger.warning("Nenhum alerta para incluir no relatório")
            return self._gerar_relatorio_vazio(caminho_saida)
        
        # Converter alertas para DataFrame
        df_alertas = self._alertas_para_dataframe(alertas)
        
        # Criar arquivo Excel com formatação
        with pd.ExcelWriter(caminho_saida, engine='xlsxwriter') as writer:
            # Aba principal com todos os alertas
            df_alertas.to_excel(writer, sheet_name='Alertas', index=False)
            
            # Aba com resumo por situação
            df_resumo = self._criar_resumo_situacoes(alertas)
            df_resumo.to_excel(writer, sheet_name='Resumo por Situação', index=False)
            
            # Aba com resumo por empresa
            df_resumo_empresa = self._criar_resumo_empresa(alertas)
            df_resumo_empresa.to_excel(writer, sheet_name='Resumo por Empresa', index=False)
            
            # Aplicar formatação
            self._aplicar_formatacao_excel(writer, df_alertas, df_resumo, df_resumo_empresa)
        
        logger.info(f"Relatório Excel gerado com sucesso: {caminho_saida}")
        return caminho_saida
    
    def gerar_relatorio_csv(self, alertas: List[AlertData], 
                           caminho_saida: str) -> str:
        """
        Gera relatório em CSV com os alertas detectados.
        
        Args:
            alertas: Lista de alertas
            caminho_saida: Caminho para salvar o arquivo CSV
            
        Returns:
            Caminho do arquivo gerado
        """
        logger.info(f"Gerando relatório CSV: {caminho_saida}")
        
        if not alertas:
            # Criar CSV vazio com cabeçalhos
            df_vazio = pd.DataFrame(columns=self._obter_colunas_relatorio())
            df_vazio.to_csv(caminho_saida, index=False, encoding='utf-8')
            logger.warning("Relatório CSV vazio gerado - nenhum alerta detectado")
            return caminho_saida
        
        # Converter alertas para DataFrame
        df_alertas = self._alertas_para_dataframe(alertas)
        
        # Salvar CSV
        df_alertas.to_csv(caminho_saida, index=False, encoding='utf-8')
        
        logger.info(f"Relatório CSV gerado com sucesso: {caminho_saida}")
        return caminho_saida
    
    def gerar_relatorio_resumo(self, alertas: List[AlertData]) -> Dict[str, Any]:
        """
        Gera resumo executivo dos alertas.
        
        Args:
            alertas: Lista de alertas
            
        Returns:
            Dicionário com resumo executivo
        """
        if not alertas:
            return {
                "total_alertas": 0,
                "data_geracao": datetime.now().isoformat(),
                "situacoes": {},
                "empresas_afetadas": [],
                "severidade": {}
            }
        
        resumo = {
            "total_alertas": len(alertas),
            "data_geracao": datetime.now().isoformat(),
            "situacoes": {},
            "empresas_afetadas": list(set(alert.empresa for alert in alertas)),
            "severidade": {},
            "top_colaboradores_afetados": []
        }
        
        # Contar por situação
        for alert in alertas:
            if alert.tipo_situacao not in resumo["situacoes"]:
                resumo["situacoes"][alert.tipo_situacao] = 0
            resumo["situacoes"][alert.tipo_situacao] += 1
        
        # Contar por severidade
        for alert in alertas:
            if alert.severidade not in resumo["severidade"]:
                resumo["severidade"][alert.severidade] = 0
            resumo["severidade"][alert.severidade] += 1
        
        # Top colaboradores mais afetados
        colaboradores_count = {}
        for alert in alertas:
            if alert.colaborador_matricula not in colaboradores_count:
                colaboradores_count[alert.colaborador_matricula] = {
                    "nome": alert.colaborador_nome,
                    "matricula": alert.colaborador_matricula,
                    "count": 0
                }
            colaboradores_count[alert.colaborador_matricula]["count"] += 1
        
        resumo["top_colaboradores_afetados"] = sorted(
            colaboradores_count.values(),
            key=lambda x: x["count"],
            reverse=True
        )[:10]  # Top 10
        
        return resumo
    
    def _alertas_para_dataframe(self, alertas: List[AlertData]) -> pd.DataFrame:
        """
        Converte lista de alertas para DataFrame.
        
        Args:
            alertas: Lista de alertas
            
        Returns:
            DataFrame com dados dos alertas
        """
        dados = []
        
        for alert in alertas:
            dados.append({
                "Tipo Situação": alert.tipo_situacao,
                "Descrição": alert.descricao,
                "Colaborador": alert.colaborador_nome,
                "Matrícula": alert.colaborador_matricula,
                "Código Rubrica": alert.codigo_rubrica,
                "Valor Atual": alert.valor_atual,
                "Valor Anterior": alert.valor_anterior,
                "Variação %": alert.variacao_percentual,
                "Mês Referência": alert.mes_referencia,
                "Empresa": alert.empresa,
                "Estabelecimento": alert.estabelecimento,
                "Severidade": alert.severidade
            })
        
        return pd.DataFrame(dados)
    
    def _criar_resumo_situacoes(self, alertas: List[AlertData]) -> pd.DataFrame:
        """
        Cria resumo agrupado por tipo de situação.
        
        Args:
            alertas: Lista de alertas
            
        Returns:
            DataFrame com resumo por situação
        """
        df_alertas = self._alertas_para_dataframe(alertas)
        
        resumo = df_alertas.groupby(['Tipo Situação', 'Severidade']).agg({
            'Matrícula': 'count',
            'Valor Atual': ['mean', 'sum']
        }).round(2)
        
        resumo.columns = ['Quantidade', 'Valor Médio', 'Valor Total']
        resumo = resumo.reset_index()
        
        return resumo
    
    def _criar_resumo_empresa(self, alertas: List[AlertData]) -> pd.DataFrame:
        """
        Cria resumo agrupado por empresa.
        
        Args:
            alertas: Lista de alertas
            
        Returns:
            DataFrame com resumo por empresa
        """
        df_alertas = self._alertas_para_dataframe(alertas)
        
        resumo = df_alertas.groupby(['Empresa', 'Tipo Situação']).agg({
            'Matrícula': 'count',
            'Valor Atual': 'sum'
        }).round(2)
        
        resumo.columns = ['Quantidade Alertas', 'Valor Total Envolvido']
        resumo = resumo.reset_index()
        
        return resumo
    
    def _aplicar_formatacao_excel(self, writer, df_alertas, df_resumo, df_resumo_empresa):
        """
        Aplica formatação ao arquivo Excel.
        
        Args:
            writer: ExcelWriter do pandas
            df_alertas: DataFrame principal
            df_resumo: DataFrame de resumo por situação
            df_resumo_empresa: DataFrame de resumo por empresa
        """
        workbook = writer.book
        
        # Formatos
        header_format = workbook.add_format({
            'bold': True,
            'text_wrap': True,
            'valign': 'top',
            'fg_color': '#D7E4BC',
            'border': 1
        })
        
        money_format = workbook.add_format({'num_format': 'R$ #,##0.00'})
        percent_format = workbook.add_format({'num_format': '0.00%'})
        
        # Formatação da aba Alertas
        worksheet_alertas = writer.sheets['Alertas']
        worksheet_alertas.set_row(0, None, header_format)
        worksheet_alertas.set_column('F:G', 15, money_format)  # Colunas de valor
        worksheet_alertas.set_column('H:H', 10, percent_format)  # Coluna de variação %
        
        # Auto-ajustar largura das colunas
        for idx, col in enumerate(df_alertas.columns):
            max_len = max(len(col), df_alertas[col].astype(str).map(len).max())
            worksheet_alertas.set_column(idx, idx, min(max_len + 2, 30))
    
    def _gerar_relatorio_vazio(self, caminho_saida: str) -> str:
        """
        Gera relatório vazio quando não há alertas.
        
        Args:
            caminho_saida: Caminho para salvar o arquivo
            
        Returns:
            Caminho do arquivo gerado
        """
        df_vazio = pd.DataFrame(columns=self._obter_colunas_relatorio())
        
        if caminho_saida.endswith('.xlsx'):
            df_vazio.to_excel(caminho_saida, index=False)
        else:
            df_vazio.to_csv(caminho_saida, index=False, encoding='utf-8')
        
        return caminho_saida
    
    def _obter_colunas_relatorio(self) -> List[str]:
        """
        Retorna lista de colunas do relatório.
        
        Returns:
            Lista de nomes das colunas
        """
        return [
            "Tipo Situação", "Descrição", "Colaborador", "Matrícula",
            "Código Rubrica", "Valor Atual", "Valor Anterior", "Variação %",
            "Mês Referência", "Empresa", "Estabelecimento", "Severidade"
        ]
