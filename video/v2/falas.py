# -*- coding: utf-8 -*-
"""Falas do vídeo do LinkedIn (Zuper Fraud Intelligence, v2). Roteiro aprovado pelo Douglas em 27/11/2026 (2ª versão:
projeto de portfólio, base do Kaggle, modelos testados, latência; sem tom de venda no fim).

Escrita pensando na voz: siglas e nomes técnicos do jeito que a ElevenLabs lê bem (XG Boost, ML flow).
Números por extenso. O gancho (f01) precisa caber em ~3,5 s.
"""
FALAS = [
    ('f01', 'Como um banco sabe, em milissegundos, que essa compra é fraude?'),
    ('f02', 'Dá uma olhada no sistema antifraude que eu montei como projeto de portfólio.'),
    ('f03', 'Usei uma base pública e fictícia do Kaggle, com um milhão e oitocentas mil transações de cartão. '
            'A base é de teste, mas eu tratei tudo como se fosse produção.'),
    ('f04', 'Fraude custa dos dois lados. Deixar passar é prejuízo. Barrar o cliente bom é atrito e fila de analista. '
            'O segredo não é só acertar: é decidir pelo custo.'),
    ('f05', 'Olha o simulador. Uma compra de rotina: aprovada na hora.'),
    ('f06', 'Agora, uma compra doze vezes acima da média do cliente, às duas da manhã, numa loja online... retida para análise. '
            'E o sistema mostra o porquê, variável por variável.'),
    ('f07', 'Testei regressão logística, random forest e XG Boost. Usei variáveis da própria compra e variáveis de comportamento '
            'pré-calculadas, como a média de gasto dos últimos trinta dias e quantas compras o cliente fez nas últimas horas. '
            'O XG Boost venceu.'),
    ('f08', 'Em produção, cada milissegundo conta. Por isso, essas variáveis já ficam prontas no Redis: a compra chega, '
            'o sistema busca o histórico do cliente, calcula o risco e decide em milissegundos.'),
    ('f09', 'E o score vira ação: aprovar, pedir confirmação ou segurar para um analista. Os limites saem do menor custo '
            'para o banco, e dá para mexer nas premissas e ver o impacto na hora.'),
    ('f10', 'No teste, com mais de meio milhão de compras, noventa e nove por cento passaram direto, e noventa e nove por cento '
            'do valor fraudado foi sinalizado.'),
    ('f11', 'E sem trapaça: o modelo aprende com o passado e é testado no futuro, sem nunca ter visto o teste. '
            'Isso é validação temporal, sem data leakage.'),
    ('f12', 'Os eventos ficam gravados no BigQuery, e o modelo fica versionado no ML flow. E modelo bom é modelo vigiado: '
            'em dezembro, as compras de fim de ano mudaram o comportamento, e o alarme de drift tocou.'),
    ('f13', 'É um MVP, um estudo de portfólio. O objetivo era montar um sistema de fraude funcional, de ponta a ponta. '
            'Um banco real tem muito mais camadas, e os números aqui são um teto otimista. Mas o raciocínio está todo aqui, '
            'e o link está no post.'),
]
