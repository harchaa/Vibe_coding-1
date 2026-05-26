import json
import logging
import time
from contextvars import ContextVar

# Holds the request_id for the current async context.
# Set by the HTTP middleware in main.py; read by the JSON formatter.
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# Built-in LogRecord fields we do NOT want to re-emit as extra JSON keys.
_SKIP_FIELDS = frozenset({
    "name", "msg", "args", "created", "filename", "funcName",
    "levelname", "levelno", "lineno", "module", "msecs", "message",
    "pathname", "process", "processName", "relativeCreated",
    "stack_info", "thread", "threadName", "exc_info", "exc_text",
    "taskName",
})


class _JsonFormatter(logging.Formatter):
    """Emit each log record as a single-line JSON object.

    Every record includes: ts, level, logger, request_id, msg.
    Any keys passed via ``extra={}`` are merged in as top-level fields,
    making logs grep-able by field (e.g. ``jq 'select(.event=="no_matches")``).
    """

    def format(self, record: logging.LogRecord) -> str:
        record.message = record.getMessage()
        payload: dict = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(record.created)),
            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_var.get("-"),
            "msg": record.message,
        }
        # Merge extra fields supplied by the caller
        for key, val in record.__dict__.items():
            if key not in _SKIP_FIELDS and not key.startswith("_"):
                payload.setdefault(key, val)
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure structured JSON logging. Call once at application startup."""
    handler = logging.StreamHandler()
    handler.setFormatter(_JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    # Silence noisy third-party loggers at WARNING and above only
    for noisy in ("uvicorn.access", "sqlalchemy.engine"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Return a standard Logger. Use module __name__ as the name."""
    return logging.getLogger(name)
