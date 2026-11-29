# Vídeo LinkedIn: Zuper Fraud Intelligence (v2)

> **Versão final das falas: `falas.py`.** Mudanças depois da aprovação, por fidelidade ao sistema: o gancho virou "Como um banco sabe, em milissegundos, que essa compra é fraude?"; a terceira ação é "segurar para um analista" (o sistema retém para análise, não bloqueia); o cenário real é "mais de doze vezes acima da média, às duas da manhã, numa loja online". Decisões do Douglas: formato 4:5 (1080×1350), voz "Douglas profissional", post em `POST-LINKEDIN.md`.

Como refazer: `python voz.py eleven` → `python3.11 palavras.py` → `python legendas.py` → `node gravar.mjs` → `python quadros.py` → `python musica.py` → `node render.mjs tudo` → `python montar.py` (efeitos em `_build/sfx/`, copiados da biblioteca dos vídeos da Zuper).

## O pedido, como prompt

Fazer um vídeo de **2 a 3 minutos para o LinkedIn**, **dinâmico e comercial**, que mostre o sistema antifraude que o Douglas pensou, estruturou e desenvolveu.
- **Para quem:** gestores de negócio, risco e fraude, e recrutadores de dados.
- **Linguagem:** de negócio e do dia a dia, com os termos técnicos certos (XGBoost, data leakage, drift, MLflow), sempre explicados numa frase simples.
- **Gancho em pergunta:** "Sabe como funciona um modelo que prevê fraude? Dá uma olhada no que eu montei."
- **Primeira pessoa:** "eu pensei, estruturei, desenvolvi".
- **Simulador:** gravação real do site no ar (sem login), no modo "simular sem gravar", com o motion das nossas artes por cima: zoom, destaque e speed ramp na troca de cena.
- **Ritmo:** cada elemento entra na palavra; um protagonista por vez; efeitos sonoros e música da ElevenLabs com ducking; legenda queimada, porque o LinkedIn começa sem som.
- **Fim:** link no post e "me chama".
- **Não fazer:** inventar número; prometer resultado de banco real (os dados são sintéticos, e o vídeo diz isso); acelerar a voz.

## Falas (cerca de 360 palavras, uns 2 min 30 s)

| # | Tela e motion | Fala |
|---|---|---|
| 01 | Título grande + compras passando rápido; a última fica vermelha | Sabe como um banco descobre, em milissegundos, se uma compra é fraude? Dá uma olhada no sistema que eu montei. |
| 02 | A tela "Como funciona" acendendo as etapas | Eu pensei, estruturei e desenvolvi do zero: o modelo, o motor de decisão, a API e o monitoramento. E está tudo no ar. |
| 03 | Balança: "fraude que passa" × "cliente bom barrado" | Fraude custa dos dois lados. Deixar passar é prejuízo. Barrar o cliente bom é atrito, reclamação e fila de analista. O segredo não é só acertar: é decidir pelo custo. |
| 04 | **Gravação real do simulador**: compra de rotina → selo verde "Aprovada" com zoom | Olha o simulador. Uma compra de rotina: aprovada na hora. |
| 05 | **Gravação real**: compra alta de madrugada → selo vermelho, punch e impacto; zoom nas barras do "porquê" | Agora, uma compra alta, de madrugada, numa loja nova... bloqueada. E o sistema mostra o porquê, variável por variável. |
| 06 | Ícones das variáveis entrando na palavra (ticket médio, compras nas últimas horas, loja nova) | Por trás, um modelo XGBoost lê o comportamento do cliente: quanto ele costuma gastar, quantas compras fez nas últimas horas, se a loja é nova. É o raciocínio de um analista, em milissegundos. |
| 07 | Gravação real do Motor de decisão, com o slider mexendo | E o score vira ação. São três caminhos: aprovar, pedir confirmação ou bloquear. Os limites saem do menor custo para o banco, e dá para mexer nas premissas e ver o impacto na hora. |
| 08 | Números contando: 555 mil compras, 99%, 99%, US$ 1 milhão | No teste, com mais de meio milhão de compras, noventa e nove por cento passaram direto, e noventa e nove por cento do valor fraudado foi sinalizado. Um benefício simulado de mais de um milhão de dólares. |
| 09 | Linha do tempo: treino → validação → teste, com uma trava no teste | E sem trapaça: o modelo aprende com o passado e é testado no futuro, sem nunca ter visto o teste. Em ciência de dados, isso é validação temporal, sem data leakage. |
| 10 | Logos acendendo em sequência: FastAPI, Redis, BigQuery, MLflow | A engenharia segue o desenho de produção: a API em FastAPI, o histórico do cliente no Redis, os eventos gravados no BigQuery e o modelo versionado no MLflow. |
| 11 | Gravação real do Monitoramento; dezembro acende em amarelo | E modelo bom é modelo vigiado. Acompanho mês a mês. Em dezembro, as compras de fim de ano mudaram o comportamento, e o alarme de drift tocou. |
| 12 | Selo "dados públicos e sintéticos" | Os dados são públicos e sintéticos, então o número é um teto otimista. O que vale aqui é o método, de ponta a ponta. |
| 13 | Tela final: o link, o Z da Zuper e "me chama" | O sistema está no ar, e o link está no post. Se você trabalha com risco, fraude ou dados, me chama. Vamos conversar. |

## Decisões em aberto
1. **Formato:**
   - **16:9 (recomendado):** a tela do site é de computador e fica legível;
   - **4:5:** ocupa mais espaço no feed do celular, mas a gravação vira recortes com zoom.
2. **Voz:** a clonada da ElevenLabs ou a sua, gravada no outro serviço.
3. **Texto do post:** escrevo junto?
