# Model Card — Mediana do Focus para o IPCA mensal (avaliação) v0.1.0

**Status:** DRAFT
**Bloqueios pendentes:** (1) baseline simples não calculado — bloqueia qualquer afirmação de que o Focus "agrega valor" frente a uma regra ingênua; (2) Git SHA e run do MLflow — bloqueiam a rastreabilidade (preencher após `make track`); (3) validação externa/fora da amostra — bloqueia o uso como insumo de decisão automatizada.

> **Observação de escopo:** este projeto **não treina um modelo**. O "modelo" documentado é a **mediana das projeções mensais do Boletim Focus** (previsor externo, do mercado), e o que o projeto produz é a **avaliação do seu erro**. Os campos de treino/algoritmo seguem o template e dizem "não se aplica" quando for o caso.

## 1. Detalhes do modelo
- **Responsável / contato:** Luan Freitas — luan.mgf@gmail.com
- **Data:** 2026-10-26 (dados coletados em 2026-10-17)
- **Algoritmo:** não se aplica — mediana das expectativas de mercado do Focus (BCB), `baseCalculo = 0` (últimos 30 dias). Avaliação em Polars (`src/analysis/focus_error.py`).
- **Rastreabilidade:** Git SHA `TODO(owner): saída de make track` · MLflow run `TODO(owner): saída de make track` · hash dos dados: SHA-256 dos snapshots bronze de 2026-10-17 (`data/bronze/manifest.json`):
  - `focus_ipca_monthly` `6e3969d250d09a7975aa5aae96211e503214415e4f26bf207af2599d5af35e6a`
  - `sgs_433` (IPCA realizado) `9c1618ca720319efa29419a35d768b185752de7d3195065566823e02191b0b9c`
- **Licença:** código MIT; dados públicos do BCB (ver [Datasheet](../datasheets/focus_expectativas_bcb.md)).

## 2. Uso pretendido
- **Uso primário:** descrever o quanto a mediana do Focus erra o IPCA mensal e se há viés, por horizonte (0 a 12 meses), como referência analítica.
- **Usuários pretendidos:** analistas e estudantes de macroeconomia; revisores do portfólio.
- **Humano no circuito:** sim — a análise é descritiva e consumida em dashboard; nenhuma decisão é automatizada.

## 3. Usos fora do escopo
- Usar o erro histórico como **intervalo de previsão** para meses futuros (os ICs são descritivos e otimistas).
- Decisões automatizadas de investimento, precificação ou política monetária.
- Inferir causalidade ou atribuir o viés a participantes específicos do mercado (só a mediana é usada).
- Generalizar para outros indicadores do Focus (Selic, câmbio, PIB) ou para o IPCA acumulado em 12 meses: não foram avaliados.

## 4. Fatores
- **Grupos relevantes:** não há atributos de pessoas. O fator relevante é o **horizonte** da projeção (meses entre a pesquisa e o mês projetado).
- **Ambientes:** IPCA mensal brasileiro, jan/2010 a out/2026; inclui choques (2015, pandemia de 2020–2021, 2022) sem tratamento separado.

## 5. Métricas
- **Métrica principal:** MAE (p.p.) do erro = mediana projetada − IPCA realizado — justificativa: interpretável na unidade do IPCA e menos sensível a outliers que o RMSE; o **viés** (erro médio com sinal) mede a direção. RMSE reportado como complemento.
- **Limiar de decisão:** não se aplica (não há classificação).
- **Calibração:** não se aplica (projeção pontual; não há probabilidades).

## 6. Dados de avaliação
Todas as projeções do Focus para IPCA mensal desde 2010-01-01 pareadas com o IPCA realizado (SGS 433). Para cada (mês, horizonte) usa-se a **última** pesquisa do mês correspondente. Painel de 202 meses (jan/2010–out/2026); `n` por horizonte entre 189 e 201. Avaliação **in-sample no tempo**: não há separação treino/teste, pois nada é ajustado. O último mês (out/2026) pode estar incompleto.

## 7. Dados de treino
Não se aplica (não há treino). Dados de entrada documentados em [focus_expectativas_bcb](../datasheets/focus_expectativas_bcb.md) e [series_sgs_bcb](../datasheets/series_sgs_bcb.md).

## 8. Análise quantitativa
Coleta de 2026-10-17; IC 95% (aproximação normal, `1,96·dp/√n`) entre parênteses; fonte: [`reports/metrics/focus_error_summary.json`](../metrics/focus_error_summary.json) (gerado por `make track`).

| Recorte (horizonte, meses) | n | Viés (p.p.) | MAE (p.p.) ± IC 95% | RMSE (p.p.) | Baseline |
|---|---|---|---|---|---|
| Geral | — | — | — | — | `TODO(owner)`: baseline ingênuo (ex.: IPCA do mês anterior) |
| 0 | 201 | −0,014 (± 0,015) | 0,082 ± 0,010 | 0,109 | `TODO(owner)` |
| 3 | 198 | −0,062 (± 0,046) | 0,244 ± 0,032 | 0,333 | `TODO(owner)` |
| 6 | 195 | −0,073 (± 0,048) | 0,260 ± 0,033 | 0,351 | `TODO(owner)` |
| 12 | 189 | −0,088 (± 0,049) | 0,265 ± 0,034 | 0,356 | `TODO(owner)` |

Não há linha "Geral" agregada por escolha: misturar horizontes esconde que o erro em `h = 0` é ~3× menor que nos demais. Sem teste formal de diferença entre horizontes nem contra baseline (`TODO(owner)`).

## 9. Considerações éticas e fairness
- Atributos sensíveis auditados: nenhum — os dados são séries macroeconômicas agregadas, sem indivíduos.
- Disparidades encontradas: não se aplica.
- Mitigação aplicada: nenhuma.
- Base legal LGPD: não se aplica (sem dados pessoais).

## 10. Limitações, riscos e monitoramento
- **Limitações conhecidas:** IC ignora a autocorrelação dos erros de meses vizinhos (otimista); IPCA realizado é o valor **atual** da série, que pode diferir do divulgado na época; só a mediana do Focus; análise descritiva, não causal.
- **Mudanças de distribuição previstas:** regimes de inflação distintos (2015–2016, 2020–2022) estão agrupados; o erro por regime não foi separado.
- **Monitoramento:** reexecutar `make reproduce` a cada coleta e comparar `reports/metrics/focus_error_summary.json` entre commits; sem alerta automático.
- **Critério de retreino / descontinuação:** não há retreino; revisar o card se a metodologia do Focus (`baseCalculo`) ou da série SGS 433 mudar.
