
---

### Estrutura do Processo de Geração - Gráfico 12a (Por Região)

**1. Lógica de Agrupamento (Pré-processamento):**
* **Mapeamento:** O sistema consulta a **Planilha de Regiões** (tabela de-para) para identificar quais cidades pertencem a qual região.
* **Referência Cruzada:** O sistema lê a **Coluna G** (Cidade) da base de dados principal e cruza com a Planilha de Regiões.
* **Agrupamento:** Todas as cidades de uma mesma região são consolidadas em um único conjunto de dados (dataset regional).
* **Iteração:** O sistema repetirá o processo de criação do gráfico para cada região distinta identificada.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem composta com a seguinte configuração:

* **Tipo de Gráfico:** Composto (Barra Principal com Detalhe em Pizza).
* **Título/Identificação:** Nome da Região correspondente - "Auxílio Governamental".
* **Gráfico Principal (Barras Verticais/Colunas):**
    * **Fonte de Dados:** **Coluna AC** (filtrada pela região atual).
    * **Categorias:** "Sim" vs. "Não" (ou outras opções da coluna).
    * **Ação:** A barra referente à resposta **"Sim"** é o ponto de conexão/destaque para o subgráfico.
* **Subgráfico (Pizza/Pie Chart):**
    * **Filtro:** Considera apenas os registros onde a Coluna AC é "Sim" dentro daquela região.
    * **Fonte de Dados:** **Coluna AD**.
    * **Função:** Mostra a distribuição percentual de *quais* programas sociais são acessados (detalhamento do "Sim").

**Resumo do Fluxo:**
Lê Coluna G (Cidade) $\rightarrow$ Agrupa por Região $\rightarrow$ Filtra Dados da Região $\rightarrow$ Monta Barra Vertical (Col AC) $\rightarrow$ Seleciona a barra "Sim" $\rightarrow$ Monta Pizza de Detalhe (Col AD) $\rightarrow$ Gera Imagem Final da Região.

---