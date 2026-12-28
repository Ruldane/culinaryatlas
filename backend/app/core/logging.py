"""Structured logs: one JSON object per line, on standard error."""

import json
import logging
from datetime import UTC, datetime

from app.core.request_id import request_id_var


class JsonFormatter(logging.Formatter):
    """Format a record as JSON, with the request ID when there is one."""

    def format(self, record: logging.LogRecord) -> str:
        """Return the record as a single line."""
        data = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if request_id := request_id_var.get():
            data["request_id"] = request_id
        if record.exc_info:
            data["exception"] = self.formatException(record.exc_info)
        return json.dumps(data, ensure_ascii=False)


def configure_logging(level: str) -> None:
    """Send the logs of the application and of its libraries through the JSON formatter."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=level, handlers=[handler], force=True)
    # uvicorn installs its own plain-text handlers before it loads the application.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        server_logger = logging.getLogger(name)
        server_logger.handlers.clear()
        server_logger.propagate = True
