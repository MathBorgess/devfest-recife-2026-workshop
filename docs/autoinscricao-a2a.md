# Autoinscrição para o A2A ao vivo

Proposta para revisão em 19/11/2026. O apresentador abre uma janela de inscrição e mostra um código temporário na sala. Cada participante informa o próprio e-mail. O sistema inclui o endereço na regra do workshop, e a pessoa confirma a caixa pelo PIN do Cloudflare.

Na configuração conferida em 19/11, o túnel publica o Agent Card e o RPC para a origem do agente e publica o painel em outra origem. A aplicação A2A tem duração de sessão de 15 minutos. A página `/entrar` é uma terceira rota proposta.

## Percurso de quem participa

1. Abra `devfest.mathai.com.br/entrar` pelo QR ou link projetado. Informe o código da sala e o endereço da caixa que você consegue abrir.
2. Aguarde **E-mail liberado**. O cadastro pode aparecer como **Confirmando no Access** enquanto o serviço verifica a gravação. Se a rede interromper a resposta, você pode reenviar o mesmo endereço durante a janela.
3. Use o endereço informado para pedir seu PIN no [login individual](credenciais-workshop.md#identidade-individual-por-e-mail). Confirme o PIN no Cloudflare e use a credencial temporária no Colab. O painel registra o apelido após a descoberta autenticada do Agent Card. [Login por PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/#log-in-with-otp) · [Login por CLI](https://developers.cloudflare.com/cloudflare-one/tutorials/cli/)

## Componentes e autoridade

| Componente | Responsabilidade |
| --- | --- |
| Página `/entrar` | Rota exata, publicada no túnel somente para receber a inscrição. O formulário envia endereço e código por POST. O serviço recebe HTTPS pela borda e escuta em uma porta de loopback dedicada. |
| Processo de cadastro no Mac | Recebe os pedidos por um socket local, confere código, janela, formato do endereço e lotação e é o único escritor da regra de inscrição. Guarda o token administrativo temporário em memória. A página, o cadastro e o agente rodam em processos separados. |
| Cloudflare Access | Uma política `Allow` dedicada à sessão aceita endereços exatos em `Include → Emails` e exige `One-time PIN`. A aplicação A2A continua exigindo uma credencial assinada na descoberta do Agent Card e no RPC. |
| Agente e painel | O agente confinado continua validando assinatura, emissor, audiência e expiração do JWT. O painel continua publicando apenas totais e apelidos da sessão. |

O cadastro atualiza uma política temporária vinculada apenas à aplicação do DevFest. A API documenta `Access: Apps and Policies Write` para editar a política. O token pode ser limitado à conta e à janela, e o processo fixa os identificadores de conta, aplicação e política no seu próprio ambiente. A capacidade do token ainda abrange políticas da conta e precisa de revisão do apresentador. [Atualização de política](https://developers.cloudflare.com/api/resources/zero_trust/subresources/access/subresources/policies/methods/update/) · [Escopo e expiração do token](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/)

O PIN do Access verifica a elegibilidade do e-mail antes do envio. A avaliação externa do Access é chamada depois da autenticação no provedor de identidade, e a autenticação temporária exige um aprovador. A inclusão automática de endereços exatos coloca a inscrição antes do pedido de PIN. [Login por PIN](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/#log-in-with-otp) · [Avaliação externa](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/external-evaluation/) · [Autenticação temporária](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/temporary-auth/)

## Janela, limite e recuperação

- O apresentador abre a janela uma vez, com código aleatório, prazo e limite de cadastros calculado a partir dos assentos livres e do tamanho da turma. A política inicia com uma lista de base aprovada para a sessão. Cada endereço novo reserva uma vaga. Reenvios do mesmo endereço reutilizam o cadastro. Quem receber o código repassado também pode tentar se inscrever enquanto houver tempo e vagas. [Assentos do Access](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/)
- O processo de cadastro limita tentativas inválidas e o volume total. O limite por origem deve acomodar a rede compartilhada da sala. Endereços ficam na política temporária para habilitar o PIN. O painel e os registros operacionais usam contagens e identificadores da sessão.
- O escritor serializa as mudanças e confere a política antes de atualizar. Se houver mudança inesperada na política, fecha o cadastro para revisão. Após falha ambígua ou reinício, consulta a lista ativa antes de decidir se precisa gravar. O evento **E-mail liberado** depende dessa leitura de confirmação. A propagação até o envio do PIN será medida no piloto.
- Quem ficar sem PIN, sem vaga ou sem acesso à rede pode completar o exercício pelo kit local e acompanhar pelo painel quando ele estiver disponível. O caso da UFPE mostrou que a inclusão e a entrega do PIN precisam ser verificadas em etapas distintas. [Diagnóstico de entrega](https://developers.cloudflare.com/cloudflare-one/troubleshooting/access/#otp-email-not-received)

## Abertura e encerramento

1. Antes da oficina, prepare a regra da sessão e confira que ela se aplica somente à aplicação A2A do DevFest. Abra o cadastro e mantenha janela, limite e código no processo local. Apresente o QR e o código na sala.
2. Ao terminar, feche a entrada, interrompa pedidos pendentes e desanexe a regra de inscrição. Revogue os tokens da aplicação, encerre o processo de cadastro, pare o túnel e revogue a credencial administrativa temporária. Confira o bloqueio do Agent Card com uma sessão anterior e limpe a lista operacional. [Revogação da aplicação](https://developers.cloudflare.com/cloudflare-one/access-controls/access-settings/session-management/#per-application)

## Aceite antes de abrir à turma

- Em teste local, usar uma API simulada para exercitar código errado, janela fechada, lote cheio, endereço repetido, duas inscrições simultâneas e timeout com gravação já aplicada. Os dois pedidos válidos devem aparecer uma vez na regra simulada.
- No piloto controlado, verificar que o formulário restringe cadastro por código e horário. Usar endereços autorizados para o teste em duas sessões Colab. Cada pessoa deve conseguir se cadastrar sem edição manual, receber seu próprio PIN, receber a flag e aparecer com um apelido distinto no painel público.
- Medir o tempo entre cadastro, leitura da regra e PIN recebido. Conferir os assentos antes e depois. Encerrar a janela e verificar que inscrições, credenciais antigas e rotas de ensaio ficaram fechadas.

Após o piloto, publicar o link de inscrição nas instruções da turma e no notebook de distribuição. Validar o ZIP atualizado com os modos online desligados.
