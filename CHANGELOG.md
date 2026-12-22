# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e versionamento
[SemVer](https://semver.org/lang/pt-BR/). Atualizado pelo commitizen (`make release`).

## [Unreleased]
### Security
- `pip-audit` ignora temporariamente a CVE-2026-137940 (pillow 13.0.0, sem versão corrigida no PyPI; `PIL.ImageMath` não é usado no projeto).

### Added

- Ingestão idempotente com cache local (SGS 432, 433 e 1; Focus de IPCA) na camada bronze.
- Transformação em Polars: painel mensal, variações e IPCA acumulado em 12 meses.
- Análise do erro de projeção do Focus por horizonte (viés, MAE, RMSE, IC 95%).
- Dashboard Streamlit com seleção de período e séries, gráficos Plotly e aba do Focus.
- Testes, CI (lint, tipos, segurança, testes) e pre-commit.
- Rastreamento com MLflow (SQLite): comando `track`, tags `git_sha`/`data_hash`/`seed` e `reports/metrics`.
- Model Card e Datasheets em `reports/`; `Dockerfile` e `docker-compose.yml` do dashboard.

### Changed

- Logging via `dictConfig` (`configs/logging.yaml`), arquivo com rotação diária e console compartilhado com as barras de progresso; nova opção `--log-level`.
- `pyproject.toml` com grupos `dev`, `quality`, `notebooks` e `tracking`; `Makefile` e pre-commit no formato dos templates (`make check` espelha o CI).
- `reports/` deixou de ser ignorado pelo Git.
