
---

### Estrutura do Processo de Geração - Gráfico 14 (Consolidado: Energia e Comunicação)

**1. Lógica de Agrupamento e Pré-processamento (Geral):**
* **Mapeamento Regional:** O sistema cruza a **Coluna G** (Cidade) com a Tabela de Regiões para definir o escopo.
* **Iteração:** Gera um arquivo de imagem único para cada Região.

**2. Pré-processamento de Texto (Específico para Gráfico 14b - Coluna AI):**
* **Problema:** A **Coluna AI** contém múltiplos valores na mesma célula separados por vírgula (ex: "Internet, Telefone Celular").
* **Tratamento (Split):** O sistema deve ler cada célula, quebrar o texto onde houver vírgula (`,`), remover espaços em branco extras (*trim*) e contabilizar cada item individualmente.
    * *Exemplo:* Uma célula com "Internet, Telefone Celular" conta +1 para "Internet" e +1 para "Telefone Celular".

**3. Estrutura Visual do Arquivo (Layout da Imagem):**
A imagem final da região será dividida em duas seções (lado a lado ou cima-baixo):

#### **Painel A (Esquerda/Topo): Eletrificação Rural (Gráfico 14a)**
* **Tipo de Gráfico:** Composto (Barra Vertical + Detalhe em Pizza).
* **Título do Painel:** "Eletrificação Rural e Energia Solar".
* **Gráfico Principal (Barras Verticais):**
    * **Fonte de Dados:** **Coluna AG**.
    * **Categorias:** "Sim" vs. "Não".
    * **Ação:** A barra referente ao **"Sim"** conecta-se ao subgráfico.
* **Subgráfico (Pizza/Pie Chart):**
    * **Filtro:** Apenas registros onde Coluna AG é "Sim".
    * **Fonte de Dados:** **Coluna AH** ("Possui energia solar?").
    * **Função:** Mostra a proporção de quem tem energia solar dentro do grupo que tem eletricidade.

#### **Painel B (Direita/Baixo): Comunicação Rural (Gráfico 14b)**
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Título do Painel:** "Meios de Comunicação".
* **Fonte de Dados:** **Coluna AI** (Processada/Separada).
* **Lógica:**
    * Utiliza os dados *pós-processamento* (onde "Internet, Celular" virou dois registros distintos).
    * **Categorias:** As categorias individuais encontradas (Internet, Telefone Celular, Rádio, etc.).
    * **Métrica:** Percentual de presença de cada tecnologia na região.
* **Visual:** Gráfico de pizza simples mostrando a distribuição dos meios de comunicação.

---

**Resumo do Fluxo Técnico:**
1.  Filtra dados pela Região (Col G).
2.  **Processa Painel A:** Lê Col AG $\rightarrow$ Monta Barra $\rightarrow$ Se "Sim", lê Col AH $\rightarrow$ Monta Pizza de detalhe.
3.  **Processa Painel B:** Lê Col AI $\rightarrow$ Aplica função *Split* (separar por vírgula) $\rightarrow$ Agrupa contagem de itens únicos $\rightarrow$ Monta Pizza.
4.  **Exportação:** Combina Painel A e Painel B em uma única imagem (ex: `Regiao_Norte_Grafico14_Energia_Comunicacao.png`).