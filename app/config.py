import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "troque-isto-em-producao")
    # Listas de votantes são pequenas; 20 MB (vários arquivos) é mais que suficiente.
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024


class TestConfig(Config):
    TESTING = True
