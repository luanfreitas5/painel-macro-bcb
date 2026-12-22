"""Rastreamento de experimentos com MLflow (backend SQLite).

Módulos
-------
tracker
    ``run_focus_error_tracking`` registra um run com tags de linhagem (``git_sha``,
    ``data_hash``, ``seed``), parâmetros da análise e métricas por horizonte, e grava
    ``reports/metrics/focus_error_summary.json``. Também expõe ``compute_git_sha``,
    ``compute_file_hash`` e ``compute_data_hash``.
"""
