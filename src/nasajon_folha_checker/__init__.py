"""
Sistema de Verificação de Folha Salarial da Nasajon

Este módulo implementa um sistema para verificar a consistência 
e identificar anomalias em folhas de pagamento processadas.
"""

__version__ = "0.1.0"
__author__ = "Nasajon Sistemas"

from .core.checker import FolhaChecker
from .core.models import FolhaData
from .validators.situations import SituationValidator
from .reports.generator import ReportGenerator

__all__ = [
    "FolhaChecker",
    "FolhaData", 
    "SituationValidator",
    "ReportGenerator"
]
