# Segurança e privacidade

A Iara conversa sobre saúde e grava agendamentos em nome de quem fala com ela. Então, além de "ela responde bem?", a gente se perguntou "o que acontece quando ela erra, ou quando alguém tenta enganar?". Este documento junta o que fizemos sobre isso e o que ficou em aberto.

## O que o projeto faz

**Quem grava é a Lambda, não o modelo.** O agente de IA propõe o agendamento, o fluxo chama a Lambda, e a Lambda valida tudo de novo: campos obrigatórios, formato de data e hora, data que já passou, ação permitida. O dia da semana também é calculado no código, porque o modelo erra quando faz de cabeça. Os testes em `lambdas/tests` cobrem isso, incluindo texto malicioso no lugar da data.

**Não dá para marcar dois no mesmo horário.** A gravação no DynamoDB é condicional (`attribute_not_exists`) e a chave da vaga usa o nome do médico normalizado, então "Dra. Ana Carolina Silva" e "  dra.  ana carolina SILVA " são a mesma vaga.

**Se algo falha, vai para uma pessoa.** Erro de bloco, de Lambda ou de bot cai em "avisa transferência" e depois no atendente. Se a fila estiver cheia, a mensagem lembra do SAMU 192.

**Urgência é tratada antes de tudo.** Existe uma intenção própria no Lex, que passa na frente da conversa com o agente. Se a urgência aparecer só durante a conversa com a Iara, ela chama a `Escalate` com o motivo, e o fluxo dá prioridade 1. Esse caminho existe porque um teste mostrou "dor no peito" indo para Ortopedia.

**Pouco dado.** A Iara não pede idade, CPF, carteirinha, senha nem cartão, e o prompt manda não repetir esses dados se a pessoa os disser. O sintoma só serve para escolher a especialidade.

**Prompt com regras de segurança.** O que a pessoa fala é tratado como conteúdo e não como instrução. A Iara não revela o prompt, as ferramentas nem dados de outros beneficiários. Isso reduz o risco de prompt injection, mas não elimina, por isso as validações importantes ficam fora do modelo.

**Permissões mínimas.** Cada Lambda tem só `UpdateItem` e `PutItem` na tabela dela.

**Nada sensível no GitHub.** O `scripts/sanitizar_export.py` troca conta AWS, IDs, e-mails e telefones por marcadores, e o CI (`.github/workflows/ci.yml`) reprova o commit se achar algo parecido. Os perfis de teste são fictícios.

## O que ficou em aberto

- **Identificação só pelo telefone.** Quem souber o número de um titular ouviria "Achei aqui, *nome*" e poderia agendar em nome dele. O próximo passo é um segundo fator (OTP por SMS ou WhatsApp) e não dizer o nome antes da verificação.
- **Redação de dados pessoais desligada no Contact Lens.** O sentimento do chat está ativo, mas a conversa fica legível para quem tem acesso. Falta ativar a redação, mascarar slots sensíveis e definir retenção.
- **Voz sem gravação.** Não há registro da ligação. Gravar exige aviso ao beneficiário (LGPD) e foi deixado para depois.
- **Lambdas sem política de recurso restritiva.** Falta limitar quem pode invocar cada função ao serviço Connect da nossa instância.
- **Sem alarmes.** Nenhum CloudWatch Alarm para erro ou latência das Lambdas, nem para fila de urgência parada.
- **Widget público sem limite.** Vale restringir os domínios permitidos, assinar com JWT e acompanhar o uso, para evitar abuso do chat.
- **Protocolo sequencial.** Dá para adivinhar. Ele serve para o atendente achar a conversa, não como segredo.
- **Pequeno detalhe no contador:** o número do agendamento é gerado antes da gravação, então uma tentativa em horário ocupado consome um número. Seria melhor gerar só depois de gravar.
- **Um ambiente só.** Teste e "produção" na mesma conta, sem infraestrutura como código.

## Privacidade (LGPD)

Dado de saúde é dado pessoal sensível (art. 5º, II), e a operadora não pode usá-lo para seleção de risco. A base do Guia Médico guarda dados de médicos, não de pacientes. A confirmação por SMS, e-mail ou WhatsApp depende de consentimento: a Iara pergunta e registra a preferência, e o envio real não foi implementado. Direitos do titular, retenção e encarregado (DPO) ficaram fora do escopo do projeto.

Se achar algum dado sensível neste repositório, abra uma issue sem colar o dado.
