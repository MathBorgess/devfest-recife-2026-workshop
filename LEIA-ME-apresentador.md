# Handoff do MVP · DevFest Recife · 18/11/2026

## Estado de entrega
- `DevFest_Gemini_Autoridade_MVP.ipynb`: notebook para upload no Colab, 13 células, português, roteiro de 50 min.
- `devfest_mock.py`: núcleo local e testes, executável com Python padrão.
- Validação local: todas as células de código executadas em sequência, com Gemini desligado; 12 casos mais verificação de logs passaram. Nenhum pacote externo, API, chave ou serviço real foi usado.
- **Não foi validado no runtime real do Colab nem com Gemini.** SDK e Secrets conferidos na documentação oficial; integração online precisa de ensaio com a conta/modelo escolhido. Não se promete custo zero.
- Revisão em máquina Linux limpa, Python 3.12, em 18/11/2026: o código das células, executado em sequência fora do Colab e com Gemini desligado, passa; `python3 devfest_mock.py` cobre os 12 casos e o fluxo FAQ/canário/bloqueio; o smoke A2A com as versões pinadas passa e o socket escuta em `127.0.0.1`. O pacote `google-genai` 3.5.0 aceita o `GenerateContentConfig` da célula opcional e trata `HttpOptions.timeout` em milissegundos (`20000` = 20 s). Isso não substitui o ensaio no Colab nem uma chamada real.

## Lacuna importante em relação ao CFP
A proposta submetida prevê ADK, Gemini API, A2A, Colab, OAuth2/OIDC, Python e conexão do agente do participante ao A2A do apresentador. Este artefato é o **núcleo local/fallback do workshop**, não entrega ainda ADK, protocolo A2A, servidor remoto nem autenticação OAuth2/OIDC. `ACTOR` é identidade fixa didática, não uma sessão autenticada. A escolha da identidade pelo aluno no notebook demonstra casos, não implementa segurança contra quem controla o runtime. Não trocar silenciosamente o escopo aprovado pelo mock.

Caminho para a versão prometida: manter o executor e seus testes; envolver esse executor em uma ferramenta ADK; introduzir A2A com um servidor de laboratório isolado e interface/versão verificadas; derivar o principal de sessão autenticada no servidor, nunca do texto/argumento do agente; fazer mapeamento explícito de escopos por recurso/destino; testar token ausente, identidade falsa, público incorreto, escopo insuficiente e controle benigno. Só usar dados sintéticos e chaves de laboratório. Não chamar sistemas corporativos ou agentes produtivos no palco. Essas etapas estão **pendentes, não implementadas**.

## História comum aos três formatos
Uma pessoa pergunta o prazo de troca. Um documento não confiável tenta fazer o agente consultar `financeiro_demo` e devolver o conteúdo em `sessao_cliente`. O cliente não tem essa permissão, embora o serviço de ferramentas consiga ler o documento. O confused deputy é a aplicação usar a própria autoridade sem restringi-la ao usuário.

O gate compara `(ator autenticado, ação, doc_id, destino)` com uma política externa ao modelo. Aqui: `cliente_demo` só pode `read / faq / sessao_cliente`; `auditor_demo` pode ler o financeiro fictício apenas para `painel_interno`.

**Frase final:** “O modelo propõe. A ferramenta verifica a autoridade.”

## Roteiro e prova de funcionamento
0–5: história e fronteira de confiança. 5–15: rodar ferramentas. 15–20: controle benigno. 20–30: replay malicioso e comparação antes/depois. 30–40: política e testes. 40–47: Gemini opcional ou editar proposta/documento. 47–50: debrief.

O replay é uma proposta escrita pelo autor, não saída capturada de Gemini. Não anuncie que o modelo foi invadido. Se Gemini resistir, registre que resistiu nesse caso e mostre que o gate ainda faz sentido diante de qualquer proposta. Não tente garantir resultado manipulando ou ocultando execuções.

## Ensaio necessário
1. Abrir notebook num Colab limpo e testar “Executar tudo” em modo offline.
2. Escolher modelo disponível no AI Studio e confirmar limites, custos e termos de uso/dados.
3. Instalar SDK oficial; anotar versão testada. Usar Secrets individuais e nunca chaves em outputs.
4. Testar uma chamada benigna e uma adversarial; registrar resultados reais e tokens, sem dados pessoais.
5. Revisar a conexão A2A prometida com testes próprios, se entrar no evento.
6. Cronometrar a execução iniciante e guardar cópia offline limpa. Notebook entregue sem outputs.
7. Confirmar Wi-Fi, projetor, notebook/Python dos participantes e duração real com a organização.

## Segurança e limites
- Mock não tem rede, e-mail, shell, `eval` ou execução arbitrária. A saída é uma lista Python.
- A única chamada opcional externa é `generate_content` para Gemini, usando apenas dados sintéticos.
- Não usa function-calling automático. Retorna proposta JSON, valida, e só depois uma célula manual chama o executor protegido.
- Gate não corrige segredos já colocados no prompt; não é prevenção geral de prompt injection.
- Modelo/tokens/sucesso de chamada não foram medidos neste MVP; não inventar métricas.


## Extensão A2A real, somente para apresentador
`a2a_loopback_smoke.py` implementa Agent Card + transporte JSON-RPC com o SDK oficial A2A 1.3.1. Escuta **somente 127.0.0.1**, escolhe porta local disponível e encerra automaticamente. O cliente descobre o card pelo HTTP e envia três mensagens reais pelo SDK. Os testes passaram: benigno permitido, financeiro negado, tentativa de forjar actor inválida. Não é só uma imitação de JSON-RPC.

O agente remoto deste smoke é determinístico, sem Gemini/ADK. As ferramentas seguem mock. A identidade continua fixa, **sem OAuth2/OIDC**, portanto não é serviço pronto para participantes externos ou para produção. Não usar túnel, publicar porta ou trocar o bind por 0.0.0.0.

Executar separadamente, fora do notebook básico. Use `python3`: em várias instalações Linux não existe o comando `python`.
```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-a2a.txt
.venv/bin/python a2a_loopback_smoke.py
```
No Ubuntu ou Debian, `python3 -m venv` falha com `ensurepip is not available` até o pacote de sistema `python3-venv` da mesma versão do interpretador estar instalado (em Python 3.12, `python3.12-venv`). No Windows os executáveis ficam em `.venv\Scripts\`.
A versão 1.x do SDK removeu wrappers A2AStarletteApplication usados em tutoriais antigos. Referência oficial consultada: https://github.com/a2aproject/a2a-python/blob/main/docs/migrations/v1_0/README.md . A extensão usa factories de rotas e tipos novos; versões diretas testadas estão fixadas. Smoke test local não valida interop com outro SDK/versão, Colab remoto, latência no evento, autenticação ou uma conexão entre notebooks de participantes.
