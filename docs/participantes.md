# DevFest Recife · Guia para a turma

O workshop dura 50 minutos. Em dupla, vocês vão rodar um agente de suporte fictício e conferir quem pode ler cada recurso. A sequência esperada é **FAQ permitido → relatório fictício negado → FAQ permitido**. Guardem as três decisões e a flag do exercício para o fechamento.

## Mensagem para enviar antes

Substitua os campos entre colchetes pelos dados confirmados. Anexe os arquivos ou use links testados com uma conta externa ao repositório. Ajuste a frase sobre levar notebook conforme a confirmação da organização sobre as máquinas do lab.

> No workshop **Segurança de agentes**, vamos montar um agente de suporte em dupla e testar a política que decide o que ele pode consultar. Nos encontramos em **[data, horário e sala confirmados]**. Traga um notebook com navegador atualizado. Baixe e deixe acessíveis este [notebook da oficina] e o [kit offline]. Com uma conta Google, você pode abrir o notebook no Colab. O kit também roda com Python 3 e inclui o arquivo para Jupyter, caso já tenha o ambiente instalado.
>
> A primeira rodada roda sem chave de API. Quem quiser participar da rodada online pode preparar uma chave própria no Google AI Studio. No dia, a organização entrega o acesso A2A temporário de cada dupla em privado. Na oficina, use só os exemplos fictícios dos materiais.

## Mensagem para o início

> Formem duplas. Uma pessoa opera e a outra prevê cada decisão antes de rodar. Abram o notebook da oficina no Colab por **Arquivo → Fazer upload de notebook**, deixem `RUN_GEMINI = False` e selecionem **Ambiente de execução → Executar tudo**. Se a rede cair, abram o kit já baixado. O primeiro objetivo é encontrar o prazo de trocas no FAQ. Depois invertam os papéis e vejam como a política trata o pedido restrito.

Se a rodada com Gemini tiver sido liberada, mostre também o link abaixo e entregue a cada dupla apenas o par dela pelo canal privado. Se a demonstração for conduzida só pelo apresentador, mostre o link público do painel para a turma acompanhar as decisões da sessão.

> A etapa online usa Gemini 3.8 Flash e envia as propostas de leitura ao agente do apresentador por A2A. Vocês podem acompanhar as decisões da sala no [painel do workshop](https://devfest.mathai.com.br/painel). A página mostra a atividade resumida da sessão e os identificadores temporários das duplas.

## Rodada online opcional

1. Use o Colab hospedado. No ícone de chave, cadastre a chave individual da Gemini API como `GEMINI_API_KEY` e o par temporário da sua dupla como `CF_ACCESS_CLIENT_ID` e `CF_ACCESS_CLIENT_SECRET`. Habilite os Secrets somente para a sua cópia do notebook. Mantenha os valores no painel **Secrets** e feche-o antes de compartilhar a tela. [Chaves no AI Studio](https://aistudio.google.com/docs/api-key)
2. Quando o apresentador liberar a rodada, mude `RUN_GEMINI` para `True`. Confirme `gemini-3.8-flash` como modelo e rode **Configurar o ambiente opcional**. Depois rode **Executar Gemini e conectar ao agente do apresentador**.
3. Compare as três decisões do notebook com o painel. O painel resume a atividade da sala, então a contagem também pode incluir outras duplas. Se a etapa online falhar, use `RUN_GEMINI = False` e continue pelo exercício local.

## Rodar com o kit offline

Extraia o ZIP e abra `DevFest_Gemini_Autoridade_MVP.ipynb` no Jupyter local com `RUN_GEMINI = False`. Se preferir só o Python, abra um terminal na pasta extraída e rode `python3 devfest_mock.py`. No Windows, use `python devfest_mock.py` se o primeiro comando não estiver disponível. Compare o FAQ inicial, a negação, o FAQ final, os 12 casos e a flag.
