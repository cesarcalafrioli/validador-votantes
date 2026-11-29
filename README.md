# Validador de lista de votantes (Helios Voting)

Valida arquivos **CSV ou XLSX** com **CPF, email (UFPE) e nome** antes de importar no Helios.
Aceita vários arquivos de uma vez; a categoria (discentes, docentes, TAEs) vem do nome do arquivo.

Verifica: CPF ausente, CPF com menos de 11 caracteres, email ausente e email que não é da UFPE.

## Categorias pelo nome do arquivo
- **Discentes:** `disc`, `discentes`, `alunos`, `estudantes`
- **Docentes:** `docente(s)`, `professor(es)`, `doc`
- **TAEs:** `tae(s)`, `técnicos`
- Qualquer outro nome cai em "Sem categoria". Arquivos da mesma categoria são juntados.

## Downloads
As listas de votantes (válidos e completa) saem **sem cabeçalho**, prontas para upload no Helios (colunas: cpf, email, nome). O CSV de erros mantém o cabeçalho.

Por categoria: votantes válidos, lista completa (com erros) e apenas votantes com erros.
Para todas as categorias: `.zip` com um CSV por categoria (válidos ou completa) e um CSV único com todos os erros.

## Rodar
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py              # http://127.0.0.1:5000
```

## Testes
```bash
pytest
```

Arquivos de teste em `exemplos/`.
