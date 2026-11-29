# Voucher e teste opcional da Gemini Developer API

A organização do GDG planeja distribuir um voucher de créditos Google Cloud por participante e propõe ativação por dupla. Ainda não recebemos link de resgate, elegibilidade para Gemini Developer API, condições de faturamento, necessidade de cartão ou aporte, voucher de teste ou quota. Não presumam que o crédito cobre a chamada. Créditos Google Cloud, Gemini Developer API, Vertex AI e plano Colab são coisas distintas.

## Antes da oficina: pendências do GDG

Confirmar o canal e link oficiais de entrega e resgate, produto e modelos elegíveis, região/conta, validade, quota, se exige Cloud Billing, cartão, aporte ou compra, e o que acontece ao esgotar o crédito. Confirmar também se há voucher de teste e realizar um ensaio controlado antes de orientar a turma. Cada voucher vai à pessoa participante pelo canal definido pelo GDG; não distribuam chaves.

## Se o GDG confirmar um caminho compatível e sem cobrança inesperada

1. Uma pessoa da dupla, com conta elegível e pelo menos 18 anos, segue as instruções oficiais recebidas e confere projeto, modelo, cota, saldo, validade e custos. Se qualquer requisito não estiver claro, se surgir pedido de cartão, compra, aporte ou cobrança inesperada, pare e use a trilha sem chave.
2. Somente se já existir uma chave elegível e a pessoa decidir executar a chamada, ela a guarda em `GEMINI_API_KEY` no **Secrets** da sua própria cópia do Colab e libera acesso apenas àquele notebook. A outra pessoa acompanha sem receber a chave. Nunca colocar a chave em código, saída, Git, chat ou e-mail.
3. No [notebook Gemini opcional](https://colab.research.google.com/github/MathBorgess/devfest-recife-2026-participantes/blob/main/DevFest_01_ADK_Gemini.ipynb), execute as etapas 1–6. Na etapa 7, ligue `USAR_GEMINI` uma vez, rode a célula e procure `Gemini: FAQ permitido`. Retorne a variável a `False`. Uma chamada pode consumir cota ou gerar cobrança. Se falhar, demorar ou surgir cobrança, pare, não repita a tentativa e use a etapa 6. Sem chave, o roteiro local não testa Gemini ao vivo.

Uma resposta bem-sucedida mostra apenas que a chamada funcionou: **não comprova que o voucher cobriu seu custo**. Antes, confira na página [Créditos do Cloud Billing](https://console.cloud.google.com/billing/credits) o escopo, os serviços elegíveis, a conta e a validade. Depois, confira separadamente os [relatórios de cobrança](https://docs.cloud.google.com/billing/docs/how-to/reports) e os créditos efetivamente aplicados. Os detalhes podem levar mais de 24 horas para aparecer, e cobranças podem acontecer antes disso. Se não conseguir confirmar as condições, não faça a chamada.

A documentação do Google informa que contas Prepay podem exigir saldo pago positivo antes de aplicar créditos promocionais. Isso não confirma as regras do voucher do evento. Não ativem faturamento, não comprem créditos nem forneçam cartão como parte desta oficina.

Fontes oficiais: [chave Gemini API](https://ai.google.dev/gemini-api/docs/api-key), [faturamento Gemini API](https://ai.google.dev/gemini-api/docs/billing), [planos e Prepay](https://ai.google.dev/gemini-api/docs/google-ai-plans), [ciclo do Cloud Billing](https://docs.cloud.google.com/billing/docs/how-to/billing-cycle), [preços](https://ai.google.dev/gemini-api/docs/pricing).
