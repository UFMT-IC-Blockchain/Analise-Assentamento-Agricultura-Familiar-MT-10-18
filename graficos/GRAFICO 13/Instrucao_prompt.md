### Estrutura do Processo de Geração - Gráfico 13 (Comparativo Regional)

**1. Lógica de Agrupamento (Pré-processamento):**
* **Mapeamento:** O sistema consulta a **Planilha de Regiões** para identificar as cidades.
* **Referência Cruzada:** O sistema lê a **Coluna G** (Cidade) e a **Coluna AF** (Financiamento).
* **Consolidação Global:** Ao invés de separar os dados, o sistema agrupa os dados de **todas** as regiões simultaneamente para permitir a comparação lado a lado.
* **Output:** Será gerada apenas **uma imagem** contendo todas as regiões.

**2. Estrutura do Objeto (O Gráfico Gerado):**
O arquivo gerado será uma imagem única com um gráfico comparativo:

* **Tipo de Gráfico:** Colunas Agrupadas (*Clustered Column Chart* / Barras Verticais lado a lado).
* **Título/Identificação:** "Acesso a Financiamento por Região".
* **Eixo Principal (X):**
    * **Categorias:** As **Regiões** identificadas (ex: Norte, Sul, Leste, Oeste, etc.) ficarão dispostas lado a lado no eixo horizontal.
* **Legenda/Séries (As Barras):**
    * **Fonte de Dados:** **Coluna AF** ("Sim" e "Não").
    * **Disposição:** Para cada região no eixo X, haverá duas barras (uma para "Sim", uma para "Não").
* **Eixo de Valores (Y):**
    * **Métrica:** Contagem (frequência) ou Percentual de respostas.
* **Estilização Visual (Cores):**
    * **Série "Sim":** Cor **Verde**.
    * **Série "Não":** Cor **Vermelha**.

**Resumo do Fluxo:**
Lê Coluna G e Coluna AF $\rightarrow$ Cruza Cidades com Regiões $\rightarrow$ Agrupa Contagem de "Sim/Não" por Região $\rightarrow$ Cria Gráfico Único com Regiões no Eixo X $\rightarrow$ Aplica Cores (Verde/Vermelho) $\rightarrow$ Gera Imagem Única Consolidada.