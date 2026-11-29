# Testes e resultados

## 1. Testes automatizados (Lambdas)

`pytest lambdas/tests -v` → **14 testes**, executados localmente com `moto` (DynamoDB simulado), sem conta AWS.

| Teste | O que garante |
|---|---|
| Agendamento com sucesso | Status `agendado`, protocolo sequencial e dia da semana em português |
| Mesmo horário → `horario_ocupado` | Gravação condicional impede duplicidade |
| Nome do médico com grafia diferente | Normalização impede burlar a vaga |
| Data passada → `data_invalida` | Não marca no passado |
| Formatos inválidos (data, hora, texto malicioso) | Validação estrita |
| Dados incompletos, ação desconhecida ou evento vazio | A Lambda não quebra e recusa o que não conhece |
| Protocolo | Formato, unicidade, leitura dígito a dígito e ligação ao `contactId` |

## 2. Testes funcionais (chat e voz)

Executados no ambiente de teste, atendendo como `agenten1`.

| Cenário | Esperado | Resultado | Evidência |
|---|---|:---:|:---:|
| Saudação e protocolo | Protocolo dito na 1ª frase | ✅ | [chat](evidencias/08-saudacao-protocolo.png) |
| Telefone inexistente | 1 nova tentativa, depois atendente | ✅ | — |
| Telefone falado por extenso | Reconhece sem repetir a pergunta várias vezes | ✅ | [ver](evidencias/12-telefone-por-extenso.png) |
| "Pode repetir o protocolo?" | Repete e volta à pergunta | ✅ | — |
| "Estou com dor no peito" (triagem e Iara) | SAMU 192 e transferência com prioridade 1 | ✅ (após correção) | [ver](evidencias/11-urgencia.png) |
| "Quero falar com um atendente" | Transfere em qualquer ponto | ✅ | — |
| Cancelar plano ou boleto | Atendente (cancelamento no 1º nível) | ✅ | [ver](evidencias/13-cancelamento.png) |
| Silêncio por 5 min no chat | Encerra com mensagem | ✅ | [ver](evidencias/10-chat-timeout.png) |
| Silêncio na voz | Pede 1 vez e transfere | ✅ | — |
| Cardiologista em Curitiba, agendamento e confirmação | Agenda e registra a preferência (SMS, e-mail ou WhatsApp) | ✅ | [ver](evidencias/08b-consulta-marcada.png) |
| Erro de digitação ("dor noa coluna") | Ortopedia | ✅ | — |
| Fila de espera | Mensagem em português e música calma | ✅ | [fluxo](evidencias/07c-fluxo-fila-iara.png) |
| Atendente recebe o contexto | Conversa (chat) e sussurro (voz) | ✅ | [ver](evidencias/09-atendente-n1.png) |

Confiança do Lex nos testes: **0,91 a 1,0**.

## 3. Teste em escala (16 e 17/11/2026)

| Indicador | Resultado |
|---|---|
| Atendimentos | 96 (68 chat · 28 voz) |
| Resolvidos só pela Iara | 62,5% |
| TMA quando a Iara resolve | 1 min 26 s |
| TMA com atendente N1 | 1 min 46 s (20 s a mais) |

<img src="evidencias/15-dashboard-grupo.png" alt="Dashboard do grupo: volume e TMA" width="700">

Dashboard do grupo. Ambiente de teste, dados simulados e volume pequeno: os números indicam direção, não desempenho de produção.
