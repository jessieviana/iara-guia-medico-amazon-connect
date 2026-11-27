# Fluxo de contato (chat e voz)
<img width="1920" height="1200" alt="image" src="https://github.com/user-attachments/assets/f0910816-b28a-4db7-b143-dcaea81d23a8" />

Fluxo final **G6-Ajuste-final** (63 blocos), um só para os dois canais. Export sanitizado em [`../fluxos-connect/iara-fluxo-principal.json`](../fluxos-connect/iara-fluxo-principal.json). Nomes dos blocos como no designer do Connect.

> Visão completa, gerada automaticamente a partir do JSON (todos os blocos e transições): [`fluxo-completo.mmd`](fluxo-completo.mmd) e [`img/fluxo-completo.svg`](img/fluxo-completo.svg) (abra no navegador e use zoom). O desenho abaixo é a versão legível.

```mermaid
flowchart TD
    A([Início]) --> LOG[log + grava chat<br/>Contact Lens]
    LOG --> V[voz pt-BR agentic]
    V --> Q[fila AgenteN1 +<br/>fluxo de fila da Iara]
    Q --> P[Lambda gera protocolo]
    P --> CH{voz ou chat?}
    CH -->|voz| IV[agenteArn = IaraVoz]
    CH -->|chat| IC[agenteArn = IaraChat]
    IV --> BV[boas-vindas + protocolo]
    IC --> BV
    BV --> TEL[pede telefone<br/>Lex bot-G6: InformarTelefone]
    TEL -->|repetir protocolo| RP[repete protocolo] --> TEL
    TEL -->|número| PC[procura cadastro<br/>Customer Profiles]
    TEL -->|outra intenção| LP
    PC -->|achou| VC[vincula cadastro<br/>guarda nome]
    PC -->|não achou| LP{já tentou?<br/>Loop 1×}
    LP -->|1ª falha| TEL2[pede de novo] --> PC
    LP -->|2ª falha| SC[sem cadastro<br/>motivo: cadastro não encontrado] --> ASC[avisa sem cadastro]
    VC --> CT{canal}
    CT -->|voz| AV[Achei aqui, nome!] --> DV[Iara direto voz] --> IARA
    CT -->|chat| TRI[triagem Lex bot-G6<br/>Achei aqui, nome! Me conta…]
    TRI -->|repetir protocolo| RP2[repete protocolo 2] --> TRI
    TRI -->|consultar / buscar / agendar / fallback| PI[prepara Iara] --> CI{canal}
    CI -->|chat| IARA
    CI -->|voz| TV[texto Iara voz] --> IARA
    IARA[Iara<br/>agente de IA via bot-iara-g6] --> W{o que a Iara fez?}
    W -->|Complete| TCH[tchau] --> FIM([fim])
    W -->|RegistrarAgendamento| AG[Lambda agenda] --> OK{status}
    OK -->|agendado| MC[marcou<br/>diaSemana + nº do agendamento] --> CF[como confirmar?<br/>SMS / e-mail / WhatsApp / nenhuma] --> IARA
    OK -->|outro status| OH[outro horário] --> IARA
    W -->|Escalate| IP[Iara passou<br/>motivo, motivoIara, resumoIara] --> EU{é urgência?}
    EU -->|sim, chat| SAMU[aviso SAMU 192] --> URG
    EU -->|sim, voz| URG
    EU -->|não| AT2[avisa transferência]
    TEL -->|urgência| URG
    TRI -->|SinaisDeUrgencia| URG[urgência<br/>motivo = urgencia] --> P1[prioridade 1]
    TEL -->|atendente| QA[quer atendente]
    TRI -->|atendente| QA
    TRI -->|OutroAssunto| OA[outro assunto]
    TEL -->|OutroAssunto| OA
    CF -->|SinaisDeUrgencia| URG
    CF -->|FalarComAtendente| QA
    CF -->|OutroAssunto| OA
    P1 --> SU
    QA --> SU
    OA --> SU
    AT2 --> SU
    ASC --> SU
    SU[sussurro atendente<br/>nome, protocolo, motivo, resumo] --> TR[transfere para fila]
    TR -->|fila cheia ou erro| FC[mensagem + SAMU 192] --> FIM
    IARA -->|silêncio 5 min| SR[sem resposta] --> FIM
    ERR[deu erro<br/>qualquer falha de bloco, Lambda ou bot] --> AT2
```

