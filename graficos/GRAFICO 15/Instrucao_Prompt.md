
---

### Estrutura do Processo de Geração - Gráfico 15 (Saneamento Básico - Por Região)

**1. Lógica de Agrupamento (Pré-processamento):**
* **Mapeamento:** O sistema consulta a **Planilha de Regiões** (tabela de-para).
* **Referência Cruzada:** O sistema lê a **Coluna G** (Cidade) e a **Coluna AJ** (Saneamento Básico).
* **Agrupamento Regional:** Os dados são separados e consolidados para cada região individualmente.
* **Iteração:** O sistema repetirá o processo, gerando um arquivo de imagem distinto para cada região identificada.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem única contendo um gráfico de pizza:

* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Título/Identificação:** Nome da Região correspondente - "Acesso a Saneamento Básico (Esgoto)".
* **Fonte de Dados:** **Coluna AJ** (filtrada apenas para os registros daquela região).
* **Categorias (Fatias):** As opções únicas encontradas na coluna AJ para aquela região (ex: "Sim", "Não", ou se houverem tipos específicos como sugere a imagem de amostra, ex: "Fossa Séptica", "Rede Geral", etc.).
* **Métrica:** Proporção/Porcentagem de cada categoria em relação ao total da região.
* **Visual:** Gráfico de pizza padrão, com legendas para cada categoria e rótulos de dados mostrando as porcentagens.

**Resumo do Fluxo:**
Lê Coluna G $\rightarrow$ Agrupa por Região $\rightarrow$ Filtra dados da Coluna AJ para a região atual $\rightarrow$ Calcula as proporções das respostas $\rightarrow$ Monta o Gráfico de Pizza $\rightarrow$ Gera Imagem Final da Região.