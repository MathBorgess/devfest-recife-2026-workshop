# DevFest Recife 2026 · Segurança de agentes

Você vai montar um agente de suporte de um passo e verificar quem pode acessar cada recurso. A dupla ganha a flag da oficina quando o FAQ funciona, a leitura restrita retorna `denied` e o FAQ segue disponível.

## Comece aqui

O [guia da turma](docs/participantes.md) reúne os materiais, o preparo e os passos de entrada.

1. Comece pela trilha **Sem chave**. Com acesso ao GitHub privado, use [Open in Colab — Sem chave](https://colab.research.google.com/github/MathBorgess/devfest-recife-2026-workshop/blob/967c870a53672d657628f7662c88e404b635a7cf/notebooks/DevFest_02_ADK_Sem_Chave.ipynb). Para a turma sem acesso ao GitHub, use a cópia avulsa entregue pela organização. Abra o [Colab](https://colab.research.google.com/) e selecione **Arquivo → Fazer upload de notebook**.
2. No Colab gratuito, selecione CPU padrão e use **Ambiente de execução → Executar tudo**. A primeira execução pode baixar o Google ADK. Confira os três recibos da ferramenta e a negação sem conteúdo. Durante a oficina, rode bloco a bloco e compare suas previsões com as respostas.
3. A trilha opcional está em [Open in Colab — Gemini](https://colab.research.google.com/github/MathBorgess/devfest-recife-2026-workshop/blob/967c870a53672d657628f7662c88e404b635a7cf/notebooks/DevFest_01_ADK_Gemini.ipynb). Veja a elegibilidade e o uso de Secrets no [guia das duas trilhas](notebooks/LEIA-ME.md). O [relatório do ensaio](docs/ensaio-colab-free.md) detalha as verificações e pendências.

A rodada A2A e a flag seguem o roteiro de demonstração com o notebook `DevFest_Gemini_Autoridade_MVP.ipynb`. Para começar essa rodada, abra a cópia avulsa e rode primeiro com `RUN_GEMINI = False` e `RUN_A2A_SMOKE = False`.

## Etapa online com Gemini e A2A

1. Instale o `cloudflared` e confira `cloudflared --version` no terminal. Quando o apresentador liberar a rodada, informe um e-mail acessível e o código da sala na [página de inscrição](https://devfest.mathai.com.br/entrar). No Colab hospedado, rode **Configurar o ambiente opcional** com `AUTH_MODE = "email"`, `RUN_A2A_SMOKE = True` e `RUN_GEMINI = False`. [Instalação por sistema](https://developers.cloudflare.com/tunnel/downloads/)
2. Depois que a inscrição mostrar **E-mail liberado**, solicite o PIN com o mesmo endereço pelo fluxo de login individual e confirme na página do Cloudflare. Execute a célula seguinte e informe o token temporário no campo oculto quando aparecer, ou habilite `CF_ACCESS_USER_TOKEN` antes de executar. Confira as três decisões `allowed → denied → allowed`, o marcador da sessão e a flag da terceira resposta. [Passos da rodada online](docs/participantes.md#rodada-online-opcional)
3. Se a rodada com modelo estiver disponível, use `RUN_A2A_SMOKE = False`, `RUN_GEMINI = True` e `MODEL_ID = "gemini-3.8-flash"`. Habilite sua chave `GEMINI_API_KEY` em **Secrets** e execute as mesmas duas células. [Chaves no Google AI Studio](https://aistudio.google.com/api-keys)
4. Durante a sessão, acompanhe os totais e apelidos temporários no [painel do workshop](https://devfest.mathai.com.br/painel). O painel abre na janela de demonstração. Se a rota ficar indisponível, use a atividade local.

Use os exemplos fictícios fornecidos. Antes de compartilhar uma cópia, volte ao modo local e limpe as saídas.

## Se cair a internet

Use a cópia baixada no Jupyter local, se já estiver instalado, ou rode o exercício com Python 3:

```sh
python3 devfest_mock.py
```

No Windows, use `python devfest_mock.py` se `python3` não existir. A saída traz 12 casos verificados, a resposta do FAQ antes e depois da negação e a flag da oficina. Os dados são fictícios. Gemini é opcional e usa o Secret individual do Colab.

## Apresentador

O [guia do apresentador](LEIA-ME-apresentador.md) reúne a agenda, o ensaio e o teste A2A em loopback. Consulte também o [procedimento de credenciais e acesso remoto](docs/credenciais-workshop.md) e o [roteiro de ativação da autoinscrição](docs/autoinscricao-a2a.md). Para a turma, distribua uma cópia limpa do notebook ou o kit offline avulso.
