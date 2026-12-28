# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e versionamento [SemVer](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2026-12-28

Primeira versão estável.

### Adicionado
- Validação de listas de votantes (CPF, email e nome) para upload no Helios Voting: CPF ausente, CPF com menos de 11 caracteres, email ausente e email que não é da UFPE.
- Envio de vários arquivos CSV e XLSX de uma vez.
- Categoria (discentes, docentes, TAEs) identificada pelo nome do arquivo; arquivos da mesma categoria são juntados.
- Downloads por categoria e para todas as categorias (`.zip`): votantes válidos e lista completa, sem cabeçalho e sem BOM, prontos para o Helios.
- Relatório de votantes com erros em duas versões, escolhidas num menu: para a equipe do Helios (linha no arquivo original e linha na lista completa) e para a comissão (só a linha da lista completa, sem cabeçalho).
- Testes automatizados e arquivos de exemplo fictícios em `exemplos/`.
- `.gitignore` que bloqueia `*.csv`, `*.xlsx` e `*.zip` fora de `exemplos/`, para não versionar listas reais.

### Limitações conhecidas
- Não detecta votantes duplicados, dentro do mesmo arquivo ou entre categorias.
- Não valida os dígitos verificadores do CPF.
- Em XLSX, só a primeira planilha é lida.
