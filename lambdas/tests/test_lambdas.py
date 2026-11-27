"""
Testes das Lambdas do projeto Iara (rodam local, sem conta AWS, usando moto).

    pip install boto3 "moto[dynamodb]" pytest
    pytest lambdas/tests -v
"""

import importlib.util
import os
import pathlib
import re
from datetime import datetime, timedelta, timezone

import boto3
import pytest
from moto import mock_aws

RAIZ = pathlib.Path(__file__).resolve().parents[1]
FUSO = timezone(timedelta(hours=-3))


def carregar(nome_pasta, variavel_tabela, nome_tabela):
    """Importa a Lambda só depois de o moto criar a tabela (ela lê o env no import)."""
    os.environ["AWS_DEFAULT_REGION"] = "us-west-2"
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ[variavel_tabela] = nome_tabela
    boto3.client("dynamodb").create_table(
        TableName=nome_tabela,
        KeySchema=[{"AttributeName": "chave", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "chave", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    caminho = RAIZ / nome_pasta / "lambda_function.py"
    spec = importlib.util.spec_from_file_location(f"lambda_{nome_pasta}", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def evento(**parametros):
    return {"Details": {"Parameters": parametros, "ContactData": {"ContactId": "contato-teste"}}}


def amanha(hora="09:30"):
    return (datetime.now(FUSO) + timedelta(days=1)).strftime("%d/%m/%Y"), hora


BASE = dict(acao="agendar", medico="Dra. Ana Carolina Silva", especialidade="Cardiologia",
            cidade="Curitiba", nome="Maria Aparecida dos Santos")


@pytest.fixture
def agendamento():
    with mock_aws():
        yield carregar("agendamento", "TABELA_AGENDAMENTOS", "AgendamentosGuiaMedico")


@pytest.fixture
def protocolo():
    with mock_aws():
        yield carregar("protocolo", "TABELA_PROTOCOLOS", "ProtocolosAtendimento")


# ---------- agendamento ----------

def test_agenda_com_sucesso(agendamento):
    data, horario = amanha()
    r = agendamento.lambda_handler(evento(**BASE, data=data, horario=horario), None)
    assert r["status"] == "agendado"
    assert r["protocolo"] == "1"
    assert r["diaSemana"] in agendamento.DIAS_SEMANA


def test_mesmo_horario_vira_horario_ocupado(agendamento):
    """Anti-duplicidade: a condição do DynamoDB recusa a 2ª gravação da mesma vaga."""
    data, horario = amanha()
    assert agendamento.lambda_handler(evento(**BASE, data=data, horario=horario), None)["status"] == "agendado"
    outro = {**BASE, "nome": "Outra Pessoa"}
    r = agendamento.lambda_handler(evento(**outro, data=data, horario=horario), None)
    assert r["status"] == "horario_ocupado"


def test_normalizacao_impede_burlar_a_vaga_mudando_a_escrita(agendamento):
    data, horario = amanha()
    agendamento.lambda_handler(evento(**BASE, data=data, horario=horario), None)
    disfarce = {**BASE, "medico": "  DRA.  ana carolina   SILVA "}
    r = agendamento.lambda_handler(evento(**disfarce, data=data, horario=horario), None)
    assert r["status"] == "horario_ocupado"


def test_recusa_data_passada(agendamento):
    r = agendamento.lambda_handler(evento(**BASE, data="01/01/2020", horario="09:00"), None)
    assert r["status"] == "data_invalida"


@pytest.mark.parametrize("data,horario", [
    ("2026-11-20", "09:00"),      # formato errado
    ("31/02/2027", "09:00"),      # data impossível
    ("20/11/2027", "25:99"),      # horário impossível
    ("'; DROP TABLE x;--", "09:00"),  # lixo / tentativa de injeção
])
def test_formatos_invalidos(agendamento, data, horario):
    r = agendamento.lambda_handler(evento(**BASE, data=data, horario=horario), None)
    assert r["status"] == "data_invalida"


def test_dados_incompletos(agendamento):
    data, horario = amanha()
    incompleto = {**BASE, "nome": ""}
    r = agendamento.lambda_handler(evento(**incompleto, data=data, horario=horario), None)
    assert r["status"] == "dados_incompletos"


def test_acao_desconhecida_e_recusada(agendamento):
    r = agendamento.lambda_handler(evento(acao="apagar_tudo"), None)
    assert r["status"] == "acao_invalida"


def test_evento_vazio_nao_quebra(agendamento):
    assert agendamento.lambda_handler({}, None)["status"] == "acao_invalida"


# ---------- protocolo ----------

def test_protocolo_formato_e_unicidade(protocolo):
    a = protocolo.lambda_handler(evento(canal="CHAT"), None)
    b = protocolo.lambda_handler(evento(canal="VOICE"), None)
    assert a["status"] == b["status"] == "protocolo_gerado"
    assert re.fullmatch(r"\d{6}0001", a["protocolo"])      # AAMMDD + sequência
    assert re.fullmatch(r"\d{6}0002", b["protocolo"])
    assert a["protocolo"] != b["protocolo"]


def test_protocolo_falado_e_digito_a_digito(protocolo):
    r = protocolo.lambda_handler(evento(canal="VOICE"), None)
    assert r["protocoloFalado"].replace(" ", "") == r["protocolo"]
    assert r["protocoloFalado"].count(" ") == len(r["protocolo"]) - 1


def test_protocolo_fica_ligado_ao_contato(protocolo):
    r = protocolo.lambda_handler(evento(canal="CHAT"), None)
    item = protocolo.tabela.get_item(Key={"chave": f"PROTOCOLO#{r['protocolo']}"})["Item"]
    assert item["contactId"] == "contato-teste"
