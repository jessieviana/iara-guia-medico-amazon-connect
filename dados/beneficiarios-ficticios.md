# Beneficiários de teste (dados 100% fictícios)

Perfis criados no **Amazon Connect Customer Profiles** para as demonstrações. Nenhum dado real de pessoa
ou plano. Os telefones `419000000xx` são inválidos de propósito.

> Regra do telefone: o Customer Profiles guarda o número em dois campos, porque cada canal o entrega em um formato.
> - `PhoneNumber` = `+55DDDNUMERO` (busca da **voz**, número de origem em E.164)
> - `MobilePhoneNumber` = `DDDNUMERO` (busca do **chat**; o bot devolve só os dígitos)

| Persona | Canal | Cenário | Telefone (chat) | Cidade | Plano |
|---|---|---|---|---|---|
| Dona Maria (com o neto Lucas) | chat | cardiologista em Curitiba (Dra. Ana Carolina Silva) | 41900000001 | Curitiba/PR | Med+ Sênior Prata |
| Seu Carlos | voz | ortopedista em Belém (dor no joelho / "no espinhaço") | 91900000002 | Belém/PA | Med+ Sênior Prata |
| Dona Josefa | chat/voz | pede atendente / assunto fora do guia (boleto) | 71900000003 | Salvador/BA | Med+ Básico |

Teste extra de cobertura: Dona Josefa (Med+ Básico) pedindo cardiologista em São Paulo. O médico dessa cidade
não atende o plano Básico, então a Iara deve avisar.

Atributos personalizados usados: `tratamento`, `plano`, `acompanhante`.
