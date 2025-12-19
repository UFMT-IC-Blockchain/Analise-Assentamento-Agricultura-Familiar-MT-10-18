### Estrutura do Processo de Geração (Gráfico de Colunas - Por Região)

**1. Lógica de Agrupamento (Pré-processamento):**
* **Mapeamento:** O sistema consulta a **Planilha de Regiões** (tabela de-para) para identificar quais cidades pertencem a qual região.
* **Referência Cruzada:** O sistema lê a **Coluna G** (Cidade) da base de dados principal e cruza com a Planilha de Regiões.
* **Agrupamento:** Todas as cidades de uma mesma região são consolidadas em um único conjunto de dados (dataset regional).
* **Iteração:** O sistema repetirá o processo de criação do gráfico para cada região distinta identificada.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem única (gráfico de barras verticais), com a seguinte configuração:

* **Tipo de Gráfico:** Colunas (*Column Chart* / Barra "em pé").
* **Título/Identificação:** Nome da Região correspondente.
* **Eixo Principal (X):**
    * **Fonte de Dados:** **Coluna AA** (filtrada pela região atual).
    * **Categorias:** Opções presentes na coluna AA.
* **Eixo de Valores (Y):**
    * **Métrica:** Contagem (frequência) de cada categoria da Coluna AA.
* **Estrutura Visual:**
    * **Layout:** Barras verticais simples.
    * **Conexões:** Não possui subgráfico ou "zoom"; visualização direta da distribuição.

**Resumo do Fluxo:**
Lê Coluna G (Cidade) $\rightarrow$ Agrupa por Região $\rightarrow$ Filtra Dados da Região $\rightarrow$ Lê Coluna AA $\rightarrow$ Conta Frequências $\rightarrow$ Monta Gráfico de Colunas $\rightarrow$ Gera Imagem Final da Região.

---