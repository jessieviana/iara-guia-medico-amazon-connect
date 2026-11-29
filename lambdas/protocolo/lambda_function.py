
import os
from datetime import datetime, timedelta, timezone

import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")
tabela = dynamodb.Table(os.environ["TABELA_PROTOCOLOS"])

FUSO_BRASILIA = timezone(timedelta(hours=-3))


def lambda_handler(event, context):
    detalhes = event.get("Details", {})
    parametros = detalhes.get("Parameters", {})
    agora = datetime.now(FUSO_BRASILIA)

    try:
        contador = tabela.update_item(
            Key={"chave": "CONTADOR"},
            UpdateExpression="ADD sequencia :incremento",
            ExpressionAttributeValues={":incremento": 1},
            ReturnValues="UPDATED_NEW"
        )
        sequencia = int(contador["Attributes"]["sequencia"])

        protocolo = f"{agora:%y%m%d}{sequencia:04d}"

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
            "protocoloFalado": " ".join(protocolo)
        }

    except ClientError:
        return {"status": "erro_banco"}
