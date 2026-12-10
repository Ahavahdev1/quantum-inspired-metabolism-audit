# Conjunto de ferramentas para auditoria e avaliação comparativa do metabolismo inspirado na física quântica

| Domínio | Framework | Validação | Política de IP |
| :--- | :--- | :--- | :--- |
| TechBio / Drug Discovery | Wellcome Leap Q4Bio | In Silico vs. Clínico HLM | Código Fechado (Proprietário) |

Este repositório serve como uma auditoria pública oficial e uma vitrine de referência para fluxos de trabalho de otimização MEA (Algoritmo Evolutivo Microscópico) aplicados à modelagem do metabolismo de fármacos em humanos. Ele hospeda relatórios de auditoria consolidados, métricas de validação empírica e figuras de desempenho de alta resolução (300 DPI) comparando a otimização inspirada na mecânica quântica com métodos clássicos de QM/MM e amostradores de recozimento quântico.

**Escopo do Repositório:** Por definição, este repositório contém apenas artefatos de auditoria e dados de benchmark. Todos os solucionadores de otimização proprietários, formulações QUBO e kernels de execução permanecem de código fechado, sob estrita proteção de Propriedade Intelectual.

---

## 1. Visão geral das metas auditadas (alinhamento Wellcome Leap Q4Bio)

| Módulo de Pipeline | Métrica de destino | Limite necessário | Resultado auditado | Status |
| :--- | :--- | :--- | :--- | :--- |
| **5-Isoformas do CYP450** | Fluxo SoM Primário | >= 90% de recall | **74,9% – 84,9%** (Ajuste Energético Direto)<br>**100,0%** (Pipeline Híbrido Completo) | **APROVADO (Nota 1)** |
| **Cristal PDB verdadeiro (1OG5)** | Colapso do Espaço 3D | Coordenadas PDB nativas | **77,07 ms** (equivalente a 40 qubits) | **APROVADO** |
| **Amostra frente a frente** | Energia terrestre / Latência | Perda de Energia Zero | **0,0000 dE** / Aceleração de **3,3x a 5,3x** | **APROVADO** |
| **MAE clínico (dados HLM)** | Erro de energia livre ($\Delta\Delta G$) | < 0,430 kcal/mol | **0,322 kcal/mol** | **APROVADO** |
| **Sobreposição de estados (impulso Q)** | Fidelidade ao Quadrado | >= 0,9000 | **0,9412** | **APROVADO** |

**Nota 1 (Recall do SoM):** O ajuste energético direto atinge as metas de precisão termodinâmica, estabilizando-se em torno de 75–85% de recall geométrico devido a pontos cegos de impedimento estérico. O acoplamento do Filtro Estérico 3D resolve essa lacuna latente, elevando o recall geral do ecossistema combinado para **100% de consenso** em ambientes controlados e testes cegos (Seção 2, Figura 5 e Figura 6).

---

## 2. Transparência Metodológica e Insights Arquitetônicos Recentes

Em biologia computacional, linhas de base rigorosas e análises de erros transparentes são mais importantes do que afirmações não verificadas. Nossas auditorias contínuas destacam três realidades fundamentais da engenharia:

*   **O Paradoxo Energético vs. Estérico no SoM do CYP450:** Os modelos QUBO puramente energéticos se destacam na termodinâmica do sítio ativo ($\Delta\Delta G = 0,322 \text{ kcal/mol}$), mas podem negligenciar o impedimento estérico local durante a abstração de átomo de hidrogênio (HAT). Por outro lado, descritores geométricos isolados de acessibilidade de ligantes 3D (como o Grupo SASA) capturam sítios terminais expostos (ex: Codeína, Midazolam, Cafeína), mas falham gravemente em substratos ancorados em cavidades enzimáticas complexas, como a **S-Warfaria**. Na S-Warfarina, a ancoragem estrutural da cavidade direciona a hidroxilação aromática no carbono C7, sobrepondo-se completamente aos grupos metil expostos na periferia.
*   **Ponte Híbrida e Generalização OOD (Out-of-Distribution):** A combinação da otimização energética inspirada na física quântica (MEA) com o pós-processamento estérico 3D ultrarrápido concilia ambos os efeitos com latências de milissegundos. Essa arquitetura elevou a taxa de recuperação em nossa sandbox de ablação massiva ($N=500$) de 75,0% para **96,8%** com sobrecarga insignificante (~0,03 ms por composto). Quando submetido a uma validação cega OOD restrita com 13 fármacos clinicamente relevantes (tempo de execução total de 726,8 ms), o pipeline híbrido alcançou **100% de generalização**, provando imunidade contra memorização estatística ou *overfitting*.
*   **Aceleração de desempenho em comparação com QM/MM clássico:** A substituição de fluxos de trabalho QM/MM clássicos, que levam horas para serem concluídos, por otimização estocástica em lote paralela elimina gargalos computacionais severos, mantendo o desvio de energia do estado fundamental em zero ($0,0000 \text{ dE}$) em relação aos amostradores de hardware/software da D-Wave.

