# Arquitetura

Região: `us-west-2`. Instância Amazon Connect única para **chat e voz**; o que muda por canal é só a configuração de voz e o agente de IA usado.
<img width="1920" height="1200" alt="image" src="https://github.com/user-attachments/assets/90017d88-9221-4c07-aac4-86345f615fdf" />

## Peças e responsabilidades

| Peça | Papel |
|---|---|
| **Amazon Connect** | Ponto de entrada (widget de chat, chamada pela web e número de telefone), fluxo de contato, filas, perfil de roteamento, Agent Workspace, painéis |
| **Fluxo de contato** | Orquestra tudo: protocolo → identificação → triagem → Iara → agendamento → transbordo |
| **Amazon Lex V2 – `bot-G6`** | Triagem com regras fixas. Intenções: `SinaisDeUrgencia`, `FalarComAtendente`, `ConsultarEspecialidade`, `BuscarPorLocalidade`, `AgendarConsulta`, `InformarTelefone`, `RepetirProtocolo`, `OutroAssunto`, `ConfirmarPorSMS`, `ConfirmarPorEmail`, `ConfirmarPorWhatsApp`, `SemConfirmacao`, `FallbackIntent` |
| **Lex – bot da Iara** | Bot com a intenção `AMAZON.QInConnectIntent`, que entrega a conversa ao agente de IA |
| **Amazon Q in Connect** | Hospeda os **agentes de IA** (IaraChat e IaraVoz) e a **base de conhecimento** lida do S3 |
| **Amazon S3** | Base do Guia Médico (dados simulados: 25 médicos, 17 especialidades, 15 cidades) |
| **Lambda `protocoloAtendimento`** | Gera o protocolo (`AAMMDD` + sequência atômica) e liga ao `contactId` |
| **Lambda `agendamentoGuiaMedico`** | Valida e grava o agendamento; devolve `status` para o fluxo |
| **DynamoDB** | `ProtocolosAtendimento` e `AgendamentosGuiaMedico` (chave `chave`, on-demand) |
| **Customer Profiles** | Perfis dos beneficiários; busca por telefone (`_phone`) |
| **Contact Lens** | Análise de sentimento nos chats |

## Divisão de papéis: Lex × agente de IA × Lambda

```mermaid
sequenceDiagram
    participant B as Beneficiário
    participant F as Fluxo Connect
    participant X as Lex (triagem)
    participant A as Agente de IA (Q in Connect)
    participant L as Lambda agendamento
    participant D as DynamoDB
    B->>F: "Quero um cardiologista em Curitiba"
    F->>X: intenção?
    X-->>F: BuscarPorLocalidade (especialidade, cidade)
    F->>A: conversa + contexto (nome, especialidade, cidade)
    A->>A: Retrieve (Guia Médico no S3)
    A-->>B: Dra. Ana Carolina Silva · horários…
    B->>A: "quarta às 9:30, pode marcar"
    A-->>B: Confirma: quarta 18/11 às 09:30, em nome de…?
    B->>A: "sim"
    A-->>F: Return to Control → RegistrarAgendamento(dados)
    F->>L: invoca (síncrono, máx. 8 s)
    L->>D: PutItem condicional (vaga única)
    D-->>L: ok / ConditionalCheckFailed
    L-->>F: status = agendado | horario_ocupado | data_invalida | erro_banco
    F-->>B: "Pronto! Consulta marcada…" ou "esse horário não está disponível"
```

**Regra de ouro:** o agente propõe, o **fluxo executa**, a **Lambda valida**. O modelo nunca escreve direto no banco.

> No diagrama acima o Lex faz a triagem **no chat**. Na **voz** o fluxo entrega direto à Iara depois de identificar o beneficiário (veja `fluxo-de-contato.md`).

## Decisões de projeto

1. **Um bot de triagem para os dois canais.** Menos manutenção; o fluxo é um só.
2. **Return to Control** nas ferramentas de ação (`RegistrarAgendamento`, `Escalate`): só os *parâmetros de entrada* da ferramenta viram atributos de sessão do Lex (`$.Lex.SessionAttributes.*`), que o fluxo lê. A `Escalate` padrão não tinha `escalationReason`/`escalationSummary`; foi trocada por uma personalizada com schema (`prompts/ferramenta-escalate.schema.json`) para classificar o motivo e dar prioridade 1 em urgência.
3. **Agente dinâmico por canal:** o fluxo grava `agenteArn` (IaraChat ou IaraVoz, sempre **versão publicada**, nunca `$SAVED`) e o repassa ao Lex via `x-amz-lex:q-in-connect:ai-agent-arn`.
4. **Datas validadas em código.** O LLM erra dia da semana "de cabeça"; o prompt traz uma tabela de calendário e a Lambda recalcula o dia.
5. **Voz para idosos:** voz *agentic* pt-BR, interrupção permitida, tempo de silêncio maior na captura do telefone (`end-timeout 6000 ms`), slot de telefone não obrigatório para não repetir a pergunta 4×, frases curtas e números por extenso.
6. **Customer Profiles no lugar de uma Lambda + tabela de beneficiários.** Menos código para manter e já integra com o atendente.
7. **Dois campos de telefone no perfil:** `PhoneNumber` (+55…, usado na voz) e `MobilePhoneNumber` (só dígitos, usado no chat), porque os canais entregam formatos diferentes.
8. **Versões como ponto de restauração:** versões do bot Lex, dos agentes e do fluxo. Editar o bot pela tela simples desfazia configurações de fluxo; passamos a editar só pela configuração avançada.

## Base do Guia Médico

- 25 médicos · 17 especialidades · 15 cidades · quase todos "presencial e telemedicina".
- Um bloco por médico (endereço, dias/horários, sintomas atendidos, convênios). A busca por **sintoma** é papel do Q in Connect; os sinônimos do Lex só cobrem o essencial.
- Cuidado: se o Q ler uma pasta com o mesmo conteúdo em 4 formatos, importa 4 vezes. Configurar **um** arquivo.
- Sintoma → especialidade é muitos-para-muitos ("peito": cardiologia, gastro, pneumologia), por isso a Iara apresenta opções em vez de decidir.

## Passo a passo resumido para reproduzir

1. **Connect:** criar a instância, habilitar chat/voz, criar fila `AgenteN1`, perfil de roteamento, usuário `agenten1`.
2. **S3 + Q in Connect:** subir a base, criar a integração/base de conhecimento.
3. **DynamoDB:** duas tabelas com partition key `chave` (String), on-demand.
4. **Lambdas:** Python 3.x, handler `lambda_function.lambda_handler`; variáveis `TABELA_AGENDAMENTOS` e `TABELA_PROTOCOLOS`; política IAM mínima (`dynamodb:UpdateItem`, `dynamodb:PutItem` na tabela correspondente) + logs. Adicionar as Lambdas à instância do Connect.
5. **Lex:** criar `bot-G6` (pt-BR), versão e alias `prod`; criar o bot da Iara com `AMAZON.QInConnectIntent`.
6. **Agentes de IA:** copiar o modelo de orquestração de self-service (voz e chat), usar os prompts de `prompts/`, trocar a `Escalate` pela personalizada, **publicar** e anotar o ARN da versão.
7. **Fluxo:** importar, trocar placeholders (IDs), atualizar `agenteArn` nos blocos "Iara chat" / "Iara voz", publicar, criar versão.
8. **Entrada:** associar o fluxo ao número e ao widget de chat (domínio do seu site em "domínios permitidos").
9. **Painéis:** criar o painel de desempenho de filas e agentes (TMA, volume) e usar a Pesquisa de contatos com o atributo `resultado`.
