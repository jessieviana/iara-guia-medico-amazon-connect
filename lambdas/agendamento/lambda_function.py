"""
Lambda de agendamento de consultas - Guia Médico Med+ Saúde (Grupo 6)

Chamada pelo fluxo do Amazon Connect (bloco "Invocar função do AWS Lambda")
quando o agente de IA usa a ferramenta RegistrarAgendamento.

Configuração:
  - Variável de ambiente TABELA_AGENDAMENTOS = AgendamentosGuiaMedico
  - Tabela DynamoDB com chave de partição "chave" (tipo String)
  - Permissões da função: dynamodb:UpdateItem e dynamodb:PutItem nessa tabela

Parâmetros recebidos do fluxo (Details.Parameters):
  acao = "agendar", medico, especialidade, cidade,
  data (DD/MM/AAAA), horario (HH:MM), nome

Também devolve diaSemana (ex.: "segunda-feira"), calculado aqui, para a
mensagem de confirmação do fluxo. Datas passadas voltam como data_invalida
(os dias de atendimento de cada médico, inclusive sábado, vêm do Guia Médico
e são conferidos pela Iara).

Status devolvidos (lidos no fluxo em $.External.status):
  agendado, horario_ocupado, data_invalida, dados_incompletos,
  acao_invalida, erro_banco
"""

import os
import re
from datetime import datetime, timedelta, timezone

import boto3
from botocore.exceptions import ClientError

# Conexão com a tabela fica fora do handler para ser reaproveitada
# entre execuções da Lambda (deixa as chamadas mais rápidas).
dynamodb = boto3.resource("dynamodb")
tabela = dynamodb.Table(os.environ["TABELA_AGENDAMENTOS"])

# A Lambda roda em UTC; usamos o horário de Brasília para comparar
# a data da consulta com o momento atual.
FUSO_BRASILIA = timezone(timedelta(hours=-3))

# Nome do dia da semana em português (Python: segunda = 0 ... domingo = 6).
# O agente de IA erra o dia da semana ao calcular de cabeça; quem confere é a Lambda.
DIAS_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
               "sexta-feira", "sábado", "domingo"]


def normalizar(texto):
    """Deixa o texto em minúsculas e sem espaços extras.

    Assim "Dr. João Silva" e " dr. joão  silva " viram a mesma vaga
    e não dá para agendar duas vezes o mesmo horário mudando a escrita.
    """
    return re.sub(r"\s+", " ", texto.strip().lower())


def proximo_numero(chave_contador):
    """Incrementa um contador guardado na própria tabela e devolve o novo valor.

    O "ADD" é atômico: duas chamadas ao mesmo tempo nunca recebem o mesmo
    número. Usado para gerar o número do agendamento.
    """
    contador = tabela.update_item(
        Key={"chave": chave_contador},
        UpdateExpression="ADD sequencia :incremento",
        ExpressionAttributeValues={":incremento": 1},
        ReturnValues="UPDATED_NEW"
    )
    return int(contador["Attributes"]["sequencia"])


def lambda_handler(event, context):
    # O Connect envia os parâmetros configurados no bloco do fluxo
    # dentro de event["Details"]["Parameters"].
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

            # Todos os campos são obrigatórios para registrar a consulta.
            if not all([medico, especialidade, cidade, data, horario, nome]):
                return {"status": "dados_incompletos"}

            # Valida o formato da data (DD/MM/AAAA) e do horário (HH:MM).
            try:
                quando = datetime.strptime(f"{data} {horario}", "%d/%m/%Y %H:%M")
            except ValueError:
                return {"status": "data_invalida"}

            dia_semana = DIAS_SEMANA[quando.weekday()]

            # Não permite agendar no passado.
            agora = datetime.now(FUSO_BRASILIA).replace(tzinfo=None)
            if quando <= agora:
                return {"status": "data_invalida", "data": data, "diaSemana": dia_semana}


            # Número do agendamento (sequencial).
            protocolo = str(proximo_numero("CONTADOR"))

            # Cada agendamento é guardado com a chave "VAGA#medico#data#horario".
            # A condição attribute_not_exists faz o DynamoDB recusar a gravação
            # se já existir uma consulta com o mesmo médico, dia e horário.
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
                    ConditionExpression="attribute_not_exists(chave)"
                )
            except ClientError as erro:
                # Horário já ocupado: devolve um status próprio para o fluxo
                # avisar o beneficiário e o agente oferecer outro horário.
                if erro.response["Error"]["Code"] == "ConditionalCheckFailedException":
                    return {"status": "horario_ocupado", "medico": medico, "data": data, "diaSemana": dia_semana, "horario": horario}
                raise

            # Sucesso: o fluxo usa estes campos na mensagem de confirmação
            # ($.External.protocolo, $.External.data etc.).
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

        # Qualquer ação diferente de "agendar" é recusada.
        return {"status": "acao_invalida"}

    except ClientError:
        # Falha de acesso ao DynamoDB (permissão, tabela inexistente etc.):
        # o fluxo encaminha para o atendente.
        return {"status": "erro_banco"}
