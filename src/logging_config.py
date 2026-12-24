"""Application logging setup for the QRLP CLI.

The library modules use Python's standard ``logging`` logger hierarchy and do
not configure handlers themselves. Calling :func:`configure_logging` applies
the configured level and rotates application logs to a file when
``logging_settings.log_file`` is set.
"""

from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path

from .config import LoggingSettings

_HANDLER_MARKER = "_qrlp_logging_handler"


def resolve_log_level(level: str) -> int:
    """Return the logging level for a configured level name."""
    resolved = getattr(logging, str(level).upper(), None)
    if type(resolved) is not int:
        raise ValueError(f"Unknown logging level: {level}")
    return resolved


def configure_logging(settings: LoggingSettings) -> None:
    """Apply ``settings`` to the process root logger.

    Repeated calls replace the handler installed by a previous call so
    embedded runners and test harnesses do not accumulate handlers.
    """
    level = resolve_log_level(settings.level)
    root = logging.getLogger()
    root.setLevel(level)

    for existing in list(root.handlers):
        if getattr(existing, _HANDLER_MARKER, False):
            root.removeHandler(existing)
            existing.close()

    handler: logging.Handler
    if settings.log_file:
        log_path = Path(settings.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.handlers.RotatingFileHandler(
            log_path,
            maxBytes=settings.max_file_size,
            backupCount=settings.backup_count,
            encoding="utf-8",
        )
    else:
        handler = logging.StreamHandler()

    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(settings.format))
    setattr(handler, _HANDLER_MARKER, True)
    root.addHandler(handler)
