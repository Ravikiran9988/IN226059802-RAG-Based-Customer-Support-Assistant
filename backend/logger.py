from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from .config import LOG_DIR

LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

handler = RotatingFileHandler(LOG_FILE, maxBytes=5_242_880, backupCount=3, encoding="utf-8")
handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

logging.basicConfig(level=logging.INFO, handlers=[handler, console_handler])


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
