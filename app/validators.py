"""Regras de validação da lista de votantes (CPF, email UFPE, nome)."""
import re
from dataclasses import dataclass, field

# Configurações da aplicação
CPF_TAMANHO = 11
DOMINIO_UFPE = "ufpe.br"

# Mensagens exibidas no relatório
CPF_AUSENTE = "CPF ausente"
CPF_CURTO = "CPF com menos de 11 caracteres"
EMAIL_AUSENTE = "Email ausente"
EMAIL_NAO_UFPE = "Email não é da UFPE"

# Aceita @ufpe.br e subdomínios (ex.: @cin.ufpe.br, @discente.ufpe.br).
# O "$" impede domínios enganosos como "ufpe.br.exemplo.com".
_EMAIL_UFPE = re.compile(r"^[^@\s]+@([a-z0-9-]+\.)*ufpe\.br$")


@dataclass
class Votante:
    """Representa um votante (linha do arquivo) e seus problemas de validação."""
    linha: int  # linha no arquivo original (com cabeçalho, se houver)
    cpf: str
    email: str
    nome: str
    arquivo: str = ""
    categoria: str = "sem-categoria"
    # Posição na "lista completa" da categoria (sem cabeçalho): é a linha que a
    # comissão e o Helios enxergam no arquivo baixado.
    posicao: int = 0
    problemas: list = field(default_factory=list)

    @property
    def valido(self) -> bool:
        """Retorna True se não houver problemas de validação."""
        return not self.problemas


def apenas_digitos(texto: str) -> str:
    """Retorna apenas os dígitos do texto, ou string vazia se None."""
    return re.sub(r"\D", "", texto or "")


def email_e_ufpe(email: str) -> bool:
    """Retorna True se o email for da UFPE (ou subdomínio).
    Aceita @ufpe.br e subdomínios (ex.: @cin.ufpe.br, @discente.ufpe.br).
    O "$" impede domínios enganosos como "ufpe.br.exemplo.com
    """
    return bool(_EMAIL_UFPE.match((email or "").strip().lower()))


def validar_linha(linha: int, cpf: str, email: str, nome: str,
                  arquivo: str = "", categoria: str = "sem-categoria") -> Votante:
    """Valida uma linha da lista de votantes.
    Retorna um objeto Votante com os problemas de validação encontrados."""
    cpf = (cpf or "").strip()
    email = (email or "").strip()
    nome = (nome or "").strip()
    votante = Votante(linha=linha, cpf=cpf, email=email, nome=nome,
                      arquivo=arquivo, categoria=categoria)

    if not cpf:
        votante.problemas.append(CPF_AUSENTE)
    elif len(apenas_digitos(cpf)) < CPF_TAMANHO:
        # Conta só os dígitos, para "123.456.789-09" (14 caracteres) passar.
        votante.problemas.append(CPF_CURTO)

    if not email:
        votante.problemas.append(EMAIL_AUSENTE)
    elif not email_e_ufpe(email):
        votante.problemas.append(EMAIL_NAO_UFPE)

    return votante


def validar_lista(linhas) -> list:
    """`linhas`: iterável de dicts com chaves linha, cpf, email, nome (e, opcionais, arquivo e categoria).

    Além de validar, numera cada votante dentro da sua categoria na ordem em que
    foi lido (`posicao`). Essa ordem é a mesma da lista completa baixada, sem
    cabeçalho e sem as linhas em branco do arquivo original.
    """
    votantes = []
    contagem = {}
    for l in linhas:
        v = validar_linha(
            l["linha"], l["cpf"], l["email"], l["nome"],
            l.get("arquivo", ""), l.get("categoria") or "sem-categoria",
        )
        contagem[v.categoria] = contagem.get(v.categoria, 0) + 1
        v.posicao = contagem[v.categoria]
        votantes.append(v)
    return votantes
