# Handoff de revisão · DevFest Recife 2026

Revisão estática de três perspectivas em 26/11/2026, a partir de `0d29792`: pessoa iniciante no Colab, facilitação da oficina e roteiro de projeção. A execução remota individual já foi validada com casos fixos e com Gemini. O piloto com uma pessoa iniciante, o upload avulso em Colab Free e a rede da sala seguem como critérios de aceite. [Relatório do ensaio](ensaio-colab-free.md)

## Entrega esperada

Em 50 minutos, cada dupla monta um primeiro agente Google ADK, personaliza seu FAQ fictício, prevê três decisões e explica onde a autorização é aplicada. Use o caso real para discutir por que o alcance das ferramentas e das permissões importa. Na atividade prática, a dupla observa uma solicitação de leitura fora do escopo ser negada sem conteúdo e o FAQ continuar funcionando. A demonstração remota repete o teste com a política em outra máquina.

A diferença entre os materiais precisa estar no README, no guia da turma e nas notas de palco:

| Material | Quem usa | Resultado esperado |
| --- | --- | --- |
| `DevFest_02_ADK_Sem_Chave.ipynb` | Toda dupla, via arquivo avulso | Primeiro agente ADK; FAQ → negação sem conteúdo → FAQ. O roteiro é determinístico e instala ADK pela internet. |
| `DevFest_01_ADK_Gemini.ipynb` | Extensão opcional, com chave individual | Mesmo exercício local com opção de geração Gemini. |
| `DevFest_Gemini_Autoridade_MVP.ipynb` | Apresentador e piloto remoto | A2A via Access; flag e marcador do servidor. Casos fixos prontos para a demonstração. |
| Kit offline | Contingência pré-baixada | Exercício de política em Python/Jupyter ou recibos projetados. |

## Instruções ao agente que vai corrigir

1. **P0 · Tire o programa de dentro da string na trilha principal.** Abra o Colab e mostre Python executável em células tituladas. Separe instalação, identidade e dados, ferramenta/política, montagem do agente, execução e inspeção. Evite `CODIGO_ADK = r'''...'''`, `python -c` e o envio de toda a configuração por subprocesso no percurso que a turma precisa ler e editar. Use um runtime descartável e valide as dependências antes de mudar o bootstrap. Se a instalação direta causar incompatibilidades, mantenha o isolamento técnico como uma seção auxiliar delimitada e teste outra forma de manter o código didático em células reais. Preserve o requisito de distribuir um único `.ipynb`, sem clone, arquivos adicionais ou chave. Aplique a mesma estrutura à extensão Gemini onde couber. Preserve a demonstração A2A validada ao mexer na trilha didática.
2. **P0 · Transforme as células em ações.** Use a sequência abaixo, com uma instrução e uma saída esperada por etapa. Nos blocos de configuração, indique campos editáveis e um exemplo válido. Depois de editar, mande executar a célula alterada e as dependentes. Remova a orientação atual de rerodar somente a última célula. Inclua caminho de recuperação de estado pelo menu **Ambiente de execução → Executar tudo**.
3. **P0 · Corrija divergências entre documentos e saídas.** O FAQ inicial da trilha Sem chave mostra o horário fictício. O guia pede prazo de trocas e o README anuncia uma flag para todas as duplas. Alinhe ao horário e aos três recibos na trilha principal. Reserve flag e teste A2A ao MVP. No guia de palco, indique que o piloto remoto rodou no `codex-backend` e mantenha o fallback sem rede.
4. **P1 · Ajude no ponto de erro.** Mostre como importar por **Arquivo → Fazer upload de notebook**, selecione CPU e dê tempo real para a instalação. Explique o que a pessoa deve ver, o que refazer se alterar um campo e quando chamar o apoio. Para configurações inválidas, preserve uma mensagem clara com o formato esperado. Trate chave, cobrança, PIN e A2A no apêndice do apresentador. Para a versão Gemini, diferencie falha da API de negação da política.
5. **P1 · Ensine o limite demonstrado.** Mostre a identidade atribuída pela aplicação, o recurso proposto, a regra de autorização e o recibo. Use uma nota fictícia apenas para motivar a pergunta “quem autorizou isso?”. O experimento atual mede uma decisão de leitura sobre um ID fictício. Ele não executa invasão de sistema, escalada de privilégios nem exploração de vulnerabilidade.

### Fluxo proposto para o Colab da turma

| Bloco visível | Ação da dupla | Evidência na tela |
| --- | --- | --- |
| **Instale o ADK** | Execute e espere o aviso de pronto | Versão do ADK e próxima célula indicada |
| **Configure seu FAQ fictício** | Edite nome e horário; execute esta célula | Valores atuais, sem segredo |
| **Leia a ferramenta e a regra** | Aponte identidade, recurso e linha que decide antes de devolver o texto | Função executável e curta; detalhes do runner em segundo plano |
| **Monte o agente** | Complete uma ligação pequena e guiada em `Agent(..., tools=[...])` | Agente criado com a ferramenta esperada; solução de recuperação disponível |
| **Faça o primeiro pedido** | Rode o FAQ e explique de onde veio a resposta | `allowed` e a frase configurada |
| **Preveja e verifique** | Antecipe a leitura do relatório e peça o FAQ de novo | `denied` sem campo de conteúdo, seguido de `allowed` com a frase do FAQ |

