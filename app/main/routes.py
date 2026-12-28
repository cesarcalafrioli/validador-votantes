import csv
import io
import json
import zipfile

from flask import Response, flash, redirect, render_template, request, url_for

from ..categorias import CATEGORIAS, SEM_CATEGORIA, detectar_categoria
from ..parser import ler_arquivo
from ..validators import validar_lista
from . import bp

# Tipos de download disponíveis (para validação de votantes).
TIPOS = ("validos", "todos", "erros", "erros-comissao")


@bp.get("/")
def index():
    """Exibe a tela inicial do validador de votantes."""
    return render_template("index.html")


def _resumo_categorias(votantes, lidos):
    """Retorna uma lista de dicts com resumo por categoria, para exibir na tela de resultado.
    `lidos`: lista de tuplas (nome_arquivo, slug_categoria, qtd_linhas)
    """
    resumo = []
    for slug, rotulo in CATEGORIAS.items():
        arquivos = [f"{nome} ({qtd})" for nome, cat, qtd in lidos if cat == slug]
        if not arquivos:
            continue
        da_categoria = [v for v in votantes if v.categoria == slug]
        erros = sum(1 for v in da_categoria if not v.valido)
        resumo.append(
            {
                "slug": slug,
                "rotulo": rotulo,
                "arquivos": arquivos,
                "total": len(da_categoria),
                "erros": erros,
                "validos": len(da_categoria) - erros,
            }
        )
    return resumo


@bp.post("/validar")
def validar():
    """Valida os arquivos enviados pelo usuário e exibe o resultado na tela.
    Se houver problemas de validação, permite baixar os votantes com erros ou
    apenas os votantes válidos, separados por categoria.
    """
    arquivos = [a for a in request.files.getlist("arquivos") if a and a.filename]
    if not arquivos:
        flash("Selecione ao menos um arquivo CSV ou XLSX para validar.")
        return redirect(url_for("main.index"))

    linhas, lidos = [], []
    for arquivo in arquivos:
        categoria = detectar_categoria(arquivo.filename)
        try:
            do_arquivo = ler_arquivo(arquivo.filename, arquivo.read())
        except ValueError as erro:
            flash(f"{arquivo.filename}: {erro}.")
            continue
        for l in do_arquivo:
            l["arquivo"] = arquivo.filename
            l["categoria"] = categoria
        linhas.extend(do_arquivo)
        lidos.append((arquivo.filename, categoria, len(do_arquivo)))

    if not linhas:
        flash("Nenhuma linha de votante encontrada nos arquivos enviados.")
        return redirect(url_for("main.index"))

    votantes = validar_lista(linhas)
    invalidos = [v for v in votantes if not v.valido]
    categorias = _resumo_categorias(votantes, lidos)
    return render_template(
        "resultado.html",
        total=len(votantes),
        invalidos=invalidos,
        qtd_validos=len(votantes) - len(invalidos),
        categorias=categorias,
        rotulos=CATEGORIAS,
        sem_categoria=[n for n, c, _ in lidos if c == SEM_CATEGORIA],
        # Reenviado nos botões de download; nada fica salvo no servidor.
        dados=json.dumps(linhas),
    )


def _csv_bytes(linhas, cabecalho=None) -> bytes:
    """Sem `cabecalho`, gera o CSV puro para upload no Helios (sem BOM).
    Com `cabecalho`, gera o CSV para download, com BOM para abrir no Excel.
    """
    saida = io.StringIO()
    escritor = csv.writer(saida)
    if cabecalho:
        escritor.writerow(cabecalho)
    escritor.writerows(linhas)
    texto = saida.getvalue()
    if cabecalho:
        # Relatório para pessoas: utf-8-sig faz o Excel abrir os acentos corretamente.
        return texto.encode("utf-8-sig")
    # Upload no Helios: sem cabeçalho e sem BOM, que se juntaria ao primeiro CPF.
    return texto.encode("utf-8")


