"""Static console assets served without escaping the packaged directory."""
from pathlib import Path
from freightline.console.interface import Console


class StaticConsole:
    def asset(self, path: str) -> tuple[bytes, str] | None:
        root = Path(__file__).parent / "static"
        name = "index.html" if path == "/" else path.removeprefix("/static/")
        if path != "/" and not path.startswith("/static/"):
            return None
        target = (root / name).resolve()
        if not target.is_relative_to(root.resolve()) or not target.is_file():
            return None
        types = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8"}
        mime = types.get(target.suffix)
        return (target.read_bytes(), mime) if mime else None


def build() -> Console:
    return StaticConsole()