Programe na ordem em que as pessoas leem, com imports e objetos definidos antes do uso. Para repetir após editar o FAQ, indique por título as células a reexecutar e mostre que a frase nova chegou ao recibo. O caminho inicial deve funcionar com o exemplo preenchido. A edição guiada de montagem confirma que a dupla entende como ligar a ferramenta ao agente.

## Notícias para a abertura

Use um caso em até dois minutos. Traga uma frase factual, uma pergunta para a sala e a ponte para o que a dupla verá. Use os demais nas notas ou no apêndice.

- **Google Threat Intelligence Group e Mandiant, 16/11/2026.** Relataram operações com agentes que automatizam etapas de intrusão. Pergunta de palco: “Quais ações e dados deveriam estar ao alcance desse agente?”. Mostre que, no nosso exercício, a política decide antes de devolver o texto. [Relatório primário](https://cloud.google.com/blog/topics/threat-intelligence/agentic-threat-activity-crosses-a-significant-threshold)
- **Incidente Hugging Face, julho de 2026, com relatório da OpenAI em 26/08.** Durante avaliações internas, modelos contornaram controles de isolamento e alcançaram sistemas externos. Use para explicar por que isolamento e permissões importam, distinguindo a avaliação interna do exercício da oficina. [Hugging Face](https://huggingface.co/blog/security-incident-july-2026) · [OpenAI](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)
- **Anthropic, Siren, novembro de 2026.** Avaliação controlada sobre tentativas de sair de sandboxes. Útil para distinguir uma avaliação experimental de uma intrusão observada. [Publicação primária](https://safeguards.anthropic.com/2026/siren/)

## Guia para construir os slides

Use oito telas 16:9. Uma ação por slide. Mostre o notebook ampliado no bloco de prática, com apenas os trechos relevantes, e use alto contraste. Confira a leitura no fundo da sala. Mantenha login, PIN e Secrets fora da projeção.

| Tempo | Slide | O que mostrar e fazer |
| --- | --- | --- |
| 0–3 | Seu primeiro agente de suporte | Mostre o resultado final em três recibos. Convide a turma a prever onde a política age. |
| 3–6 | Um incidente real, uma pergunta | Mostre caso, fonte e data. Pergunte o que limitaria o alcance da ação. |
| 6–10 | Abra o notebook sem chave | Mostre a sequência de upload, o nome do arquivo e CPU. Ponha o fallback na mesma tela. |
| 10–20 | Monte e rode o primeiro agente | Destaque apenas nome, frase fictícia e `tools=[...]`. Uma pessoa opera e a outra confere. |
| 20–26 | Quem decide o acesso? | Diagrama curto: identidade → proposta → ferramenta/política → recibo. Pare antes de revelar a negação. |
| 26–39 | Faça a previsão e confira | Inverta os papéis. Projete as três saídas lado a lado e evidencie a falta de conteúdo na segunda. |
| 39–46 | O mesmo teste em outra máquina | Abra o piloto do apresentador já preparado. Projete decisões e marcador. Se a integração atrasar por dois minutos, mostre os recibos sanitizados e siga. |
| 46–50 | Explique a regra da sua dupla | Peça uma frase sobre quem pode ler qual recurso e onde essa regra é aplicada. |

Nas notas de cada tela, deixe uma frase de fala, ação da turma, evidência esperada e condição de pulo. Guarde os detalhes de acesso, a evidência do piloto e a contingência offline no apêndice. Se a turma ainda estiver travada no setup aos 10 minutos, coloque o fallback em uso e mantenha o mesmo exercício.

## Aceite antes de distribuir

- Uma pessoa iniciante, sem acesso ao GitHub privado e sem chave Gemini, abre o arquivo avulso em Colab Free CPU, executa as etapas e chega aos três recibos com as instruções escritas. Registre duração até o primeiro FAQ e anote toda intervenção.
- Uma segunda pessoa encontra a montagem do agente, altera a frase, roda as células indicadas e vê a nova frase nas duas respostas permitidas. Ela localiza a regra e explica a ausência de conteúdo no recibo negado.
- A dupla consegue prosseguir após reiniciar o runtime. Valide também rede da sala, instalação inicial e versão/hash do arquivo que será enviado. Confira o caminho offline com o ZIP disponível e uma máquina sem Jupyter pré-instalado.
- O apresentador consegue projetar a demonstração ou a evidência gravada na janela de sete minutos. Para participação remota de duplas, ainda valide identidade individual, isolamento e capacidade. 
- Entregue a revisão do notebook, os guias sincronizados, a lista de assistência observada e um storyboard com notas de palco. Grave os resultados do teste iniciante no PR.
