# Validador de lista de votantes (Helios Voting)

Aplicação web em Flask que valida listas de votantes da UFPE (**discentes, docentes e TAEs**) antes do upload no [Helios Voting](https://heliosvoting.org/). Cada linha tem **CPF, email e nome**.

> **Dados pessoais:** as listas reais têm CPF. O aplicativo não grava nada em disco nem em banco de dados, e o `.gitignore` bloqueia `*.csv`, `*.xlsx` e `*.zip` fora de `exemplos/`. Não versione listas reais.

## O que valida
- CPF ausente.
- CPF com menos de 11 caracteres (pontos e traço não contam; vale também para o zero à esquerda perdido pelo Excel).
- Email ausente.
- Email que não é da UFPE (`@ufpe.br` e subdomínios; domínios enganosos como `ufpe.br.exemplo.com` são rejeitados).

## Como usar
1. Envie um ou vários arquivos **CSV ou XLSX** de uma vez.
2. A categoria vem do **nome do arquivo**:
   - **Discentes:** `disc`, `discentes`, `alunos`, `estudantes`
   - **Docentes:** `docente(s)`, `professor(es)`, `doc`
   - **TAEs:** `tae(s)`, `técnicos`
   - Outros nomes caem em "Sem categoria" (com aviso). Arquivos da mesma categoria são juntados.
3. Colunas na ordem **CPF, email, nome**, com ou sem cabeçalho. CSV com vírgula ou ponto e vírgula; em XLSX só a primeira planilha é lida.

### Downloads
| Botão | Conteúdo | Cabeçalho |
|---|---|---|
| Baixar válidos | só votantes sem problemas | não |
| Baixar lista completa | todos, inclusive com erros | não |
| Baixar apenas votantes com erros | categoria, arquivo, linha, cpf, email, nome, problemas | sim |

Os arquivos sem cabeçalho (e sem BOM) estão prontos para upload no Helios. Para todas as categorias, válidos e lista completa saem em um `.zip` com um CSV por categoria; os erros saem em um único CSV.

## Rodar
```bash
git clone https://github.com/cesarcalafrioli/validador-votantes.git
cd validador-votantes
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py              # http://127.0.0.1:5000
```

## Testes
```bash
pytest
```
Arquivos fictícios para experimentar estão em `exemplos/`.

## Estrutura
```
app/
  __init__.py        # create_app()
  config.py
  categorias.py      # categoria pelo nome do arquivo
  parser.py          # leitura de CSV e XLSX
  validators.py      # regras de validação
  main/routes.py     # upload e downloads
  templates/ static/
tests/
exemplos/
run.py
```

## Próximos passos
- [ ] Duplicidades dentro do arquivo e entre categorias, mantendo o vínculo de maior precedência (docente, depois TAE, depois discente), conforme a minuta da resolução em consulta pública.
- [ ] Validação dos dígitos verificadores do CPF.
- [ ] Domínio de email aceito configurável por categoria.
- [ ] Relatório de auditoria (data e hora, contagens por categoria, hash dos arquivos).
- [ ] Comparação entre versões da lista.
- [ ] Desempenho para listas muito grandes e acesso protegido por login.

## Licença
A definir.
