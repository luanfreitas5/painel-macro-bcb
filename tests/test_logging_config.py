"""Testes da configuração de logging (console Rich + arquivo diário via dictConfig)."""

import logging
import warnings
from logging.handlers import TimedRotatingFileHandler

import pytest
import yaml
from rich.logging import RichHandler

from config.logging import _rename_rotated, configure_logging
from config.paths import ROOT

CONFIG_TEMPLATE = """
version: 1
disable_existing_loggers: false
formatters:
  file:
    format: "%(asctime)s \\t %(levelname)s \\t %(name)s \\t %(message)s"
handlers:
  console:
    "()": config.logging.create_console_handler
  file:
    "()": config.logging.create_daily_file_handler
    filename: "{log_file}"
    backup_count: 3
    formatter: file
root:
  level: INFO
  handlers: [console, file]
"""


@pytest.fixture
def root_logger():
    """Entrega o logger raiz e restaura handlers e nível após o teste."""
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    yield root
    for handler in root.handlers[:]:
        if handler not in handlers:
            handler.close()
    root.handlers[:] = handlers
    root.setLevel(level)
    logging.captureWarnings(False)


@pytest.fixture
def config_file(tmp_path):
    """YAML dictConfig mínimo apontando o arquivo de log para ``tmp_path``."""
    path = tmp_path / "logging.yaml"
    log_file = (tmp_path / "logs" / "aninhado" / "log.log").as_posix()
    path.write_text(CONFIG_TEMPLATE.format(log_file=log_file), encoding="utf-8")
    return path


def _flush(root: logging.Logger) -> None:
    """Força a escrita dos handlers no disco."""
    for handler in root.handlers:
        handler.flush()


def _read_log(config_file) -> str:
    """Lê o arquivo de log ativo criado pela configuração de teste."""
    return (config_file.parent / "logs" / "aninhado" / "log.log").read_text(encoding="utf-8")


def test_configure_logging_creates_log_file_and_directory(config_file, root_logger):
    """O arquivo ativo é criado, inclusive o diretório inexistente."""
    configure_logging("INFO", config_file)
    assert (config_file.parent / "logs" / "aninhado" / "log.log").is_file()


def test_configure_logging_installs_rich_and_rotating_handlers(config_file, root_logger):
    """Há um handler Rich e um de rotação diária, com o nível pedido."""
    configure_logging("DEBUG", config_file)
    assert sum(isinstance(h, RichHandler) for h in root_logger.handlers) == 1
    assert sum(isinstance(h, TimedRotatingFileHandler) for h in root_logger.handlers) == 1
    assert root_logger.level == logging.DEBUG


def test_configure_logging_is_idempotent(config_file, root_logger):
    """Chamadas repetidas substituem os handlers, sem duplicar."""
    configure_logging("INFO", config_file)
    configure_logging("INFO", config_file)
    assert len(root_logger.handlers) == 2


def test_file_log_uses_tab_separated_format(config_file, root_logger):
    """O arquivo registra ``data <tab> nível <tab> logger <tab> mensagem``."""
    configure_logging("INFO", config_file)
    logging.getLogger("teste.modulo").info("mensagem de teste")
    _flush(root_logger)
    fields = [field.strip() for field in _read_log(config_file).strip().split("\t")]
    assert fields[1:] == ["INFO", "teste.modulo", "mensagem de teste"]


def test_level_filters_lower_severity(config_file, root_logger):
    """Mensagens abaixo do nível configurado não chegam ao arquivo."""
    configure_logging("WARNING", config_file)
    logging.getLogger("teste").info("ignorada")
    logging.getLogger("teste").warning("registrada")
    _flush(root_logger)
    content = _read_log(config_file)
    assert "registrada" in content
    assert "ignorada" not in content


def test_warnings_are_captured_by_file_log(config_file, root_logger):
    """``warnings.warn`` passa pelos mesmos handlers do logging."""
    configure_logging("INFO", config_file)
    warnings.warn("aviso de teste", UserWarning, stacklevel=1)
    _flush(root_logger)
    assert "aviso de teste" in _read_log(config_file)


def test_rename_rotated_uses_date_suffix():
    """O arquivo rotacionado vira ``log_YYYY-MM-DD.log``."""
    assert _rename_rotated("logs/log.log.2026-09-27").endswith("log_2026-09-27.log")


def test_project_logging_yaml_is_dictconfig_compatible():
    """O YAML do projeto mantém ``disable_existing_loggers: false`` e os handlers no root."""
    config = yaml.safe_load((ROOT / "configs" / "logging.yaml").read_text(encoding="utf-8"))
    assert config["disable_existing_loggers"] is False
    assert config["root"]["handlers"] == ["console", "file"]
