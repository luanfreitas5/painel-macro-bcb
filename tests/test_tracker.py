"""Testes dos utilitários de rastreamento (hashes, linhagem Git e relatório de métricas)."""

import hashlib
import json
import subprocess

import polars as pl
import pytest

from config.paths import DataLayout
from exceptions.data import IngestionError
from experiment import tracker


@pytest.fixture
def summary() -> pl.DataFrame:
    """Resumo sintético por horizonte (mesmas colunas de ``summarize_errors``)."""
    return pl.DataFrame(
        {
            "horizon": [0, 1],
            "n_obs": [10, 9],
            "bias_pp": [-0.01, -0.05],
            "bias_ci95_pp": [0.02, 0.03],
            "mae_pp": [0.08, 0.2],
            "mae_ci95_pp": [0.01, 0.02],
            "rmse_pp": [0.1, 0.3],
        }
    )


def test_compute_file_hash_matches_sha256(tmp_path):
    """O hash em blocos é idêntico ao SHA-256 do conteúdo inteiro."""
    path = tmp_path / "dados.bin"
    path.write_bytes(b"abc" * 1000)
    assert tracker.compute_file_hash(path) == hashlib.sha256(b"abc" * 1000).hexdigest()


def test_compute_data_hash_is_order_independent_and_sensitive(tmp_path):
    """A ordem dos arquivos não altera o hash; o conteúdo altera."""
    a, b = tmp_path / "a.bin", tmp_path / "b.bin"
    a.write_bytes(b"1")
    b.write_bytes(b"2")
    original = tracker.compute_data_hash([a, b])
    assert original == tracker.compute_data_hash([b, a])
    b.write_bytes(b"3")
    assert tracker.compute_data_hash([a, b]) != original


def test_compute_git_sha_rejects_dirty_tree(monkeypatch, tmp_path):
    """Árvore suja levanta ``RuntimeError`` em vez de registrar um SHA enganoso."""

    def fake_run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, 0, stdout=" M arquivo.py\n", stderr="")

    monkeypatch.setattr(tracker.subprocess, "run", fake_run)
    with pytest.raises(RuntimeError, match="Árvore Git suja"):
        tracker.compute_git_sha(tmp_path)


def test_compute_git_sha_returns_head_when_clean(monkeypatch, tmp_path):
    """Árvore limpa devolve o SHA do HEAD sem espaços."""

    def fake_run(cmd, **kwargs):
        stdout = "" if cmd[1] == "status" else "abc123\n"
        return subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr="")

    monkeypatch.setattr(tracker.subprocess, "run", fake_run)
    assert tracker.compute_git_sha(tmp_path) == "abc123"


def test_find_input_snapshots_requires_all_sources(tmp_path):
    """Sem snapshots bronze a busca falha listando as fontes ausentes."""
    layout = DataLayout(tmp_path)
    layout.ensure()
    with pytest.raises(IngestionError, match="sgs_432"):
        tracker.find_input_snapshots(layout)


def test_build_and_write_metrics_report(summary, tmp_path):
    """O JSON traz linhagem, parâmetros e as métricas de cada horizonte."""
    report = tracker.build_metrics_report(summary, {"git_sha": "x"}, {"indicator": "IPCA"})
    path = tracker.write_metrics_report(report, tmp_path / "metricas" / "resumo.json")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["lineage"] == {"git_sha": "x"}
    assert set(loaded["horizons"]) == {"0", "1"}
    assert loaded["horizons"]["1"]["mae_pp"] == pytest.approx(0.2)
    assert set(loaded["horizons"]["0"]) == set(tracker.SUMMARY_FIELDS)