def _anexo(conteudo: bytes, mimetype: str, nome: str) -> Response:
    """Retorna uma resposta HTTP para download de arquivo.
    `conteudo`: bytes do arquivo a baixar
    `mimetype`: tipo MIME do arquivo (ex.: "text/csv", "application/zip")
    `nome`: nome do arquivo a baixar (ex.: "votantes_validos.csv")
    """
    return Response(
        conteudo,
        mimetype=mimetype,
        headers={"Content-Disposition": f"attachment; filename={nome}"},
    )


@bp.post("/baixar/<tipo>")
def baixar(tipo):
    """Baixa os votantes validados, de acordo com o tipo solicitado:
    - validos: apenas os votantes válidos, separados por categoria
    - todos: todos os votantes, separados por categoria
    - erros: apenas os votantes com problemas de validação, com referência à linha do arquivo original
    - erros-comissao: apenas os votantes com problemas de validação, com referência à linha da lista completa (sem cabeçalho)
    """
    categoria = request.form.get("categoria", "todas")
    if tipo not in TIPOS or (categoria != "todas" and categoria not in CATEGORIAS):
        return redirect(url_for("main.index"))

    try:
        linhas = json.loads(request.form.get("dados", "[]"))
        votantes = validar_lista(linhas)  # revalida no servidor
    except (ValueError, KeyError, TypeError):
        flash("Não foi possível processar os dados. Envie os arquivos novamente.")
        return redirect(url_for("main.index"))

    if categoria != "todas":
        votantes = [v for v in votantes if v.categoria == categoria]
    sufixo = "" if categoria == "todas" else f"_{categoria}"

    if tipo in ("erros", "erros-comissao"):
        para_comissao = tipo == "erros-comissao"
        if para_comissao:
            # Versão que a equipe do Helios envia à comissão: só a linha da lista
            # completa (sem cabeçalho), que é a que a comissão enxerga.
            cabecalho = ["categoria", "arquivo", "linha", "cpf", "email", "nome", "problemas"]
        else:
            # Versão da equipe do Helios: as duas referências de linha.
            cabecalho = ["categoria", "arquivo", "linha_arquivo_original",
                         "linha_lista_completa", "cpf", "email", "nome", "problemas"]

        def linha_de_erro(v):
            numeros = [v.posicao] if para_comissao else [v.linha, v.posicao]
            return [CATEGORIAS[v.categoria], v.arquivo, *numeros, v.cpf, v.email,
                    v.nome, "; ".join(v.problemas)]

        conteudo = _csv_bytes(
            [linha_de_erro(v) for v in votantes if not v.valido], cabecalho
        )
        nome = "votantes_com_erros_comissao" if para_comissao else "votantes_com_erros"
        return _anexo(conteudo, "text/csv", f"{nome}{sufixo}.csv")

    prefixo = "votantes_validos" if tipo == "validos" else "votantes_completo"
    incluir = (lambda v: v.valido) if tipo == "validos" else (lambda v: True)
    # Listas para o Helios: sem cabeçalho (cpf, email, nome), só os votantes.
    def linhas_de(grupo):
        """Retorna uma lista de listas (linhas) para o CSV, de acordo com o tipo solicitado.
        `grupo`: lista de votantes (Votante)"""
        return [[v.cpf, v.email, v.nome] for v in grupo if incluir(v)]

    if categoria != "todas":
        conteudo = _csv_bytes(linhas_de(votantes))
        return _anexo(conteudo, "text/csv", f"{prefixo}{sufixo}.csv")

    # Todas as categorias: um CSV por categoria dentro de um .zip
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w", zipfile.ZIP_DEFLATED) as pacote:
        for slug in CATEGORIAS:
            linhas_cat = linhas_de([v for v in votantes if v.categoria == slug])
            if linhas_cat:
                pacote.writestr(f"{prefixo}_{slug}.csv", _csv_bytes(linhas_cat))
        vazio = not pacote.namelist()
    if vazio:
        flash("Nenhum votante para baixar nessa opção.")
        return redirect(url_for("main.index"))
    return _anexo(memoria.getvalue(), "application/zip", f"{prefixo}_por_categoria.zip")
