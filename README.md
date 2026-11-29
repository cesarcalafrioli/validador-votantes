# Validador de Eleitores - UFPE

**Script para higienização, validação e auditoria de listas de votantes (Discentes, Docentes e TAEs) da Universidade Federal de Pernambuco (UFPE).**

O objetivo principal desta ferramenta é garantir a integridade dos dados antes da realização de processos de votação, identificando inconsistências comuns que possam comprometer o pleito.

---

## 🚀 Funcionalidades Atuais

O script realiza as seguintes verificações automáticas nas listas fornecidas:
* **Validação de CPF:** Identifica CPFs com menos de 11 dígitos e formatações incorretas.
* **Detecção de Duplicados:** Alerta sobre eleitores registrados mais de uma vez.
* **Auditoria de E-mail:** Identifica votantes sem endereço de e-mail cadastrado ou com e-mails inválidos.
* **Status "OK":** Classifica e separa os votantes com dados 100% íntegros.

---

## 🛠️ Como Funciona (Pré-requisitos e Uso)

### Pré-requisitos
* Python 3.x
* *(Adicione aqui as bibliotecas necessárias, ex: pandas, openpyxl)*

### Instalação
```bash
# Clonar o repositório
git clone https://github.com

# Entrar no diretório
cd seu-repositorio

# Instalar dependências (se houver)
pip install -r requirements.txt
```

### Como Executar
```bash
python validador.py --input seu_arquivo.csv
```

---

## 📊 Estrutura de Entrada Esperada
O script espera receber arquivos no formato `?.csv` ou `?.xlsx` contendo as seguintes colunas obrigatórias:
* `Nome`
* `CPF`
* `E-mail`
* `Categoria` (Discente, Docente ou TAE)

---

## 🔮 Próximos Passos & Futuras Implementações
*(Espaço reservado para a evolução do projeto)*
- [ ] Implementar validação do dígito verificador real do CPF (algoritmo de validação).
- [ ] Criar interface gráfica (GUI) ou painel web para facilitar o uso por não-programadores.
- [ ] Gerar relatórios automáticos de saída em formato PDF ou Excel formatado.
- [ ] Integração direta com sistemas de votação específicos (ex: Helios Voting).

---

## 🤝 Como Contribuir

1. Faça um **Fork** do projeto.
2. Crie uma nova **Branch** para sua modificação (`git checkout -b feature/NovaValidacao`).
3. Faça o **Commit** de suas alterações (`git commit -m 'Adiciona validação X'`).
4. Envie para o repositório remoto (`git push origin feature/NovaValidacao`).
5. Abra um **Pull Request**.

---

## 📄 Licença
Este projeto está sob a licença MIT - consulte o arquivo [LICENSE](LICENSE) para detalhes.

SEGUNDA OPÇÃO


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
