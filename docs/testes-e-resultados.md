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
| Saudação e protocolo | Protocolo dito na 1ª frase | ✅ | [ver](evidencias/08-saudacao-protocolo.png) |
| Telefone inexistente | 1 nova tentativa, depois atendente | ✅ | [ver](evidencias/08c-telefone-inexistente.png) |
| Telefone falado por extenso | Reconhece sem repetir a pergunta várias vezes | ✅ | [ver](evidencias/12_entende%20como%20voce%20fala.png) |
| "Pode repetir o protocolo?" | Repete e volta à pergunta | ✅ | [ver](evidencias/08d-repetir-protocolo.png) |
| "Estou com dor no peito" (triagem e Iara) | SAMU 192 e transferência com prioridade 1 | ✅ (após correção) | [ver](evidencias/11_urgencia.png) |
| "Quero falar com um atendente" | Transfere em qualquer ponto | ✅ | [ver](evidencias/08e-falar-com-atendente.png) |
| Cancelar plano ou boleto | Atendente (cancelamento no 1º nível) | ✅ | [ver](evidencias/13_cancelamento%20primeiro%20nivel.png) |
| Silêncio por 5 min no chat | Encerra com mensagem | ✅ | [ver](evidencias/10-chat-timeout.png) |
| Silêncio na voz | Pede 1 vez e transfere | ✅ | — |
| Cardiologista em Curitiba, agendamento e confirmação | Agenda e registra a preferência (SMS, e-mail ou WhatsApp) | ✅ | [ver](evidencias/08b_confirmacao_lgpd.png) |
| Dor na lombar | Triagem no chat | ✅ | [ver](evidencias/08a_print1_dor_na_lombar_chat.png) |
| Erro de digitação ("dor noa coluna") | Ortopedia | ✅ | [ver](evidencias/08f-erro-digitacao.png) |
| Fila de espera | Mensagem em português e música calma | ✅ | [fluxo](evidencias/07c-fluxo-fila-iara.png) |
| Atendente recebe o contexto | Conversa (chat) e sussurro (voz) | ✅ | [chat](evidencias/09-atendente-n1.png) · [fluxo](evidencias/07d-fluxo-sussurro-iara.png) |

Confiança do Lex nos testes: **0,91 a 1,0**.

## 3. Dashboard
Confira os resultados obtidos em 16 e 17/11 [dashboard](https://github.com/jessieviana/iara-guia-medico-amazon-connect/blob/main/docs/evidencias/15-dashboard-grupo.png)
