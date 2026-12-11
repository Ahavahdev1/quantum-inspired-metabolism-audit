# Quantum-Inspired Metabolism Auditing (QIMA)

**Por que abordagens puramente energéticas atingem um platô de ~80% na previsão do CYP450 — e como a ponte híbrida ultrapassa 90%**

Na modelagem computacional do metabolismo de fármacos, um dos maiores desafios não é apenas calcular as energias de reação, mas conciliar a termodinâmica com a restrição espacial tridimensional dentro da cavidade da enzima. Durante testes de ablação e validação em nossos pipelines de **Microscopic Evolutionary Algorithm (MEA)** (alinhados às metas técnicas do programa *Wellcome Leap Q4Bio*), mapeamos os dois principais gargalos dos modelos preditivos convencionais:

* **O Ponto Cego Energético:** Solvers puramente termodinâmicos identificam a ligação quimicamente mais favorável para abstração de hidrogênio (HAT) com alta precisão, mas falham quando o sítio está estericamente bloqueado pela cavidade enzimática.
* **A Armadilha Geométrica:** Métodos baseados exclusivamente em acessibilidade espacial 3D do ligante (como *Group SASA*) acertam reações em grupos terminais expostos (8/8 no conjunto OOD), mas falham em substratos como a **S-Varfarina**, onde a ancoragem específica no sítio ativo (ponte salina com Arg108 e empilhamento $\pi\text{-}\pi$ com Phe114 no cristal `1OG5` de CYP2C9) direciona a posição C7 para o grupo heme.
* **Nossa Solução Híbrida:** Ao acoplar a otimização energética QUBO inspirada na mecânica quântica ao pós-processamento estérico 3D ultrarrápido, recuperamos o sítio catalítico correto da S-Varfarina e atingimos **100% de Top-2 SoM Recall (13/13 fármacos)** com latência média de **~55,9 ms por molécula** em CPU padrão.

---

## 1. Auditoria de Desempenho (KPIs)

| Módulo / Escopo | Métrica | Meta Q4Bio | Resultado Auditado | Status |
| :--- | :--- | :---: | :---: | :---: |
| **5 Isoformas CYP450 (N=13)** | Top-2 SoM Recall (Canônico + OOD) | $\ge 90\%$ | **100% (13/13)** | APROVADO |
| **Cristal PDB (`1OG5` / CYP2C9)** | Latência End-to-End (QUBO + 3D SASA) | Tempo Real | **77,07 ms** | APROVADO |
| **Solver QUBO Nativo (LLVM CSR)** | Tempo Médio por Substrato (16T CPU) | Sub-segundo | **5,76 – 19,6 ms** | APROVADO |
| **Equivalência QUBO vs. D-Wave** | Divergência de *Ground State Energy* | Equivalente | **0,000 (Idêntico)** | APROVADO |
| **Energia Livre Relativa ($\Delta\Delta G$)** | MAE Médio vs. Ensaios Microssomais (HLM) | $< 0,430\text{ kcal/mol}$ | **0,322 kcal/mol** | APROVADO |

> **Nota Metodológica sobre $\Delta\Delta G$ e Latência:** O erro médio absoluto (MAE) de **0,322 kcal/mol** nos 5 fármacos canônicos fica abaixo do limiar de 0,430 kcal/mol (com 4 de 5 fármacos abaixo do corte individual e o Midazolam em 0,457 kcal/mol). O tempo de execução do kernel QUBO isolado varia de **5,76 ms a ~20 ms** (paridade de milissegundos com o *D-Wave Ocean C++ Simulated Annealing*), enquanto o pipeline híbrido completo com restrições estéricas 3D opera em **55,9 ms/fármaco** na média do lote (726,8 ms para 13 fármacos) — ordens de magnitude mais rápido que cálculos tradicionais de *Docking* (~3 min) ou *QM/MM DFT/B3LYP* (~8 h em GPU/HPC).

---

## 2. Evidências Visuais e Benchmarks

### Validação Farmacológica vs. Dados Experimentais In Vitro
![Validação Farmacológica: Predição MEA vs. Fluxo Experimental In Vitro](./abstract/figures/fig1_validacao_experimental_mea.png)

### Auditoria Empírica: Correlação In Silico vs. In Vitro e Erro $\Delta\Delta G$
![Auditoria Empírica: Correlação In Silico vs. In Vitro e Erro ddG](./abstract/figures/fig4_correlacao_experimental_auditada.png)

### Benchmark Computacional: MEA LLVM CSR vs. Docking Clássico e QM/MM
![Benchmark Computacional: MEA LLVM CSR vs. Docking Clássico e QM/MM](./abstract/figures/fig2_benchmark_latencia_qmmm.png)

### Head-to-Head: MEA Native Annealer vs. D-Wave Ocean Sampler
![Head-to-Head: MEA Native Annealer vs. D-Wave Ocean Sampler](./abstract/figures/fig3_head_to_head_mea_vs_dwave.png)

### Visão Estérica Híbrida (Cavidade Enzimática vs. SASA)
![Visão Estérica Híbrida](./abstract/figures/fig5_hybrid_steric_insight.png)

### Matriz de Ablação Controlada e Validação Out-of-Distribution (OOD)
![Matriz de Ablação Controlada e Validação OOD](./abstract/figures/Figure_6_Ablation_OOD_Matrix.png))

---

## 3. Transparência Metodológica

Este repositório funciona como uma vitrine pública de auditoria e reprodutibilidade de métricas. Embora os solvers principais (*MEA Native CSR Annealer*), as formulações hamiltonianas QUBO e os kernels compilados em LLVM permaneçam sob proteção de propriedade intelectual, os dados de entrada, os critérios de ablação e os resultados experimentais comparativos estão documentados abertamente.

No protocolo de validação **Out-of-Distribution (OOD)** com **8 fármacos inéditos** (similaridade de Tanimoto entre `0,12` e `0,22` em relação ao conjunto canônico de 5 fármacos), o pipeline híbrido manteve **100% de Top-2 SoM Recall (8/8)** sem degradação de desempenho, confirmando ausência de sobreajuste (*overfitting*) estrutural.

Para registros de execução brutos, especificações das 5 isoformas (`CYP1A2`, `CYP2C9`, `CYP2C19`/`2E1`, `CYP2D6`, `CYP3A4`) e detalhes da arquitetura, consulte o arquivo [`AUDIT_REPORT.md`](./AUDIT_REPORT.md).

---

## 4. Aviso de Propriedade Intelectual

Este repositório é restrito a relatórios públicos de auditoria, benchmarks e métricas agregadas de desempenho. Todos os solucionadores algébricos principais, kernels paralelos em formato esparso (CSR/LLVM) e formulações hamiltonianas metabólicas especializadas constituem propriedade intelectual preexistente de código fechado, protegida pela legislação aplicável.
