# Testes e resultados

## 1. Testes automatizados (Lambdas)

`pytest lambdas/tests -v` → **14 testes**, rodam local com `moto` (DynamoDB simulado), sem conta AWS.

| Teste | O que garante |
|---|---|
| agenda com sucesso | status `agendado`, protocolo sequencial, dia da semana em português |
| mesmo horário → `horario_ocupado` | anti-duplicidade via gravação condicional |
| nome do médico com grafia diferente | normalização impede burlar a vaga |
| data passada → `data_invalida` | não marca no passado |
| formatos inválidos (data/hora impossíveis, texto malicioso) | validação estrita |
| dados incompletos / ação desconhecida / evento vazio | a Lambda nunca quebra e recusa o que não conhece |
| protocolo: formato, unicidade, falado dígito a dígito, ligação ao `contactId` | requisitos da ANS (protocolo) e da voz |

## 2. Testes funcionais (chat e voz)

Executados no ambiente de teste, atendendo como `agenten1`.

| Cenário | Esperado | Resultado |
|---|---|---|
| Saudação + protocolo (chat e voz) | Protocolo dito na 1ª frase | ✅ |
| Número de telefone inexistente | 1 nova tentativa (Loop) → depois atendente | ✅ |
| Telefone falado por extenso na voz | Reconhecido sem repetir a pergunta várias vezes | ✅ |
| "Pode repetir o protocolo?" | Repete e volta à pergunta | ✅ |
| "Estou com dor no peito" (triagem e dito à Iara) | SAMU 192 + transferência com prioridade 1 | ✅ (após correção) |
| "Quero falar com um atendente" em qualquer ponto | Transfere | ✅ |
| "Cancelar plano" / boleto | Atendente (cancelamento no 1º nível) | ✅ |
| Silêncio por 5 min | Encerra com mensagem | ✅ |
| Voz: silêncio | Pede 1× e transfere | ✅ |
| Cardiologista em Curitiba → agendar → confirmar por SMS/e-mail/WhatsApp | Agenda, registra preferência | ✅ |
| Erro de digitação ("dor noa coluna") | Ortopedia | ✅ |
| Fila de espera | Mensagem em português, música calma, sem inglês | ✅ |
| Atendente recebe conversa e contexto | Conversa (chat) / sussurro (voz) | ✅ |

Confiança do Lex nos testes: **0,91 a 1,0**.

## 3. Teste em escala (16 e 17/11/2026)
<img width="1700" height="1117" alt="image" src="https://github.com/user-attachments/assets/28ec1e5b-d440-4102-8a31-9ebc279b1e0a" />

<img width="1700" height="948" alt="image" src="https://github.com/user-attachments/assets/35d6e010-3551-4084-8a1d-4cba73aaed63" />

| Indicador | Resultado |
|---|---|
| Atendimentos | 96 (68 chat · 28 voz) |
| Resolvidos só pela Iara (`resultado = contido`) | 62,5% |
| TMA quando a Iara resolve | 1 min 26 s |
| TMA com atendente N1 | 1 min 46 s (≈ 20 s a menos com a Iara) |

Fonte: números apresentados pela equipe. Ambiente de teste, dados simulados, volume pequeno: indicam direção, não desempenho de produção. Como medir: painel de desempenho de filas e agentes + Pesquisa de contatos filtrando `resultado` e `motivo`.

## 4. Falhas encontradas (e o que mudou)

| Achado | Correção |
|---|---|
| "Dor no peito" ia para **Ortopedia** (sinônimo "peito") | Sinônimos removidos; `SinaisDeUrgencia` com confiança 1,0; fila de urgência com prioridade 1 |
| `motivoIara` / `resumoIara` vazios → urgência dita à Iara não ganhava prioridade 1 | A ferramenta `Escalate` padrão não tinha campos; trocada por **Escalate personalizada** (Return to Control com schema) |
| Iara respondia em **inglês** | Faltava criar a sessão do Q in Connect com o agente certo; fluxo passou a passar `agenteArn` dinâmico |
| Editar o bot pela tela simples desfazia configurações | Edição só pela configuração avançada + versões como ponto de restauração |
| Prompt afirmava "seu plano atende Cardiologia e Ortopedia" | Texto corrigido: a Iara não afirma cobertura que não está nos resultados |
| Atendente não via contexto na **voz** | Fluxo de **sussurro do agente** com nome, protocolo, motivo e resumo |
| Slot de telefone repetia a pergunta 4× na voz | Slot não obrigatório + timeouts maiores |
