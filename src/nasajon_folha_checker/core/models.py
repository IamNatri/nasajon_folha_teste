"""
Modelos de dados para o sistema de verificação de folha.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
import pandas as pd


@dataclass
class ColaboradorData:
    """Dados básicos do colaborador."""
    nome: str
    matricula: str
    cpf: str
    sexo: str
    cargo: str
    cargo_nivel: str
    data_admissao: str
    data_rescisao: Optional[str]
    data_nascimento: str
    ge: str
    empresa: str
    estabelecimento: str
    lotacao: str
    departamento: str


@dataclass
class RubricaData:
    """Dados de uma rubrica processada."""
    tipo_rubrica: str  # BASE, RENDIMENTO, DESCONTO
    ordem_rubrica: int
    codigo_rubrica: str
    valor: float
    quantidade: float
    tipo_calculo: str  # FO, FE, F13
    ano_calculo: int
    mes_calculo: int


@dataclass
class FolhaData:
    """Dados completos de uma linha da folha."""
    colaborador: ColaboradorData
    rubrica: RubricaData
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FolhaData':
        """Cria instância a partir de dicionário."""
        colaborador = ColaboradorData(
            nome=data['nome'],
            matricula=data['matricula'],
            cpf=data['cpf'],
            sexo=data['sexo'],
            cargo=data['cargo'],
            cargo_nivel=data['cargo_nivel'],
            data_admissao=data['dataadmissao'],
            data_rescisao=data.get('datarescisao'),
            data_nascimento=data['datanascimento'],
            ge=data['ge'],
            empresa=data['empresa'],
            estabelecimento=data['estabelecimento'],
            lotacao=data['lotacao'],
            departamento=data['departamento']
        )
        
        rubrica = RubricaData(
            tipo_rubrica=data['tipo_rubrica'],
            ordem_rubrica=data['ordem_rubrica'],
            codigo_rubrica=data['codigo_rubrica'],
            valor=data['valor'],
            quantidade=data['quantidade'],
            tipo_calculo=data['tipo_calculo'],
            ano_calculo=data['ano_calculo'],
            mes_calculo=data['mes_calculo']
        )
        
        return cls(colaborador=colaborador, rubrica=rubrica)


@dataclass
class AlertData:
    """Dados de um alerta/situação detectada."""
    tipo_situacao: str
    descricao: str
    colaborador_nome: str
    colaborador_matricula: str
    codigo_rubrica: str
    valor_atual: float
    valor_anterior: Optional[float]
    variacao_percentual: Optional[float]
    mes_referencia: str
    empresa: str
    estabelecimento: str
    severidade: str  # ALTA, MEDIA, BAIXA
    detalhes: dict
