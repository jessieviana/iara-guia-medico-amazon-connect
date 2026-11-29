# Evidências

Registros do projeto Iara (Amazon Connect, Grupo 6), na ordem de construção.

## 1. Planejamento

### 1.1 Trello
<img src="00-trello-organizacao.png" width="700">
Organização das tarefas do grupo.

### 1.2 Esboço
<img width="705" height="1260" alt="GM_-_Fluxo_Chat_online_(esbo_C3_A7o) drawio" src="https://github.com/user-attachments/assets/fe1d5a9b-12e3-46f4-8988-6bde6846c73c" />


Primeira ideia do fluxo de chat online.

## 2. Configuração

### 2.1 Instância
<img src="01-instancia-connect.png" width="700">

Amazon Connect criada e ativa.

### 2.2 Fila AgenteN1
<img src="02-fila-agente-n1.png" width="700">

Transbordo para atendimento humano, 24x7.

### 2.3 Bot de triagem
<img src="03a-bot-triagem.png" width="700">

Reconhece o que o cliente precisa.

### 2.4 Bot da Iara
<img src="03b-bot-iara.png" width="700">

Leva a conversa ao Q in Connect.

### 2.5 Bot de telefone
<img src="03c-bot-telefone.png" width="700">

Capta o celular do titular.

### 2.6 Agentes de IA
<img src="04-agentes-ia.png" width="700">

Um para chat e outro para voz.

### 2.7 Base do Guia Médico
<img src="14_base%20s3.png" width="700">

Informações consultadas pela Iara.

### 2.8 DynamoDB
<img src="05-dynamodb-tabelas.png" width="700">

Tabelas de protocolos e agendamentos.

### 2.9 Lambdas
<img src="06a-lambdas-lista.png" width="700">

As duas funções do projeto.

### 2.10 Lambda de agendamento
<img src="06b-lambda-agendamento.png" width="700">

Registra a consulta.

### 2.11 Lambda de protocolo
<img src="06c-lambda-protocolo.png" width="700">

Gera o número do atendimento.

## 3. Fluxos

### 3.1 Fluxos publicados
<img src="07a-fluxos-publicados.png" width="700">

Lista dos fluxos ativos.

### 3.2 Fluxo principal
<img src="07b-fluxo-principal.png" width="900">

Atendimento por chat e voz.

### 3.3 Fila da Iara
<img src="07c-fluxo-fila-iara.png" width="700">

O que acontece durante a espera.

### 3.4 Sussurro
<img src="07d-fluxo-sussurro-iara.png" width="500">

Informações para o atendente.

## 4. Testes

### 4.1 Saudação
<img src="08-saudacao-protocolo.png" width="300">

A Iara informa o protocolo.

### 4.2 Triagem
<img src="08a_print1_dor_na_lombar_chat.png" width="300">

Cliente com dor na lombar.

### 4.3 Confirmação
<img src="08b_confirmacao_lgpd.png" width="300">

Escolha de como receber os dados.

### 4.4 Telefone inexistente
<img src="08c-telefone-inexistente.png" width="300">

A Iara pede o número de novo.

### 4.5 Repetir protocolo
<img src="08d-repetir-protocolo.png" width="300">

O número é informado novamente.

### 4.6 Pedido de atendente
<img src="08e-falar-com-atendente.png" width="300">

A Iara anuncia a transferência.

### 4.7 Erro de digitação
<img src="08f-erro-digitacao.png" width="300">

O pedido é entendido mesmo assim.

### 4.8 Atendente N1
<img src="09-atendente-n1.png" width="700">

Visão de quem recebe o contato.

### 4.9 Sem resposta
<img src="10-chat-timeout.png" width="300">

O chat encerra após 5 minutos.

### 4.10 Urgência
<img src="11_urgencia.png" width="300">

Cliente relata um caso urgente, recebe orientação e já é imediatamente transferido para um Atendente com prioridade 1.

### 4.11 Fala natural
<img src="12_entende%20como%20voce%20fala.png" width="300">

Telefone informado por extenso.

### 4.12 Cancelamento
<img src="13_cancelamento%20primeiro%20nivel.png" width="300">

Cliente pede para cancelar o plano.

## 5. Resultados

### 5.1 Dashboard do grupo
<img src="15-dashboard-grupo.png" width="700">

Volume e tempo médio de atendimento, em ambiente de teste.
