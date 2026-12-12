"""Read-only transport routes delegate tenant scoping to domain protocols."""
from fastapi import FastAPI, Depends, Request, Response
from freightline.shipments.interface import Shipments
from freightline.incidents.interface import Incidents
from freightline.approvals.interface import Approvals
from freightline.console.interface import Console
from freightline.utilities.interface import (Principal, Session, Health, Manifest,
    ShipmentDetail, IncidentQueue, ApprovalQueue, AuditTrail, DomainError)
from .boundary import Boundary


def install(app: FastAPI, boundary: Boundary, shipments: Shipments,
            incidents: Incidents, approvals: Approvals, console: Console) -> None:
    @app.get("/api/session", response_model=Session)
    def session(actor: Principal = Depends(boundary.actor)) -> Session:
        return Session(user=actor)

    @app.get("/api/health", response_model=Health)
    def health(response: Response) -> Health:
        ready = shipments.health()
        response.status_code = 200 if ready else 503
        return Health(status="ready" if ready else "unavailable", database=ready)

    @app.get("/api/shipments", response_model=Manifest)
    def manifest(q: str = "", status: str = "", actor: Principal = Depends(boundary.actor)) -> Manifest:
        return Manifest(shipments=shipments.manifest(actor, q, status))

    @app.get("/api/shipments/{shipment_id}", response_model=ShipmentDetail)
    def detail(shipment_id: str, actor: Principal = Depends(boundary.actor)) -> ShipmentDetail:
        return shipments.detail(actor, shipment_id)

    install_queues(app, boundary, shipments, incidents, approvals)
    install_assets(app, console)


def install_queues(app: FastAPI, boundary: Boundary, shipments: Shipments,
                   incidents: Incidents, approvals: Approvals) -> None:
    @app.get("/api/incidents", response_model=IncidentQueue)
    def incident_queue(actor: Principal = Depends(boundary.actor)) -> IncidentQueue:
        return IncidentQueue(incidents=incidents.queue(actor))

    @app.get("/api/approvals", response_model=ApprovalQueue)
    def approval_queue(actor: Principal = Depends(boundary.actor)) -> ApprovalQueue:
        return ApprovalQueue(approvals=approvals.queue(actor))

    @app.get("/api/audit", response_model=AuditTrail)
    def audit(actor: Principal = Depends(boundary.actor)) -> AuditTrail:
        return AuditTrail(events=shipments.audit(actor))


def install_assets(app: FastAPI, console: Console) -> None:
    @app.get("/", response_class=Response, include_in_schema=False)
    @app.get("/static/{asset_path:path}", response_class=Response, include_in_schema=False)
    def static_asset(request: Request, asset_path: str = "") -> Response:
        asset = console.asset(request.url.path)
        if asset is None:
            raise DomainError("NOT_FOUND", "Asset not found.", 404)
        content, mime = asset
        return Response(content=content, headers={"Content-Type": mime})
