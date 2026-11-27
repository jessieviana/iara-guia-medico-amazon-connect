# Evidências

Prints e esboços que documentam o projeto. **Antes de subir qualquer print:** conferir se não aparece ID de conta, ARN, e-mail, telefone real, nome de colega sem autorização ou dado pessoal (cortar/borrar).

## Já incluído

| Arquivo | O que mostra |
|---|---|
| `esboco-fluxo-voz.jpg` | Primeiro esboço (draw.io) do fluxo de voz, mostra a evolução até o fluxo final |

## Prints recomendados (nome sugerido → o que mostrar)

| Arquivo | Conteúdo |
|---|---|
| `01-demo-chat-cardiologia.png` | Chat: "batedeira no coração" → cardiologia → confirmação antes de agendar |
| `02-demo-voz-ortopedia.png` | Voz: fala natural → ortopedista (se houver só áudio, deixe o link do vídeo) |
| `03-agente-n1-contexto.png` | Agent Workspace: conversa, protocolo e motivo chegando ao atendente |
| `04-urgencia-prioridade1.png` | Contato com prioridade 1 e `motivoIara = urgencia` (Pesquisa de contatos → atributos) |
| `05-lex-inspecionar.png` | Painel "Inspecionar" do Lex: intenção, confiança e slot resolvido |
| `06-dashboard-tma-volume.png` | Painel "G6 – Guia Médico (TMA e volume)" |
| `07-contact-lens-sentimento.png` | Sentimento por conversa no chat |
| `08-base-guia-medico.png` | Base no S3 / Q in Connect (sem nome de bucket visível) |
| `09-fluxo-designer.png` | Designer do fluxo completo (sem ARNs expostos) |
| `10-dynamodb-agendamento.png` | Item gravado (`VAGA#...`) mostrando a chave única |

Dica: PNG, largura máx. 1600 px, e uma legenda de uma linha no `docs/testes-e-resultados.md`.
