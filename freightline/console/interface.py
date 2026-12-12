"""CON2-1: Serve accessible freight-terminal static assets, rejecting path traversal.
Build: build() -> Console. asset('/') serves index.html; /static/... serves named assets.
HTTP payloads and seeded login accounts are defined in .p8/contracts/api.md.
No database or FastAPI imports. UTF-8 HTML/CSS/JS have explicit MIME type.
"""
from typing import Protocol

class Console(Protocol):
    def asset(self, path: str) -> tuple[bytes, str] | None: ...
