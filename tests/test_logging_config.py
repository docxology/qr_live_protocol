"""Tests for CLI logging configuration."""

import json
import logging
import logging.handlers

import pytest
from click.testing import CliRunner

from src.cli import cli
from src.config import LoggingSettings
from src.logging_config import configure_logging, resolve_log_level


@pytest.fixture
def restore_root_logger():
    root = logging.getLogger()
    original_level = root.level
    original_handlers = list(root.handlers)
    try:
        yield root
    finally:
        for handler in list(root.handlers):
            if handler not in original_handlers:
                root.removeHandler(handler)
                handler.close()
        root.setLevel(original_level)


def test_resolve_log_level_rejects_unknown_name():
    with pytest.raises(ValueError, match="Unknown logging level"):
        resolve_log_level("LOUD")


def test_configure_logging_emits_debug_to_stderr(restore_root_logger, capsys):
    configure_logging(LoggingSettings(level="DEBUG"))
    logging.getLogger("qrlp.test").debug("debug-message")
    captured = capsys.readouterr()
    assert "debug-message" in captured.err
    assert restore_root_logger.level == logging.DEBUG


def test_configure_logging_rotating_file(restore_root_logger, tmp_path):
    log_file = tmp_path / "logs" / "qrlp.log"
    configure_logging(
        LoggingSettings(
            level="INFO",
            log_file=str(log_file),
            max_file_size=1024,
            backup_count=3,
        )
    )
    logging.getLogger("qrlp.test").info("file-message")
    for handler in restore_root_logger.handlers:
        handler.flush()

    assert log_file.exists()
    assert "file-message" in log_file.read_text(encoding="utf-8")
    rotating = [
        handler for handler in restore_root_logger.handlers
        if isinstance(handler, logging.handlers.RotatingFileHandler)
    ]
    assert len(rotating) == 1
    assert rotating[0].maxBytes == 1024
    assert rotating[0].backupCount == 3


def test_configure_logging_replaces_previous_handler(restore_root_logger):
    configure_logging(LoggingSettings(level="INFO"))
    configure_logging(LoggingSettings(level="WARNING"))
    marked = [
        handler for handler in restore_root_logger.handlers
        if getattr(handler, "_qrlp_logging_handler", False)
    ]
    assert len(marked) == 1
    assert restore_root_logger.level == logging.WARNING


def test_cli_debug_lowers_logger_level(restore_root_logger, tmp_path):
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps({"time_settings": {"time_servers": []}}), encoding="utf-8")

    result = CliRunner().invoke(cli, ["--debug", "--config", str(config_path), "config-validate", str(config_path)])

    assert result.exit_code == 0, result.output
    assert restore_root_logger.level == logging.DEBUG


def test_cli_applies_log_level_from_environment(restore_root_logger, monkeypatch, tmp_path):
    monkeypatch.setenv("QRLP_LOG_LEVEL", "ERROR")
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps({"time_settings": {"time_servers": []}}), encoding="utf-8")

    result = CliRunner().invoke(cli, ["config-validate", str(config_path)])

    assert result.exit_code == 0, result.output
    assert restore_root_logger.level == logging.ERROR
