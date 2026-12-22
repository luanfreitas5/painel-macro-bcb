# syntax=docker/dockerfile:1.7
# Imagem do dashboard Streamlit: código + dependências travadas (só runtime).
# Não há modelo treinado: os dados (data/) são coletados do BCB na primeira abertura
# e ficam em um volume, nunca dentro da imagem.
# Fixe as tags por patch; em produção acrescente @sha256:<digest>
# (obtido com `docker buildx imagetools inspect <imagem>:<tag>`). Mesma tag nos dois estágios.
# As tags abaixo são exemplos: reavalie-as para os patch releases atuais.

# ---------- Estágio 1: binário do uv, versão fixa ----------
FROM ghcr.io/astral-sh/uv:0.8.15 AS uv

# ---------- Estágio 2: resolve o ambiente a partir do uv.lock ----------
FROM python:3.12.11-slim-bookworm AS builder
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0
WORKDIR /app
# Só os manifestos: esta camada fica em cache até o lock mudar.
# --locked falha se o uv.lock estiver desatualizado em relação ao pyproject.toml.
# --no-default-groups deixa de fora dev, quality, notebooks e tracking (mlflow).
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    uv sync --locked --no-default-groups --no-install-project

# ---------- Estágio 3: runtime enxuto, sem uv, sem compiladores ----------
FROM python:3.12.11-slim-bookworm AS runtime
RUN groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
# Código e venv pertencem ao root: o usuário da aplicação só lê
COPY --from=builder /app/.venv /app/.venv
COPY src/ src/
COPY app/ app/
COPY configs/ configs/
# Únicos diretórios graváveis: dados coletados (volume) e logs (tmpfs no compose)
RUN mkdir -p /app/data /app/logs \
    && chown app:app /app/data /app/logs
ENV PATH="/app/.venv/bin:${PATH}" \
    PYTHONPATH="/app/src:/app" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HOME=/tmp \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
USER app:app
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=4)"]
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501"]
