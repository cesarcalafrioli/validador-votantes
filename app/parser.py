"""Leitura dos arquivos enviados (CSV ou XLSX) com CPF, email e nome."""
import csv
import io
import os

_CABECALHOS = {
    "cpf": "cpf",
    "email": "email",
    "e-mail": "email",
    "nome": "nome",
    "name": "nome",
}

EXTENSOES = (".csv", ".xlsx")


def decodificar(conteudo: bytes) -> str:
    for codificacao in ("utf-8-sig", "latin-1"):
        try:
            return conteudo.decode(codificacao)
        except UnicodeDecodeError:
            continue
    return conteudo.decode("utf-8", errors="replace")


def _detectar_delimitador(texto: str) -> str:
    primeira = next((l for l in texto.splitlines() if l.strip()), "")
    # No Brasil, o Excel costuma salvar CSV com ponto e vírgula.
    return max(",;\t", key=primeira.count) if primeira else ","


def _texto_celula(valor) -> str:
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))  # CPF numérico no Excel: 12345678909.0 -> "12345678909"
    return str(valor)


def _extrair(linhas_de_celulas) -> list:
    """Converte linhas de células em dicts {linha, cpf, email, nome}.

    Se a primeira linha tiver cabeçalho (cpf/email/nome), as colunas são
    mapeadas por nome; senão, assume a ordem CPF, email, nome.
    O cabeçalho é procurado na primeira linha não vazia.
    `linha` é o número da linha no arquivo original (1 = primeira).
    """
    ordem = {"cpf": 0, "email": 1, "nome": 2}
    resultado = []
    primeira = True
    for numero, bruto in enumerate(linhas_de_celulas, start=1):
        celulas = [_texto_celula(c) for c in bruto]
        if not any(c.strip() for c in celulas):
            continue  # linha vazia

        if primeira:
            primeira = False
            nomes = [_CABECALHOS.get(c.strip().lower()) for c in celulas]
            if any(nomes):
                ordem = {n: i for i, n in enumerate(nomes) if n}
                continue

        def campo(chave):
            i = ordem.get(chave)
            return celulas[i] if i is not None and i < len(celulas) else ""

        resultado.append(
            {
                "linha": numero,
                "cpf": campo("cpf"),
                "email": campo("email"),
                "nome": campo("nome"),
            }
        )
    return resultado


def ler_csv(conteudo: bytes) -> list:
    texto = decodificar(conteudo)
    leitor = csv.reader(io.StringIO(texto), delimiter=_detectar_delimitador(texto))
    return _extrair(leitor)


def ler_xlsx(conteudo: bytes) -> list:
    """Lê a primeira planilha do arquivo."""
    from openpyxl import load_workbook

    try:
        pasta = load_workbook(io.BytesIO(conteudo), read_only=True, data_only=True)
    except Exception as erro:
        raise ValueError("arquivo XLSX inválido ou corrompido") from erro
    try:
        return _extrair(pasta.worksheets[0].iter_rows(values_only=True))
    finally:
        pasta.close()


def ler_arquivo(nome_arquivo: str, conteudo: bytes) -> list:
    extensao = os.path.splitext(nome_arquivo)[1].lower()
    if extensao == ".csv":
        return ler_csv(conteudo)
    if extensao == ".xlsx":
        return ler_xlsx(conteudo)
    raise ValueError("formato não suportado (use .csv ou .xlsx)")
