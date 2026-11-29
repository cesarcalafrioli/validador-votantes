import pytest

from app.categorias import detectar_categoria


@pytest.mark.parametrize("nome,esperada", [
    ("votantes_discentes.csv", "discentes"),
    ("DISC_2026.xlsx", "discentes"),
    ("alunos-graduação.csv", "discentes"),
    ("listadiscentes.csv", "discentes"),
    ("docentes.csv", "docentes"),
    ("professores_2026.xlsx", "docentes"),
    ("doc_votantes.csv", "docentes"),
    ("taes.csv", "taes"),
    ("votantes_TAE.xlsx", "taes"),
    ("técnicos administrativos.csv", "taes"),
    ("documento.csv", "sem-categoria"),
    ("lista.csv", "sem-categoria"),
])
def test_detectar_categoria(nome, esperada):
    assert detectar_categoria(nome) == esperada
