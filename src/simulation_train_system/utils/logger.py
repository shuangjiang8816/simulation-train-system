import structlog
from structlog import contextvars, processors


try:
    from orjson import dumps
except ImportError:
    from json import dumps


structlog.configure(
    [
        contextvars.merge_contextvars,
        processors.add_log_level,
        processors.TimeStamper("iso"),
        processors.JSONRenderer(dumps)
    ]
)
