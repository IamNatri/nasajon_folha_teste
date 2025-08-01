"""
Constantes e configurações do sistema.
"""

# Tipos de rubrica
TIPO_RUBRICA_BASE = "BASE"
TIPO_RUBRICA_RENDIMENTO = "RENDIMENTO"
TIPO_RUBRICA_DESCONTO = "DESCONTO"

# Tipos de cálculo
TIPO_CALCULO_FOLHA = "FO"
TIPO_CALCULO_FERIAS = "FE"
TIPO_CALCULO_DECIMO_TERCEIRO = "F13"

# Configurações de detecção
MESES_AUSENCIA_LIMITE = 6  # Situação 1: meses de ausência para considerar alerta
VARIACAO_PERCENTUAL_LIMITE = 5.0  # Situação 2: variação percentual mínima

# Níveis de severidade
SEVERIDADE_ALTA = "ALTA"
SEVERIDADE_MEDIA = "MEDIA"
SEVERIDADE_BAIXA = "BAIXA"

# Limites para severidade baseada em variação percentual
LIMITE_SEVERIDADE_ALTA = 20.0
LIMITE_SEVERIDADE_MEDIA = 10.0

# Colunas obrigatórias no dataset
COLUNAS_OBRIGATORIAS = [
    'nome',
    'matricula',
    'cpf',
    'sexo',
    'cargo',
    'cargo_nivel',
    'dataadmissao',
    'datanascimento',
    'ge',
    'empresa',
    'estabelecimento',
    'lotacao',
    'departamento',
    'tipo_rubrica',
    'ordem_rubrica',
    'codigo_rubrica',
    'valor',
    'quantidade',
    'tipo_calculo',
    'ano_calculo',
    'mes_calculo'
]

# Códigos de situação
SITUACAO_RUBRICA_AUSENTE_6_MESES = "RUBRICA_AUSENTE_6_MESES"
SITUACAO_VARIACAO_BRUSCA_DESCONTO = "VARIACAO_BRUSCA_DESCONTO"

# Configurações de relatório
RELATORIO_MAX_LINHAS = 100000  # Máximo de linhas por aba no Excel
RELATORIO_ENCODING = 'utf-8'

# Configurações de banco de dados
DB_TIMEOUT_SEGUNDOS = 30
DB_POOL_SIZE = 5
