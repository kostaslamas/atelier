"""Logging with a redaction filter in front of every handler.

A secret that never reaches a log is a secret that cannot be read out of one
later.  This is defence in depth, not the primary control: the primary control
is that values are held for the duration of one request and written down
nowhere.
"""

import logging
import logging.config
from typing import Any

from app.errors import sanitize_error


class RedactionFilter(logging.Filter):
    """Scrub credential shapes from the message and from every argument.

    Runs on the formatted result too, because "%s" with a secret in args is the
    common way a value slips into a log line.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = sanitize_error(record.msg, limit=4000)
        if record.args:
            record.args = self._scrub_args(record.args)
        return True

    @staticmethod
    def _scrub_args(args: Any) -> Any:
        def clean(value: Any) -> Any:
            return sanitize_error(value, limit=4000) if isinstance(value, str) else value

        if isinstance(args, dict):
            return {k: clean(v) for k, v in args.items()}
        return tuple(clean(v) for v in args)


def configure_logging(debug: bool = False) -> None:
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "filters": {"redact": {"()": RedactionFilter}},
            "formatters": {
                "default": {"format": "%(asctime)s %(levelname)-8s %(name)s  %(message)s"}
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                    "filters": ["redact"],
                    # stderr, always: an MCP server writes protocol to stdout.
                    "stream": "ext://sys.stderr",
                }
            },
            "root": {"handlers": ["console"], "level": "DEBUG" if debug else "INFO"},
        }
    )
