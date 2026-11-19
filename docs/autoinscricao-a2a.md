# Autoinscrição para o A2A ao vivo

O apresentador abre a inscrição por uma janela curta e mostra o código da sala. Cada pessoa cadastra um e-mail que consegue acessar. O Cloudflare Access envia um PIN depois que a inclusão do endereço na política foi confirmada. Use a entrada com a turma após o [aceite do piloto](#aceite-do-piloto).

## Preparar Cloudflare e a origem

| Endereço | Origem no Mac | Regra na borda |
|---|---|---|
| `/entrar` | `http://127.0.0.1:8789` | Aplicação **DevFest Cadastro Público**, no caminho `/entrar`, com a regra dedicada **DevFest Cadastro Público Bypass**. Publique a origem com o padrão exato `^/entrar$`. |
| `/` e `/.well-known/agent-card.json` | `http://127.0.0.1:8787` | Aplicação **DevFest Recife A2A**, com **Protect with Access**, e origem com validação de JWT em `--identity-mode email`. |
| `/painel` e `/painel/dados` | `http://127.0.0.1:8788` | Mantenha a rota de leitura do [painel do workshop](credenciais-workshop.md#preparação-do-túnel-e-da-aplicação). |

Configure as três origens do túnel `devfest-mac` conforme os caminhos acima. Limite o **Bypass** da entrada à aplicação **DevFest Cadastro Público**, usando o hostname `devfest.mathai.com.br` com o caminho `/entrar` e sem wildcard. Antes do piloto, confirme que o card e o RPC continuam protegidos. [Caminhos e precedência no Access](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/)

1. Na conta MathAI, confirme que **DevFest Recife A2A** é **Self-hosted**, tem o domínio exato `devfest.mathai.com.br` e usa sessão de 15 minutos. Habilite **One-time PIN** como provedor. Suba o Mac conforme o [procedimento do apresentador](credenciais-workshop.md#subida-e-ensaio).
2. Crie a política reutilizável **DevFest Autoinscrição**, com ação **Allow**, `Include → Emails` com ao menos um endereço inicial previamente autorizado, `Require → Login Methods → One-time PIN` e sem `Exclude`. Vincule-a apenas à aplicação **DevFest Recife A2A**. Anote em privado a lista inicial para restaurá-la ao terminar e confira os assentos disponíveis. [Login por PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/#log-in-with-otp) · [Assentos do Access](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/)
3. Separe os IDs da conta, da aplicação A2A, da política reutilizável e do método **One-time PIN**. O ID da aplicação usado no comando é o recurso da API do Access. O valor **AUD** continua reservado à validação do JWT na origem.
4. Crie um token de API temporário na conta MathAI com **Account → Access: Apps and Policies → Edit**. Use a menor validade que cubra o piloto e a limpeza, e revogue-o no fim. A permissão abrange políticas da conta. O processo local valida os IDs, o nome e domínio da aplicação e o vínculo exclusivo antes de atuar na política dedicada. [Atualização de política](https://developers.cloudflare.com/api/resources/zero_trust/subresources/access/subresources/policies/methods/update/) · [Escopo e expiração do token](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/)

O formulário usa um processo HTTP de loopback sem o token administrativo. O cadastrador recebe pedidos pelo socket Unix de uma pasta privada e usa o token em memória para gravar a política. O agente A2A e o painel escutam em portas distintas, separadas do cadastro. Se a política divergir do estado esperado, o cadastrador fecha a janela para revisão.

## Ensaiar localmente

Na raiz do repositório, execute os casos com a API do Access simulada. Eles verificam o formulário, o socket, a regra dedicada, código incorreto, janela fechada, lotação, duplicatas, concorrência e gravação com resposta perdida.

```sh
python3 -B -m unittest -v test_autoinscricao_a2a
```

## Abrir o piloto

1. Prepare a pasta local da inscrição a partir da raiz do repositório. Use um terminal fora da projeção.

   ```sh
   cadastro_dir="$(mktemp -d /tmp/devfest-cadastro.XXXXXX)"
   chmod 700 "$cadastro_dir"
   cadastro_dir="$(cd "$cadastro_dir" && pwd -P)"
   cp registrar_a2a.py inscricao_a2a.py "$cadastro_dir/"
   printf '%s\n' "$cadastro_dir"
   ```

   Se o Python do Mac falhar na validação do certificado da API, use `SSL_CERT_FILE=/etc/ssl/cert.pem` no ambiente do cadastrador para carregar o pacote de certificados do sistema. Mantenha a validação TLS ativa.

2. No primeiro terminal, defina `ACCESS_ACCOUNT_ID`, `ACCESS_APPLICATION_ID`, `ACCESS_POLICY_ID` e `ACCESS_LOGIN_METHOD_ID` com os IDs conferidos. Inicie o cadastrador. O exemplo abre 10 minutos e permite dois endereços novos além da lista inicial. Nos dois campos ocultos, informe o token administrativo e um código de sala aleatório de 8 a 64 caracteres ASCII com letras, números ou hífens. A duração conta a partir do início do cadastrador.

   ```sh
   cd "$cadastro_dir"
   python3 -B registrar_a2a.py --socket "$PWD/cadastro.sock" \
     --account-id "$ACCESS_ACCOUNT_ID" --application-id "$ACCESS_APPLICATION_ID" \
     --policy-id "$ACCESS_POLICY_ID" --login-method-id "$ACCESS_LOGIN_METHOD_ID" \
     --duration 600 --capacity 2
   ```

3. No segundo terminal, entre no diretório impresso no passo 1 e inicie o formulário. Confira `http://127.0.0.1:8789/entrar` em loopback. Com as origens preparadas, inicie somente o conector do workshop e abra a entrada em uma janela anônima.

   ```sh
   python3 -B inscricao_a2a.py --socket "$PWD/cadastro.sock" --port 8789
   ```

4. Na sala, mostre o QR com o endereço da entrada e o código em texto separado. Use [https://devfest.mathai.com.br/entrar](https://devfest.mathai.com.br/entrar) como destino do QR. O código pode ser repassado por quem o viu. Defina a janela e a lotação conforme a turma e os assentos disponíveis.
5. Cada pessoa usa um e-mail que consegue abrir e o código exibido. **E-mail liberado** confirma que a política retornou com a inclusão. Em **Confirmação pendente**, tente novamente com o mesmo endereço. Se persistir, feche a entrada, confira a política e recalcule vagas e tempo restantes antes de reiniciar. **Vagas preenchidas** ou **Inscrições fechadas** indicam que a pessoa pode seguir pela atividade local.
6. Depois de **E-mail liberado**, cada pessoa solicita o PIN usando o [login individual](credenciais-workshop.md#identidade-individual-por-e-mail), confirma o PIN na página do Access e executa a rodada A2A no Colab. O painel inclui um apelido após a primeira descoberta autenticada. Se o PIN demorar, verifique o endereço ativo e a pasta de spam. [Diagnóstico da entrega do PIN](https://developers.cloudflare.com/cloudflare-one/troubleshooting/access/#otp-email-not-received)

A regra temporária retém os e-mails cadastrados para o login no Access. Registre apenas contagens, marcadores da sessão e latências de teste no diário do ensaio. Oriente a turma a usar a atividade local caso faltem PIN, vaga ou rede.

## Fechar e limpar

1. Feche o formulário e interrompa o cadastrador com `Ctrl+C` nos terminais correspondentes. Mantenha a janela do conector apenas enquanto executa as verificações de encerramento.
2. No Access, desvincule a política temporária e restaure a lista de e-mails à base registrada, ou remova a política descartável conforme a configuração do ensaio. Revogue as sessões da aplicação **DevFest Recife A2A** e o token administrativo temporário. [Revogação de sessões da aplicação](https://developers.cloudflare.com/cloudflare-one/access-controls/access-settings/session-management/#per-application)
3. Verifique na borda que a credencial antiga foi bloqueada e que a inscrição encerrou. Pare as origens e o conector do workshop. Confira as três portas locais e a remoção do socket. Em cópias de ensaio, remova apenas os tokens temporários da sessão e limpe as saídas.

## Aceite do piloto

| Verificação | Evidência a registrar |
|---|---|
| Borda | Em sessão sem credencial, `GET /entrar` abre o formulário. Código inválido e janela fechada deixam a política intacta. O Agent Card e o RPC continuam protegidos. |
| Inscrição e PIN | Uma caixa autorizada para teste passa pelo formulário sem edição manual e recebe o PIN. Registre o tempo até **E-mail liberado** e até o PIN. Use outra caixa em uma sessão independente quando houver um segundo participante disponível para ensaiar a separação de identidades. |
| A2A e painel | No Colab hospedado, confirme a descoberta do Agent Card, a resposta `allowed` para o FAQ e o marcador da origem. No painel, compare a contagem antes e depois e confirme que o apelido foi exibido. O teste de inscrição pode rodar sem Gemini. |
| Encerramento | Confirme assentos antes e depois, restauração da política, bloqueio da credencial antiga e saída dos processos de ensaio. |

Em 19/11/2026, o formulário público recusou um código inválido. Com o código da sala, a primeira resposta ficou pendente e a repetição com o mesmo endereço retornou **E-mail liberado**, após a leitura de confirmação da política dedicada. O PIN chegou ao e-mail usado no piloto. A sessão do Colab terminou aguardando a confirmação do PIN e o painel registrou zero agentes. A lista inicial da política foi restaurada, a política foi desvinculada da aplicação e o token temporário foi revogado.
