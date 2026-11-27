# Iara: guia médico por chat e voz no Amazon Connect

Assistente virtual de uma operadora de saúde fictícia (Med+ Saúde). O beneficiário fala ou escreve o que precisa, a Iara acha o médico no Guia Médico, agenda a consulta e, quando não resolve, passa para um atendente com o contexto já na tela.

Projeto em grupo (8 pessoas) do curso de extensão em Amazon Connect da Escola da Nuvem, Case 1. Entregue em 23/11/2026.

[![Vídeo da apresentação](https://img.youtube.com/vi/dI8Z_fwjyCo/hqdefault.jpg)](https://www.youtube.com/watch?v=dI8Z_fwjyCo)

[Vídeo da apresentação e demo](https://www.youtube.com/watch?v=dI8Z_fwjyCo) · [Arquitetura](docs/arquitetura.md) · [Fluxo de contato](docs/fluxo-de-contato.md) · [Testes](docs/testes-e-resultados.md) · [Segurança](docs/seguranca-e-privacidade.md)

## Equipe e contribuições

A Iara é um projeto do Grupo 6 da Escola da Nuvem, feito em equipe de oito pessoas. Na prática todo mundo passou por várias partes para praticar (fluxo, prompts, testes), então a tabela mostra o que cada pessoa assumiu mais de perto.

| Pessoa | Frente | O que fez | LinkedIn |
| --- | --- | --- | --- |
| Daniel Villegas | Fluxos de atendimento e voz | Desenhou o esboço do fluxo ponta a ponta, iniciou o fluxo de voz em linguagem natural para o público idoso e publicou o fluxo de chat e voz em pt-BR, com protocolo, fila AgenteN1, urgência com prioridade e atributos de motivo e resultado para o atendente e as métricas. | [LinkedIn](https://www.linkedin.com/in/vdaniel07/) |
| Jéssica Viana | Bot, IA generativa e governança | Bot Lex de triagem, agentes de IA da Iara no Q in Connect, Lambdas e DynamoDB de protocolo e agendamento, depuração pelo CloudWatch, widget do site, organização da squad no Trello e demonstrações com a Ana Paula (detalhes abaixo). | [jessieviana](https://linkedin.com/in/jessieviana) |
| Ana Paula Tavares Lopes | Conversação e linguagem natural | Intenções `BuscarPorLocalidade` e `AgendarConsulta` no Lex: frases de exemplo em linguagem natural, slots de especialidade, cidade, data e horário e a confirmação do agendamento. Conduziu com a Jéssica as demonstrações de chat e voz. | [LinkedIn](https://www.linkedin.com/in/aptlopes/) |
| Lucivaldo Junior | Cloud, dados e portal web | Desenvolveu o site Med+Saúde conforme os requisitos do documento oficial do Case 1, conectando a simulação do chat online e reunindo a documentação do grupo. Na Frente C, provisionou o S3 (`dados-guia-medico`), estruturou a base de conhecimento única para o Q in Connect e cuidou da governança de dados compatível com a LGPD. | [LinkedIn](https://www.linkedin.com/in/lucivaldojr/) |
| Camila Landy Fernandes de Oliveira | Análise de dados, métricas e QA | Configurou inicialmente o Customer Profiles com os perfis de demonstração, que permitem à Iara identificar o beneficiário pelo telefone. Responsável pelos testes integrados de chat, voz e transbordo para o atendente e pelo dashboard de TMA e volume. | [LinkedIn](https://www.linkedin.com/in/camila-landy-fernandes-de-oliveira/) |

### O que fizemos em detalhes

- O bot Lex de triagem, as intenções e os sinônimos de especialidade (as intenções de busca e agendamento são da Ana Paula).
- Ajustes na base do Guia Médico no S3 e na base de conhecimento do Q in Connect (a estrutura foi do Lucivaldo e os dados dos médicos, do Felipe).
- Os prompts e a configuração dos agentes da Iara no chat e na voz, usando o tipo de agente orquestrador de self-service do Q in Connect, e a ferramenta `Escalate` personalizada.
- As tabelas do DynamoDB (agendamentos e protocolos) e a Lambda de protocolo.
- Cadastro e ajustes de beneficiários de teste no Customer Profiles, a partir da configuração inicial da Camila.
- Parte do fluxo de contato, que o Daniel fez o esboço ponta a ponta e refinou depois, e o fluxo de fila da Iara.
- A análise dos erros nos logs do CloudWatch durante os testes.
- Administração da instância do Connect e integração do widget de chat e da chamada pela web.
- Testes de ponta a ponta no chat e na voz, atendendo como agente N1.
- Neste repositório: testes automatizados das Lambdas, script de sanitização dos exports e a documentação.

## O que a Iara faz

- Atende no chat e no telefone com o mesmo fluxo de contato.
- Dá o protocolo logo na primeira mensagem (na voz, número por número).
- Pede o telefone, acha o cadastro no Customer Profiles e chama a pessoa pelo nome. Se o número vem errado, dá uma segunda chance.
- Entende pedidos como "médico de osso em Curitiba" ou "batedeira no coração", consulta a base do Guia Médico e oferece horários.
- Confirma o dia e o horário antes de agendar. O agendamento é gravado por uma Lambda no DynamoDB, que não deixa marcar dois no mesmo horário.
- Se a pessoa relata algo grave (dor forte no peito, por exemplo), orienta ligar para o SAMU 192 e transfere para o atendente humano com prioridade 1.
- Se não resolve, ou se a pessoa pede um atendente, transfere para a fila. No chat o atendente vê a conversa; na voz ouve um resumo (nome, protocolo, motivo) antes de falar.

## Como funciona

```mermaid
flowchart LR
    B([Beneficiário]) -->|chat ou voz| C[Amazon Connect<br/>fluxo de contato]
    C --> L1[Lambda protocolo] --> D1[(DynamoDB)]
    C --> CP[(Customer Profiles)]
    C --> LX[Lex bot-G6<br/>triagem]
    C --> QA[Q in Connect<br/>agente de IA]
    QA --> S3[(S3<br/>Guia Médico)]
    C --> L2[Lambda agendamento] --> D2[(DynamoDB)]
    C -->|transbordo| N1[Atendente N1]
```

O Lex cuida do que precisa ser previsível: pedir telefone, detectar urgência, pedir atendente, "outro assunto" (boleto, cancelamento). O agente de IA do Q in Connect cuida da conversa: entender sintoma, cidade e data, e busca na base. Quando o agente decide agendar ou transferir, ele devolve a ação ao fluxo (Return to Control), e o fluxo chama a Lambda ou a fila. Quem grava no banco é a Lambda, depois de validar a data, o horário e os campos. O modelo nunca escreve direto.

## Problemas que apareceram e como resolvemos

**"Dor no peito" caía em Ortopedia.** Num teste, o sinônimo "peito" empurrava a frase para a especialidade errada. Tirei o sinônimo, criei uma intenção própria de urgência no Lex e passamos a transferir com prioridade 1.

**Urgência dita à Iara não ganhava prioridade.** O fluxo lia `escalationReason`, mas a ferramenta `Escalate` padrão do agente não tem esse campo. Só os parâmetros de entrada de uma ferramenta Return to Control viram atributos de sessão do Lex. O Daniel trocou pela `Escalate` personalizada, com schema (em `prompts/`).

**Na voz, a Iara falava em inglês só na hora de transferir para o atendente** O fluxo não criava a sessão do Q in Connect com o nosso agente, então nesse trecho valia o agente padrão. Passei o ARN da versão publicada do agente da Iara em um atributo (`agenteArn`) e o repassei ao Lex.

**Na voz, o telefone era pedido quatro vezes.** Deixamos o slot de telefone como não obrigatório e aumentamos os tempos de silêncio, porque quem tem mais idade, fala devagar.

**O atendente da voz não via nada.** Não existe transcrição na hora da transferência, então o Daniel criou um fluxo de sussurro que fala nome, protocolo, motivo e resumo antes da conversa.

## Resultados dos testes

Testes de 16 e 17/11/2026, ambiente de teste, dados simulados:

| | |
|---|---|
| Atendimentos | 96 (68 chat, 28 voz) |
| Resolvidos só pela Iara | 62,5% |
| TMA quando a Iara resolve | 1 min 26 s |
| TMA com atendente N1 | 1 min 46 s |

Volume pequeno, então vale como direção e não como número de produção.

## Melhorias que sugerimos

Estes pontos ficaram fora porque não faziam parte do escopo de entrega do Case 1. Para uma versão de produção, nós faríamos:
- A identificação é só pelo telefone. Em produção precisaria de um segundo fator (OTP), senão qualquer pessoa que souber o número de um titular ouviria o nome dele.
- A Iara pergunta como a pessoa quer a confirmação (SMS, e-mail, WhatsApp) mas só registra a preferência. O envio não foi implementado.
- A redação de dados pessoais do Contact Lens está desligada, e a voz não é gravada.
- Tudo foi feito na mesma conta, sem ambientes separados e sem infraestrutura como código.

Mais detalhe em [`docs/seguranca-e-privacidade.md`](docs/seguranca-e-privacidade.md).

## Rodando os testes

As Lambdas têm 14 testes que rodam sem conta AWS (usam o `moto`):

```bash
pip install boto3 "moto[dynamodb]" pytest
pytest lambdas/tests -v
```

Eles cobrem agendamento com sucesso, horário ocupado, mesma vaga com grafia diferente, data passada, formatos inválidos, campos faltando e o formato do protocolo.

## Estrutura

```
lambdas/            agendamento e protocolo, com testes
fluxos-connect/     export sanitizado do fluxo principal, da fila e do sussurro
prompts/            prompts V5 do agente (chat e voz) e schema da Escalate
docs/               arquitetura, fluxo, segurança, testes, conformidade, PDFs
dados/              perfis de teste, todos fictícios
scripts/            sanitizar_export.py (tira IDs e dados antes de publicar)
```

Para reproduzir em outra conta, siga o passo a passo de [`docs/arquitetura.md`](docs/arquitetura.md) e leia [`fluxos-connect/README.md`](fluxos-connect/README.md) antes de importar o fluxo (os IDs viraram marcadores).

## Tecnologias

Amazon Connect (fluxos, filas, Customer Profiles, Contact Lens, Agent Workspace), Amazon Lex V2, Amazon Q in Connect, AWS Lambda (Python), DynamoDB, S3, CloudWatch Logs.

## Créditos

Grupo 6, Escola da Nuvem: Daniel Villegas, Rebeca Espinoza Alves, Ana Paula Tavares Lopes, Lucivaldo Junior, Felipe Henrique Souza, Camila Landy Fernandes de Oliveira, Elizabeth Silva do Nascimento e Jéssica Viana. Contribuição de cada pessoa na seção [Equipe e contribuições](#equipe-e-contribuições).

## Aviso

Projeto realizado para fins acadêmicos. Med+ Saúde não existe, e médicos, beneficiários e telefones são inventados. Nada aqui é orientação médica.

## In English

Omnichannel (chat + voice) virtual assistant built on Amazon Connect for a fictional health insurer. It identifies the caller by phone (Customer Profiles), triages intent with Lex, searches a doctor directory through a Q in Connect AI agent, books appointments through Lambda and DynamoDB, and hands off to a human agent with context. Urgent symptoms are escalated with priority 1.
