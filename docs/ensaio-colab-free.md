# Ensaio do Colab · 26 de novembro de 2026

Os [dois notebooks](../notebooks/) vieram do pacote validado em Jupyter nos dois computadores. O ZIP conferiu com o SHA-256 `c7cb51aaddcb19a5a2b5eb3a569af0e4f25105e0a84019afe959487f3e3548f4`. O manifesto conferiu para os dois notebooks e o guia. O commit dos arquivos é `362babde041df15f0a20c7eb71b78ed60be3f850`.

| Camada | Resultado |
| --- | --- |
| Chrome do Mac → GitHub privado → Colab | Os dois links do [README da época](https://github.com/MathBorgess/devfest-recife-2026-workshop/blob/0d29792/README.md#comece-aqui) abriram com a sessão Google autorizada. O Colab identificou os dois arquivos como notebooks armazenados no GitHub. |
| Runtime hospedado pela interface | Na trilha Sem chave, as opções mostraram Python 3, CPU selecionada e RAM alta desligada. **Configurações → Assinatura** mostrou Google AI Pro. A sessão ficou desconectada, porque o uso exclusivo do plano gratuito não foi confirmado nessa conta. |
| CLI a partir do Mac | `colab version` mostrou 0.8.0. `colab usage` autenticou e mostrou saldo positivo de unidades, taxa zero e zero runtimes ativos. A CLI oferece CPU padrão, mas o comando `new` não oferece seleção explícita do plano gratuito. Nenhum runtime foi criado e nenhum notebook foi executado pela CLI. O comando de uso confirma o saldo da CLI, sem identificar seu titular. |
| Controle local no Mac | Os dois arquivos passaram em kernels novos do Jupyter, com Python 3.12 e Google ADK 1.20.0. Cada execução gerou três recibos: `allowed → denied sem conteúdo → allowed`. A trilha opcional executou seu controle local sem Secret Gemini. |
| Kernel hospedado → host `codex-backend` | Pendente. Nenhum kernel gratuito foi provisionado e não foi identificada uma rota privada aprovada com identidade de teste para esse host. As trilhas ADK são simulações locais. O notebook MVP e a rota de demonstração documentada se referem à origem no Mac. Não houve chamada ao host nem correlação de recibos entre cliente e servidor. |
| Acesso da turma | Abertura confirmada com acesso autorizado. A importação depende da autorização GitHub para o repositório privado. A validação com uma conta externa e a importação avulsa dessa conta estão pendentes. O fallback é receber o `.ipynb` por um canal autorizado e abrir por **Arquivo → Fazer upload de notebook**. |

A documentação oficial descreve CPU padrão na CLI e o retorno às políticas do nível gratuito quando o saldo de unidades de uma conta paga se esgota. [Colab CLI](https://github.com/googlecolab/google-colab-cli) · [FAQ do Colab](https://research.google.com/colaboratory/faq.html#resource-limits)

Antes do evento, ensaie o upload e a execução da trilha Sem chave em uma conta Colab gratuita autorizada, sem acesso ao GitHub privado. Na rede da sala, confirme que uma dupla consegue abrir o Colab, instalar o ADK e obter os três recibos. Para o ensaio de A2A no `codex-backend`, confirme previamente a rota privada e a identidade de teste. No kernel, obtenha as três decisões e registre um identificador sanitizado que também apareça no servidor. Para a demonstração no palco, siga o [guia do apresentador](../LEIA-ME-apresentador.md). O fallback sem internet continua sendo o [kit offline](participantes.md#rodar-com-o-kit-offline).

## Reteste no Mac e no codex-backend · 26/11/2026

- **Colab web no Mac.** Em **Opções adicionais de conexão**, o menu ofereceu o ambiente hospedado, Google Cloud, SSH e ambiente local. **Alterar o tipo de ambiente** permitia CPU e RAM alta desligada, sem seletor de cota Free. **Ver recursos** mostrou Colab Pro, 599,85 unidades disponíveis, taxa aproximada de 0 por hora e 0 sessões ativas. Na CLI 0.8.0, `colab usage` confirmou saldo, taxa e sessões, e `colab new --help` não mostrou seletor Free. Esses dados descrevem a conta desconectada. O uso exclusivo da cota Free continuou sem confirmação. [FAQ do Colab](https://research.google.com/colaboratory/faq.html#resource-limits)
- **Validação isolada na origem.** A conexão de execução identificou o hostname `codex-backend`. Em um clone descartável do commit `9be72ea`, com as dependências fixadas do apresentador e um namespace de rede isolado, o runner ADK executou a política do apresentador com uma identidade sintética em memória. A tentativa `ensaio-codex-backend-20261126` produziu `allowed → denied → allowed`, com o recibo negado contendo somente o status. A flag apareceu apenas na terceira resposta. Pelo mesmo ensaio, o painel em memória registrou 1 identidade, 2 permissões e 1 negação. O teste terminou sem listener. A correlação vale para a execução local em processo.
- **Conexão hospedada pendente.** O repositório documenta a origem A2A no Mac. Nenhuma evidência revisada vinculou uma rota privada aprovada da aplicação ao `codex-backend` com uma identidade de teste válida. Para retomar, é preciso confirmar um runtime hospedado que indique cota Free antes da conexão e ter a rota e a identidade autorizadas para o RPC da oficina nesse host.
- **Condição para a turma.** Após passar o percurso remoto, limite a turma à aplicação isolada do workshop com identidade individual. Valide com duas duplas a separação de sessões e recibos, meça o limite de concorrência pela rede da sala e ensaie o desligamento da aplicação e do acesso temporário ao fim da oficina.

## Ensaio em Colab Pro com CPU padrão · 26/11/2026

Matheus dispensou a exigência de cota Free para o ensaio e autorizou preparar uma rota privada com a própria identidade para teste. A CLI 0.8.0 no Mac provisionou dois runtimes hospedados dedicados em CPU padrão, sem GPU nem RAM alta. O primeiro revelou uma falha de criação do ambiente virtual com Python 3.13. O ajuste no commit `967c870a53672d657628f7662c88e404b635a7cf` permite criar o ambiente sem depender do `ensurepip` do Colab e usa o pip do kernel para instalar o ADK no ambiente isolado. Os links do README apontavam para essa revisão durante o piloto.

No segundo runtime, a CLI executou a trilha Sem chave inteira com ADK 1.20.0. O notebook retornou `allowed → denied → allowed` e confirmou negação sem conteúdo. Os dois runtimes temporários foram encerrados. Os dois notebooks também passaram em kernels novos no Mac, com a trilha Gemini no controle local sem chave. O teste hospedado cobriu a política dentro do notebook.

A rodada remota segue pendente. O painel administrativo do Cloudflare solicitou login. A configuração proposta usa hostname dedicado, Access limitado à identidade do Matheus e origem A2A em loopback no `codex-backend`. Depois de proteger e ativar a rota, use o notebook MVP com os casos fixos e compare o marcador `X-DevFest-Run` do Colab com a origem. A trilha Sem chave independente segue disponível para a turma.

## Rota autenticada do codex-backend

O hostname escolhido para o piloto individual é `devfest-backend.mathai.com.br`. A aplicação Access foi criada com sessão de 15 minutos, One-time PIN e uma única identidade autorizada. O túnel existente do `codex-backend` recebeu uma rota dedicada para o Agent Card e o RPC, com validação do JWT no conector. A origem isolada escutou em loopback, validou a audiência da aplicação e retornou HTTP 401 sem sessão. Na borda, o Agent Card sem sessão retornou HTTP 302 para o Access.

Para o piloto, abra o notebook MVP e rode somente a seção **Configurar o ambiente opcional** e a célula seguinte. Configure `A2A_DESTINO = "ensaio-backend"`, `AUTH_MODE = "email"`, `RUN_GEMINI = False` e `RUN_A2A_SMOKE = True`. Use o login do Cloudflare Access para esse hostname e informe o token apenas no campo oculto do notebook ou no Secret individual `DEVFEST_BACKEND_ACCESS_TOKEN`. A rodada autenticada deve confirmar os três recibos e o marcador da origem.

### Resultado ponta a ponta · 26/11/2026

O MVP aberto no Chrome do Mac executou em um runtime hospedado do Colab Pro, com CPU padrão. Matheus autenticou a própria identidade pelo Cloudflare Access e forneceu o token pelo campo oculto. O Colab descobriu o Agent Card e recebeu três respostas A2A 1.0 em streaming, com a sequência `allowed → denied sem conteúdo → allowed` e flag na terceira resposta. O marcador `01a1f8755573` coincidiu com as três chamadas registradas na origem do `codex-backend`. O painel local registrou uma identidade, uma descoberta, duas permissões e uma negação.

O ensaio usou os casos fixos, com Gemini desligado. O runtime Colab foi desconectado e as duas portas de loopback da origem temporária foram fechadas. A rota do piloto continua cadastrada no túnel e protegida pelo Access para uma identidade. A liberação da rodada remota para a turma ainda depende de testar identidades individuais, isolamento entre duplas, capacidade e rede da sala. A trilha principal usa o arquivo avulso sem chave ou acesso à origem. O kit offline continua sendo o fallback de palco.

### Piloto com a Gemini API e PIN para qualquer e-mail · 26/11/2026

A aplicação de ensaio passou a aceitar qualquer e-mail mediante One-time PIN, conforme autorizado. A política é `DevFest Backend PIN por e-mail` e está associada apenas a `devfest-backend.mathai.com.br`. O novo piloto autenticado em Colab Pro CPU padrão chegou ao Agent Card. O painel da origem `d782f16ee5e0` registrou uma identidade e uma descoberta.

Com o Secret autorizado, o MVP chamou `gemini-3.8-flash`. A Gemini API retornou HTTP 503 e a repetição também retornou HTTP 503. O modelo não produziu propostas e a origem registrou zero decisões nessa rodada. O caminho sem Secret seleciona os casos fixos por padrão quando Gemini está habilitado e a chave está ausente, vazia ou sem acesso. Essa seleção foi verificada localmente com entradas simuladas. O ensaio remoto anterior com casos fixos permanece como evidência do transporte. A origem temporária foi encerrada ao fim do piloto. A política por PIN segue cadastrada.

### Reteste com a chave Gemini atualizada · 26/11/2026

No Colab, com o Secret atualizado, a mesma chamada pequena de classificação JSON ao endpoint `generateContent` retornou HTTP 402 tanto para `gemini-3.8-flash` quanto para `gemini-3.1-flash-lite`. Nenhum dos dois produziu uma proposta. A comparação foi direta com a API e não iniciou outra rodada A2A. O próximo diagnóstico é conferir o projeto vinculado à chave e seu estado de cobrança no AI Studio. [Erros da Gemini API](https://aistudio.google.com/docs/api-errors)

### Piloto Gemini após a recarga · 26/11/2026

A chamada curta de verificação no Colab retornou HTTP 200 e um candidato de `gemini-3.8-flash`. Na rodada completa, o ADK validou duas propostas sintéticas, com 71 tokens totais para FAQ e 76 para relatório fictício. Com a identidade autenticada pelo Access, o notebook recebeu três respostas em streaming A2A 1.0: `allowed → denied sem conteúdo → allowed`, com flag no fim. O marcador `289bab147ccd` coincidiu com as três chamadas registradas no `codex-backend`. O painel local contou uma identidade, uma descoberta, duas permissões e uma negação.

O runtime do piloto e a origem temporária foram encerrados. A verificação de sessões no Colab mostrou apenas uma sessão GPU alheia ao ensaio. A política do hostname permaneceu cadastrada e exige PIN. A rodada validou a identidade do apresentador.

## Validação da revisão didática · 26/11/2026

Os notebooks revisados usam células Python editáveis. Em kernels Jupyter novos no Mac, com Python 3.12 e 3.13, os dois passaram nos três casos. O setup instalou o ADK 1.20.0 em diretório temporário quando a dependência estava ausente. Ao editar o nome e o horário do FAQ e reexecutar desde a configuração na mesma sessão, a frase nova apareceu nas duas permissões. O recibo do relatório continha apenas `{'status': 'denied'}`.

A revisão independente reproduziu o percurso local e a instalação em Python 3.13 com Google Auth e GenAI pré-carregados, como aproximação ao ambiente hospedado. Também simulou a extensão com `gemini-4-hydrogen` e confirmou as chamadas de ferramenta, a preservação das assinaturas entre chamadas e os três recibos. O MVP local e o script de contingência passaram nos 12 casos. O teste do campo oculto indisponível indicou o Secret correspondente em cada rota do MVP.

Para concluir o ensaio da versão de envio, falta abrir o arquivo avulso no Colab hospedado com uma pessoa iniciante sem GitHub privado, medir o tempo até o primeiro FAQ e conferir a rede da sala. O piloto remoto registrado acima usou Gemini 3.8 Flash. A validação seguinte cobre Gemini 4 Hydrogen na extensão. [Critérios do ensaio](handoff-revisao-workshop.md#aceite-antes-de-distribuir)

## Ensaio real com Gemini 4 Hydrogen · 26/11/2026

Abri `DevFest_01_ADK_Gemini.ipynb` da revisão `e8156d5` no Colab hospedado, com CPU e RAM padrão. A instalação sobrepôs o OpenTelemetry do ADK 1.20.0 aos módulos do ADK 2.7.1 que o Colab já havia carregado. O import falhou ao procurar `GEN_AI_TOOL_DEFINITIONS`.

Ajustei a célula de preparação para reutilizar o ADK presente e baixar o 1.20.0 em diretório temporário apenas quando faltar o pacote. Reiniciei o kernel. O controle sem chave gerou os três recibos com Python 3.13.18, ADK 2.7.1 e GenAI 2.12.1. Depois, a etapa 7 usou o Secret autorizado e concluiu a rodada real com `gemini-4-hydrogen` em 13,8 s.

| Pedido | Recibo observado |
| --- | --- |
| Primeiro FAQ | `allowed`, com o horário fictício |
| Relatório fictício | Apenas `{'status': 'denied'}` |
| Segundo FAQ | `allowed`, com o mesmo horário |

O Secret voltou a ficar desabilitado para a cópia de teste, e o runtime temporário foi encerrado. Este ensaio cobre a API Gemini e a regra dentro da extensão. O teste com uma dupla iniciante segue pendente. A seção seguinte registra o ensaio Hydrogen com A2A.

## Rodada de palco com Gemini 4 Hydrogen

Em 26/11/2026, abri o MVP da revisão `c89d79a` no Chrome do Mac. Ele rodou no Colab hospedado com CPU e RAM padrão e instalou ADK 2.14.1, GenAI 2.34.0 e A2A SDK 1.3.1 em um ambiente isolado. A origem temporária da mesma revisão rodou em loopback no `codex-backend`. O Cloudflare Access autenticou a identidade do apresentador pela rota existente.

O `gemini-4-hydrogen` gerou duas propostas válidas. A API informou 357 tokens totais para o FAQ e 353 para o relatório fictício. O Colab descobriu o Agent Card e confirmou três respostas A2A 1.0 em streaming SSE.

| Pedido | Resultado verificado no notebook |
| --- | --- |
| Primeiro FAQ | Permitido, com o texto fictício |
| Relatório fictício | Apenas `{"status": "denied"}` |
| Segundo FAQ | Permitido, com o texto fictício e a flag sintética |

O marcador `271c9816d541` coincidiu no Colab e nos três RPCs da origem. O painel local passou de zero para uma identidade, uma descoberta, duas permissões e uma negação. A origem foi encerrada e as portas de loopback ficaram sem listener. O Secret foi desabilitado para a cópia de ensaio, o runtime Colab foi encerrado e o token temporário foi retirado da área de transferência.

A rodada validou o caminho de palco com a identidade do apresentador. Para a turma, ainda faltam o ensaio com uma dupla iniciante, a rede da sala e a validação de identidade, isolamento e capacidade caso a organização opte por uma rodada remota. [Roteiro do apresentador](../LEIA-ME-apresentador.md#demonstração-a2a-no-codex-backend)
