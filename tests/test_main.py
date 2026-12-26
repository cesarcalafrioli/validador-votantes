import io
import json
import zipfile

from openpyxl import Workbook


def csv_arquivo(nome, texto):
    return (io.BytesIO(texto.encode("utf-8")), nome)


def xlsx_arquivo(nome, linhas):
    wb = Workbook()
    ws = wb.active
    for l in linhas:
        ws.append(l)
    memoria = io.BytesIO()
    wb.save(memoria)
    memoria.seek(0)
    return (memoria, nome)


def enviar(client, *arquivos):
    return client.post(
        "/validar",
        data={"arquivos": list(arquivos)},
        content_type="multipart/form-data",
    )


def dados_exemplo():
    return json.dumps([
        {"linha": 2, "cpf": "12345678909", "email": "b@ufpe.br", "nome": "Bia",
         "arquivo": "discentes.csv", "categoria": "discentes"},
        {"linha": 3, "cpf": "", "email": "c@gmail.com", "nome": "Caio",
         "arquivo": "discentes.csv", "categoria": "discentes"},
        {"linha": 2, "cpf": "98765432100", "email": "d@ufpe.br", "nome": "Dani",
         "arquivo": "docentes.csv", "categoria": "docentes"},
    ])


def test_index(client):
    assert client.get("/").status_code == 200


def test_sem_arquivo_redireciona(client):
    r = client.post("/validar", data={}, content_type="multipart/form-data")
    assert r.status_code == 302


def test_varios_arquivos_csv_e_xlsx(client):
    r = enviar(
        client,
        csv_arquivo("votantes_discentes.csv", "cpf;email;nome\n;a@ufpe.br;Ana\n12345678909;b@ufpe.br;Bia\n"),
        csv_arquivo("docentes.csv", "12345678909,c@gmail.com,Carla\n"),
        xlsx_arquivo("taes.xlsx", [["cpf", "email", "nome"], [55566677788, "r@ufpe.br", "Rita"], [None, None, "Paulo"]]),
    )
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "Discentes" in html and "Docentes" in html and "TAEs" in html
    assert "CPF ausente" in html
    assert "Email não é da UFPE" in html
    assert "Email ausente" in html
    assert "3 com problemas" in html  # Ana, Carla e Paulo


def test_cpf_numerico_do_excel(client):
    r = enviar(client, xlsx_arquivo("taes.xlsx", [["cpf", "email", "nome"], [12345678909, "r@ufpe.br", "Rita"], [1234567890, "s@ufpe.br", "Sara"]]))
    html = r.get_data(as_text=True)
    assert "1 válidos" in html and "1 com problemas" in html
    assert "CPF com menos de 11 caracteres" in html


def test_arquivo_sem_categoria_avisa(client):
    r = enviar(client, csv_arquivo("lista.csv", "12345678909,b@ufpe.br,Bia\n"))
    assert "Não identifiquei a categoria" in r.get_data(as_text=True)


def test_formato_nao_suportado(client):
    r = enviar(client, csv_arquivo("lista.txt", "x"))
    assert r.status_code == 302


def test_baixar_validos_de_uma_categoria(client):
    r = client.post("/baixar/validos", data={"dados": dados_exemplo(), "categoria": "discentes"})
    corpo = r.get_data(as_text=True)
    assert "Bia" in corpo and "Caio" not in corpo and "Dani" not in corpo
    assert "votantes_validos_discentes.csv" in r.headers["Content-Disposition"]


def test_baixar_validos_todas_gera_zip_por_categoria(client):
    r = client.post("/baixar/validos", data={"dados": dados_exemplo(), "categoria": "todas"})
    assert r.mimetype == "application/zip"
    pacote = zipfile.ZipFile(io.BytesIO(r.data))
    assert sorted(pacote.namelist()) == ["votantes_validos_discentes.csv", "votantes_validos_docentes.csv"]
    assert "Dani" in pacote.read("votantes_validos_docentes.csv").decode("utf-8-sig")


def test_baixar_completo_inclui_invalidos(client):
    r = client.post("/baixar/todos", data={"dados": dados_exemplo(), "categoria": "discentes"})
    corpo = r.get_data(as_text=True)
    assert "Bia" in corpo and "Caio" in corpo
    assert "votantes_completo_discentes.csv" in r.headers["Content-Disposition"]


def test_baixar_erros_todas_um_csv_com_categoria(client):
    r = client.post("/baixar/erros", data={"dados": dados_exemplo(), "categoria": "todas"})
    corpo = r.get_data(as_text=True)
    assert "Bia" not in corpo and "Dani" not in corpo and "Caio" in corpo
    assert "Discentes" in corpo and "discentes.csv" in corpo
    assert "CPF ausente; Email não é da UFPE" in corpo
    assert "votantes_com_erros.csv" in r.headers["Content-Disposition"]


def test_baixar_categoria_invalida(client):
    r = client.post("/baixar/validos", data={"dados": dados_exemplo(), "categoria": "xyz"})
    assert r.status_code == 302


def test_xlsx_com_linhas_em_branco_antes_do_cabecalho(client):
    memoria = io.BytesIO()
    wb = Workbook()
    ws = wb.active
    ws["A3"], ws["B3"], ws["C3"] = "cpf", "email", "nome"
    ws["B4"], ws["C4"] = "x@ufpe.br", "Zé"
    wb.save(memoria)
    memoria.seek(0)
    html = enviar(client, (memoria, "discentes.xlsx")).get_data(as_text=True)
    assert "1 votantes" in html and "CPF ausente" in html
    assert "<td>4</td>" in html  # linha original no Excel


