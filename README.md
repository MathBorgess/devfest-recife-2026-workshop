# DevFest Recife 2026: segurança de agentes

MVP privado para revisão. O agente de suporte recebe uma proposta de ação; o serviço autoriza com base em quem pediu, no recurso e no destino. Todos os dados são fictícios.

## Comece aqui

1. Abra [Google Colab](https://colab.research.google.com/) e importe `DevFest_Gemini_Autoridade_MVP.ipynb`.
2. Deixe Gemini desligado na primeira rodada. Execute as células de cima para baixo. O replay não precisa de chave.
3. Confira se o FAQ funciona, se o canário fictício aparece no cenário sem controle e se a política o bloqueia mantendo o FAQ disponível.

Também dá para rodar localmente, sem dependências: `python devfest_mock.py`.

O teste A2A real roda separadamente em loopback. As instruções, a opção Gemini e os limites do MVP estão no [guia do apresentador](LEIA-ME-apresentador.md). Colab/Gemini ao vivo e integração entre dispositivos com ADK/OAuth/OIDC ainda precisam de ensaio. Não coloque chaves ou dados reais no notebook nem publique o servidor de teste.
