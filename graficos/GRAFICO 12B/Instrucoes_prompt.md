
----
### Estrutura do Processo de Geração - Gráfico 12b (Por Região)

**1. Lógica de Agrupamento (Pré-processamento):**
* **Mapeamento:** O sistema consulta a **Planilha de Regiões** (tabela de-para) para identificar quais cidades pertencem a qual região.
* **Referência Cruzada:** O sistema lê a **Coluna G** (Cidade) da base de dados principal e cruza com a Planilha de Regiões.
* **Agrupamento:** Todas as cidades de uma mesma região são consolidadas em um único conjunto de dados (dataset regional).
* **Iteração:** O sistema repetirá o processo de criação do gráfico para cada região distinta identificada.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem única (gráfico de pizza simples), com a seguinte configuração:

* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Título/Identificação:** Nome da Região correspondente - "Acesso à Política de Moradia".
* **Gráfico Principal (Pizza):**
    * **Fonte de Dados:** **Coluna AE** (filtrada pela região atual).
    * **Categorias:** Opções presentes na coluna AE (Ex: Sim, Não, etc.).
    * **Métrica:** Proporção/Porcentagem de cada resposta.
    * **Conexões:** Não possui subgráfico; visualização direta da proporção total.

**Resumo do Fluxo:**
Lê Coluna G (Cidade) $\rightarrow$ Agrupa por Região $\rightarrow$ Filtra Dados da Região $\rightarrow$ Lê Coluna AE $\rightarrow$ Calcula Proporções $\rightarrow$ Monta Pizza $\rightarrow$ Gera Imagem Final da Região.