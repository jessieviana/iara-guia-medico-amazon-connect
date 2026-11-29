"""
Agendamento de consultas - Guia Médico Med+ Saúde (Grupo 6).

Chamada pelo fluxo do Amazon Connect quando a IA usa RegistrarAgendamento.

Variável de ambiente: TABELA_AGENDAMENTOS (chave de partição "chave", String).
Permissões: dynamodb:UpdateItem e dynamodb:PutItem.
Parâmetros: acao="agendar", medico, especialidade, cidade, data (DD/MM/AAAA),
horario (HH:MM), nome.
Status: agendado, horario_ocupado, data_invalida, dados_incompletos,
acao_invalida, erro_banco.
"""

import os
import re
from datetime import datetime, timedelta, timezone

import boto3
from botocore.exceptions import ClientError

# Fora do handler para reaproveitar a conexão entre execuções
dynamodb = boto3.resource("dynamodb")
tabela = dynamodb.Table(os.environ["TABELA_AGENDAMENTOS"])

# A Lambda roda em UTC; a comparação de datas usa o horário de Brasília
FUSO_BRASILIA = timezone(timedelta(hours=-3))

# Calculado aqui porque o agente de IA errava o dia da semana
DIAS_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
               "sexta-feira", "sábado", "domingo"]


def normalizar(texto):
    """Evita agendar o mesmo horário duas vezes só mudando a escrita."""
    return re.sub(r"\s+", " ", texto.strip().lower())


def proximo_numero(chave_contador):
    """Contador atômico: duas chamadas nunca recebem o mesmo número."""
    contador = tabela.update_item(
        Key={"chave": chave_contador},
        UpdateExpression="ADD sequencia :incremento",
        ExpressionAttributeValues={":incremento": 1},
        ReturnValues="UPDATED_NEW"
    )
    return int(contador["Attributes"]["sequencia"])


def lambda_handler(event, context):
    parametros = event.get("Details", {}).get("Parameters", {})
    acao = parametros.get("acao", "").strip().lower()

    try:
        if acao == "agendar":
            medico = parametros.get("medico", "").strip()
            especialidade = parametros.get("especialidade", "").strip()
            cidade = parametros.get("cidade", "").strip()
            data = parametros.get("data", "").strip()
            horario = parametros.get("horario", "").strip()
            nome = parametros.get("nome", "").strip()

            if not all([medico, especialidade, cidade, data, horario, nome]):
                return {"status": "dados_incompletos"}

            try:
                quando = datetime.strptime(f"{data} {horario}", "%d/%m/%Y %H:%M")
            except ValueError:
                return {"status": "data_invalida"}

            dia_semana = DIAS_SEMANA[quando.weekday()]

            agora = datetime.now(FUSO_BRASILIA).replace(tzinfo=None)
            if quando <= agora:
                return {"status": "data_invalida", "data": data, "diaSemana": dia_semana}

            protocolo = str(proximo_numero("CONTADOR"))
            chave_vaga = f"VAGA#{normalizar(medico)}#{data}#{horario}"

            try:
                tabela.put_item(
                    Item={
                        "chave": chave_vaga,
                        "protocolo": protocolo,
                        "medico": medico,
                        "especialidade": especialidade,
                        "cidade": cidade,
                        "data": data,
                        "diaSemana": dia_semana,
                        "horario": horario,
                        "nome": nome,
                        "criadoEm": agora.isoformat(timespec="seconds")
                    },
                    # Recusa a gravação se o médico já tiver consulta nesse horário
                    ConditionExpression="attribute_not_exists(chave)"
                )
            except ClientError as erro:
                if erro.response["Error"]["Code"] == "ConditionalCheckFailedException":
                    return {"status": "horario_ocupado", "medico": medico, "data": data, "diaSemana": dia_semana, "horario": horario}
                raise

            return {
                "status": "agendado",
                "protocolo": protocolo,
                "medico": medico,
                "especialidade": especialidade,
                "cidade": cidade,
                "data": data,
                "diaSemana": dia_semana,
                "horario": horario,
                "nome": nome
            }

        return {"status": "acao_invalida"}

    except ClientError:
        # Falha no DynamoDB: o fluxo encaminha para o atendente
        return {"status": "erro_banco"}
