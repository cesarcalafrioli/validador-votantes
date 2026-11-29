import pytest

from app.validators import (
    CPF_AUSENTE, CPF_CURTO, EMAIL_AUSENTE, EMAIL_NAO_UFPE,
    email_e_ufpe, validar_linha,
)


def problemas(cpf, email, nome="Fulano"):
    return validar_linha(1, cpf, email, nome).problemas


def test_linha_valida():
    assert problemas("123.456.789-09", "a@ufpe.br") == []
    assert problemas("12345678909", "a@cin.ufpe.br") == []


def test_cpf_ausente():
    assert problemas("", "a@ufpe.br") == [CPF_AUSENTE]
    assert problemas("   ", "a@ufpe.br") == [CPF_AUSENTE]


def test_cpf_curto():
    assert problemas("1234567890", "a@ufpe.br") == [CPF_CURTO]  # zero à esquerda perdido


def test_email_ausente():
    assert problemas("12345678909", "") == [EMAIL_AUSENTE]


@pytest.mark.parametrize("email", ["a@gmail.com", "a@ufpe.br.evil.com", "a@ufpe.com", "ufpe.br", "a@xufpe.br"])
def test_email_nao_ufpe(email):
    assert problemas("12345678909", email) == [EMAIL_NAO_UFPE]


def test_email_ufpe_ignora_caixa_e_espacos():
    assert email_e_ufpe("  Maria@UFPE.BR ")


def test_varios_problemas_juntos():
    assert problemas("", "") == [CPF_AUSENTE, EMAIL_AUSENTE]
