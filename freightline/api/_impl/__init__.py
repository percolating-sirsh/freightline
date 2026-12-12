"""Compose FastAPI transport from public domain, aspect and console protocols."""
from fastapi import FastAPI
from freightline.shipments.interface import Shipments
from freightline.incidents.interface import Incidents
from freightline.approvals.interface import Approvals
from freightline.identity.interface import Identity
from freightline.telemetry.interface import Telemetry
from freightline.console.interface import Console
from .boundary import Boundary, install as install_boundary
from .reads import install as install_reads
from .writes import install as install_writes


def build(shipments: Shipments, incidents: Incidents, approvals: Approvals,
          identity: Identity, telemetry: Telemetry, console: Console) -> FastAPI:
    app = FastAPI(title="Freightline Operations API", version="0.1.0",
                  description="Tenant-scoped freight exceptions, approvals and audit.")
    boundary = Boundary(identity, telemetry)
    install_boundary(app, boundary)
    install_reads(app, boundary, shipments, incidents, approvals, console)
    install_writes(app, boundary, incidents, approvals)
    return app
