"""
Lambda de protocolo de atendimento - Guia Médico Med+ Saúde (Grupo 6)

Chamada pelo fluxo do Amazon Connect no início do contato, antes da saudação,
para gerar o número de protocolo informado ao beneficiário.

Configuração:
  - Variável de ambiente TABELA_PROTOCOLOS = ProtocolosAtendimento
  - Tabela DynamoDB com chave de partição "chave" (tipo String)
  - Permissões da função: dynamodb:UpdateItem e dynamodb:PutItem nessa tabela

Parâmetros recebidos do fluxo (Details.Parameters):
  canal (opcional) - ex.: $.Channel (VOICE ou CHAT)

Retorno (lido no fluxo em $.External):
  status = protocolo_gerado ou erro_banco
  protocolo        - ex.: 2611090001 (para o chat)
  protocoloFalado  - ex.: "2 6 1 1 0 9 0 0 0 1" (para a voz)
"""

import os
from datetime import datetime, timedelta, timezone

import boto3
from botocore.exceptions import ClientError

# Conexão com a tabela fica fora do handler para ser reaproveitada
# entre execuções da Lambda (deixa as chamadas mais rápidas).
dynamodb = boto3.resource("dynamodb")
tabela = dynamodb.Table(os.environ["TABELA_PROTOCOLOS"])

# A Lambda roda em UTC; a data do protocolo segue o horário de Brasília.
FUSO_BRASILIA = timezone(timedelta(hours=-3))


def lambda_handler(event, context):
    detalhes = event.get("Details", {})
    parametros = detalhes.get("Parameters", {})
    agora = datetime.now(FUSO_BRASILIA)

    try:
        # Contador guardado na própria tabela. O "ADD" é atômico: duas
        # ligações ao mesmo tempo nunca recebem o mesmo número.
        contador = tabela.update_item(
            Key={"chave": "CONTADOR"},
            UpdateExpression="ADD sequencia :incremento",
            ExpressionAttributeValues={":incremento": 1},
            ReturnValues="UPDATED_NEW"
        )
        sequencia = int(contador["Attributes"]["sequencia"])

        # Formato AAMMDD + sequência de 4 dígitos (ex.: 2611090001):
        # curto para ser falado e anotado, e único porque a sequência
        # nunca se repete.
        protocolo = f"{agora:%y%m%d}{sequencia:04d}"

        # Guarda a ligação entre o protocolo e o contato do Connect, para que
        # o atendente localize a conversa pelo número que o beneficiário informar.
        tabela.put_item(
            Item={
                "chave": f"PROTOCOLO#{protocolo}",
                "protocolo": protocolo,
                "contactId": detalhes.get("ContactData", {}).get("ContactId", ""),
                "canal": parametros.get("canal", "").strip(),
                "criadoEm": agora.replace(tzinfo=None).isoformat(timespec="seconds")
            }
        )

        return {
            "status": "protocolo_gerado",
            "protocolo": protocolo,
            # Versão para a voz: dígito por dígito, para a fala não ler
            # "dois bilhões, seiscentos e onze milhões...".
            "protocoloFalado": " ".join(protocolo)
        }

    except ClientError:
        # Falha de acesso ao DynamoDB: o fluxo segue com o $.ContactId.
        return {"status": "erro_banco"}
