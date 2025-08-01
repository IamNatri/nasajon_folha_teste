"""
Módulo core - funcionalidades principais do sistema.
"""

from .checker import FolhaChecker
from .models import FolhaData, ColaboradorData, RubricaData, AlertData

__all__ = [
    "FolhaChecker",
    "FolhaData",
    "ColaboradorData", 
    "RubricaData",
    "AlertData"
]
