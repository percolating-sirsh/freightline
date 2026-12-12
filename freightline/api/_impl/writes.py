"""Validated mutations preserve domain ownership of roles and versions."""
from fastapi import FastAPI, Depends, Request, Response
from freightline.incidents.interface import Incidents
from freightline.approvals.interface import Approvals
from freightline.utilities.interface import (Principal, Login, Session, Message,
    Incident, IncidentCreate, IncidentChange, Approval, ApprovalCreate, ApprovalDecision)
from .boundary import Boundary, COOKIE


def install(app: FastAPI, boundary: Boundary, incidents: Incidents, approvals: Approvals) -> None:
    @app.post("/api/session", response_model=Session)
    def login(data: Login, request: Request, response: Response) -> Session:
        actor, token = boundary.identity.login(data.username, data.password)
        response.set_cookie(COOKIE, token, max_age=28800, httponly=True,
                            secure=request.url.scheme == "https", samesite="strict", path="/")
        return Session(user=actor)

    @app.delete("/api/session", response_model=Message)
    def logout(response: Response, actor: Principal = Depends(boundary.actor)) -> Message:
        response.delete_cookie(COOKIE, path="/", httponly=True, samesite="strict")
        return Message(message="Signed out.")

    install_incidents(app, boundary, incidents)
    install_approvals(app, boundary, approvals)


def install_incidents(app: FastAPI, boundary: Boundary, incidents: Incidents) -> None:
    @app.post("/api/incidents", response_model=Incident, status_code=201)
    def create(data: IncidentCreate, request: Request, actor: Principal = Depends(boundary.actor)) -> Incident:
        return incidents.create(actor, data, request.state.request_id)

    @app.patch("/api/incidents/{incident_id}", response_model=Incident)
    def change(incident_id: str, data: IncidentChange, request: Request,
               actor: Principal = Depends(boundary.actor)) -> Incident:
        return incidents.change(actor, incident_id, data, request.state.request_id)


def install_approvals(app: FastAPI, boundary: Boundary, approvals: Approvals) -> None:
    @app.post("/api/approvals", response_model=Approval, status_code=201)
    def create(data: ApprovalCreate, request: Request, actor: Principal = Depends(boundary.actor)) -> Approval:
        return approvals.create(actor, data, request.state.request_id)

    @app.post("/api/approvals/{approval_id}/decision", response_model=Approval)
    def decide(approval_id: str, data: ApprovalDecision, request: Request,
               actor: Principal = Depends(boundary.actor)) -> Approval:
        return approvals.decide(actor, approval_id, data, request.state.request_id)
