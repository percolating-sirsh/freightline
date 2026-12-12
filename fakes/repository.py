"""Deterministic tenant fixture implementing the repository contract for domain tests."""
from freightline.utilities.interface import (Approval, ApprovalCreate, ApprovalDecision,
    AuditEvent, DomainError, Incident, IncidentChange, IncidentCreate, Principal,
    Shipment, ShipmentDetail)


class FakeRepository:
    def __init__(self) -> None:
        self.actor = Principal(id="operator", name="Operator", role="operator", tenant_id="north")
        self.rows = [Shipment(id="s1", reference="FL-2048", origin="Rotterdam", destination="Basel",
                             carrier="DB Cargo", cargo="Medicines", status="held", eta="2026-12-13T18:00:00Z",
                             progress=50, temperature_c=9.1, value_minor=120000, version=1)]
        self.cases: list[Incident] = []
        self.requests: list[Approval] = []
        self.events: list[AuditEvent] = []

    def initialize(self) -> None:
        pass

    def close(self) -> None:
        pass

    def health(self) -> bool:
        return True

    def shipments(self, actor: Principal, query: str = "", status: str = "") -> list[Shipment]:
        if actor.tenant_id != "north":
            return []
        return [row for row in self.rows if query.lower() in row.reference.lower() and (not status or row.status == status)]

    def detail(self, actor: Principal, shipment_id: str) -> ShipmentDetail:
        rows = [row for row in self.shipments(actor) if row.id == shipment_id]
        if not rows:
            raise DomainError("NOT_FOUND", "Shipment not found", 404)
        return ShipmentDetail(shipment=rows[0], incidents=self.incidents(actor),
                              approvals=self.approvals(actor), timeline=self.audit(actor))

    def incidents(self, actor: Principal) -> list[Incident]:
        return list(self.cases) if actor.tenant_id == "north" else []

    def create_incident(self, actor: Principal, data: IncidentCreate, request_id: str) -> Incident:
        self.detail(actor, data.shipment_id)
        row = Incident(**data.model_dump(), id="i1", state="open", created_at="2026-12-12T12:00:00Z", version=1)
        self.cases.append(row)
        return row

    def change_incident(self, actor: Principal, incident_id: str, data: IncidentChange, request_id: str) -> Incident:
        row = next((r for r in self.incidents(actor) if r.id == incident_id), None)
        if row is None:
            raise DomainError("NOT_FOUND", "Incident not found", 404)
        if row.version != data.version or (row.state == "resolved" and data.state != "resolved"):
            raise DomainError("CONFLICT", "Version or transition conflict", 409)
        changed = row.model_copy(update={"owner": data.owner, "state": data.state, "version": row.version + 1})
        self.cases[self.cases.index(row)] = changed
        return changed

    def approvals(self, actor: Principal) -> list[Approval]:
        return list(self.requests) if actor.tenant_id == "north" else []

    def create_approval(self, actor: Principal, data: ApprovalCreate, request_id: str) -> Approval:
        self.detail(actor, data.shipment_id)
        row = Approval(**data.model_dump(), id="a1", submitted_by=actor.id, state="pending",
                       created_at="2026-12-12T12:00:00Z", version=1)
        self.requests.append(row)
        return row

    def decide_approval(self, actor: Principal, approval_id: str, data: ApprovalDecision, request_id: str) -> Approval:
        row = next((r for r in self.approvals(actor) if r.id == approval_id), None)
        if row is None:
            raise DomainError("NOT_FOUND", "Approval not found", 404)
        if actor.role != "manager" or actor.id == row.submitted_by:
            raise DomainError("FORBIDDEN", "A different manager must decide", 403)
        if row.version != data.version or row.state != "pending":
            raise DomainError("CONFLICT", "Version conflict", 409)
        changed = row.model_copy(update={"state": data.decision, "decided_by": actor.id, "version": row.version + 1})
        self.requests[self.requests.index(row)] = changed
        return changed

    def audit(self, actor: Principal) -> list[AuditEvent]:
        return list(self.events) if actor.tenant_id == "north" else []
