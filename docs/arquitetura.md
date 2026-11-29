# Arquitetura
<img width="1512" height="1062" alt="Arquitetura-Iara" src="https://github.com/user-attachments/assets/7be6940f-d1c0-4a8f-8dab-a22cb1597577" />

Região: `us-west-2`. Instância Amazon Connect única para **chat e voz**; o que muda por canal é só a configuração de voz e o agente de IA usado.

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

**Regra de ouro:** o agente propõe, o **fluxo executa**, a **Lambda valida**. O modelo nunca escreve direto no banco.

## Decisões que melhoraram o projeto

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
