# Sistema de Verificação de Folha Salarial - Nasajon

Sistema automatizado para verificação de consistência e detecção de anomalias em folhas de pagamento processadas.

## Características

- Detecção de rubricas de RENDIMENTO ausentes por 6+ meses que voltaram a aparecer
- Identificação de variações bruscas (≥5%) em rubricas de DESCONTO 
- Suporte a múltiplas fontes de dados (CSV, Excel, Banco de dados)
- Relatórios em Excel e CSV com formatação profissional
- Sistema de alertas com níveis de severidade
- Arquitetura modular e extensível

## Estrutura do Projeto

```
nasajon_folha/
├── src/
│   └── nasajon_folha_checker/
│       ├── core/           # Funcionalidades principais
│       ├── data/           # Carregamento de dados
│       ├── validators/     # Validação de regras
│       └── reports/        # Geração de relatórios
├── scripts/               # Scripts executáveis
├── tests/                 # Testes automatizados
├── data/                  # Dados de exemplo
└── docs/                  # Documentação
```

## Instalação

### Pré-requisitos

- Python 3.8+
- Poetry (para gerenciamento de dependências)

### Instalação via Poetry

```bash
# Clonar o repositório
git clone <url-repositorio>
cd nasajon_folha

# Instalar dependências
poetry install

# Ativar ambiente virtual
poetry shell
```
## Uso Rápido

### 1. Exemplo básico

```python
from nasajon_folha_checker import FolhaChecker, ReportGenerator

# Inicializar verificador
checker = FolhaChecker()

# Executar verificação em arquivo CSV
alertas = checker.executar_verificacao_completa('csv', caminho='dados_folha.csv')

# Gerar relatório
generator = ReportGenerator()
generator.gerar_relatorio_excel(alertas, 'relatorio_alertas.xlsx')

print(f"Detectados {len(alertas)} alertas")
```

### 2. Script de linha de comando

```bash
# Verificar arquivo CSV
python scripts/verificar_folha.py --fonte csv --arquivo dados.csv --saida relatorio.xlsx

# Verificar banco de dados
python scripts/verificar_folha.py --fonte database --conexao "postgresql://user:pass@host/db" --tabela folha_pagamento
```

### 3. Executar exemplo completo

```bash
python scripts/exemplo_uso.py
```

## Situações Detectadas

### Situação 1: Rubrica de RENDIMENTO ausente por 6+ meses

Detecta quando uma rubrica de rendimento que não era paga há mais de 6 meses volta a aparecer no mês atual.

**Exemplo**: Comissão de vendas que estava zerada por 8 meses e voltou a ser paga.

### Situação 2: Variação brusca em rubrica de DESCONTO

Identifica quando uma rubrica de desconto apresenta variação ≥ 5% em relação ao mês anterior.

**Exemplo**: INSS que aumentou 15% sem justificativa aparente.

## Fontes de Dados Suportadas

### CSV/Excel
```python
checker.executar_verificacao_completa('csv', caminho='arquivo.csv')
checker.executar_verificacao_completa('excel', caminho='arquivo.xlsx')
```

### Banco de Dados
```python
checker.executar_verificacao_completa(
    'database',
    connection_string='postgresql://user:pass@host/db',
    query='SELECT * FROM folha WHERE ano_calculo >= 2024'
)
```

## Formato dos Dados

O sistema espera as seguintes colunas obrigatórias:

| Campo | Tipo | Descrição |
|-------|------|-----------|
| nome | str | Nome do colaborador |
| matricula | str | Matrícula/código do colaborador |
| cpf | str | CPF do colaborador |
| tipo_rubrica | str | BASE, RENDIMENTO ou DESCONTO |
| codigo_rubrica | str | Código da rubrica |
| valor | float | Valor da rubrica |
| tipo_calculo | str | FO (folha), FE (férias), F13 (13º) |
| ano_calculo | int | Ano do cálculo |
| mes_calculo | int | Mês do cálculo |
| empresa | str | Código da empresa |
| estabelecimento | str | Código do estabelecimento |

## Relatórios Gerados

### Excel (Recomendado)
- **Aba "Alertas"**: Lista completa de todos os alertas
- **Aba "Resumo por Situação"**: Agrupamento por tipo de situação
- **Aba "Resumo por Empresa"**: Agrupamento por empresa
- Formatação profissional com filtros automáticos

### CSV
- Arquivo simples com todos os alertas
- Compatível com importação em outros sistemas

## Desenvolvimento

### Executar testes

```bash
poetry run python -m pytest tests/
```

### Adicionar nova situação de validação

1. Editar `src/nasajon_folha_checker/validators/situations.py`
2. Implementar método de validação
3. Adicionar chamada em `checker.py`
4. Criar testes correspondentes

### Estrutura de um AlertData

```python
AlertData(
    tipo_situacao="NOVA_SITUACAO",
    descricao="Descrição do problema detectado", 
    colaborador_nome="Nome Colaborador",
    colaborador_matricula="123",
    codigo_rubrica="001",
    valor_atual=1000.0,
    valor_anterior=800.0,
    variacao_percentual=25.0,
    mes_referencia="08/2024",
    empresa="EMP001",
    estabelecimento="EST001", 
    severidade="ALTA",  # ALTA, MEDIA, BAIXA
    detalhes={"info_adicional": "valor"}
)
```

## Agendamento Automático

Para execução mensal automática, adicionar ao crontab:

```bash
#  todo dia 1 às 08:00
0 8 1 * * cd /caminho/projeto && poetry run python scripts/verificar_folha.py --fonte database --conexao "..." --saida /relatorios/folha_$(date +\%Y\%m).xlsx
```

## Logging

O sistema gera logs automáticos em:
- Console (nível INFO por padrão)
- Arquivo `folha_checker.log`

Configurar nível de log:
```bash
python scripts/verificar_folha.py --log-level DEBUG ...
```