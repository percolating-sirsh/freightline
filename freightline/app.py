"""Explicit application composition; importing this module performs no I/O."""
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from freightline.api._impl import build as build_api
from freightline.approvals._impl import build as build_approvals
from freightline.console._impl import build as build_console
from freightline.identity._impl import build as build_identity
from freightline.incidents._impl import build as build_incidents
from freightline.repository._impl import build as build_repository
from freightline.shipments._impl import build as build_shipments
from freightline.telemetry._impl import build as build_telemetry
from freightline.utilities._impl import build as build_utilities


def create_app(database_url: str | None = None, session_secret: str | None = None) -> FastAPI:
    """Compose a local demo; callers can provide an isolated database and secret."""
    database_url = database_url or os.environ.get(
        "DATABASE_URL", "postgresql://freightline:freightline_local_dev@127.0.0.1:5456/freightline")
    session_secret = session_secret or os.environ.get(
        "SESSION_SECRET", "freightline-local-demo-change-before-deployment")
    utilities = build_utilities()
    repository = build_repository(database_url, utilities)
    app = build_api(build_shipments(repository), build_incidents(repository),
                    build_approvals(repository), build_identity(session_secret, utilities),
                    build_telemetry(), build_console())

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        try:
            repository.initialize()
            yield
        finally:
            repository.close()

    app.router.lifespan_context = lifespan
    return app
