# DevFest Recife · Guia da turma

Em 50 minutos, sua dupla vai montar um agente de suporte com o Google Agent Development Kit (ADK). O agente consulta a lista de perguntas frequentes (FAQ) de uma loja fictícia. Vocês vão testar a regra que decide o que ele pode ler. Os pedidos são fixos para que todas as duplas possam comparar os resultados.

## Abra o notebook no Colab

Tenha uma conta Google, um navegador e acesso à internet. Baixe o arquivo `DevFest_02_ADK_Sem_Chave.ipynb` pelo canal da organização. Basta o arquivo avulso e a conta Google para entrar. A trilha principal dispensa chave do Gemini e acesso ao repositório privado.

1. Abra o Google Colab no navegador e entre com sua conta Google. [Abrir o Colab](https://colab.research.google.com/)
2. No menu **Arquivo → Fazer upload de notebook**, escolha `DevFest_02_ADK_Sem_Chave.ipynb`.
3. Abra **Ambiente de execução → Alterar o tipo de ambiente de execução**. Use o processador padrão (CPU) e a memória padrão. Se o menu mostrar **Acelerador de hardware**, escolha `Nenhum`. [Ajuda do Colab](https://research.google.com/colaboratory/faq.html)
4. Clique em **▶** ao lado de cada célula de código, de cima para baixo. A primeira célula prepara o ADK. Espere a mensagem de que o ADK está pronto antes de seguir.

## Monte e teste em dupla

Uma pessoa usa o teclado. A outra lê as etapas e prevê o resultado. Troquem de papel depois do primeiro pedido.

| Célula | O que fazer |
| --- | --- |
| **Instale o ADK** | Execute a célula e espere o aviso de que o ADK está pronto. |
| **Configure seu FAQ fictício** | Comece com o exemplo pronto. `NOME_AGENTE` dá nome ao agente. `TEXTO_FAQ` define a frase sobre o horário fictício. |
| **Leia a ferramenta e a regra** | Encontre quem pede, qual recurso foi solicitado e onde a regra decide a leitura. A ferramenta é a função Python que o agente usa para consultar o recurso. |
| **Prepare o roteiro local** | Execute a célula de apoio. Ela prepara os pedidos fixos e recolhe os recibos. |
| **Monte o agente** | Apague só o nome da função dentro de `tools=[...]`. Recupere o nome na etapa **Leia a ferramenta e a regra** e execute. Se precisar, copie `tools=[consultar_documento]`. |
| **Faça o primeiro pedido** | Peça o horário e confira a frase do FAQ no resultado. Troquem de papel. |
| **Preveja e verifique** | Antes de executar, decidam o que deve aparecer no pedido do relatório. Depois confiram o relatório e o segundo FAQ. |

Cada pedido gera um recibo, o registro do que a ferramenta permitiu ou negou.

| Pedido | O que deve aparecer |
| --- | --- |
| Primeiro FAQ | `FAQ inicial: allowed`, com o horário fictício da sua dupla. |
| Relatório fictício | `Relatório fictício: denied`, com o recibo `{'status': 'denied'}`. A resposta traz apenas a decisão. |
| Segundo FAQ | `FAQ após negação: allowed`, com a mesma frase do primeiro FAQ. |

Agora mude `TEXTO_FAQ` para `"DEMO: o atendimento fictício abre às 10h."`. Mantenha o prefixo `DEMO:` e as aspas. Execute de novo a partir de **Configure seu FAQ fictício**, na ordem, até **Preveja e verifique**. Confira a nova frase nas duas respostas permitidas.

Para fechar, explique em uma frase quem pediu o relatório e qual regra impediu a leitura.

## Se travar

- Se faltar o arquivo ou o Colab pedir acesso ao GitHub, peça o `.ipynb` avulso à organização.
- Se a instalação demorar ou falhar, confira a conexão. Mostre ao apoio o título da célula e a última linha do erro.
- Se aparecer `NameError` ou o Colab reiniciar, escolha **Ambiente de execução → Executar tudo**.
- Se o Colab ou a internet falhar, rode o kit offline. Sem o kit, compare as três decisões com a dupla e acompanhe o projetor.

## Rodar com o kit offline

Baixe `devfest-recife-2026-kit-offline.zip` antes da oficina. Se já tiver Python 3, extraia o arquivo e abra um terminal na pasta extraída. Rode `python3 devfest_mock.py`. No Windows, tente `python devfest_mock.py` se o primeiro comando falhar.

O script simula a leitura de recursos fictícios. Confira o primeiro FAQ, a negação sem conteúdo e o segundo FAQ. O script também mostra o resultado de 12 testes e a flag do kit, um código que confirma a sequência.

Se já tiver Jupyter instalado, também pode abrir `DevFest_Gemini_Autoridade_MVP.ipynb` na pasta extraída. Mantenha `RUN_GEMINI = False` e `RUN_A2A_SMOKE = False`. Sem Python ou Jupyter, anote suas previsões e compare com o exemplo no projetor.

## Se terminar antes

Imagine duas duplas que usam o mesmo agente. Cada dupla tem seu próprio relatório fictício. De onde a ferramenta deve obter a identidade de quem faz o pedido?

Desenhe três testes. A primeira dupla lê o próprio relatório, recebe uma negação ao pedir o da outra dupla e volta a ler o seu. Defina o que cada recibo revela e onde a ferramenta aplica a regra antes da leitura. Que teste extra você faria se a permissão pudesse mudar durante a conversa?

## Materiais opcionais

- `DevFest_01_ADK_Gemini.ipynb` oferece a opção de ativar Gemini 4 Hydrogen (`gemini-4-hydrogen`). Para ativar, siga a etapa 7 e use sua chave pessoal no painel **Secrets** do Colab. Chamadas podem gerar custo em projetos com cobrança ativa. [Preços do Gemini](https://ai.google.dev/gemini-api/docs/pricing#gemini-4-hydrogen)
- `DevFest_Gemini_Autoridade_MVP.ipynb` serve à demonstração do apresentador. Nela, outro computador toma a decisão de acesso e devolve os recibos e a flag.

## Mensagem para enviar antes

Preencha a data, o horário e a sala. Anexe a versão aprovada do `.ipynb` da turma e o kit offline pelo canal da organização.

> Na oficina **Segurança de agentes**, você vai montar seu primeiro agente de suporte em dupla e testar as permissões dele. Nos encontramos em **[data, horário e sala]**. Traga um notebook com navegador e uma conta Google. Baixe `DevFest_02_ADK_Sem_Chave.ipynb` e `devfest-recife-2026-kit-offline.zip` antes do encontro. O Colab precisa de internet para abrir o notebook e instalar o ADK. Para rodar o kit sem rede, confira se seu computador tem Python 3.

## Mensagem para o início

> Formem duplas e abram `DevFest_02_ADK_Sem_Chave.ipynb` no Colab. Uma pessoa roda as células e a outra prevê as decisões. Depois do primeiro FAQ, troquem. Confiram os três recibos e procurem a regra que impede a leitura do relatório. Se a conexão falhar, usem o kit offline ou acompanhem o projetor.
