from __future__ import annotations
import logging
from contextvars import ContextVar

request_id_ctx: ContextVar[str]=ContextVar("request_id", default="-")
LOG_FORMAT="%(asctime)s %(levelname)s [%(request_id)s %(name)s: %(message)s]"

class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord)->bool:
        record.request_id=request_id_ctx.get()
        return True

def setup_logging(level: str)->None:
    handler=logging.StreamHandler()
    handler.addFilter(RequestIdFilter())
    handler.setFormatter(logging.Formatter(LOG_FORMAT))

    root=logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)

    # Third party HTTP libraries log every call at INFO; keep our logs readable
    for noisy in ("httpx", "httpcore"):
        logging.getLogger(noisy).setLevel(logging.WARNING)