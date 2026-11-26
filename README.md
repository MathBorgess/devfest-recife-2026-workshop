# DevFest Recife 2026 · Segurança de agentes

Monte um agente de suporte em Python e descubra quem decide o que ele pode consultar. O exercício usa um FAQ e um relatório fictícios.

## Abra o notebook da turma

1. Baixe `DevFest_02_ADK_Sem_Chave.ipynb` pelo canal da organização. Entre na sua conta Google, abra o [Colab](https://colab.research.google.com/) e faça o upload do arquivo em **Arquivo → Fazer upload de notebook**. Com acesso ao repositório privado, você também pode [abrir a versão revisada no Colab](https://colab.research.google.com/github/MathBorgess/devfest-recife-2026-workshop/blob/a79b2c8694d01e6c45ce53097bcd01f3f8fbe3e5/notebooks/DevFest_02_ADK_Sem_Chave.ipynb).
2. Use CPU padrão. Na oficina, siga os blocos na ordem e faça as previsões antes de rodar cada teste. Para conferir o arquivo de uma vez, use **Ambiente de execução → Executar tudo**. A célula de preparação usa o ADK do ambiente e baixa uma versão de apoio se ele estiver ausente.
3. Procure três decisões na saída: FAQ permitido, relatório fictício negado sem conteúdo e FAQ permitido de novo. Depois, altere o texto do FAQ e confira a nova resposta. O [guia da turma](docs/participantes.md) traz os passos e ajuda com erros.

A trilha principal funciona com um único arquivo e dispensa GitHub e chave de API. Se a internet cair, use o [kit offline baixado antes da oficina](docs/participantes.md#rodar-com-o-kit-offline) com Python 3 ou acompanhe a projeção.

## Depois do exercício

A [extensão com Gemini 4 Hydrogen](https://colab.research.google.com/github/MathBorgess/devfest-recife-2026-workshop/blob/a79b2c8694d01e6c45ce53097bcd01f3f8fbe3e5/notebooks/DevFest_01_ADK_Gemini.ipynb) usa a mesma ferramenta com um modelo online. Você decide se quer ativar a API no fim. A chamada usa uma chave do seu próprio projeto e pode consumir cota ou gerar cobrança. Veja o [guia dos notebooks](notebooks/LEIA-ME.md).

## Apresentação

O [guia do apresentador](LEIA-ME-apresentador.md) reúne a agenda e o plano offline. Use o [roteiro de oito slides](docs/roteiro-slides.md) para preparar a abertura, a prática em dupla e a demonstração. A demonstração de palco usa o notebook `DevFest_Gemini_Autoridade_MVP.ipynb` e concentra a rodada A2A e a flag. O [relatório do ensaio](docs/ensaio-colab-free.md) reúne a evidência dos pilotos remotos.
