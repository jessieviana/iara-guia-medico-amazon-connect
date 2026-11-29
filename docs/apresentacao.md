# Apresentação (pitch de 10 minutos)

▶️ Vídeo: <https://youtu.be/dI8Z_fwjyCo)>

## Roteiro dos slides

| # | Slide | Mensagem |
|---|---|---|
| 1 | Capa | Iara atende no chat e no telefone, a qualquer hora |
| 2 | O problema | Dona Maria (72) e o neto Lucas: menu, fila, endereço num papel; novo Decreto do SAC |
| 3 | A solução | Fluxo inteiro: protocolo, identificação, triagem, Iara, transbordo |
| 4 | Como a Iara entende | Lex faz a triagem ("dor na lombar" → Ortopedia) |
| 5 | Demo 1 | Chat (Lucas) |
| 6 | Base do Guia Médico | S3 → Q in Connect; atualizar médicos = atualizar o arquivo |
| 7 | Seu Carlos | Número de telefone dito por extenso |
| 8 | Demo 2 | Voz (ligação) |
| 9 | Transbordo | Atendente recebe contexto; ninguém repete nada |
| 10 | Decreto do SAC | Quatro pontos de conformidade |
| 11 | Segurança e LGPD | Mínimo de dados, consentimento |
| 12 | Testes e dashboard | TMA, volume, sentimento |
| 13 | Impacto | Antes × depois |
| 14 | Quem a Iara já atendeu | Dona Maria e Lucas, Seu Carlos, Dona Josefa |
| 15 | Próximos passos | Envio real do protocolo e confirmação de agendamento por SMS, E-mail e WhatsApp |

## Diferenciais

- Voz natural para idosos (sem "digite 1"), interrupção permitida, números por extenso.
- Confirmação antes de agendar (evita marcação errada por voz).
- Transbordo com contexto e prioridade 1 para urgência.
- Atendimento humano 24 h (o decreto exige das 8h às 20h).
- Linguagem do beneficiário: sinônimos e sintomas ("médico de osso" → Ortopedia, "batedeira" → Cardiologia, "meu bebê precisa de um médico" → Pediatria).

## FAQ

**Como o bot sabe quais médicos existem?** 
O bot não guarda médicos. Ele consulta o Q in Connect, que lê a base no S3. Para atualizar, basta atualizar o arquivo.

**Como o bot se conecta ao Q?** 
Pela intenção `AMAZON.QInConnectIntent` (agente de IA do Amazon Connect), que permite perguntas abertas consultando a base.

**Por que Lex e agente de IA?** 
Lex para regras fixas (urgência, atendente, outro assunto); IA generativa para a conversa.

**Por que só duas especialidades na demo?** 
A base tem 17. Os dois cenários do case (cardiologista no chat, ortopedista na voz) bastam para demonstrar; ampliar é cadastrar valores no slot, sem mudar a arquitetura.

**E a segurança?** 
Veja [seguranca-e-privacidade.md](seguranca-e-privacidade.md): validação em código, falha segura, mínimo de dados, e lacunas assumidas (OTP, redação de PII).

**E a conformidade?** 
Veja [conformidade.md](conformidade.md).
