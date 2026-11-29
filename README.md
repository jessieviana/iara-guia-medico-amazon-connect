# Iara — Guia Médico por Chat e Voz no Amazon Connect

A **Iara** é uma assistente virtual de uma operadora de saúde fictícia, a Med+ Saúde. Pelo chat ou telefone, o beneficiário pode buscar médicos, consultar horários e agendar consultas. Quando necessário, a Iara transfere o atendimento para um agente humano, levando o contexto da conversa.

Projeto acadêmico em grupo, desenvolvido por oito pessoas no **Case 1 do curso de extensão em Amazon Connect da Escola da Nuvem**. Entregue em 23/11/2026.

[![Vídeo da apresentação e demonstração](https://img.youtube.com/vi/dI8Z_fwjyCo/hqdefault.jpg)](https://www.youtube.com/watch?v=dI8Z_fwjyCo)

**Links:** [Portal web (demonstração)](https://luci-jr.github.io/amazon-connect-medsaude/#inicio) · [Arquitetura](docs/arquitetura.md) · [Fluxo de contato](docs/evidencias/07b-fluxo-principal.png) · [Testes e resultados](docs/testes-e-resultados.md) · [Segurança e privacidade](docs/seguranca-e-privacidade.md)

---

## O que a Iara faz

- Atende pelo chat e pela voz, utilizando o mesmo fluxo de contato.
- Gera um protocolo no início do atendimento e, na voz, informa os dígitos individualmente.
- Identifica o beneficiário pelo telefone usando o Amazon Connect Customer Profiles.
- Permite buscar médicos por especialidade, cidade e disponibilidade, interpretando expressões em linguagem natural.
- Consulta a base do Guia Médico e apresenta opções de horários.
- Confirma a data e o horário antes de realizar o agendamento.
- Registra os agendamentos em uma tabela do DynamoDB por meio de uma AWS Lambda, que valida os dados e impede a reserva duplicada de um mesmo horário.
- Reconhece situações de urgência, como relato de dor forte no peito, orienta a ligar para o SAMU (192) e realiza o transbordo para o atendimento humano com prioridade 1.
- Transfere a conversa para a fila de atendimento quando não consegue resolver a solicitação ou quando o beneficiário pede um atendente.

No chat, o atendente recebe o histórico da conversa. Na voz, um fluxo de sussurro apresenta nome, protocolo, motivo e resumo do atendimento antes de iniciar a conversa.

## Como funciona

```mermaid
flowchart LR
    Beneficiario([Beneficiário])
    Widget["Widget do site<br/>(chat e chamada web)"]
    Telefone["Telefone<br/>(voz)"]

    Beneficiario --> Widget
    Beneficiario --> Telefone

    subgraph AWS ["AWS Cloud (us-west-2)"]
        direction LR

        subgraph Connect ["Amazon Connect"]
            direction TB
            Profiles[("Customer Profiles")]
            Flow["Contact Flow"]
            Atendente["Atendente N1"]

            Profiles <--> Flow
            Flow -->|"transbordo<br/>Fila AgenteN1"| Atendente
        end

        subgraph IA ["IA conversacional"]
            direction LR
            Lex["Amazon Lex - 3 bots<br/>(triagem, Iara e telefone)"]
            QConnect["Amazon Q in Connect<br/>(agente Iara)"]

            Lex --> QConnect
        end

        subgraph Dados ["Dados"]
            direction TB
            S3[("Amazon S3<br/>(Guia Médico)")]
            DDB_Prot[("DynamoDB<br/>(ProtocolosAtendimento)")]
            DDB_Agend[("DynamoDB<br/>(AgendamentosGuiaMedico)")]
        end

        subgraph Lambdas ["Integrações (AWS Lambda)"]
            direction TB
            L_Prot["protocoloAtendimento"]
            L_Agend["agendamentoGuiaMedico"]
        end

        CW[("CloudWatch<br/>(logs)")]

        Flow <--> Lex
        QConnect <-->|"base de conhecimento"| S3

        Flow --> L_Prot --> DDB_Prot
        Flow --> L_Agend --> DDB_Agend

        Flow -.->|"logs do fluxo"| CW
        Lambdas -.->|"logs"| CW
    end

    Widget --> Flow
    Telefone --> Flow
```

A solução combina serviços da AWS e uma camada web de apresentação com responsabilidades distintas:

- **Portal do Beneficiário (Frontend):** aplicação web em Angular ([repositório do portal](https://github.com/luci-jr/amazon-connect-medsaude)) onde fica embarcado o widget de chat e chamada web da Iara, integrada ao Amazon Connect.
- **Amazon Connect:** orquestra os atendimentos, os fluxos de contato, as filas e as transferências.
- **Amazon Lex V2:** identifica intenções previsíveis, como identificação, urgência, solicitação de atendente e outros assuntos.
- **Amazon Q in Connect:** conduz a conversa com linguagem natural, interpreta a solicitação e consulta a base de conhecimento do Guia Médico.
- **AWS Lambda:** executa as operações de protocolo e agendamento, validando os dados antes de gravá-los.
- **Amazon DynamoDB:** armazena protocolos e agendamentos.
- **Amazon S3:** armazena a base do Guia Médico.

Quando o agente de IA precisa realizar uma ação, ele devolve o controle ao fluxo do Amazon Connect (*Return to Control*). O fluxo então aciona a Lambda correspondente ou encaminha o atendimento para a fila. O modelo de IA não grava diretamente no banco de dados.

Para conhecer os componentes e as configurações da solução, consulte a [documentação da arquitetura](docs/arquitetura.md).

## Problemas encontrados e soluções

Durante a implementação e os testes, alguns comportamentos exigiram ajustes nos fluxos, nas intenções e na configuração dos agentes.

| Problema | Solução adotada |
|---|---|
| A expressão "dor no peito" era interpretada como Ortopedia. | Removemos o sinônimo ambíguo e criamos uma intenção específica de urgência no Lex. |
| A urgência identificada pelo agente não recebia prioridade na transferência. | Criamos uma ferramenta `Escalate` personalizada, com parâmetros de entrada que permitem devolver os dados necessários ao fluxo. |
| Na transferência por voz, a Iara falava em inglês. | Passamos o ARN da versão publicada do agente por meio do atributo `agenteArn`, permitindo utilizar o agente correto nessa etapa. |
| O telefone era solicitado repetidamente na voz. | Deixamos o slot de telefone não obrigatório e ajustamos os tempos de silêncio para acomodar respostas mais lentas. |
| O atendente não recebia o contexto da conversa por voz. | Criamos um fluxo de sussurro com nome, protocolo, motivo e resumo antes da transferência. |

Esses ajustes foram importantes para tornar a experiência mais consistente nos canais de chat e voz.

## Resultados dos testes

Testes realizados em 16 e 17/11/2026, em ambiente de teste e com dados simulados.

| Indicador | Resultado |
|---|---:|
| Total de atendimentos | 96 |
| Atendimentos por chat | 68 |
| Atendimentos por voz | 28 |
| Resolvidos somente pela Iara | 62,5% |
| TMA quando a Iara resolve | 1 min 26 s |
| TMA com atendente N1 | 1 min 46 s |

Os resultados representam uma amostra de testes e servem como referência inicial, não como indicadores de operação em produção.

## Testes automatizados

As Lambdas possuem **14 casos de teste automatizados**, executados localmente com Pytest e Moto, sem necessidade de uma conta AWS.

Os testes contemplam cenários como agendamento bem-sucedido, horário ocupado, datas passadas, formatos inválidos, campos obrigatórios ausentes e validação do protocolo.

Consulte [Testes e resultados](docs/testes-e-resultados.md) para conhecer os cenários e as instruções de execução.

## Limitações e melhorias futuras

Alguns recursos ficaram fora do escopo do Case 1. Para uma eventual versão de produção, consideramos importantes as seguintes melhorias:

- **Autenticação:** a identificação atual utiliza somente o telefone. Seria necessário implementar um segundo fator, como OTP, para evitar que alguém que conheça o número do titular tenha acesso às informações dele.
- **Confirmação de agendamento:** a Iara pergunta se o beneficiário prefere receber a confirmação por SMS, e-mail ou WhatsApp, mas o envio efetivo dessas mensagens não foi implementado.
- **Privacidade:** a redação de dados pessoais do Contact Lens está desativada e as chamadas de voz não são gravadas.
- **Infraestrutura:** o projeto foi desenvolvido em uma única conta AWS, sem ambientes separados e sem infraestrutura como código (IaC).

Mais informações estão disponíveis em [Segurança e privacidade](docs/seguranca-e-privacidade.md).

## Equipe e contribuições

Projeto desenvolvido pelo **Grupo 6 da Escola da Nuvem**, com oito integrantes.

| Integrante | Frente e principais contribuições |
|---|---|
| Daniel Villegas | Fluxos de atendimento e voz: desenho do fluxo ponta a ponta, publicação dos fluxos de chat e voz em pt-BR, protocolo, fila Agente N1, prioridade de urgência e atributos para atendimento e métricas. |
| Jéssica Viana | Bot e IA generativa: Lex, prompts e agentes de IA no Q in Connect, ferramenta `Escalate` personalizada, Lambdas e DynamoDB de protocolo e agendamento, análise de logs no CloudWatch, integração do widget de chat, testes e organização da squad. |
| Ana Paula Tavares Lopes | Conversação e linguagem natural: intenções `BuscarPorLocalidade` e `AgendarConsulta` no Lex, frases de exemplo, slots de especialidade, cidade, data e horário, confirmação de agendamento e demonstrações de chat e voz com Jéssica. |
| Lucivaldo Junior | Cloud, dados e portal web: desenvolvimento do site Med+ Saúde, integração da simulação de chat, provisionamento do S3, estruturação da base de conhecimento do Q in Connect e governança de dados. |
| Camila Landy Fernandes de Oliveira | Dados, métricas e QA: configuração inicial do Customer Profiles, testes integrados de chat, voz e transferência e dashboard de TMA e volume. |

Também fizeram parte do grupo: **Rebeca Espinoza Alves, Felipe Henrique Souza e Elizabeth Silva do Nascimento**.

A equipe trabalhou de forma colaborativa, com participação de diferentes integrantes em atividades de fluxos, prompts, testes e documentação.

### Contribuições neste repositório

Além da implementação e dos testes realizados no ambiente de demonstração, este repositório reúne:

- Testes automatizados das funções Lambda.
- Script para sanitização de exports antes da publicação.
- Exports sanitizados dos fluxos do Amazon Connect.
- Prompts e schema da ferramenta personalizada.
- Documentação técnica e diagramas da solução.

## Estrutura do repositório

```text
├── .github/
│   └── workflows/
│       └── ci.yml                       # Pipeline de CI no GitHub Actions
├── dados/
│   └── beneficiarios-ficticios.md       # Dados e perfis fictícios para demonstração
├── docs/
│   ├── evidencias/                      # Prints, dashboards e evidências de execução/testes
│   ├── apresentacao.md                  # Material de apresentação do projeto
│   ├── arquitetura.md                   # Arquitetura, fluxos e integrações AWS
│   ├── conformidade.md                  # Conformidade e diretrizes aplicáveis
│   ├── licoes-aprendidas.md             # Lições aprendidas e resoluções durante o projeto
│   ├── seguranca-e-privacidade.md       # Segurança, privacidade e boas práticas
│   └── testes-e-resultados.md           # Cenários de teste e resultados obtidos
├── fluxos-connect/
│   ├── fila-da-iara.json                # Export sanitizado do fluxo da fila da Iara
│   ├── iara-fluxo-principal.json        # Export sanitizado do fluxo principal do Connect
│   ├── sussurro-iara.json               # Export sanitizado do fluxo de sussurro ao agente
│   └── README.md                        # Instruções antes da importação dos fluxos
├── lambdas/
│   ├── agendamento/
│   │   └── lambda_function.py           # Função Lambda de agendamento
│   ├── protocolo/
│   │   └── lambda_function.py           # Função Lambda de consulta/registro de protocolo
│   └── tests/
│       └── test_lambdas.py              # Testes automatizados das funções Lambda
├── prompts/
│   ├── ferramenta-escalate.schema.json  # Schema da ferramenta de escalonamento
│   ├── iara-chat.v5.yaml                # Prompt do agente para canal de chat
│   └── iara-voz.v5.yaml                 # Prompt do agente para canal de voz
├── scripts/
│   ├── flow_to_mermaid.py               # Conversão de fluxos para diagramas Mermaid
│   ├── gerar_pdfs.py                    # Geração de PDFs a partir da documentação
│   └── sanitizar_export.py              # Sanitização de exports antes da publicação
├── .gitignore                           # Arquivos e diretórios ignorados pelo Git
├── LICENSE                              # Licença de uso do repositório
└── README.md                            # Documentação principal do projeto
```

Para reproduzir a solução em outra conta AWS, consulte primeiro [docs/arquitetura.md](docs/arquitetura.md). Antes de importar os fluxos, leia também [fluxos-connect/README.md](fluxos-connect/README.md), pois os identificadores específicos da conta foram substituídos por marcadores nos exports publicados.

## Tecnologias utilizadas

- **Atendimento e comunicação:** Amazon Connect, Contact Lens, Customer Profiles e Agent Workspace.
- **Inteligência artificial:** Amazon Lex V2 e Amazon Q in Connect.
- **Backend:** AWS Lambda (Python).
- **Persistência e armazenamento:** Amazon DynamoDB e Amazon S3.
- **Monitoramento:** Amazon CloudWatch Log Analytics.
- **Testes:** Pytest e Moto.
- **Documentação:** Markdown e Mermaid.
- **Frontend e portal web:** Angular, HTML, CSS, JavaScript/TypeScript e GitHub Pages.

## Aviso

Este é um projeto acadêmico desenvolvido para fins de estudo e demonstração. A Med+ Saúde é fictícia. Médicos, beneficiários e telefones utilizados são dados inventados. A solução não realiza atendimentos reais e não deve ser utilizada como orientação médica.

---

## In English

**Iara** is an omnichannel virtual assistant (chat and voice) built with Amazon Connect for a fictional health insurance provider.

It identifies beneficiaries through Amazon Connect Customer Profiles, uses Amazon Lex V2 for intent recognition and triage, and an Amazon Q in Connect AI agent to understand requests and search a medical directory stored in Amazon S3.

Appointments are processed by AWS Lambda and stored in DynamoDB, with validation to prevent duplicate time slots. When human assistance is needed, Amazon Connect transfers the interaction to an agent with relevant context. Urgent symptoms can trigger priority-based escalation.

This academic group project was developed by eight students as part of Escola da Nuvem's Amazon Connect extension course, Case 1, and delivered on November 23, 2026.
