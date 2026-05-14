from __future__ import annotations

import logging
import os
from functools import lru_cache


@lru_cache(maxsize=1)
def get_logger(name: str | None = None) -> logging.Logger:
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(level=level)
    return logging.getLogger(name if name else "tecmer")
