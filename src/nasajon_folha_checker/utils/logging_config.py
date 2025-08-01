"""
Configuração de logging para o sistema.
"""

import logging
import logging.config
from pathlib import Path


def configurar_logging(nivel: str = "INFO", arquivo_log: str = None):
    """
    Configura o sistema de logging.
    
    Args:
        nivel: Nível de log (DEBUG, INFO, WARNING, ERROR)
        arquivo_log: Caminho para arquivo de log (opcional)
    """
    config = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'detailed': {
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            },
            'simple': {
                'format': '%(asctime)s - %(levelname)s - %(message)s'
            }
        },
        'handlers': {
            'console': {
                'class': 'logging.StreamHandler',
                'level': nivel,
                'formatter': 'simple',
                'stream': 'ext://sys.stdout'
            }
        },
        'loggers': {
            'nasajon_folha_checker': {
                'level': nivel,
                'handlers': ['console'],
                'propagate': False
            }
        },
        'root': {
            'level': nivel,
            'handlers': ['console']
        }
    }
    
    # Adicionar handler de arquivo se especificado
    if arquivo_log:
        # Criar diretório se não existir
        Path(arquivo_log).parent.mkdir(parents=True, exist_ok=True)
        
        config['handlers']['file'] = {
            'class': 'logging.FileHandler',
            'level': 'DEBUG',
            'formatter': 'detailed',
            'filename': arquivo_log,
            'mode': 'a',
            'encoding': 'utf-8'
        }
        
        # Adicionar handler de arquivo aos loggers
        config['loggers']['nasajon_folha_checker']['handlers'].append('file')
        config['root']['handlers'].append('file')
    
    logging.config.dictConfig(config)


def obter_logger(nome: str = None) -> logging.Logger:
    """
    Obtém logger configurado.
    
    Args:
        nome: Nome do logger (opcional)
        
    Returns:
        Logger configurado
    """
    if nome:
        return logging.getLogger(f'nasajon_folha_checker.{nome}')
    return logging.getLogger('nasajon_folha_checker')
