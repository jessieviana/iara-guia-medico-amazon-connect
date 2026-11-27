# O que a gente aprendeu

- **A automação precisa saber a hora de parar.** O teste em que "dor no peito" virou Ortopedia mudou o desenho: urgência ganhou intenção própria, prioridade 1 na fila e orientação de SAMU.
- **O modelo propõe, o fluxo executa, a Lambda valida.** Modelo erra dia da semana e pode dizer "agendado" sem ter agendado. Data, horário e vaga única ficam em código.
- **Return to Control só entrega ao fluxo os parâmetros de entrada da ferramenta.** Se o fluxo precisa de um campo (motivo, resumo), ele tem que estar no schema. Perdemos um tempo achando isso.
- **Versione o que muda comportamento** (bot, agentes, fluxo) e aponte sempre para a versão publicada, nunca para o rascunho.
- **Lex para o que é regra, agente de IA para o que é conversa.** Os dois juntos funcionaram melhor do que qualquer um sozinho.
- **Voz para idosos é outro produto.** Frases curtas, números por extenso, mais tempo de silêncio, confirmar antes de agir, nada de menu.
- **Guardar `resultado` e `motivo` em atributos de contato desde o começo** foi o que permitiu medir quanto a Iara resolve sozinha.
- **Dados fictícios desde o primeiro dia**, mais um script para limpar os exports, evitaram vazar ID e ARN no GitHub.
- **A conformidade entrou como requisito do produto** (protocolo, atendimento humano, atendente em qualquer passo), e não como checklist no final.
