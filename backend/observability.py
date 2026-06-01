import logging
import sys
from pathlib import Path

PREVIEW_CHARS = 500


def configure_logging(level: str = "INFO", log_file: Path | None = None) -> None:
    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )
    root = logging.getLogger()
    root.setLevel(level)

    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setFormatter(fmt)
    root.addHandler(stderr_handler)

    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(fmt)
        root.addHandler(file_handler)


def agent_logger(agent_name: str) -> logging.Logger:
    return logging.getLogger(agent_name)
