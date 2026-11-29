# Post do LinkedIn (vídeo do Zuper Fraud Intelligence)

Como postar: suba o vídeo direto no LinkedIn (não o link do YouTube) e escolha como capa o quadro do carimbo "RETIDA". O link vai no **primeiro comentário**, logo depois de publicar: post com link externo no texto tem menos alcance.

O link do comentário tem etiqueta (`utm_source=linkedin`): no painel admin.zuperdata.com.br, botão **Fraud Intelligence**, quem veio do post aparece separado em Origens e Campanhas.

---

## Texto

Um banco tem milissegundos para decidir se uma compra é fraude.

Eu construí o sistema que toma essa decisão, de ponta a ponta.

Projeto de portfólio, com base pública e fictícia (Kaggle, 1,8 milhão de transações de cartão), desenhado com o rigor de produção:

→ Modelagem: comparei regressão logística, random forest e XGBoost. O XGBoost venceu, alimentado por variáveis da compra e por variáveis de comportamento pré-calculadas, como a média de gasto dos últimos 30 dias e o número de compras nas últimas horas.
→ Latência: essas variáveis ficam prontas no Redis. A compra chega, o histórico do cliente é lido, o risco é calculado e a decisão sai em milissegundos.
→ Decisão por custo: o score vira ação, seja aprovar, pedir confirmação ou segurar para um analista. Os limites minimizam o custo total do banco: fraude perdida, atrito com o cliente bom e operação.
→ Rastreabilidade: cada decisão vira evento no BigQuery, e o modelo é versionado no MLflow.
→ Monitoramento: acompanhamento mês a mês. Em dezembro, as compras de fim de ano mudaram o comportamento e o alarme de drift disparou.

Validação temporal, sem data leakage: o modelo aprende com o passado e é avaliado num período futuro que nunca viu.

Resultado no teste, com mais de 555 mil compras:
• 99% aprovadas direto, sem atrito
• 99% do valor fraudado sinalizado

É um MVP. Um banco real tem mais camadas, e com base sintética esses números são um teto. O ponto aqui é o método completo funcionando, do dado à decisão.

O simulador está aberto, sem login: faça uma compra e veja o modelo decidir, com a explicação de cada variável.

Link no primeiro comentário. 👇

#CiênciaDeDados #MachineLearning #PrevençãoAFraude #MLOps #DataScience

---

## Primeiro comentário

Simulador e o sistema por dentro: https://fraude-analytics.zuperdata.com.br/?utm_source=linkedin&utm_medium=post&utm_campaign=portfolio-fraude
Código no GitHub: https://github.com/douglas-data99/zuper-fraud-intelligence
