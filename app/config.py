"""Configurações da aplicação.

Coisas a configurar em produção:
- SECRET_KEY: chave secreta para sessões
- MAX_CONTENT_LENGTH: tamanho máximo de upload (bytes)
- TESTING: True para testes, False para produção
"""
import os


class Config:
    """Configurações padrão da aplicação.
    Em produção, use variáveis de ambiente para sobrescrever.
    """
    # Chave secreta para sessões. Troque em produção!
    SECRET_KEY = os.environ.get("SECRET_KEY", "troque-isto-em-producao")
    
    # Listas de votantes são pequenas; 20 MB (vários arquivos) é mais que suficiente.
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024


class TestConfig(Config):
    """Configurações para testes."""
    TESTING = True
