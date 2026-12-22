# 📈 Painel Macro BCB: Focus subestima o IPCA mensal em ~0,09 p.p. a 12 meses

[![CI](https://github.com/luanfreitas5/painel-macro-bcb/actions/workflows/ci.yml/badge.svg)](https://github.com/luanfreitas5/painel-macro-bcb/actions/workflows/ci.yml)
[![Tests](https://github.com/luanfreitas5/painel-macro-bcb/actions/workflows/tests.yml/badge.svg)](https://github.com/luanfreitas5/painel-macro-bcb/actions/workflows/tests.yml)
[![codecov](https://codecov.io/gh/luanfreitas5/painel-macro-bcb/graph/badge.svg)](https://codecov.io/gh/luanfreitas5/painel-macro-bcb)
[![License](https://img.shields.io/github/license/luanfreitas5/painel-macro-bcb)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue) <!-- = matriz do CI (tests.yml) -->

> **Resultado:** a mediana do Focus erra o IPCA mensal em **MAE = 0,082 p.p. (IC 95%: 0,072–0,092)** no mês corrente e **0,265 p.p. (0,231–0,299)** a 12 meses, com viés de **−0,088 p.p. (−0,137 a −0,039)** em 12 meses (n = 189), em 202 meses de jan/2010 a out/2026. **Baseline simples (ex.: IPCA do mês anterior): ainda não calculado**, então este resultado descreve o erro do Focus, mas não prova que ele supera uma regra ingênua.

![Painel Macro BCB](banner/painel.png)

## 🎯 Problema

- **Quem decide o quê:** analistas e investidores usam o Focus como referência da inflação esperada; este projeto mede o quanto essa referência acerta, para calibrar a confiança nela.
- **Custo dos erros:** superestimar a inflação (erro > 0) e subestimá-la (erro < 0) têm custos diferentes por perfil de decisão, então o **viés** (com sinal) é reportado ao lado do **MAE**, a métrica principal por estar na unidade do IPCA (p.p.) e ser menos sensível a outliers que o RMSE.
- **Unidade e momento `t0`:** uma linha por (mês projetado, horizonte *h*); *h* = meses entre a pesquisa e o mês projetado (`h = 0` é o próprio mês). Usa-se a **última** pesquisa do mês de pesquisa correspondente. Erro = mediana projetada − IPCA realizado.

> **Pergunta:** o quanto a mediana do Focus erra o IPCA mensal, esse erro muda com o horizonte e há viés sistemático?

## 🗂️ Dados

| Item | Valor |
|---|---|
| Fonte e licença | [Banco Central do Brasil](https://www.bcb.gov.br) via [`python-bcb`](https://github.com/wilsonfreitas/python-bcb) — dados abertos (licença exata: `TODO(owner)`, ver Datasheets) |
| Tamanho / período | Focus: 153.488 linhas; SGS 432: 6.134; SGS 433: 201; SGS 1: 4.217 — jan/2010 a out/2026 (coleta de 17/10/2026) |
| Alvo e prevalência | IPCA mensal realizado (SGS 433); não é classificação, não há prevalência |
| Documentação | [Datasheet SGS](reports/datasheets/series_sgs_bcb.md) · [Datasheet Focus](reports/datasheets/focus_expectativas_bcb.md) |

| Fonte | Série | Frequência |
|---|---|---|
| SGS 432 | Meta Selic (% a.a.) | diária |
| SGS 433 | IPCA, variação mensal (%) | mensal |
| SGS 1 | Dólar comercial, venda (R$) | diária |
| Expectativas de Mercado | Focus: projeções mensais de IPCA (mediana) | por pesquisa |

Camadas em `data/` (**fora do Git**): `bronze/` snapshots datados exatamente como recebidos + `manifest.json` com SHA-256 (nunca modificada); `silver/` limpa, tipada e validada por contrato de dados; `gold/` painel mensal e tabelas do erro do Focus, consumidas pelo app. Séries diárias são consultadas **por janelas de data** (a API do SGS limita séries diárias a 10 anos por consulta).

## 📊 Resultados

Protocolo: análise descritiva sobre todo o período (não há treino nem split; nada é ajustado), seed 42 registrada nas tags do run; IC 95% por **aproximação normal** (`1,96·dp/√n`), que ignora a autocorrelação dos erros e é otimista.

| Horizonte (meses) | n | Viés (p.p.) (IC 95%) | MAE (p.p.) (IC 95%) | RMSE (p.p.) | Baseline |
|---|---|---|---|---|---|
| 0 | 201 | −0,014 (± 0,015) | 0,082 (± 0,010) | 0,109 | `TODO`: não calculado |
| 3 | 198 | −0,062 (± 0,046) | 0,244 (± 0,032) | 0,333 | `TODO` |
| 6 | 195 | −0,073 (± 0,048) | 0,260 (± 0,033) | 0,351 | `TODO` |
| 12 | 189 | −0,088 (± 0,049) | 0,265 (± 0,034) | 0,356 | `TODO` |

Tabela completa (horizontes 0 a 12): `data/gold/focus_error_summary.parquet` e [`reports/metrics/focus_error_summary.json`](reports/metrics/focus_error_summary.json).

- **O erro cresce com o horizonte, mas satura.** O MAE vai de 0,08 p.p. (mês corrente) a ~0,25 p.p. em 3 meses e praticamente estabiliza depois (0,26 em 6 e 12 meses): o ganho de informação do Focus se concentra nos primeiros meses.
- **Viés levemente negativo: o Focus tende a subestimar o IPCA mensal.** Em `h = 0` o viés não se distingue de zero; de `h = 1` em diante o IC exclui zero e o viés chega a ~−0,09 p.p. em 12 meses, cerca de um terço do MAE: o erro é dominado por dispersão, não por viés.
- **Diferença vs baseline e significância:** sem baseline, não há teste de diferença; também não há teste formal entre horizontes. Pior recorte: horizonte 12 (MAE 0,265 p.p.); Model Card em [`reports/model_cards/focus_ipca_median_v0.1.0.md`](reports/model_cards/focus_ipca_median_v0.1.0.md).
- **Figura de resultados:** `TODO` — gerar `reports/figures/mae_por_horizonte.png`. O dashboard (imagem acima) mostra o painel e o erro do Focus interativamente.

## 🔁 Reproduzir

Requisitos: [uv](https://docs.astral.sh/uv/) e `make`. Sem credenciais: as APIs do BCB são públicas (não há `.env`). Tempo: alguns minutos na primeira coleta (depois, cache em disco).

```bash
git clone https://github.com/luanfreitas5/painel-macro-bcb.git
cd painel-macro-bcb
```

<!-- verify:start -->
```bash
uv sync --locked
make pipeline    # ingestão (bronze) -> silver -> gold
make track       # run no MLflow (SQLite) + reports/metrics/focus_error_summary.json
```
<!-- verify:end -->

Saída esperada: tabela da seção Resultados para a coleta de 17/10/2026. O BCB revisa e acrescenta dados, então uma nova coleta muda os números (compare o `data_hash` das tags do run). Versão de Python e SHA do `uv.lock` usados na coleta publicada: `TODO` (registrados nas tags do run do MLflow após `make track`). Os números de Resultados vêm de [`reports/metrics/focus_error_summary.json`](reports/metrics/focus_error_summary.json).

Outros alvos (`make help` lista todos):

```bash
make app         # dashboard em http://localhost:8501
make test        # pytest com cobertura (mínimo 80%)
make check       # lint, tipos, segurança, qualidade e testes (espelha o CI)
make docker-up   # dashboard em contêiner (imagem só com runtime, usuário não-root)
make reproduce   # pipeline + track
```

A ingestão é **idempotente**: reexecutar no mesmo dia reutiliza o snapshot (TTL em `configs/config.yaml`); `python src/main.py ingest --force` ignora o cache. `make track` recusa árvore Git suja e registra `git_sha`, `data_hash` e `seed`; a UI do MLflow: `uv run mlflow ui --backend-store-uri sqlite:///mlruns/mlflow.db`.

**Deploy no Streamlit Community Cloud:** suba o repositório (público), confirme `requirements.txt` atualizado (`make export`), crie o app em [share.streamlit.io](https://share.streamlit.io) com *Main file path* `app/streamlit_app.py` e Python 3.12. Como `data/` não está no Git, o app coleta os dados na primeira abertura; o disco do Community Cloud é efêmero.

## 🧱 Estrutura

```
src/                config/ · constants/ · exceptions/ · ingestion/ · transformation/ · analysis/ · experiment/ · pipelines/
src/main.py         CLI (ingest | transform | run | track)
app/streamlit_app.py
configs/            config.yaml (Pydantic) · logging.yaml (dictConfig)
reports/            metrics/ · model_cards/ · datasheets/
data/{bronze,silver,gold}/   fora do Git
Dockerfile · docker-compose.yml · Makefile
tests/  notebooks/
```

Decisões: Polars para as transformações (lazy-friendly e mais rápido que pandas na janela diária); `pandas` só porque o `python-bcb` o devolve; contratos de dados validados a cada fronteira bronze → silver → gold.

## ⚠️ Limitações

- **Sem baseline simples:** não se sabe se o Focus supera, por exemplo, "IPCA do mês anterior"; é o próximo passo antes de qualquer afirmação de valor agregado.
- O IPCA realizado é o valor **atual** da série, que pode diferir do divulgado na época.
- O último mês das séries diárias pode estar incompleto (a média/fechamento mensal é parcial).
- O IC 95% ignora a autocorrelação dos erros de meses vizinhos e tende a ser otimista; não há teste formal de significância entre horizontes nem recorte por regime de inflação.
- Usa-se apenas a mediana do Focus com a base de cálculo configurada (`calculation_base`); a análise é descritiva, não causal.
- Cobertura do Focus mensal e limites da API do BCB podem mudar; falhas de rede são repetidas (`max_retries`) e depois reportadas.

## 📄 Licença e citação

MIT — ver [LICENSE](LICENSE).
