# DevFest Recife 2026 · Segurança de agentes

Você vai montar um agente de suporte de um passo e verificar quem pode acessar cada recurso. A dupla ganha a flag da oficina quando o FAQ funciona, a leitura restrita retorna `denied` e o FAQ segue disponível.

## Comece aqui

O [guia da turma](docs/participantes.md) reúne os materiais, o preparo e os passos de entrada.

1. Baixe a cópia de `DevFest_Gemini_Autoridade_MVP.ipynb` entregue pela organização. Abra o [Google Colab](https://colab.research.google.com/) e use **Fazer upload de notebook**.
2. Deixe `RUN_GEMINI = False`. No menu **Ambiente de execução**, use **Executar tudo** para conferir o setup. Durante a oficina, rode bloco a bloco e compare suas previsões com as respostas.
3. Compare o FAQ inicial, a negação e o FAQ após o bloqueio. Use os resultados junto da flag para explicar a regra aplicada.

## Etapa online com Gemini e A2A

1. Use um runtime hospedado do Colab. A pessoa que executa o notebook cadastra a própria chave da Gemini API em **Secrets** (ícone de chave), com o nome `GEMINI_API_KEY`. Confira o projeto e a cota no [Google AI Studio](https://aistudio.google.com/api-keys).
2. Para a rodada individual, use `AUTH_MODE = "email"` e autentique pelo endereço autorizado pela organização. Passe a credencial temporária no campo oculto do Colab ou em `CF_ACCESS_USER_TOKEN`. A configuração de ensaio com Service Token continua disponível ao apresentador. [Credenciais e login](docs/credenciais-workshop.md)
3. Quando a organização liberar `https://devfest.mathai.com.br`, ajuste `RUN_GEMINI = True` na configuração da seção online. Execute a célula de configuração e, depois, a célula de teste remoto. Observe as três decisões esperadas `allowed → denied → allowed` e o marcador da sessão.
4. Use `gemini-3.8-flash`, o modelo padrão. Para demonstrar o Hydrogen, selecione `gemini-4-hydrogen` e execute novamente as duas células. Se faltar acesso ao serviço ou uma credencial, volte a `RUN_GEMINI = False` e siga com a atividade local.
5. No modo por e-mail, a terceira resposta inclui a flag da tentativa. Durante a sessão, acompanhe as decisões e os apelidos temporários em [devfest.mathai.com.br/painel](https://devfest.mathai.com.br/painel).

Use os exemplos fictícios fornecidos. Antes de compartilhar uma cópia, volte ao modo local e limpe as saídas.

## Se cair a internet

Use a cópia baixada no Jupyter local, se já estiver instalado, ou rode o exercício com Python 3:

```sh
python3 devfest_mock.py
```

No Windows, use `python devfest_mock.py` se `python3` não existir. A saída traz 12 casos verificados, a resposta do FAQ antes e depois da negação e a flag da oficina. Os dados são fictícios. Gemini é opcional e usa o Secret individual do Colab.

## Apresentador

O [guia do apresentador](LEIA-ME-apresentador.md) reúne a agenda, o ensaio e o teste A2A em loopback. O [procedimento de credenciais e acesso remoto](docs/credenciais-workshop.md) cobre a preparação e o encerramento da etapa online. Para a turma, distribua uma cópia limpa do notebook ou o kit offline avulso.
