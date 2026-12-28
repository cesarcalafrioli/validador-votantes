"""Descobre a categoria dos votantes (discentes, docentes, TAEs) pelo nome do arquivo."""
import os
import re
import unicodedata

# Configurações da aplicação
SEM_CATEGORIA = "sem-categoria" # slug para arquivos que não se encaixam em nenhuma categoria

# slug -> rótulo (a ordem aqui é a ordem de exibição)
CATEGORIAS = {
    "discentes": "Discentes",
    "docentes": "Docentes",
    "taes": "TAEs",
    SEM_CATEGORIA: "Sem categoria",
} # slug -> rótulo (a ordem aqui é a ordem de exibição)

# 1) Palavra inteira (ou começo dela) no nome: votantes_disc_2026.csv, alunos.xlsx
_PALAVRAS = [
    ("discentes", re.compile(r"^(disc|alun|estud)")),
    ("docentes", re.compile(r"^(docent|professor|prof$|profs$|docs?\d*$)")),
    ("taes", re.compile(r"^(taes?\d*$|tecnic)")),
]
# 2) Trecho dentro do nome colado: listadiscentes.csv
_TRECHOS = [
    ("discentes", ("discent", "aluno", "estudant")),
    ("docentes", ("docent", "professor")),
    ("taes", ("tecnic",)),
]


def _normalizar(texto: str) -> str:
    """Normaliza o texto para facilitar a detecção de categoria.
    Além de converter para minúsculas, remove acentos,caracteres não alfanuméricos,espaços em branco,
    caracteres de controle,caracteres de pontuação,caracteres especiais,caracteres de formatação,
    caracteres de marcação,caracteres de separação, e caracteres de símbolo.
    """
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).lower()


def detectar_categoria(nome_arquivo: str) -> str:
    """Detecta a categoria do arquivo pelo nome do arquivo.
    Retorna o slug da categoria ou SEM_CATEGORIA se não for possível detectar.
    """
    base = _normalizar(os.path.splitext(os.path.basename(nome_arquivo))[0])
    palavras = [p for p in re.split(r"[^a-z0-9]+", base) if p]
    for slug, regex in _PALAVRAS:
        if any(regex.match(p) for p in palavras):
            return slug
    for slug, trechos in _TRECHOS:
        if any(t in base for t in trechos):
            return slug
    return SEM_CATEGORIA
