"""Bounded structured request telemetry without credentials or payloads."""
import json
import logging
import math
import re
from uuid import uuid4
from freightline.telemetry.interface import Telemetry


class RequestLog:
    def __init__(self) -> None:
        self.logger = logging.getLogger("freightline.requests")

    def request_id(self, supplied: str | None) -> str:
        if supplied and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", supplied):
            return supplied
        return uuid4().hex

    def record(self, request_id: str, method: str, path: str, status: int, elapsed_ms: float) -> None:
        safe_path = path.split("?", 1)[0].split("#", 1)[0][:200]
        safe_path = "".join(char for char in safe_path if char.isprintable())
        elapsed = round(max(0, elapsed_ms), 2) if math.isfinite(elapsed_ms) else 0
        event = {"request_id": self.request_id(request_id), "method": method[:12],
                 "path": safe_path, "status": status, "elapsed_ms": elapsed}
        self.logger.info(json.dumps(event, separators=(",", ":")))


def build() -> Telemetry:
    return RequestLog()
