# Conformidade (Brasil)

> Resumo técnico para o projeto, **não é parecer jurídico**. Confira os textos oficiais antes de usar em produto real.

| Norma | O que exige | Como o projeto atende |
|---|---|---|
| **LGPD** (Lei 13.709/2018) | Dado de saúde é **sensível** (art. 5º, II); tratamento apenas nas hipóteses do art. 11; operadora não pode usar dado de saúde para seleção de risco | Coleta mínima; sintoma só direciona a especialidade; confirmação só com consentimento; em produção: mascarar dados sensíveis, controle de acesso e retenção |
| **ANS – RN 623/2024** (vigente desde 01/07/2025, substituiu a RN 395/2016) | Protocolo informado no início do atendimento, em qualquer canal; canais presencial, telefônico e virtual 24 h; resposta imediata em urgência/emergência | Protocolo na 1ª frase (Lambda); chat e voz 24 h; fila de urgência com prioridade 1 |
| **Decreto 13.135/2026 – novo SAC** (vigente desde 02/11/2026, revogou o 11.034/2022) | IA permitida desde que **não impeça** o atendimento humano; humano das 8 h às 20 h e opção de atendente em todos os níveis; máx. 5 níveis; idosos com atendimento prioritário; urgência com risco → humano a qualquer hora | Sem labirinto de menus; "quero atendente" funciona em qualquer ponto; atendimento humano **24 h**; cancelamento já no 1º nível; transbordo com contexto (não repetir informação); urgência → prioridade 1 |
| **HIPAA (EUA)** | Aparece nos cursos AWS | Só referência internacional; no Brasil vale a LGPD |

> Os requisitos acima foram levantados pela equipe durante o projeto (nov/2026). Valide a vigência e o texto atual nas fontes oficiais (Planalto, ANS) antes de citar em outro contexto.
