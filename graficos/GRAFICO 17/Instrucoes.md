###Estrutura do Processo de Geração - Gráfico 17 (Logística e Escoamento)**1. Lógica de Agrupamento:**

* **Mapeamento:** Cruza a **Coluna G** (Cidade) com a Tabela de Regiões.
* **Agrupamento:** Processa os dados separadamente para cada região.
* **Output:** Gera uma imagem única por região, contendo 2 gráficos (lado a lado).

**2. Estrutura do Objeto (Layout da Imagem):**
A imagem será dividida em dois painéis (Esquerda e Direita):

* **Título Geral da Imagem:** Nome da Região - "Logística e Problemas de Escoamento".

####**Painel A (Esquerda): Meio de Transporte*** **Pergunta:** Qual é o principal meio de transporte da produção?
* **Fonte de Dados:** **Coluna AP**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Categorias:** Os tipos de transporte listados (ex: Caminhão Próprio, Carroça, Animal, Frete Contratado, etc.).
* **Métrica:** Percentual de utilização de cada meio.

####**Painel B (Direita): Problemas no Transporte*** **Pergunta:** Indicar os principais problemas no transporte e venda.
* **Fonte de Dados:** **Coluna AQ**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Categorias:** Os problemas relatados (ex: Estradas ruins, Custo do frete, Falta de veículo, etc.).
* **Nota:** Caso esta coluna permita múltiplas respostas (ex: "Estradas ruins, Frete caro"), deve-se aplicar o mesmo tratamento de quebra de texto (split) usado no Gráfico 14b. Caso seja resposta única, segue normal.

---

**Resumo do Fluxo:**
Lê Coluna G (Região) \rightarrow Cria Canvas com 2 posições \rightarrow

1. Filtra e plota **Col AP** (Meios) na esquerda.
2. Filtra e plota **Col AQ** (Problemas) na direita.
\rightarrow Salva Imagem Consolidada da Região.