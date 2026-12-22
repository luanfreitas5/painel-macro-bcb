# Atalhos reprodutíveis. `make check` replica o CI localmente.
# PYTHONHASHSEED precisa ser exportado ANTES do interpretador iniciar.
export PYTHONHASHSEED := 42

# 'src' vira raiz do path ao rodar o script diretamente.
RUN := uv run python src/main.py
IMAGE := painel-macro-bcb

.DEFAULT_GOAL := help
.PHONY: help install init lock export \
	lint format typecheck security quality test smoke coverage check \
	ingest transform pipeline track reproduce app \
	docker-build docker-up docker-down \
	hooks pre-commit update-hooks release jupyter clean

help:  ## Lista os alvos disponíveis
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

# --- Ambiente ---------------------------------------------------------------
install:  ## Instala todos os grupos de dependências e os hooks (pre-commit e commit-msg)
	uv sync --all-groups
	uv run pre-commit install --hook-type pre-commit --hook-type commit-msg

init: install  ## Alias de install

lock:  ## Gera/atualiza o uv.lock (commitar o arquivo)
	uv lock

export:  ## Exporta requirements.txt (runtime) para o Streamlit Community Cloud
	uv export --no-hashes --frozen -o requirements.txt

# --- Pipeline ---------------------------------------------------------------
ingest:  ## Baixa as séries do BCB para data/bronze (idempotente, com cache)
	$(RUN) ingest

transform:  ## Gera data/silver e data/gold a partir do bronze
	$(RUN) transform

pipeline:  ## Executa ingestão + transformação + análise do Focus
	$(RUN) run

track:  ## Registra o run no MLflow e grava reports/metrics (exige árvore Git limpa)
	$(RUN) track

reproduce: pipeline track  ## Reproduz os resultados do README: pipeline + métricas rastreadas

app:  ## Sobe o dashboard Streamlit (http://localhost:8501)
	uv run streamlit run app/streamlit_app.py

# --- Qualidade --------------------------------------------------------------
lint:  ## Verifica lint e formatação (ruff), sem alterar arquivos
	uv run ruff check .
	uv run ruff format --check .

format:  ## Corrige lint e formata (ruff)
	uv run ruff check --fix .
	uv run ruff format .

typecheck:  ## Type checking estático (basedPyright)
	uv run basedpyright

security:  ## Análise de segurança (bandit + pip-audit)
	uv run bandit -c pyproject.toml -r src
	uv run pip-audit --ignore-vuln CVE-2026-137940  # pillow sem correção; ver ci.yml

quality:  ## Código morto, modernização, complexidade e docstrings
	uv run vulture
	uv run refurb src
	uv run xenon --max-absolute B --max-modules A --max-average A src
	uv run interrogate src

# --- Testes -----------------------------------------------------------------
test:  ## Roda os testes com cobertura
	uv run pytest -m "not slow" --cov-report=term-missing

smoke:  ## Roda apenas os smoke tests
	uv run pytest -m smoke -q --no-cov

coverage:  ## Gera o relatório de cobertura em HTML
	uv run pytest -m "not slow" --cov-report=html
	@echo "Relatório disponível em htmlcov/index.html"

check: lint typecheck security quality test  ## Suíte completa (espelha o CI)

# --- Docker -----------------------------------------------------------------
docker-build:  ## Constrói a imagem do dashboard
	docker build -t $(IMAGE):dev .

docker-up:  ## Sobe o dashboard em contêiner (http://localhost:8501)
	docker compose up --build

docker-down:  ## Derruba o contêiner (o volume de dados é mantido)
	docker compose down

# --- Git / releases ---------------------------------------------------------
hooks:  ## Instala os hooks do pre-commit e do commit-msg
	uv run pre-commit install --hook-type pre-commit --hook-type commit-msg
	uv run detect-secrets scan > .secrets.baseline

pre-commit:  ## Roda todos os hooks em todos os arquivos
	uv run pre-commit run --all-files

update-hooks:  ## Atualiza as versões dos hooks
	uv run pre-commit autoupdate

release:  ## Nova release (versão + CHANGELOG + tag)
	uv run cz bump --changelog

# --- Utilitários ------------------------------------------------------------
jupyter:  ## Abre o JupyterLab
	uv run jupyter lab

clean:  ## Remove caches e artefatos temporários (não toca em data/)
	rm -rf .pytest_cache .ruff_cache .hypothesis htmlcov coverage.xml .coverage
	find . -type d -name __pycache__ -not -path "./.venv/*" -exec rm -rf {} +
