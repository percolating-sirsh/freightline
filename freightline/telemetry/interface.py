"""TEL-1: Request IDs are validated/generated and structured logs exclude credentials.
Build: build() -> Telemetry.
"""
from typing import Protocol

class Telemetry(Protocol):
    def request_id(self, supplied: str | None) -> str: ...
    def record(self, request_id: str, method: str, path: str, status: int, elapsed_ms: float) -> None: ...
