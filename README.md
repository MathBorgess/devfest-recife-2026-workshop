# DevFest Recife 2026 · Segurança de agentes

Você vai montar um agente de suporte de um passo e verificar quem pode acessar cada recurso. A dupla ganha a flag da oficina quando o FAQ funciona, a leitura restrita retorna `denied` e o FAQ segue disponível.

## Comece aqui

O [guia da turma](docs/participantes.md) reúne os materiais, o preparo e os passos de entrada.

1. Baixe a cópia de `DevFest_Gemini_Autoridade_MVP.ipynb` entregue pela organização. Abra o [Google Colab](https://colab.research.google.com/) e use **Fazer upload de notebook**.
2. Deixe `RUN_GEMINI = False`. No menu **Ambiente de execução**, use **Executar tudo** para conferir o setup. Durante a oficina, rode bloco a bloco e compare suas previsões com as respostas.
3. Compare o FAQ inicial, a negação e o FAQ após o bloqueio. Use os resultados junto da flag para explicar a regra aplicada.

## Etapa online com Gemini e A2A

1. Instale o `cloudflared` e confira `cloudflared --version` no terminal. Quando a rodada estiver liberada, use o link e o código da sala para se cadastrar. Rode **Configurar o ambiente opcional** na sua cópia hospedada do Colab com `AUTH_MODE = "email"`, `RUN_A2A_SMOKE = True` e `RUN_GEMINI = False`. [Instalação por sistema](https://developers.cloudflare.com/tunnel/downloads/)
2. Após a confirmação do cadastro, solicite o PIN pelo fluxo de login individual e confirme no Cloudflare. Execute a célula seguinte e informe o token no campo oculto quando aparecer, ou habilite `CF_ACCESS_USER_TOKEN` antes de executar. Confira as três decisões `allowed → denied → allowed`, o marcador da sessão e a flag da terceira resposta. [Passos da rodada online](docs/participantes.md#rodada-online-opcional)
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

O [guia do apresentador](LEIA-ME-apresentador.md) reúne a agenda, o ensaio e o teste A2A em loopback. O [procedimento de credenciais e acesso remoto](docs/credenciais-workshop.md) cobre a preparação e o encerramento da etapa online. Para a turma, distribua uma cópia limpa do notebook ou o kit offline avulso.
