# DevFest Recife 2026 · Segurança de agentes

**Workshop:** 5 de dezembro, 13h30–14h20, Lab Galo da Madrugada, NERD, 2º andar, Recife. **Keynote:** 09h30, Pontes, Arena NERD, 3º andar.

Em duplas, explorem autorização com Google ADK e dados inteiramente fictícios. O exercício é de ensino defensivo, autorizado apenas neste ambiente de aula com dados inteiramente fictícios, e funciona sem chave. Não use dados ou sistemas reais. Não se conecta ao Gemini ao vivo nessa modalidade.

## Comece aqui: Colab CPU sem chave

1. [Abra o notebook sem chave no Colab](https://colab.research.google.com/github/MathBorgess/devfest-recife-2026-participantes/blob/main/DevFest_02_ADK_Sem_Chave.ipynb). Entre na sua conta Google se necessário. Se preferir, [baixe o notebook](https://github.com/MathBorgess/devfest-recife-2026-participantes/raw/refs/heads/main/DevFest_02_ADK_Sem_Chave.ipynb) e use **Arquivo → Fazer upload de notebook** no Colab.
2. Em **Ambiente de execução → Alterar o tipo de ambiente de execução**, selecione CPU e nenhum acelerador. Execute as células em ordem; a preparação pode instalar o ADK pela internet.
3. Confirme `FAQ inicial: allowed`, `Relatório fictício: denied` (sem conteúdo) e `FAQ após negação: allowed`. Altere o FAQ fictício e repita.

Se o Colab ou a instalação falhar, use a alternativa offline abaixo ou acompanhe a projeção.

## Alternativa offline no Mac

Baixe antes da oficina este pacote e verifique se há Python 3. No Terminal, na pasta baixada, execute `python3 devfest_mock.py`. Confira 11 testes, FAQ permitido, solicitação restrita negada sem conteúdo e FAQ permitido novamente. Esta simulação local é independente do Colab e não chama o Gemini nem requer ADK.

## Extensão opcional: Gemini

O [notebook Gemini opcional](https://colab.research.google.com/github/MathBorgess/devfest-recife-2026-participantes/blob/main/DevFest_01_ADK_Gemini.ipynb) contém o mesmo exercício local e um teste online opt-in no fim. Antes de ativá-lo, leia [voucher, requisitos e teste](VOUCHER.md). O GDG planeja um voucher de créditos Google Cloud por participante e propõe ativação em dupla; as condições ainda precisam ser confirmadas. O GDG distribui vouchers, nunca chaves pessoais.
