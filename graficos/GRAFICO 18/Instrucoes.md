
###Estrutura do Processo de Geração - Gráfico 18 (Extrativismo)**1. Lógica de Agrupamento e Pré-processamento:**

* **Mapeamento Regional:** O sistema cruza a **Coluna G** (Cidade) com a Tabela de Regiões.
* **Tratamento de Texto (Coluna FJ):** Como a pergunta é "Marque os produtos", é provável que existam múltiplas respostas na mesma célula (ex: "Açaí, Castanha, Buriti"). O sistema deve aplicar a função de **Split (separar por vírgula)** para contabilizar cada produto individualmente.
* **Iteração:** Gera um arquivo de imagem único para cada Região.

**2. Estrutura do Objeto (Layout da Imagem):**
A imagem será dividida em dois painéis (lado a lado):

* **Título Geral da Imagem:** Nome da Região - "Extrativismo: Produtos e Finalidade".

####**Painel A (Esquerda): Produtos Obtidos*** **Pergunta:** Marque os produtos obtidos por meio do extrativismo.
* **Fonte de Dados:** **Coluna FJ** (Processada/Split).
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Categorias:** Os tipos de produtos extraídos (Açaí, Castanha, Mel, etc.).
* **Métrica:** Percentual de frequência de cada produto na região.

####**Painel B (Direita): Finalidade*** **Pergunta:** Esses produtos são para?
* **Fonte de Dados:** **Coluna FK**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Categorias:** O destino da produção (ex: Consumo, Venda, Troca, Ambos).
* **Métrica:** Distribuição percentual da finalidade.

---

**Resumo do Fluxo:**
Lê Coluna G (Região) \rightarrow Cria Canvas com 2 posições \rightarrow

1. Lê **Col FJ** \rightarrow Separa itens por vírgula \rightarrow Conta \rightarrow Plota Pizza na esquerda.
2. Lê **Col FK** \rightarrow Conta categorias \rightarrow Plota Pizza na direita.
\rightarrow Salva Imagem Consolidada da Região.