## Regras que valem em **qualquer** ponto da conversa

- **Urgência** e **"quero atendente"** passam direto, inclusive na pergunta do telefone e na de confirmação (Decreto do SAC).
- **Outro assunto** (cancelar plano, boleto…) vai ao atendente: cancelamento no 1º nível.
- **Erro técnico** (`deu erro`) → avisa e transfere. Nunca silêncio.
- **Silêncio por 5 min** → encerra com mensagem educada.
- **Urgência dita à Iara:** a `Escalate` devolve `escalationReason`; se contiver "urgen", o fluxo avisa o SAMU 192 (no chat; na voz a própria Iara fala) e transfere com **prioridade 1**.

## Voz × chat: o que muda no mesmo fluxo

| Etapa | Chat | Voz |
|---|---|---|
| Agente de IA | `IaraChat` | `IaraVoz` |
| Depois de identificar o beneficiário | Triagem pelo Lex (`bot-G6`) → Iara | "Achei aqui, nome!" → **direto para a Iara** (ela conduz a conversa) |
| Timeout de fala no Lex | n/a | 6 s no telefone (idoso fala devagar), 2,5 s na triagem |
| Aviso de urgência | bloco "aviso SAMU chat" | a Iara fala a orientação de SAMU |
| Contact Lens | sentimento no chat | sem gravação (evolução: com aviso LGPD) |

## Atributos de contato usados

| Atributo | Quem grava | Para quê |
|---|---|---|
| `protocolo`, `protocoloFalado`, `protocoloDito` | Lambda → fluxo | Chat: número; voz: dígito a dígito |
| `agenteArn` | fluxo | IaraChat ou IaraVoz (sempre **versão publicada**) |
| `nome`, `sobrenome` | Customer Profiles → fluxo | A Iara recebe "A consulta é em nome de…" e não pergunta de novo |
| `pedido`, `especialidade`, `cidade` | Lex → fluxo | Mensagem inicial para a Iara |
| `motivo`, `resultado` | fluxo | `contido` / `transferido` + motivo → métricas de contenção |
| `motivoIara`, `resumoIara` | Escalate (Return to Control) | Prioridade 1 em urgência; resumo no sussurro |
| `confirmacao`, `textoIara` | fluxo | Preferência (sms / email / whatsapp / nenhuma) e texto que a Iara diz a seguir |

## Valores de `status` da Lambda de agendamento

`agendado` · `horario_ocupado` · `data_invalida` · `dados_incompletos` · `acao_invalida` · `erro_banco`. O fluxo trata "agendado" como sucesso e **qualquer outro como "ofereça outro horário"**; falha de invocação cai em `deu erro` → atendente.

## Notas de operação

- Invocação síncrona de Lambda tem limite de **8 s** no fluxo; validação de resposta em JSON.
- Se a Lambda de protocolo falhar, o fluxo usa o `ContactId` como protocolo (`sem protocolo`).
- Mensagens de bloco aparecem como `SYSTEM_MESSAGE` na transcrição do chat.
- O histórico de auditoria do fluxo está em **UTC** (Brasília + 3 h). Depois de publicar, **criar versão**.
- Log útil (CloudWatch Logs Insights, grupo `/aws/connect/<instância>`):
  `fields @timestamp, Identifier, Parameters, Results | filter Identifier = "procura cadastro" | sort @timestamp desc | limit 5`
- Gravação de voz **desligada** de propósito (exige aviso de gravação/LGPD): o bloco "grava chat" retorna `ChannelMismatch` na voz e segue sem quebrar.
- Fluxos auxiliares: [`fila-da-iara.json`](../fluxos-connect/fila-da-iara.json) (mensagem + áudio de espera) e [`sussurro-iara.json`](../fluxos-connect/sussurro-iara.json) (o que o atendente ouve/lê).