def test_listas_para_o_helios_nao_tem_cabecalho(client):
    for tipo in ("validos", "todos"):
        r = client.post(f"/baixar/{tipo}", data={"dados": dados_exemplo(), "categoria": "docentes"})
        corpo = r.get_data(as_text=True).lstrip("\ufeff")
        assert corpo.splitlines()[0] == "98765432100,d@ufpe.br,Dani"
        assert "cpf" not in corpo.lower()

    r = client.post("/baixar/validos", data={"dados": dados_exemplo(), "categoria": "todas"})
    pacote = zipfile.ZipFile(io.BytesIO(r.data))
    for nome in pacote.namelist():
        assert "cpf" not in pacote.read(nome).decode("utf-8-sig").lower()


def test_relatorio_de_erros_mantem_cabecalho(client):
    r = client.post("/baixar/erros", data={"dados": dados_exemplo(), "categoria": "todas"})
    assert r.get_data(as_text=True).lstrip("\ufeff").startswith("categoria,arquivo,linha")


def test_listas_para_o_helios_sem_cabecalho_e_sem_bom(client):
    for tipo in ("validos", "todos"):
        r = client.post(f"/baixar/{tipo}", data={"dados": dados_exemplo(), "categoria": "discentes"})
        assert not r.data.startswith(b"\xef\xbb\xbf")
        assert r.data.startswith(b"12345678909,b@ufpe.br,Bia")
        assert b"cpf,email,nome" not in r.data
    r = client.post("/baixar/validos", data={"dados": dados_exemplo(), "categoria": "todas"})
    pacote = zipfile.ZipFile(io.BytesIO(r.data))
    for nome in pacote.namelist():
        assert not pacote.read(nome).lower().startswith((b"cpf", b"\xef\xbb\xbf"))


def test_lista_de_erros_mantem_cabecalho(client):
    r = client.post("/baixar/erros", data={"dados": dados_exemplo(), "categoria": "todas"})
    assert r.get_data(as_text=True).startswith(
        "\ufeffcategoria,arquivo,linha_arquivo_original,linha_lista_completa,cpf,email,nome,problemas"
    )


def test_linha_do_erro_corresponde_a_lista_completa_sem_cabecalho(client):
    """Com cabeçalho e linha em branco no arquivo, a linha do erro deve apontar
    para a posição real do votante na lista completa baixada."""
    texto = (
        "cpf,email,nome\n"
        "11111111111,a@ufpe.br,Ana\n"
        "\n"
        "22222222222,b@ufpe.br,Bia\n"
        ",c@ufpe.br,Caio\n"
    )
    html = enviar(client, csv_arquivo("discentes.csv", texto)).get_data(as_text=True)
    import re
    from html import unescape
    dados = unescape(re.search(r'name="dados" value="([^"]*)"', html).group(1))

    completa = client.post(
        "/baixar/todos", data={"dados": dados, "categoria": "discentes"}
    ).get_data(as_text=True).splitlines()
    erros = client.post(
        "/baixar/erros", data={"dados": dados, "categoria": "discentes"}
    ).get_data(as_text=True).splitlines()

    linha = erros[1].split(",")
    assert linha[2] == "5"  # linha no arquivo original (cabeçalho + linha em branco)
    assert linha[3] == "3"  # linha na lista completa, sem cabeçalho
    assert completa[int(linha[3]) - 1].endswith("Caio")


def test_erros_para_a_comissao_tem_so_a_linha_da_lista_completa(client):
    dados = json.dumps([
        {"linha": 5, "cpf": "", "email": "c@ufpe.br", "nome": "Caio",
         "arquivo": "discentes.csv", "categoria": "discentes"},
    ])
    # a posição na lista completa é recalculada pela ordem dos dados (aqui, 1)
    r = client.post("/baixar/erros-comissao", data={"dados": dados, "categoria": "todas"})
    linhas = r.get_data(as_text=True).splitlines()
    assert linhas[0] == "\ufeffcategoria,arquivo,linha,cpf,email,nome,problemas"
    assert linhas[1].startswith("Discentes,discentes.csv,1,")
    assert "linha_arquivo_original" not in r.get_data(as_text=True)
    assert "votantes_com_erros_comissao.csv" in r.headers["Content-Disposition"]

    r = client.post("/baixar/erros", data={"dados": dados, "categoria": "discentes"})
    equipe = r.get_data(as_text=True).splitlines()
    assert "linha_arquivo_original,linha_lista_completa" in equipe[0]
    assert equipe[1].startswith("Discentes,discentes.csv,5,1,")
    assert "votantes_com_erros_discentes.csv" in r.headers["Content-Disposition"]


def test_menu_de_erros_oferece_as_duas_versoes(client):
    html = enviar(client, csv_arquivo("discentes.csv", "12345678909,b@ufpe.br,Bia\n,c@ufpe.br,Caio\n")).get_data(as_text=True)
    assert '<details class="menu">' in html
    assert "Para a equipe do Helios" in html and "Para enviar à comissão" in html
    assert "/baixar/erros" in html and "/baixar/erros-comissao" in html
    assert "Baixar erros (equipe Helios" not in html  # botões soltos antigos saíram
