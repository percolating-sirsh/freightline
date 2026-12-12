"""API-1: Typed HTTP boundary maps domain errors, verified cookie sessions and request IDs.
API-2: Mutations reject cross-origin requests; cookies HttpOnly/SameSite strict; production TLS required.
Build: build(shipments: Shipments, incidents: Incidents, approvals: Approvals,
identity: Identity, telemetry: Telemetry, console: Console) -> FastAPI.
API-3: Readiness returns HTTP 503 with database=false when its database probe fails.
All routes are documented in .p8/contracts/api.md. Error responses are ErrorBody.
"""
from typing import Protocol

class Api(Protocol):
    """The build function returns a FastAPI ASGI application."""
