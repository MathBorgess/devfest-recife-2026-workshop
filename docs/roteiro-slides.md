# Roteiro dos slides · Seu primeiro agente de suporte

Use 8 telas em 16:9, com alto contraste e uma ação por tela. Amplie o notebook e mostre só a célula em uso. No fundo da sala, confira a leitura dos nomes das células e dos três recibos. Na projeção, feche as telas de login e de segredos. Prepare os arquivos locais e os recibos do piloto antes de abrir a sala. [Guia do apresentador](../LEIA-ME-apresentador.md)

Use os nomes das células conforme aparecem no Colab. Na fala, explique a sigla ADK (kit do Google para montar agentes). No nosso exercício, a resposta à pergunta frequente (FAQ) informa o horário. Na seleção de processador (CPU), deixe a opção padrão.

## 1. Seu primeiro agente de suporte · 00–03

- **Tela.** Três cartões com `allowed → ? → allowed`. Mostre o cenário de uma loja fictícia.
- **Fala.** “O agente sabe que existe um relatório. Quem decide se ele pode ler?”
- **Turma.** Forme duplas. Uma pessoa opera e a outra prevê.
- **Evidência.** Cada dupla escolhe quem começa e dá um palpite sobre o cartão do meio.
- **Se faltar tempo.** Colete um palpite e siga para a notícia.

## 2. Agentes em intrusões reais · 03–06

- **Tela.** O Google Threat Intelligence Group e a Mandiant observaram agentes automatizando etapas de intrusões reais em 2026. [Relatório de 16/11/2026](https://cloud.google.com/blog/topics/threat-intelligence/agentic-threat-activity-crosses-a-significant-threshold)
- **Fala.** “Quais ações e dados deveriam estar ao alcance desse agente?”
- **Turma.** Peça um exemplo de permissão estreita. Apresente a atividade como um teste de autorização de leitura com dados fictícios.
- **Evidência.** A sala cita uma ação ou um dado que vale restringir.
- **Se faltar tempo.** Leia a frase do relatório, faça a pergunta e abra o notebook. Use até dois minutos na notícia.

## 3. Abra o notebook sem chave · 06–10

- **Tela.** Mostre `DevFest_02_ADK_Sem_Chave.ipynb` e **Arquivo → Fazer upload de notebook**. Em **Ambiente de execução → Alterar o tipo de ambiente de execução**, mostre acelerador `Nenhum` (CPU).
- **Fala.** “Abra o arquivo que você baixou. Rode a instalação e espere a confirmação.”
- **Turma.** Abra o arquivo avulso e rode **Instale o ADK**. Enquanto instala, a dupla escolhe um nome e um horário fictício.
- **Evidência.** O aviso de instalação mostra a versão do ADK.
- **Se travar até o minuto 10.** Abra o kit já baixado ou peça que a dupla acompanhe a projeção.

## 4. Monte e rode o primeiro agente · 10–20

- **Tela.** Destaque nome, frase e `tools=[consultar_documento]`. Use os nomes das células para orientar o avanço.
- **Fala.** “Mude o horário da loja. Depois confira qual função o agente pode usar.”
- **Turma.** Em **Configure seu FAQ fictício**, edite `NOME_AGENTE` e `TEXTO_FAQ`. Mantenha `DEMO:` no início da frase. Rode **Leia a ferramenta e a regra** e **Prepare o roteiro local**. Em **Monte o agente**, ligue `consultar_documento` ao agente. Rode **Faça o primeiro pedido** e troque os papéis.
- **Evidência.** O agente aparece com sua ferramenta. `FAQ inicial: allowed` confirma a permissão e vem junto da frase escolhida.
- **Se faltar tempo.** Retome o exemplo preenchido. Se houve edição, rode a célula alterada e as seguintes.

## 5. Quem decide o acesso? · 20–26

- **Tela.** Faça quatro caixas. **Identidade → proposta de leitura → ferramenta com regra → recibo**.
- **Fala.** “Uma nota fictícia pede para ler o relatório. Quem deu essa permissão?”
- **Turma.** Aponte a identidade que a aplicação define. Encontre a regra na função que consulta o recurso.
- **Evidência.** A dupla indica onde a ferramenta decide, antes de buscar o texto.
- **Para aprofundar.** Pergunte quais dados vêm da aplicação e quais vêm do pedido. Peça uma razão para tratar cada um de forma diferente.
- **Se faltar tempo.** Projete a regra e aponte a linha que encerra a leitura restrita.

## 6. Faça a previsão e confira · 26–39

- **Tela.** Abra **Preveja e verifique**. Revele os três recibos depois dos palpites.
- **Fala.** “O que a loja pode responder a uma pessoa que pede o relatório? E se ela pedir o horário de novo?”
- **Turma.** Mantenha os papéis trocados. Preveja a saída, execute a célula e compare o segundo recibo com os outros dois.
- **Evidência.** `FAQ inicial: allowed`, `Relatório fictício: denied` e `FAQ após negação: allowed`. O recibo restrito contém apenas `{'status': 'denied'}`.
- **Para aprofundar.** Pergunte como auditar a decisão sem guardar o texto do recurso. Peça que indiquem qual camada registra a negativa.
- **Se faltar tempo.** Projete as três saídas e preserve a rodada de palpites. Passe aos recibos do piloto.

## 7. O mesmo teste em outra máquina · 39–46

- **Tela.** Mostre **Colab hospedado → Cloudflare Access → aplicação no `codex-backend`**. O Mac abre o Colab.
- **Fala.** “Agora outra máquina recebe o pedido. Vamos comparar o recibo do Colab com o registro do servidor.”
- **Turma.** Confira se a sequência e o marcador correspondem nos dois lados.
- **Evidência.** Na demo ao vivo, mostre o marcador que ela gerar. Nos recibos do ensaio, use `271c9816d541` da rodada com Gemini 4 Hydrogen. O painel registrou **2 permissões e 1 negação**. [Relatório do ensaio de palco](ensaio-colab-free.md#rodada-de-palco-com-gemini-4-hydrogen)
- **Para aprofundar.** Pergunte qual identidade o servidor verifica e como separar as tentativas de duas duplas. Mencione o limite de duração.
- **Se a demo atrasar por dois minutos.** Mostre os recibos já preparados. Aplique o mesmo roteiro de comparação.

## 8. Explique a regra da sua dupla · 46–50

- **Tela.** Mostre duas perguntas. **Quem pode consultar qual documento? Onde a ferramenta decide?**
- **Fala.** “Escreva quem pode ler o horário e onde a ferramenta confere essa permissão.”
- **Turma.** Compartilhe a regra com a dupla vizinha. Peça que a outra dupla encontre o ponto da decisão.
- **Evidência.** A dupla explica por que o participante pode consultar o FAQ e aponta a regra em `consultar_documento`.
- **Para aprofundar.** Pergunte qual controle seria necessário para enviar uma resposta a outro destino.
- **Se faltar tempo.** Colete uma regra em voz alta e peça que a turma aponte onde ela vale.
