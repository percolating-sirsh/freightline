"""HTTP authentication, origin isolation and uniform error transport."""
from dataclasses import dataclass
from time import monotonic
from collections.abc import Awaitable, Callable
from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from fastapi.responses import JSONResponse
from freightline.identity.interface import Identity
from freightline.telemetry.interface import Telemetry
from freightline.utilities.interface import DomainError, ErrorBody, Principal

COOKIE = "freightline_session"


@dataclass(frozen=True)
class Boundary:
    identity: Identity
    telemetry: Telemetry

    def actor(self, request: Request) -> Principal:
        return self.identity.authenticate(request.cookies.get(COOKIE, ""))

    def error(self, request: Request, code: str, message: str, status: int) -> JSONResponse:
        body = ErrorBody(code=code, message=message, request_id=request.state.request_id)
        return JSONResponse(body.model_dump(), status_code=status)

    def origin_allowed(self, request: Request) -> bool:
        if request.method in {"GET", "HEAD", "OPTIONS"}:
            return True
        origin = request.headers.get("origin")
        expected = f"{request.url.scheme}://{request.url.netloc}"
        return (origin is None or origin == expected) and request.headers.get("sec-fetch-site") != "cross-site"

    async def middleware(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        started = monotonic()
        request.state.request_id = self.telemetry.request_id(request.headers.get("x-request-id"))
        if not self.origin_allowed(request):
            response = self.error(request, "FORBIDDEN", "Cross-origin writes are not allowed.", 403)
        else:
            try:
                response = await call_next(request)
            except Exception:
                response = self.error(request, "INTERNAL_ERROR", "The request could not be completed.", 500)
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        self.telemetry.record(request.state.request_id, request.method, request.url.path,
                              response.status_code, (monotonic() - started) * 1000)
        return response


def install(app: FastAPI, boundary: Boundary) -> None:
    app.middleware("http")(boundary.middleware)

    @app.exception_handler(DomainError)
    async def domain_error(request: Request, error: DomainError) -> JSONResponse:
        return boundary.error(request, error.code, error.message, error.status)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
        fields = ", ".join(".".join(str(part) for part in item["loc"]) for item in error.errors())
        return boundary.error(request, "VALIDATION_ERROR", f"Invalid request fields: {fields}", 422)

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, error: HTTPException) -> JSONResponse:
        code = "NOT_FOUND" if error.status_code == 404 else "HTTP_ERROR"
        return boundary.error(request, code, str(error.detail), error.status_code)
