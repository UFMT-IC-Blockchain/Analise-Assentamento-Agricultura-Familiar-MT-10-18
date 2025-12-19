### Estrutura do Processo de Geração (Por Região)

**1. Lógica de Agrupamento (Pré-processamento):**
* **Mapeamento:** O sistema consulta a **Planilha de Regiões** (tabela de-para) para identificar quais cidades pertencem a qual região.
* **Referência Cruzada:** O sistema lê a **Coluna G** (Cidade) da base de dados principal e cruza com a Planilha de Regiões.
* **Agrupamento:** Todas as cidades de uma mesma região são consolidadas em um único conjunto de dados (dataset regional).
* **Iteração:** O sistema repetirá o processo de criação do gráfico para cada região distinta identificada.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem única (conforme padrão visual do "gráfico 10"), com a seguinte configuração:

* **Tipo de Gráfico:** Barra de Pizza (*Bar of Pie*).
* **Título/Identificação:** Nome da Região correspondente.
* **Gráfico Principal (Pizza):**
    * **Fonte de Dados:** **Coluna Z** (filtrada pela região atual).
    * **Categorias:** "Sim" vs. "Não".
    * **Ação:** A fatia referente ao **"Não"** se expande para conectar ao subgráfico.
* **Subgráfico (Barra Lateral):**
    * **Filtro:** Considera apenas os registros onde a Coluna Z é "Não" dentro daquela região.
    * **Fonte de Dados:** **Coluna AB**.
    * **Função:** Detalha os motivos ou categorias da resposta "Não" específicas daquela região.

**Resumo do Fluxo:**
Lê Coluna G (Cidade) $\rightarrow$ Agrupa por Região $\rightarrow$ Filtra Dados da Região $\rightarrow$ Monta Pizza (Col Z) $\rightarrow$ Explode o "Não" $\rightarrow$ Monta Barra (Col AB) $\rightarrow$ Gera Imagem Final da Região.