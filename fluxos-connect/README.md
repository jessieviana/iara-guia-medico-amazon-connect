# Fluxos do Amazon Connect

## O que fica aqui

| Arquivo | Descrição |
|---|---|
| `iara-fluxo-principal.json` | Export **sanitizado** do fluxo final `G6-Ajuste-final` (chat + voz, 63 blocos) |
| `sussurro-iara.json` | Fluxo do tipo **Sussurro do agente** (nome, protocolo, motivo e resumo falados/lidos ao atendente) |
| `fila-da-iara.json` | Fluxo de **fila do cliente** (mensagem em português + áudio de espera) |

O desenho do fluxo e a lógica de cada bloco estão em [`../docs/fluxo-de-contato.md`](../docs/fluxo-de-contato.md).

## Como exportar do Connect

1. Fluxos de contato → abrir o fluxo → menu ▾ ao lado de **Salvar** → **Exportar fluxo (v2)** → `.json`.
2. Salvar fora do repositório (pasta `exports-brutos/` está no `.gitignore`).

## Sanitizar antes de publicar

```bash
python scripts/sanitizar_export.py exports-brutos/G6-Ajuste-final.json \
    -o fluxos-connect/iara-fluxo-principal.json
python scripts/sanitizar_export.py --check .      # tem que dar "OK"
```

O script troca conta AWS, IDs de instância/fila/fluxo/assistente/agente/bot por marcadores (`<INSTANCE_ID>`, `<QUEUE_ID>`…), e remove e-mails, telefones e chaves.
**Abra o JSON e leia antes de dar commit.** Se o export tiver nomes de bucket, domínios pessoais ou nomes de colegas, use `--extra "texto"`.

## Como importar na sua conta

1. Crie fila, bots, agentes de IA, Lambdas e os fluxos auxiliares (`fila-da-iara` e `sussurro-iara`, nessa ordem, publicados antes do principal).
2. Substitua os marcadores `<...>` pelos IDs/ARNs da **sua** conta (`123456789012` → sua conta). Marcadores distintos: `<FLOW_ID_FILA_DA_IARA>`, `<FLOW_ID_SUSSURRO_IARA>`, `<AI_AGENT_ID_VOZ>`, `<AI_AGENT_ID_CHAT>`, `<BOT_ID_G6>`, `<BOT_ID_IARA>`, `<ALIAS_ID_PROD>`.
3. Fluxos de contato → **Criar fluxo** → ▾ → **Importar fluxo (v2)**.
4. Abra cada bloco com aviso (Lambda, Lex, fila, agente de IA) e reselecione o recurso no menu.
5. **Publicar** e criar uma **versão** (ponto de restauração).

## Cuidados

- Sempre use o ARN da **versão publicada** do agente de IA (`...:11` na voz, `...:12` no chat, no nosso caso), nunca `:$SAVED`.
- Ao trocar o prompt de um agente: publicar → copiar o novo ARN → atualizar os blocos "Iara chat"/"Iara voz" → publicar o fluxo.
- Nunca commitar o export bruto.
