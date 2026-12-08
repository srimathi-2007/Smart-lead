"""Structured application logging configuration."""

from __future__ import annotations

import logging
import sys


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure root logger for SmartLead AI backend."""
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger("smartlead")
    if not root_logger.handlers:
        root_logger.addHandler(handler)
    root_logger.setLevel(level)
    return root_logger


logger = setup_logging()
