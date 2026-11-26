# DevFest Recife · Guia para a turma

O workshop dura 50 minutos. Em dupla, vocês vão rodar um agente de suporte fictício e conferir quem pode ler cada recurso. A sequência esperada é **FAQ permitido → relatório fictício negado → FAQ permitido**. Guardem as três decisões para o fechamento. A flag é da demonstração opcional com o notebook MVP.

## Entrada nas duas trilhas ADK

A trilha principal usa `DevFest_02_ADK_Sem_Chave.ipynb`. Abra o arquivo avulso recebido pelo canal da organização em **Arquivo → Fazer upload de notebook** no Colab. Use CPU padrão e **Ambiente de execução → Executar tudo**. A instalação inicial usa internet. Confira **FAQ permitido → relatório fictício negado sem conteúdo → FAQ permitido**. Os [links privados do GitHub e a trilha opcional Gemini](../README.md#comece-aqui) ficam no índice da oficina.

O roteiro abaixo é da demonstração com o notebook MVP, que inclui a flag, a etapa A2A e o fallback offline.

## Mensagem para enviar antes

Preencha data, horário e sala com os dados confirmados. Prepare os arquivos abaixo nesta ordem. Se usar links em vez de anexos, teste com uma conta sem acesso ao repositório privado. O link do GitHub é só para revisão interna.

1. **Trilha principal:** `DevFest_02_ADK_Sem_Chave.ipynb` avulso da [revisão validada em Colab hospedado](https://github.com/MathBorgess/devfest-recife-2026-workshop/blob/967c870a53672d657628f7662c88e404b635a7cf/notebooks/DevFest_02_ADK_Sem_Chave.ipynb). Antes do envio, confira que a cópia a distribuir é a dessa revisão e ensaie a abertura do anexo sem acesso ao GitHub.
2. **Contingência sem internet:** `devfest-recife-2026-kit-offline.zip`.
3. **Material opcional:** `DevFest_Gemini_Autoridade_MVP.ipynb` apenas se a rodada remota for confirmada. Não é pré-requisito para a trilha principal.

> No workshop **Segurança de agentes**, vamos montar um agente de suporte em dupla e testar a política que decide o que ele pode consultar. Nos encontramos em **[data, horário e sala confirmados]**. Traga seu notebook com navegador atualizado e uma conta Google para abrir o Colab. Baixe `DevFest_02_ADK_Sem_Chave.ipynb` e o kit offline antes da oficina. A trilha principal não exige chave de API nem acesso ao GitHub. Você só precisa de internet para abrir o Colab e instalar o ADK na primeira execução. Se quiser rodar o ZIP sem internet, confira antes se tem Python 3 instalado. A rodada remota, se confirmada, será explicada na sala.

## Mensagem para o início

> Formem duplas. Uma pessoa opera e a outra prevê a decisão. Abram `DevFest_02_ADK_Sem_Chave.ipynb` no Colab por **Arquivo → Fazer upload de notebook**, usem CPU padrão e selecionem **Ambiente de execução → Executar tudo**. Encontrem o prazo de trocas no FAQ. Depois, invertam os papéis e confiram o que a política responde ao pedido restrito e ao FAQ final. O notebook principal não usa as flags do MVP. Se a rede cair, usem o kit já baixado ou acompanhem a demonstração offline no projetor.

Para preparar a rodada individual, mostre o link de inscrição e o código na sala após o aceite do piloto. Abra o painel para a turma acompanhar as decisões da sessão.

> A etapa online envia pedidos de leitura ao agente do apresentador por A2A. Abra a [página de inscrição](https://devfest.mathai.com.br/entrar) e use o código mostrado na sala. As três decisões e a flag aparecem no seu Colab. O [painel do workshop](https://devfest.mathai.com.br/painel) mostra os totais da sessão e os apelidos temporários.

## Rodada online opcional

1. Quando o apresentador liberar a inscrição, abra a [página de entrada](https://devfest.mathai.com.br/entrar) e informe um e-mail que você consegue acessar e o código exibido na sala. Se aparecer **Confirmação pendente**, espere alguns instantes e tente o mesmo endereço. Enquanto isso, confira `cloudflared --version` no terminal, abra sua cópia no Colab hospedado e rode **Configurar o ambiente opcional** com `AUTH_MODE = "email"`, `RUN_A2A_SMOKE = True` e `RUN_GEMINI = False`. [Instalação por sistema](https://developers.cloudflare.com/tunnel/downloads/)
2. Depois de **E-mail liberado**, inicie o [login individual](credenciais-workshop.md#identidade-individual-por-e-mail) e peça o PIN com o mesmo e-mail. Digite o PIN na página do Cloudflare. Copie o token temporário e execute a célula seguinte. Cole-o no campo oculto, ou habilite o Secret `CF_ACCESS_USER_TOKEN` antes de executar. Se o PIN demorar, verifique o spam. Se a janela estiver fechada ou as vagas preenchidas, complete a atividade local e acompanhe o painel quando disponível.
3. Observe **FAQ permitido → relatório fictício negado → FAQ permitido**. O agente do apresentador acrescenta a flag `FLAG{A2A_…}` à última resposta da mesma tentativa autenticada. O painel acompanha as decisões usando apelidos.
4. Se a rodada com Gemini estiver disponível, use `RUN_GEMINI = True`, `RUN_A2A_SMOKE = False` e `MODEL_ID = "gemini-3.8-flash"`. Habilite seu Secret `GEMINI_API_KEY` e rode as duas células da seção online. [Chaves no AI Studio](https://aistudio.google.com/docs/api-key)

## Rodar com o kit offline

Extraia o ZIP e abra `DevFest_Gemini_Autoridade_MVP.ipynb` no Jupyter local com `RUN_GEMINI = False` e `RUN_A2A_SMOKE = False`. Se preferir só o Python, abra um terminal na pasta extraída e rode `python3 devfest_mock.py`. No Windows, use `python devfest_mock.py` se o primeiro comando não estiver disponível. Compare o FAQ inicial, a negação, o FAQ final, os 12 casos e a flag.