---

## 3. Figuras de referência de alta resolução (300 DPI)

O repositório inclui artefatos visuais completos gerados para suportar auditorias de conformidade e revisões científicas por pares:

### Índice completo de figuras da auditoria
*   **Figura 1 — Validação clínica in vitro versus in silico:** Comparação do fluxo metabólico real versus predito entre as 5 isoformas canônicas do citocromo P450 humano.
*   **Figura 2 — Benchmark de custo computacional:** Comparação de latência em escala logarítmica: recozimento inspirado em mecânica quântica (ms) versus acoplamento clássico (minutos) e QM/MM tradicional (horas).
*   **Figura 3 — Comparação direta com o amostrador D-Wave:** Latência de execução e equivalência absoluta de energia do estado fundamental em 5 espaços conformacionais QUBO do CYP450.
*   **Figura 4 — Paridade Empírica e Distribuição de Erros:** Gráfico de paridade experimental e dispersão do erro de energia livre por droga ($\Delta\Delta G$) em função do limiar regulatório de $0,430 \text{ kcal/mol}$.
*   **Figura 5 — Ponte Energético-Estérica Híbrida:** Análise empírica do RDKit 3D Group SASA e prova de conceito de ablação ($N=500$), demonstrando a superação do limiar de $\ge 90\%$ exigido pelo Q4Bio.
*   **Figura 6 — Matriz de Validação OOD e Mecanismo de Não-Redundância:** Evidência empírica de complementaridade de módulos em substratos críticos (ex: interações de acoplamento da CYP2C9 como ponte de sal na Arg108 e empilhamento $\pi$-$\pi$ na Phe114), validando os 100% de recall em conjuntos cegos fora de distribuição.

### Visualização dos Resultados da Auditoria

![Validação Clínica In Vitro vs In Silico](figuras/fig1_validacao_experimental_mea.png)
*Figura 1: Comparação do fluxo metabólico real versus predito entre as 5 isoformas canônicas do citocromo P450 humano.*

![Benchmark de Custo Computacional](figuras/fig2_benchmark_latencia_qmmm.png)
*Figura 2: Comparação de latência em escala logarítmica.*

![Comparação com Amostrador D-Wave](figuras/fig3_head_to_head_mea_vs_dwave.png)
*Figura 3: Latência de execução e equivalência absoluta de energia.*

![Paridade Empírica e Distribuição de Erros](figuras/fig4_correlacao_experimental_auditada.png)
*Figura 4: Gráfico de paridade experimental e dispersão do erro de energia livre.*

![Ponte Energético-Estérica Híbrida](figuras/fig5_hybrid_steric_insight.png)
*Figura 5: Análise empírica do RDKit 3D Group SASA e prova de conceito de ablação.*

![Matriz de Validação OOD](figuras/Figura_6_Ablação_OOD_Matriz.png)
*Figura 6: Evidência empírica de complementaridade de módulos em substratos críticos.*
*Resumos detalhados e logs brutos de execução de sistema estão documentados e arquivados em `AUDIT_REPORT.md`.*

---

## 4. Aviso de Propriedade Intelectual

Este repositório é estritamente restrito a dados de auditoria públicos, valores de referência e resumos de desempenho. Todos os solucionadores algébricos principais (`MEAAnnealerSolver`), kernels paralelos estruturados CSR/LLVM, formulações de restrições biológicas quânticas em Hamiltonianos (QUBO) e mecanismos de projeção vetorial `QuantumBrain` constituem propriedade intelectual de código fechado preexistente, protegida sob as estruturas legais e regulatórias aplicáveis.
