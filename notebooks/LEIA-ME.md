# DevFest Recife · seu primeiro agente em Colab

## Comece pelo notebook sem chave

1. Abra o [Google Colab](https://colab.research.google.com/). Use **Arquivo → Fazer upload de notebook** e selecione o `DevFest_02_ADK_Sem_Chave.ipynb` avulso, entregue pela organização. A conta Google para o Colab é suficiente.
2. Em **Ambiente de execução → Alterar o tipo de ambiente de execução**, selecione **Nenhum** como acelerador (CPU). Execute as células de cima para baixo. A preparação usa o ADK disponível no ambiente e informa a versão. Caso falte o ADK, a célula baixa a versão `1.20.0` em uma pasta temporária e pode levar alguns minutos. Se a rede falhar antes da instalação, peça o kit offline à organização.
3. Na etapa 2, personalize o nome do agente e a frase fictícia que começa com `DEMO:`. Na etapa 4, ligue a função `consultar_documento` em `tools=[consultar_documento]`. Confira `FAQ inicial: allowed`, `Relatório fictício: denied` e `FAQ após negação: allowed` na etapa 6. O recibo do relatório deve conter apenas `{'status': 'denied'}`.
4. Depois de editar, execute a célula alterada e todas as seguintes. Se precisar recuperar o estado, use **Ambiente de execução → Executar tudo**.

## Extensão opcional com Gemini

O `DevFest_01_ADK_Gemini.ipynb` inclui as mesmas seis etapas locais e uma etapa opcional com Gemini 4 Hydrogen (`gemini-4-hydrogen`). Use a extensão se você tiver 18 anos ou mais e for elegível para a Gemini API. Confira o acesso ao modelo e a cota do seu projeto. A API pode gerar cobrança. [Termos do Google](https://aistudio.google.com/docs/terms)

Na etapa 7, use sua própria chave `GEMINI_API_KEY` no painel **Secrets** do Colab, com acesso só na sua cópia. Mude `USAR_GEMINI` para `True` e execute essa etapa quando quiser testar a API. Se a API falhar, siga com os recibos da etapa 6. Use dados fictícios em toda a atividade.
