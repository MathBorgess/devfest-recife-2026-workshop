# Credenciais e acesso remoto do workshop

O Colab hospedado usa Gemini para classificar dois pedidos fictícios. A política roda no Mac do apresentador. O notebook consulta o Agent Card e envia as propostas por A2A 1.0, com JSON-RPC em streaming sobre HTTPS. A organização libera a janela de acesso pelo Cloudflare Access.

## Identidade individual por e-mail

1. Confirme quantas pessoas vão operar o A2A e quantos assentos estão disponíveis no Zero Trust. Na entrada da turma, acrescente os endereços recebidos pelo canal privado à aplicação **DevFest Recife A2A** em **Allow → Include → Emails**. Mantenha **One-time PIN** como método exigido. Salve o grupo antes de avisar os participantes. Cada pessoa solicita o PIN quando inicia o login, sem precisar de convite individual. [Política por e-mail](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/common-policies/#allow-contractor-access-with-email-based-authentication) · [Assentos do Access](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/)
2. Suba a origem com `--identity-mode email`. O Mac valida a assinatura, o emissor, a audiência e o prazo do JWT de aplicação do Access. Exige `email` e `sub` assinados, usa `sub` para vincular a tentativa à pessoa e mostra um apelido no painel público. A política do Access decide quais endereços podem entrar. [JWT com identidade](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/application-token/#identity-based-authentication)
3. Antes da atividade online, cada pessoa instala o `cloudflared` no computador e confirma a instalação com `cloudflared --version` no terminal pessoal. No Windows, se usar o executável avulso, renomeie para `cloudflared.exe` e use `./cloudflared.exe` no PowerShell aberto nessa pasta. [Instalação por sistema](https://developers.cloudflare.com/tunnel/downloads/)

   Para entrar, execute `cloudflared access login --quiet --app=https://devfest.mathai.com.br/.well-known/agent-card.json` e siga o link de login no navegador. Digite o código recebido somente na página do Cloudflare. Copie o token da aplicação diretamente para a área de transferência com o comando do notebook para seu sistema. No Colab, use `AUTH_MODE = "email"` e cole no campo oculto ou no Secret individual `CF_ACCESS_USER_TOKEN`. Depois limpe a área de transferência. [Login por CLI](https://developers.cloudflare.com/cloudflare-one/tutorials/cli/)
4. Use `RUN_A2A_SMOKE = True` e `RUN_GEMINI = False` com a primeira dupla pronta. Confirme as três decisões A2A, a flag, o marcador do Mac e um novo apelido no painel. Em seguida, libere as demais duplas em grupos. Se um PIN não chegar, confira o endereço ativo na política e o spam. A confirmação genérica do formulário aparece mesmo quando o código não é enviado. [Comportamento do PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/#log-in-with-otp) · [Diagnóstico de entrega](https://developers.cloudflare.com/cloudflare-one/troubleshooting/access/#otp-email-not-received)

Feche a janela removendo a política temporária ou seus endereços de ensaio e revogando as sessões da aplicação conforme o procedimento do Access. Remova apenas credenciais locais do ensaio. [Sessões Access](https://developers.cloudflare.com/cloudflare-one/access-controls/access-settings/session-management/)

## Credenciais do ensaio com Service Token

| Secret no Colab | Quem fornece | Uso |
|---|---|---|
| `GEMINI_API_KEY` | Cada participante cria a própria chave no Google AI Studio. | Fazer as consultas ao Gemini na cota do projeto do participante. |
| `CF_ACCESS_CLIENT_ID` | A organização entrega o Client ID da dupla. | Autenticar as requisições da dupla no Access. |
| `CF_ACCESS_CLIENT_SECRET` | A organização entrega o Client Secret da mesma dupla. | Completar a autenticação do Service Token. |

Distribua para a turma os [passos do notebook](../README.md#etapa-online-com-gemini-e-a2a) e o arquivo `DevFest_Gemini_Autoridade_MVP.ipynb` com as saídas limpas. Entregue cada par separadamente pelo canal privado combinado com a dupla. Limite os valores ao painel **Secrets** do Colab e ao canal de entrega. Na projeção, mostre somente as decisões e o marcador do ensaio. [Chaves da Gemini API](https://aistudio.google.com/docs/api-key) · [Cloudflare Access Service Tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/)

## Preparação do túnel e da aplicação

1. Crie uma aplicação **Self-hosted** do Access para o hostname exato `devfest.mathai.com.br` antes de publicar a rota. A aplicação deve proteger todo o hostname, inclusive o Agent Card em `/.well-known/agent-card.json` e o JSON-RPC em `/`.
2. Crie um Service Token por dupla e outro para o ensaio. Use nomes sintéticos, como `devfest-dupla-01`. Escolha o menor prazo disponível que cubra a atividade e confirme a expiração. Copie o segredo para o canal privado no momento da criação.
3. Vincule à aplicação uma política **Service Auth**. Em **Include**, selecione os tokens do workshop por **Service Token Tag**, com a tag exata `workshop=devfest-2026` aplicada somente a esses tokens. Se o seletor de tag estiver indisponível, adicione cada token com **Service Token**. Restrinja a política ao host da oficina e revise as demais políticas aplicáveis para evitar acesso mais amplo. A dupla usa somente o par de Service Token criado para ela.
4. Configure a rota publicada no túnel `devfest-mac`, gerenciado remotamente. Mapeie apenas `devfest.mathai.com.br` para o serviço HTTP em `127.0.0.1:8787` no Mac. Restrinja o caminho a `^(?:/|/\.well-known/agent-card\.json)$` e ative **Protect with Access** para a aplicação do workshop. Mantenha o conector parado entre as sessões.
5. Copie do Access o identificador de audiência da aplicação (**AUD**) e o emissor HTTPS do time. Baixe as chaves públicas do emissor em `/cdn-cgi/access/certs` para o ensaio. Renove a cópia das chaves antes do evento para acompanhar rotações. O serviço no Mac valida a assinatura RS256, o emissor, a audiência e a expiração do JWT recebido em `Cf-Access-Jwt-Assertion` antes de servir o card ou o RPC.
6. Adicione uma segunda rota no mesmo túnel, para `devfest.mathai.com.br`, com o caminho `^/painel(?:/dados)?$` e origem `http://127.0.0.1:8788`. Essa origem aceita só `GET /painel` e `GET /painel/dados`. Para uma página de leitura aberta à plateia, use uma aplicação Access separada para o caminho `devfest.mathai.com.br/painel`, com **Bypass** limitado ao caminho do painel. Deixe **Protect with Access** ativo na rota A2A com sua audiência original. Cada porta tem seu próprio limite de conexões. [Precedência por caminho no Access](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/)

[Aplicação Self-hosted e Protect with Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/) · [Políticas Access](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/) · [Service Tokens e tags](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/) · [Validação de JWT](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/)

Se a preparação for automatizada por API, reserve as permissões administrativas ao apresentador na conta responsável. Use `Access: Service Tokens Write` para criar e revogar os tokens e `Access: Apps and Policies Write` para a aplicação e política. Para criar o túnel, use `Cloudflare One Connector: cloudflared Write`. Quando criar DNS por API, limite `DNS Write` à zona do hostname aprovado. [Permissões de API](https://developers.cloudflare.com/fundamentals/api/reference/permissions/) · [API de criação do túnel](https://developers.cloudflare.com/api/resources/zero_trust/subresources/tunnels/subresources/cloudflared/methods/create/)

## Subida e ensaio

1. Prepare o ambiente do Mac fora do home. Parta da raiz do repositório e use um Python 3.11 ou mais recente instalado fora do home. O notebook usa `google-adk[a2a,agent-identity,mcp]==2.14.1`, `google-genai==2.34.0` e `a2a-sdk[http-server]==1.3.1`. O ADK 2.14.1 requer GenAI abaixo da versão 3. [Metadados do ADK](https://pypi.org/pypi/google-adk/2.14.1/json)

   ```sh
   home_probe="$PWD/README.md"
   workshop_dir=$(mktemp -d /tmp/devfest-apresentador.XXXXXX)
   cp apresentador_a2a.py dashboard.html requirements-apresentador.txt "$workshop_dir/"
   cd "$workshop_dir"
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements-apresentador.txt
   cat > apresentador.sb <<EOF
   (version 1)
   (allow default)
   (deny file-read* (subpath "$HOME"))
   (deny file-write* (subpath "$HOME"))
   (deny network-outbound)
   (allow network-outbound (remote ip "localhost:*"))
   EOF
   env -i /usr/bin/sandbox-exec -f apresentador.sb \
     .venv/bin/python -B apresentador_a2a.py \
     --self-test --identity-mode email --test-home-denial "$home_probe"
   ```

2. Use os valores de `ACCESS_ISSUER` e `ACCESS_AUDIENCE` da aplicação. Baixe o JWKS público antes de iniciar o processo confinado. Execute este passo a partir do diretório de ensaio em `/tmp`, com o mesmo perfil do autoteste. O ADK consulta o diretório de trabalho ao processar a primeira requisição.

   ```sh
   curl --fail --silent --show-error --output access-jwks.json \
     "$ACCESS_ISSUER/cdn-cgi/access/certs"
   env -i /usr/bin/sandbox-exec -f apresentador.sb \
     .venv/bin/python -B apresentador_a2a.py \
     --port 8787 --dashboard-port 8788 --advertised-host devfest.mathai.com.br --duration 3600 \
     --identity-mode email --access-issuer "$ACCESS_ISSUER" --access-audience "$ACCESS_AUDIENCE" \
     --access-jwks access-jwks.json
   ```

   Use `--identity-mode service` nos dois comandos ao repetir o ensaio legado com Service Tokens.

3. Inicie apenas o conector do túnel `devfest-mac`, em primeiro plano, para a janela do ensaio. Cole o token do conector quando o terminal solicitar. O comando o passa por ambiente ao processo. A origem escuta em loopback e o perfil bloqueia o acesso ao home. O Colab usa HTTPS verificado até o Access. [Parâmetros do cloudflared](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/run-parameters/#token)

   ```sh
   (
     printf 'Token do conector: '
     read -rs TUNNEL_TOKEN
     printf '\n'
     export TUNNEL_TOKEN
     cloudflared tunnel --no-autoupdate --metrics 127.0.0.1:0 run
   )
   ```
4. Abra um runtime hospedado limpo do Colab. Primeiro confirme que o Access impede que o Agent Card e o RPC cheguem ao Mac sem credenciais. Para o modo `email`, siga o [login individual](#identidade-individual-por-e-mail) e rode a etapa online. Para o modo `service`, configure os dois Secrets de Access antes de executar o notebook.
5. Confirme a descoberta do Agent Card, três respostas JSON-RPC com `Content-Type: text/event-stream` e a sequência `allowed → denied → allowed`. Compare o marcador `X-DevFest-Run` visto no Colab com a sessão do Mac. Registre horário, transporte, estados e marcador, mantendo credenciais e dados pessoais fora do registro.
6. Use `gemini-3.8-flash` para a rodada com geração. Se o modelo estiver indisponível, use o smoke A2A com os casos fixos. Se a rota, a autenticação ou o streaming falharem, siga com o exercício local para a turma. O túnel nomeado preserva SSE quando a origem emite `text/event-stream`. [Streaming no Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/troubleshoot-tunnels/common-errors/#cloudflare-tunnel-is-buffering-my-streaming-response-instead-of-streaming-it-live) · [Streaming no A2A](https://a2a-protocol.org/latest/specification/#942-sendstreamingmessage)
7. Abra `http://127.0.0.1:8788/painel` no Mac ou [o painel remoto](https://devfest.mathai.com.br/painel) em uma janela anônima enquanto o conector está ativo. O painel conta identidades autenticadas, consultas de Agent Card e decisões do executor. Usa apelidos como `Agente 01`, derivados em memória a partir da identidade assinada pelo Access. A API guarda até 24 eventos, e a página mostra os 12 mais recentes. O histórico zera ao reiniciar.
8. Para isolar o transporte, rode a etapa online no Colab com `RUN_GEMINI = False` e `RUN_A2A_SMOKE = True`. O teste usa a autenticação selecionada e os IDs fixos do exercício. Passe para `RUN_GEMINI = True` e `RUN_A2A_SMOKE = False` para validar a geração e a integração com o 3.8 Flash. Confira que o painel abre sem credenciais. Sem autenticação, o Agent Card e o RPC devem redirecionar para o login ou ser bloqueados pelo Access, conforme a política.

## Encerramento e revogação

Desative os Service Tokens do ensaio e das duplas ao fechar a janela. Exclua os pares descartáveis quando a organização concluir a sessão. Revogar apenas as sessões da aplicação permite novas autenticações enquanto o token de serviço permanece válido. Pare o conector e o processo do apresentador e confirme que o serviço remoto deixou de responder com dados da oficina. Se a organização desativar a rota, mantenha a proteção Access até a retirada da rota e do DNS. [Desativar e revogar Service Tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/#revoke-service-tokens)

Na cópia de distribuição, mantenha `RUN_GEMINI = False`, `RUN_A2A_SMOKE = False` e as saídas limpas. Nas cópias usadas para o ensaio, remova os pares temporários do painel de Secrets após a revogação.
