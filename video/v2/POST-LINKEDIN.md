# Post do LinkedIn (vídeo do Zuper Fraud Intelligence)

Dica de alcance: o LinkedIn entrega menos post com link externo. Poste o texto sem o link e coloque o link no **primeiro comentário**, logo depois de publicar. Suba o vídeo direto no LinkedIn (não o link do YouTube) e escolha como capa o quadro do carimbo "RETIDA".

---

## Texto (versão principal)

Como um banco sabe, em milissegundos, que uma compra é fraude?

Eu queria entender isso na prática. Então montei um sistema antifraude de ponta a ponta, como projeto de portfólio.

A base é pública e fictícia (Kaggle, 1,8 milhão de transações de cartão). Mas eu tratei tudo como se fosse produção:

→ testei regressão logística, random forest e XGBoost, com variáveis da própria compra e variáveis de comportamento pré-calculadas, como a média de gasto dos últimos 30 dias e quantas compras o cliente fez nas últimas horas
→ essas variáveis ficam prontas no Redis, porque em produção cada milissegundo conta
→ um motor de decisão transforma o risco em ação pelo menor custo: aprovar, pedir confirmação ou segurar para um analista
→ cada decisão vira evento no BigQuery, e o modelo fica versionado no MLflow
→ e o modelo é vigiado mês a mês: em dezembro, as compras de fim de ano mudaram o comportamento e o alarme de drift tocou

Sem trapaça: o modelo aprendeu com o passado e foi testado no futuro, sem nunca ter visto o teste.

No período de teste, com mais de meio milhão de compras, 99% passaram direto e 99% do valor fraudado foi sinalizado.

Mas é um MVP, um estudo. Um banco real tem muito mais camadas, e esses números são um teto otimista. O que eu quis mostrar é o raciocínio inteiro funcionando, do dado à decisão.

O simulador está aberto, sem login: dá para fazer uma compra e ver o modelo decidir, com o porquê de cada decisão.

Link no primeiro comentário. 👇

Quem trabalha com fraude ou risco: o que você colocaria a mais num sistema desses?

#CiênciaDeDados #MachineLearning #PrevençãoAFraude #MLOps #DataScience

---

## Primeiro comentário

Simulador e o sistema por dentro: https://fraude-analytics.zuperdata.com.br
Código no GitHub: https://github.com/douglas-data99/zuper-fraud-intelligence

---

## Versão curta (se preferir)

Como um banco sabe, em milissegundos, que uma compra é fraude?

Montei um sistema antifraude de ponta a ponta como projeto de portfólio: base pública e fictícia do Kaggle, mas tratada como produção. Três modelos testados, variáveis pré-calculadas no Redis, decisão pelo custo, eventos no BigQuery, modelo no MLflow e monitoramento mês a mês.

É um MVP, um estudo: um banco real tem muito mais camadas. O simulador está aberto.

Link no primeiro comentário. 👇

#CiênciaDeDados #MachineLearning #PrevençãoAFraude
