### Estrutura do Processo de Geração - Gráfico 16 (Painel de Recursos Hídricos)

**1. Lógica de Agrupamento:**
* **Mapeamento:** Cruza cidade (Col G) com Região.
* **Agrupamento:** Processa os dados separadamente para cada região.
* **Output:** Gera uma imagem única por região, contendo 4 gráficos menores dentro dela.

**2. Estrutura do Objeto (Layout da Imagem):**
A imagem será dividida em um grade 2x2 (dois gráficos em cima, dois embaixo):

* **Título Geral da Imagem:** Nome da Região - "Panorama de Acesso à Água e Irrigação".

#### **Quadrante 1 (Superior Esquerdo): Acesso Geral**
* **Pergunta:** A moradia tem acesso à água?
* **Fonte de Dados:** **Coluna AK**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Categorias:** "Sim", "Não".

#### **Quadrante 2 (Superior Direito): Origem da Água**
* **Pergunta:** Qual é a origem da água consumida?
* **Fonte de Dados:** **Coluna AL**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*) ou Rosca.
* **Categorias:** As fontes listadas (ex: Poço, Rede Pública, Rio, Cisterna, etc.).
* **Nota:** Mostra a distribuição das fontes utilizadas.

#### **Quadrante 3 (Inferior Esquerdo): Disponibilidade**
* **Pergunta:** O Lote tem acesso a água o ano todo?
* **Fonte de Dados:** **Coluna AM**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Categorias:** "Sim" (Perene), "Não" (Sazonal/Falta água).

#### **Quadrante 4 (Inferior Direito): Irrigação**
* **Pergunta:** Possui algum sistema de irrigação?
* **Fonte de Dados:** **Coluna NA** (ou **AN**, assumindo a sequência lógica das colunas).
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Categorias:** "Sim", "Não".

---

**Resumo do Fluxo:**
Lê Coluna G (Região) $\rightarrow$ Cria Canvas 2x2 $\rightarrow$
1.  Filtra e plota **Col AK** (Acesso) na pos. 1.
2.  Filtra e plota **Col AL** (Origem) na pos. 2.
3.  Filtra e plota **Col AM** (Ano Todo) na pos. 3.
4.  Filtra e plota **Col NA/AN** (Irrigação) na pos. 4.
    $\rightarrow$ Salva Imagem Consolidada da Região.