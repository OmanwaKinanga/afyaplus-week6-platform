"""One JSON log line per event, written to logs/api.log, so a request can be traced later."""
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path(os.getenv("LOG_DIR", Path(__file__).resolve().parent.parent / "logs"))
LOG_DIR.mkdir(parents=True, exist_ok=True)

_logger = logging.getLogger("afyaplus.api")
if not _logger.handlers:
    _logger.setLevel(logging.INFO)
    _logger.addHandler(logging.FileHandler(LOG_DIR / "api.log"))
    _logger.addHandler(logging.StreamHandler())


def log_event(**fields):
    fields = {"time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "service": "api", **fields}
    _logger.info(json.dumps(fields))
