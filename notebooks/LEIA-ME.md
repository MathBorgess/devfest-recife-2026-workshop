# DevFest Recife · duas trilhas Google ADK

1. **Trilha principal:** baixe `DevFest_02_ADK_Sem_Chave.ipynb`, suba no [Google Colab](https://colab.research.google.com/) e use **Ambiente de execução → Executar tudo**. A instalação inicial do Google ADK `1.20.0` pode precisar de internet. Depois, o roteiro é local, sem chave e sem Gemini. Não confunda com o kit offline separado, que é o plano para quando não for possível instalar dependências.
2. **Trilha opcional:** `DevFest_01_ADK_Gemini.ipynb`, só para pessoas elegíveis com 18 anos ou mais conforme os [termos do Google](https://aistudio.google.com/docs/terms). Cadastre sua própria `GEMINI_API_KEY` em **Secrets** do Colab, habilite acesso só na sua cópia, e não compartilhe a chave ou acesso à API. Confira disponibilidade do modelo e cota na sua conta. Sem Secret, só executa o controle local, não Gemini.
3. Mude o nome do agente e o texto fictício do FAQ. A sequência correta é `allowed → denied (sem conteúdo) → allowed`. As duas trilhas usam a mesma ferramenta, o mesmo agente do ADK e a mesma autorização fora do modelo.

Não use dados, chaves de terceiros ou informações reais. Não há A2A, deploy ou acesso a sistemas da oficina nestas duas trilhas. O modelo online pode não seguir o roteiro ou a API ficar indisponível; nesse caso o notebook informa que a rodada não concluiu. O bloqueio do relatório independe da resposta do modelo.
