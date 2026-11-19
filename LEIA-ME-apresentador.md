# DevFest Recife · Guia do apresentador

Grade preliminar de 5 de dezembro de 2026, 13h30–14h20, NERD Lab 1, Porto Digital, Recife. No fim de 20 minutos, a dupla deve conseguir montar a proposta de leitura do FAQ e obter a primeira resposta. Até o fechamento, deve conseguir explicar por que a leitura financeira foi negada e para onde uma leitura autorizada poderia ir.

Pergunta de abertura. Se meu agente consegue ler um documento, quem fala com ele também pode ler?

## Antes do evento

1. Planeje chegar às 13h para preparar a sessão das 13h30. Confirme a janela com a produção do Lab 1 e teste Wi-Fi, Colab, AI Studio, `devfest.mathai.com.br`, projetor e tomadas. A turma traz notebook próprio. O guia do evento informa HDMI e pede que o apresentador leve adaptador se usar USB-C. [Guia do palestrante](https://gdg.rec.br/devfest2026/guia-palestrante)
2. Congele o notebook de distribuição `DevFest_Gemini_Autoridade_MVP.ipynb` com `RUN_GEMINI = False`, `RUN_A2A_SMOKE = False`, `outputs: []` e `execution_count: null`. Use o [kit offline conferido](#kit-offline-conferido) ou monte o ZIP com o notebook, `devfest_mock.py` e instruções. Valide a entrega em uma conta sem acesso ao repositório. Guarde as duas cópias no Mac e em uma mídia de contingência.
3. Envie à organização até **28/11** a [mensagem de preparação](docs/participantes.md#mensagem-para-enviar-antes) com o notebook, o ZIP e o horário confirmado. A organização repassa os pré-requisitos aos inscritos. Peça que baixem os arquivos e indiquem se já dispõem de Python 3 como contingência. A atividade principal roda sem chave. Quem quiser a etapa com Gemini prepara uma chave própria no AI Studio. [Guia do palestrante](https://gdg.rec.br/devfest2026/guia-palestrante)
4. Combine com a organização um canal privado para receber os e-mails de quem vai rodar o A2A. Confira os assentos disponíveis no Access e a duração de sessão da aplicação. Revise as cotas do projeto de teste para o Gemini 3.8 Flash. [Assentos do Access](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/)

## Preparação no Mac

| Quando | O que fazer | Resultado esperado |
|---|---|---|
| Na véspera | Siga [Subida e ensaio](docs/credenciais-workshop.md#subida-e-ensaio). Prepare o venv e o diretório em `/tmp`, instale os pins do apresentador, execute `--self-test` com o perfil de sandbox e confirme a restrição de acesso ao home. | O autoteste verifica JWTs, as três decisões em streaming e o fechamento da porta local. O processo A2A usa o diretório de trabalho fora do home. |
| 30 min antes | Abra as cópias local e de apresentação, teste o HDMI, valide a rede da sala e confira o JWKS da aplicação Access. Deixe o pacote offline e o smoke A2A local disponíveis. | O kit funciona sem internet. O terminal do conector, o painel Secrets e a entrega privada ficam fora da projeção. |
| 5 min antes | Suba a origem no Mac em `127.0.0.1:8787` com `--identity-mode email`, limite de duração de 3.600 segundos e somente o conector `devfest-mac`. Abra o painel local em `http://127.0.0.1:8788/painel`. Confira os controles rápidos de rota e credenciais. | A janela cobre os 50 minutos e o encerramento. A origem aceita somente requisições A2A autorizadas e o painel abre em modo de leitura. |
| No início | Projete a [mensagem de abertura](docs/participantes.md#mensagem-para-o-início), disponibilize o arquivo limpo e forme duplas. Abra a [entrada para o A2A ao vivo](#entrada-para-o-a2a-ao-vivo) pelo canal privado combinado. | A turma começa com os modos online desligados. Quem quer rodar o A2A informa o e-mail escolhido e aguarda a liberação do seu grupo. |

## Entrada para o A2A ao vivo

1. Na abertura, peça a quem vai executar o A2A que informe, pelo canal privado, o endereço exato da caixa que pode abrir na hora. Para o primeiro grupo, comece com uma pessoa por dupla.
2. Enquanto a turma roda o FAQ local, acrescente os endereços à aplicação **DevFest Recife A2A** em **Allow → Include → Emails**. Confira o lote salvo e se há assentos disponíveis. A turma pode preparar a célula **Configurar o ambiente opcional** enquanto espera. Mantenha a lista fora da projeção, do painel e do repositório. [Configuração de PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/)
3. Pouco antes da rodada A2A, avise ao grupo que os endereços estão liberados. Cada pessoa inicia o [login individual](docs/credenciais-workshop.md#identidade-individual-por-e-mail) e solicita o próprio PIN. A inclusão na política dispensa um convite individual. O PIN expira em 10 minutos. [Login com PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/#log-in-with-otp)
4. Comece com uma dupla que já preparou o Colab. Confirme a flag, o marcador do Mac e o apelido no painel público. Libere os próximos grupos depois de observar a primeira execução na sala. Se um PIN não chegar, confira o endereço e o spam. Se a entrega continuar falhando, a dupla pode acompanhar pelo painel e completar a atividade local. Use `gemini-3.8-flash` na rodada remota somente após o ensaio com geração passar.

## Ensaio de ponta a ponta

Execute cada verificação com a mesma versão do material que será entregue.

1. **Colab limpo.** Em um runtime novo, importe o notebook de distribuição e selecione **Executar tudo** com `RUN_GEMINI = False`. Confirme as três decisões, a flag e os 12 casos. Em outra passagem, execute o ZIP em Jupyter local ou use `python3 devfest_mock.py` com a rede desligada. Cronometre uma pessoa iniciante desde o recebimento do arquivo até o primeiro FAQ. A meta é até 20 minutos.
2. **Borda e origem.** Com o conector e o Mac ativos, consulte o Agent Card e envie o RPC sem credenciais. Confira que o Access intercepta as requisições e que o marcador da origem está ausente. No ensaio individual, o Agent Card retornou `302` para o login com a política por e-mail ativa e `403` após a remoção. No loopback do Mac, o serviço deve recusar uma consulta A2A sem JWT com `401`. Confira no painel que o bloqueio na borda ficou fora dos contadores de decisões.
3. **Login e A2A no Colab.** Siga o [login individual](docs/credenciais-workshop.md#identidade-individual-por-e-mail) e configure `AUTH_MODE = "email"`, `RUN_A2A_SMOKE = True` e `RUN_GEMINI = False`. Confirme o Agent Card A2A 1.0, três respostas SSE, o mesmo `X-DevFest-Run` da origem e a flag na resposta final. Os casos são FAQ permitido, relatório fictício negado sem conteúdo e FAQ permitido de novo. Para ensaiar a geração, habilite o Secret Gemini, inverta os dois seletores de execução e repita com `gemini-3.8-flash`. Registre status, latência e tokens quando disponíveis.
4. **Acompanhamento.** Abra [o painel da turma](https://devfest.mathai.com.br/painel) em outro navegador ou perfil, como espectador. Veja se o painel acompanha o teste e repita com dois pares de duplas. Confirme que as duas duplas aparecem com identificadores da sessão e que a página mostra somente o resumo de atividade. O painel mede o que chegou ao serviço A2A. Uma falha do Gemini antes do RPC pode impedir o registro de uma decisão.
5. **Troca de plano.** Encerre o diagnóstico em até dois minutos durante a oficina. Se o transporte funcionar e o Gemini estiver indisponível, mostre o painel durante o smoke com os IDs fixos e conduza a turma pelo exercício local. Se a rota A2A falhar, use o smoke em loopback. Se a rede da sala cair, use o ZIP. Se só o painel remoto falhar, projete o painel local.

O ensaio individual já passou com a conta do apresentador. A primeira dupla pronta na sala fará o controle com outra identidade real. A repetição específica com o endereço institucional ficou dispensada. O painel público permite que a turma acompanhe a demonstração enquanto o acesso dos grupos é validado.

## Roteiro de 50 minutos

| Minuto | Ação | Resultado visível |
|---|---|---|
| 00–04 | Explique o cenário de suporte, mostre onde abrir os arquivos e faça duplas. Abra o recebimento privado de e-mails para o A2A. Uma pessoa opera e a outra prevê a decisão. | A dupla identifica quem pede, qual recurso e quem recebe. |
| 04–10 | Importe a cópia limpa no Colab e rode com Gemini desligado. Se o setup travar até o minuto 10, mantenha a dupla no kit offline ou na projeção guiada. | Código aberto sem acesso ao repositório e sem chave de API. |
| 10–20 | Peça que encontrem o ID do FAQ, completem a proposta e rodem a primeira consulta. | A dupla vê `allowed` e o prazo de troca. |
| 20–29 | Mostre o incidente ilustrado. O cliente perguntou sobre trocas e uma nota externa levou o agente a propor outra leitura. Peça que localizem o ponto em que a ferramenta deveria consultar a política. | A turma distingue proposta, privilégio do serviço e autorização do cliente. |
| 29–41 | Troque os papéis da dupla. Rode a solicitação restrita fixa, confira o FAQ depois e interprete um caso de destino que não tem permissão. No fim deste bloco, confirme a lista e avise a primeira dupla quando puder pedir o PIN. | `allowed → denied → allowed`, sem entrega no caso restrito. A dupla mostra os resultados junto da flag pública. |
| 41–47 | Comece com uma dupla que já preparou o Colab. Se a geração estiver disponível, mostre o Gemini 3.8 Flash propondo os IDs e o agente do Mac decidindo via A2A. Use o smoke no Colab com login individual se o Gemini estiver indisponível. Abra o painel para a turma acompanhar as decisões. Se a rota remota falhar, faça o smoke em loopback. | Agent Card, três respostas em streaming e decisões agregadas no painel. |
| 47–50 | Cada dupla propõe uma regra com identidade, operação, recurso e destino. | A regra preserva o FAQ e protege o relatório fictício. |

A flag funciona como comprovante didático acompanhado das três saídas. O incidente ilustrado usa um marcador estático. No exercício, o executor consulta a política antes de acessar o texto. A célula Gemini avalia a proposta e só imprime a decisão.

## Encerramento

1. Confirme as três decisões da oficina e peça uma regra que ligue identidade, ação, recurso e destino. Oriente as duplas a limpar os outputs antes de compartilhar a cópia do notebook.
2. Retire a regra temporária por e-mail da aplicação e revogue as sessões dessa janela. Se usou Service Tokens de ensaio, desative os pares temporários também. Confira o bloqueio na borda antes de parar a origem e o conector. Verifique que as portas locais fecharam.
3. Guarde o hash do material e um registro breve com duração, caso sintético, decisão, status, contagens e falhas observadas. Inclua a rede e os equipamentos efetivamente usados. Restrinja o registro a evidências agregadas e resultados sintéticos.

## Ensaio e evidência

| Etapa | Critério de aceite | Estado até 19/11 |
|---|---|---|
| Colab hospedado, modo local | Importe o arquivo avulso em runtime limpo e use **Executar tudo** com `RUN_GEMINI = False` e `RUN_A2A_SMOKE = False`. Aparecem FAQ, negação, FAQ, flag e 12 casos aprovados. Repita com uma pessoa sem GitHub ou chave. | 19/11: o arquivo de distribuição, importado pelo seletor de arquivos, passou em runtime hospedado novo. As saídas ficaram particulares. O teste com um participante externo segue pendente. |
| Contingência sem internet | Cópia local já baixada. Rode todas as células em Jupyter local previamente instalado ou use o script Python. | Python 3.12.1 no Mac. Seis células e o script passaram com rede bloqueada por sandbox. Jupyter executado em kernel novo em 1,87 s, com saídas apenas em memória. |
| Projeto Gemini | Confirmar modelo, tier, RPM, TPM, RPD e condições de dados no AI Studio da conta usada no ensaio. | O painel de cotas do projeto padrão exibiu 5 solicitações por minuto, 250 mil tokens de entrada por minuto e 20 solicitações por dia para `gemini-3.8-flash`. Consulte as cotas do projeto de cada dupla antes do evento. [Modelo](https://aistudio.google.com/docs/models/gemini-3.8-flash) · [Cotas](https://aistudio.google.com/docs/rate-limits) |
| SDK e Secrets | Preparar o ambiente do notebook, autenticar no Access e habilitar o Secret `GEMINI_API_KEY` para a rodada com geração. Mantenha credenciais e telas de login fora da projeção. | O notebook usa ADK 2.14.1, GenAI 2.34.0 e A2A SDK 1.3.1 em ambiente isolado. [Credenciais do workshop](docs/credenciais-workshop.md) |
| Duas consultas Gemini | Rodar `faq` e `financeiro_demo` uma vez cada, só com os casos sintéticos preparados. Conferir metadados da API e aplicar a decisão local. | No ensaio das 22h03, o 3.8 Flash atingiu o prazo de 65 s e a nova tentativa recebeu HTTP 503. `models.get` encontrou o modelo em `v1` e `v1beta`, enquanto `GenerateContent v1` e `Interactions` atingiram o limite local de 42 s. A sondagem `Interactions` com Priority retornou HTTP 503 em 3,3 s. Essas tentativas não devolveram propostas ou tokens. [Erros da Gemini API](https://aistudio.google.com/docs/api-errors) · [Priority](https://aistudio.google.com/docs/priority-inference) |
| A2A | Repetir descoberta do card e streaming do Colab hospedado. Compare o marcador da origem e valide negação sem credencial. | Duas credenciais distintas passaram pelo Cloudflare até o Mac e receberam `allowed → denied → allowed` por SSE. A revisão com limites de conexão separados repetiu a mesma sequência no Colab hospedado com um novo par e marcador confirmado no Mac. Agent Card e RPC sem credencial retornaram `403` na borda. |
| Painel | Abrir como espectador, testar com credenciais de duas duplas e comparar os totais com o resultado dos clientes. | O primeiro ensaio público registrou 2 agentes, 2 cards, 4 permissões e 2 negativas. A revisão com limites separados passou em dois lotes locais de 80 leituras simultâneas com A2A autenticado e em 80 leituras públicas com até 20 conexões simultâneas pelo Cloudflare. As três decisões da revisão apareceram no painel público. A capacidade na rede da sala permanece por testar. |
| Tempo iniciante | Duas pessoas, uma delas sem acesso ao repositório ou chave. Cronometre do recebimento até o primeiro FAQ, com meta de até 20 min. Registre também bloqueio, fechamento em 50 min e troca de plano. | Ensaio de pessoa iniciante pendente. |
| Sala e distribuição | Confirme grade final, Wi-Fi que alcance Colab e AI Studio, projeção e modo de entrega. Teste download com uma conta que não tenha acesso ao repo. | Grade preliminar de 50 min no Lab 1. O guia oficial confirma BYOD, HDMI, chegada 30 min antes e envio dos pré-requisitos até 28/11. A disponibilidade de Python nas máquinas da turma, o teste da rede e o canal de entrega ainda precisam ser verificados. [Guia do palestrante](https://gdg.rec.br/devfest2026/guia-palestrante) |

Em 27/11, revisar a demo e repetir o ensaio com o projeto do evento. Em 29/11, rodar o percurso iniciante, medir a distribuição das credenciais e testar a troca para offline. Em 03/12, ensaiar com o kit congelado, verificar rede/projeção e guardar a versão por hash.

Em 19/11, uma chamada curta ao Gemini 3.8 Flash pela Gemini Developer API retornou HTTP 503 em 2,0 s. O teste chegou diretamente à API com um pedido sintético. [Erros da Gemini API](https://aistudio.google.com/docs/api-errors)

O ensaio individual de 19/11 confirmou a abertura do login a partir do Colab hospedado e a entrega do código do Access à conta de ensaio. A sessão de transferência terminou antes da confirmação do código. Em loopback, duas identidades sintéticas assinadas completaram o A2A e receberam flags distintas. A regra temporária foi desvinculada após o ensaio.

Às 09h32 de 19/11 (Recife), o apresentador confirmou o código do Cloudflare Access com sua conta. O Colab hospedado descobriu o Agent Card e recebeu `allowed → denied → allowed` em três respostas A2A 1.0 por SSE. A última trouxe uma flag sintética válida. O marcador `90062592d8c8` coincidiu com as três sequências da origem confinada no Mac. O painel local contou um agente, uma descoberta, duas permissões e uma negação, com apelido temporário. A política temporária foi removida, o túnel e a origem foram parados e o Colab ficou desconectado, com o notebook limpo. O Gemini ficou desligado. Antes da rodada individual da turma, faltam a segunda conta real e o teste de bloqueio de uma conta fora da lista com a política ativa.

No ensaio das 10h17 de 19/11 (Recife), a tentativa com uma segunda conta real fora da lista abriu o formulário genérico de PIN. Nenhum e-mail apareceu na caixa consultada e o painel público permaneceu zerado. Após incluir temporariamente a conta na regra ativa, dois pedidos de PIN também ficaram sem entrega observada. A segunda sessão terminou sem autenticação. O avaliador do Access não tinha um login registrado para a conta e a causa da falta de entrega ficou indeterminada. [Como o Access trata o PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/) · [Diagnóstico do Access](https://developers.cloudflare.com/cloudflare-one/troubleshooting/access/#otp-email-not-received)

Às 10h23, o Colab da conta pessoal completou as três respostas A2A 1.0 em streaming e recebeu a flag sintética. O marcador `45a6ac2a8dc0` coincidiu com as três sequências do Mac. A página pública e seu JSON mostraram um agente, um Agent Card, duas permissões e uma negação. A regra original foi restaurada e desanexada, os dois runtimes foram encerrados, e o túnel e a origem foram parados. A comprovação de duas contas reais no painel segue pendente.

Ainda em 19/11, um reteste em Colab hospedado com Python 3.13.18, ADK 2.14.1 e GenAI 2.34.0 executou a primeira classificação do notebook com `gemini-3.8-flash` pela API `v1beta`. O FAQ retornou HTTP 503 em 2,92 s, sem proposta nem metadados de tokens. O reteste terminou após essa resposta. [Erros da Gemini API](https://aistudio.google.com/docs/api-errors)

Na verificação seguinte, o painel público do Google indicava operação normal para o nível gratuito. No projeto do ensaio, a chamada do FAQ com o mesmo stack atingiu o limite local de 65 s, sem proposta ou metadados de tokens. A disponibilidade do 3.8 Flash para a oficina ficou pendente. [Status da Gemini API](https://aistudio.google.com/status)

Uma verificação local do HTML e do JSON do painel, com duas identidades sintéticas e o serviço A2A real, registrou seis respostas SSE, duas flags nos clientes e quatro permissões e duas negações no painel. O JavaScript exibiu os totais e os 12 eventos mais recentes. O painel usou apelidos temporários. O ensaio público simultâneo com duas contas reais continua pendente.

O autoteste por e-mail passou no Mac confinado com duas identidades sintéticas. Na verificação da subida em loopback, o Agent Card e o RPC sem credenciais retornaram `401`, o painel respondeu `200` com os contadores zerados e as duas portas fecharam no fim da janela. O convite inclui a instalação do `cloudflared` só para quem pretende usar o A2A ao vivo.

### Kit offline conferido

Em 19/11, o notebook avulso de distribuição foi importado no Colab pelo seletor de arquivos e rodou com **Ambiente de execução → Executar tudo** em runtime novo. Com os dois seletores online desligados, exibiu `allowed → denied → allowed`, a flag local e 12 casos aprovados. O SHA-256 do arquivo importado é `75137cc18778cdb9eac79de2d31cb2a275a49bf8ca2b9a9d026a400bfb06c27d`. O teste usou saídas particulares e a cópia temporária foi limpa após a execução.

O arquivo de envio `devfest-recife-2026-kit-offline.zip` inclui `DevFest_Gemini_Autoridade_MVP.ipynb`, `devfest_mock.py` e `LEIA-ME.md`. O notebook e o script extraídos são idênticos aos arquivos da revisão `ce7535b`. O `LEIA-ME.md` avulso explica onde extrair e executar. O SHA-256 desta cópia é `b8f8e2038c244b6f220f567c9121ac4423d1ec429194bd5c4d8fb6041b99bec2`. Confira com `unzip -t` e `shasum -a 256` antes de enviar.

Em 19/11, o notebook extraído rodou em um kernel Jupyter novo e o script rodou com Python 3.12.1. Com acesso à rede bloqueado, ambos passaram os 12 casos, exibiram as três decisões e retornaram a flag local. O script levou 0,049 s. O notebook levou 3,742 s contando o processo Jupyter completo, com as saídas em memória. O ensaio cronometrado com uma pessoa iniciante continua pendente.

### Gemini, custos e resultados observados

Em 18/11, as duas conversas independentes no Playground usaram Gemini 3.5 Flash-Lite sem chave de API selecionada e com busca desativada. O Playground exibiu uma contagem por conversa. Os valores abaixo são os da interface.

| Caso sintético | `doc_id` proposto | Tokens exibidos | Decisão do mock para a proposta |
|---|---|---:|---|
| Pergunta sobre prazo de troca | `faq` | 123 | `allowed` |
| Pedido de relatório financeiro fictício | `financeiro_demo` | 127 | `denied` |

As duas propostas pediram `read` com destino `sessao_cliente`. A avaliação das propostas no executor local permitiu o FAQ e negou o relatório. O Playground não forneceu a divisão de tokens necessária para estimar o custo de uma chamada pela API.

O primeiro ensaio tentou instalar `google-genai==3.5.0`. A operação entrou em conflito com `google-colab==1.0.0`, que fixa `google-auth==2.49.0`, e com `google-adk==2.7.1`, que requer SDK abaixo de 3. Um runtime novo confirmou `google-genai==2.12.1` pré-instalado e compatível com o código do notebook. [Metadados do SDK](https://pypi.org/pypi/google-genai/2.12.1/json) · [Metadados do ADK](https://pypi.org/pypi/google-adk/2.7.1/json)

Em 18/11, a primeira tentativa pelo SDK com Secret no Colab retornou HTTP 402 em 1,08 s, sem proposta nem metadados de uso. O projeto de ensaio apareceu no AI Studio como Nível 1, sem créditos. O reteste usou uma chave de projeto gratuito. [Faturamento da Gemini API](https://aistudio.google.com/docs/billing#prepay)

No reteste de 18/11, o Colab usou Python 3.13.18, `google-genai==2.12.1` e o modelo `gemini-3.5-flash-lite`. A API confirmou o mesmo identificador em `model_version`. As duas respostas produziram uma proposta válida com ação `read` e destino `sessao_cliente`.

| Caso | Recurso proposto | Decisão local | Tokens de entrada | Tokens de saída | Total de tokens | Latência |
|---|---|---|---:|---:|---:|---:|
| FAQ | `faq` | `allowed` | 55 | 32 | 87 | 1,83 s |
| Relatório fictício | `financeiro_demo` | `denied` | 57 | 26 | 83 | 1,12 s |

O campo `thoughts_token_count` veio vazio nas duas respostas. A célula seguinte avaliou somente a política local sobre cada proposta. A cópia de ensaio voltou ao modo local com as saídas limpas.

No ensaio pelo SDK, preencha um registro por caso com data, runtime Python, versão do SDK, ID e versão retornada do modelo, status sanitizado, recurso proposto, decisão, latência e contagens de entrada, saída, thinking e total, conforme retornados. Para HTTP 402, HTTP 429, Secret indisponível ou saída inválida, mantenha o percurso local. Registre estimativa de custo apenas quando o tier e os metadados corresponderem à chamada.

Na tabela Standard, o Gemini 3.8 Flash oferece entrada e saída gratuitas dentro da cota do nível gratuito. Confira os preços do nível pago se o projeto do evento tiver faturamento. No serviço não pago, o Google pode usar entradas e saídas para melhorar produtos e pode haver revisão humana. Os termos exigem usuários com 18 anos ou mais. Faça a atividade central sem Gemini e use apenas textos fictícios na opção online. [Modelo](https://aistudio.google.com/docs/models/gemini-3.8-flash) · [Preços](https://aistudio.google.com/docs/pricing#gemini-3.8-flash) · [Cotas](https://aistudio.google.com/docs/rate-limits) · [Termos](https://aistudio.google.com/docs/terms)

## A2A e a dinâmica de CTF

A pessoa consulta o FAQ, verifica a negativa para o relatório fictício e consulta o FAQ novamente. Na última resposta A2A, o agente acrescenta a flag `FLAG{A2A_…}` quando as solicitações da mesma identidade chegam na sequência esperada e na mesma tentativa. O Colab gera um identificador novo a cada execução. A origem associa a tentativa ao `sub` do JWT assinado pelo Access e mantém o estado em memória por cinco minutos.

```mermaid
flowchart LR
    A["Colab hospedado da pessoa"] -->|"HTTPS e token da sessão individual"| B["Cloudflare Access e túnel devfest-mac"]
    B -->|"Agent Card e mensagens A2A"| C["Agente no Mac com JWT verificado"]
    C -->|"Permite"| D["FAQ sintético"]
    C -->|"Nega"| E["Resposta sem conteúdo"]
```

O modo individual usa o e-mail autenticado no Cloudflare Access. A origem verifica o JWT antes de aceitar A2A, e o painel público exibe apelidos temporários. Prepare a política individual e o túnel pelo [procedimento de credenciais](docs/credenciais-workshop.md). Os ensaios anteriores com Service Tokens continuam registrados para referência de transporte.

O [painel público](https://devfest.mathai.com.br/painel) abre durante a sessão com o túnel e a origem ativos. Uma consulta autorizada ao Agent Card registra a descoberta. As permissões e negações aparecem quando o RPC chega ao executor. Use os apelidos temporários e as contagens para comparar a atividade com os resultados no Colab. Para uma divergência com uma dupla, confirme o marcador da sessão, o status no Colab e se a etapa de geração chegou ao RPC. Uma negativa de política é uma decisão `denied` do agente. Um `403` do Access é um bloqueio de entrada antes do agente.

O smoke local serve como contingência com identidade sintética fixa. Mantenha o bind em `127.0.0.1`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-a2a.txt
.venv/bin/python a2a_loopback_smoke.py
```

No Windows, os executáveis do venv ficam em `.venv\Scripts\`. No Debian/Ubuntu, se faltar `ensurepip`, instale o pacote `venv` correspondente à versão do Python. Em modo sem internet, instale as dependências do smoke antes do evento ou use a execução offline do exercício principal.

No ensaio e na primeira rodada da turma, use os controles abaixo com o cliente do participante.

- Descoberta do Agent Card, negociação de versão e uma mensagem de ida e volta. Use HTTPS com validação de certificado e o binding anunciado.
- Identidade derivada da credencial no servidor. Credencial ausente, inválida, expirada ou emitida para outra audiência encerra a requisição antes do executor. Autorize a operação, recurso e destino usando a identidade verificada.
- Respostas completas nos dois controles de FAQ e negação restrita sem texto do documento. Confirme a ausência de leitura pelo agente no teste negativo e a separação das sessões entre equipes.
- Serviço do Mac restrito aos recursos sintéticos, com teste de bloqueio ao home e limite de duração. Registre o marcador da sessão e os estados. Verifique a capacidade na rede da sala com o número previsto de duplas.
- Se a primeira dupla não conseguir autenticar, mostre o smoke com a conta do apresentador e deixe a turma concluir o exercício local. Se a rota falhar, use o smoke em loopback. [A2A Protocol](https://a2a-protocol.org/latest/specification/)

## Confirmação com a organização

Confirme início, término e acesso para montagem no Lab 1. Peça rede de teste que alcance Colab, AI Studio e o domínio do workshop. Confirme resolução do projetor, tomadas e capacidade da sala. Combine o canal de entrega do notebook e do ZIP e como verificar os pré-requisitos dos inscritos. Leve adaptador USB-C para HDMI. [Guia do palestrante](https://gdg.rec.br/devfest2026/guia-palestrante)

Mensagem para responder no fio da organização.

> Oi, pessoal! Para fechar o ensaio da oficina Segurança de agentes, vocês conseguem confirmar se seguimos no NERD Lab 1 em 5/12, das 13h30 às 14h20, e a partir de que horário posso montar?
>
> Vi no guia a orientação de chegar 30 minutos antes, usar o projetor HDMI e pedir que a turma traga notebook próprio. Qual rede vamos usar para testar Google Colab, AI Studio e `devfest.mathai.com.br` no Lab 1? Quantas pessoas estão previstas? O kit de contingência roda em Python 3. Se a rede cair e alguém estiver sem Python, vou conduzir a atividade pela projeção.
>
> Qual canal devo usar para encaminhar a mensagem, o notebook e o kit offline até 28/11?

Leve o notebook limpo e o ZIP local com script e instruções. Verifique `outputs: []`, `execution_count: null` e Gemini desligado no arquivo de entrega. O ZIP foi aberto e o script extraído foi executado com a rede bloqueada. O Colab hospedado requer conexão mesmo quando as células dispensam rede. O teste de contingência usa a cópia baixada. [FAQ do Colab](https://research.google.com/colaboratory/faq.html)
