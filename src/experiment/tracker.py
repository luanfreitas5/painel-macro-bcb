"""Rastreamento do erro do Focus no MLflow: tags de linhagem, parâmetros e métricas.

Não há modelo treinado neste projeto (a mediana do Focus é uma projeção externa), então o
run registra a **avaliação**: nada é logado com ``log_model`` e não há assinatura a inferir.
"""

import hashlib
import json
import logging
import subprocess  # nosec B404
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import polars as pl

from config.paths import ROOT, DataLayout
from config.settings import Settings
from constants.datasets import FOCUS_SOURCE, GOLD_FOCUS_SUMMARY
from constants.series import SGS_SERIES
from exceptions.data import IngestionError
from ingestion.cache import find_latest_snapshot

logger = logging.getLogger(__name__)

METRICS_FILE = ROOT / "reports" / "metrics" / "focus_error_summary.json"
SUMMARY_FIELDS = ("n_obs", "bias_pp", "bias_ci95_pp", "mae_pp", "mae_ci95_pp", "rmse_pp")


def compute_git_sha(repo_dir: Path = ROOT) -> str:
    """Retorna o SHA do HEAD; levanta erro se houver alterações não commitadas.

    Parameters
    ----------
    repo_dir : Path, optional
        Raiz do repositório Git, by default a raiz do projeto.

    Returns
    -------
    str
        SHA completo do commit atual.

    Raises
    ------
    RuntimeError
        Se a árvore Git estiver suja (o SHA de uma árvore suja não descreve o código usado).

    Examples
    --------
    >>> len(compute_git_sha())  # doctest: +SKIP
    40
    """
    status = subprocess.run(  # nosec B603 B607
        ["git", "status", "--porcelain"],
        cwd=repo_dir,
        capture_output=True,
        text=True,
        check=True,
    )
    if status.stdout.strip():
        raise RuntimeError("Árvore Git suja: faça commit antes de registrar o experimento.")
    head = subprocess.run(  # nosec B603 B607
        ["git", "rev-parse", "HEAD"], cwd=repo_dir, capture_output=True, text=True, check=True
    )
    return head.stdout.strip()


def compute_file_hash(path: Path) -> str:
    """Calcula o SHA-256 do arquivo em blocos de 1 MiB.

    Parameters
    ----------
    path : Path
        Arquivo a ser verificado.

    Returns
    -------
    str
        Hash hexadecimal.
    """
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compute_data_hash(paths: Iterable[Path]) -> str:
    """Combina os hashes dos arquivos de entrada em um único SHA-256 estável.

    Parameters
    ----------
    paths : Iterable[Path]
        Snapshots bronze usados pelo run; a ordem não altera o resultado.

    Returns
    -------
    str
        Hash hexadecimal da concatenação ordenada dos hashes individuais.
    """
    digest = hashlib.sha256()
    for file_hash in sorted(compute_file_hash(path) for path in paths):
        digest.update(file_hash.encode())
    return digest.hexdigest()


def find_input_snapshots(layout: DataLayout) -> list[Path]:
    """Localiza o snapshot bronze mais recente de cada fonte.

    Raises
    ------
    IngestionError
        Se alguma fonte não tiver snapshot (a ingestão precisa ter rodado).
    """
    sources = [series.source for series in SGS_SERIES] + [FOCUS_SOURCE]
    found = {source: find_latest_snapshot(layout.bronze, source) for source in sources}
    missing = [source for source, path in found.items() if path is None]
    if missing:
        raise IngestionError(f"Sem snapshot bronze para: {', '.join(missing)}. Rode a ingestão.")
    return [path for path in found.values() if path is not None]


def build_metrics_report(
    summary: pl.DataFrame, tags: dict[str, str], params: dict[str, Any]
) -> dict[str, Any]:
    """Monta o relatório de métricas (JSON versionado) a partir do resumo por horizonte.

    Parameters
    ----------
    summary : pl.DataFrame
        Saída de ``summarize_errors`` (uma linha por horizonte).
    tags : dict[str, str]
        Tags de linhagem (``git_sha``, ``data_hash``, ``seed``).
    params : dict[str, Any]
        Parâmetros da análise.

    Returns
    -------
    dict[str, Any]
        Relatório com linhagem, parâmetros e métricas por horizonte (p.p.).
    """
    horizons = {
        str(row["horizon"]): {field: row[field] for field in SUMMARY_FIELDS}
        for row in summary.iter_rows(named=True)
    }
    return {"lineage": tags, "params": params, "horizons": horizons}


def write_metrics_report(report: dict[str, Any], path: Path = METRICS_FILE) -> Path:
    """Grava o relatório de métricas em JSON (UTF-8, chaves ordenadas)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def run_focus_error_tracking(
    settings: Settings, layout: DataLayout, metrics_path: Path = METRICS_FILE
) -> str:
    """Registra no MLflow a avaliação do erro do Focus e grava ``reports/metrics``.

    Parameters
    ----------
    settings : Settings
        Configuração validada (``experiment`` e ``focus``).
    layout : DataLayout
        Diretórios de dados (precisa de bronze e do resumo gold).
    metrics_path : Path, optional
        Destino do JSON de métricas, by default ``reports/metrics/focus_error_summary.json``.

    Returns
    -------
    str
        Identificador do run no MLflow.

    Raises
    ------
    IngestionError
        Se faltar snapshot bronze ou o resumo gold.
    RuntimeError
        Se a árvore Git estiver suja.

    Examples
    --------
    >>> run_focus_error_tracking(settings, layout)  # doctest: +SKIP
    """
    import mlflow  # grupo opcional `tracking`; importado sob demanda

    summary_path = layout.gold / GOLD_FOCUS_SUMMARY
    if not summary_path.is_file():
        raise IngestionError(f"Resumo gold ausente: {summary_path}. Rode `make pipeline`.")
    summary = pl.read_parquet(summary_path)

    cfg = settings.experiment
    tags = {
        "git_sha": compute_git_sha(),
        "data_hash": compute_data_hash(find_input_snapshots(layout)),
        "seed": str(cfg.seed),
    }
    params: dict[str, Any] = {
        "indicator": settings.focus.indicator,
        "calculation_base": settings.focus.calculation_base,
        "max_horizon_months": settings.focus.max_horizon_months,
        "start_date": settings.ingestion.start_date.isoformat(),
    }

    (ROOT / "mlruns").mkdir(exist_ok=True)  # o SQLite não cria o diretório do arquivo
    mlflow.set_tracking_uri(cfg.tracking_uri)
    mlflow.set_experiment(cfg.experiment_name)
    with mlflow.start_run(run_name="focus-ipca-error", tags=tags) as run:
        mlflow.log_params(params)
        for row in summary.iter_rows(named=True):
            horizon = row["horizon"]
            mlflow.log_metrics(
                {f"{field}_h{horizon}": float(row[field]) for field in SUMMARY_FIELDS}
            )
        report = build_metrics_report(summary, tags, params)
        report_path = write_metrics_report(report, metrics_path)
        mlflow.log_artifact(str(report_path))
        logger.info("Run MLflow registrado: %s (git %s)", run.info.run_id, tags["git_sha"][:8])
    return run.info.run_id
