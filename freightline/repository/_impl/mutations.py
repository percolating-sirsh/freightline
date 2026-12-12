"""Versioned transitions and their audit event share one database transaction."""
from uuid import uuid4
from freightline.utilities.interface import (Approval, ApprovalCreate, ApprovalDecision,
    DomainError, Incident, IncidentChange, IncidentCreate, Principal, Shipment)
from .store import Store


class Mutations:
    def __init__(self, store: Store) -> None:
        self.store = store

    def writer(self, actor: Principal) -> None:
        if actor.role not in ("operator", "manager"):
            raise DomainError("FORBIDDEN", "An operator or manager is required.", 403)

    def create_incident(self, actor: Principal, data: IncidentCreate, request_id: str) -> Incident:
        self.writer(actor)
        row = Incident(**data.model_dump(), id=uuid4().hex, state="open",
                       created_at=self.store.utilities.utc_now(), version=1)
        with self.store.pool.connection() as connection:
            self.store.get(connection, actor.tenant_id, "freight_shipments", data.shipment_id, Shipment)
            self.store.insert(connection, actor.tenant_id, "freight_incidents", row, data.shipment_id)
            self.store.audit(connection, actor, data.shipment_id, "incident.created", row.title, request_id)
        return row

    def change_incident(self, actor: Principal, incident_id: str, data: IncidentChange,
                        request_id: str) -> Incident:
        self.writer(actor)
        with self.store.pool.connection() as connection:
            row = self.store.get(connection, actor.tenant_id, "freight_incidents", incident_id, Incident, True)
            if row.version != data.version or (row.state == "resolved" and data.state != "resolved"):
                raise DomainError("CONFLICT", "Version conflict — reload this record", 409)
            changed = row.model_copy(update={"owner": data.owner, "state": data.state, "version": row.version + 1})
            self.store.update(connection, actor.tenant_id, "freight_incidents", incident_id, changed)
            self.store.audit(connection, actor, row.shipment_id, "incident.changed",
                             f"{row.title}: {changed.state}; owner {changed.owner}", request_id)
        return changed

    def create_approval(self, actor: Principal, data: ApprovalCreate, request_id: str) -> Approval:
        self.writer(actor)
        row = Approval(**data.model_dump(), id=uuid4().hex, submitted_by=actor.id,
                       state="pending", created_at=self.store.utilities.utc_now(), version=1)
        with self.store.pool.connection() as connection:
            self.store.get(connection, actor.tenant_id, "freight_shipments", data.shipment_id, Shipment)
            self.store.insert(connection, actor.tenant_id, "freight_approvals", row, data.shipment_id)
            self.store.audit(connection, actor, data.shipment_id, "approval.requested",
                             f"{row.kind}: {self.store.utilities.money(row.amount_minor)}; {row.reason}", request_id)
        return row

    def decide_approval(self, actor: Principal, approval_id: str, data: ApprovalDecision,
                        request_id: str) -> Approval:
        with self.store.pool.connection() as connection:
            row = self.store.get(connection, actor.tenant_id, "freight_approvals", approval_id, Approval, True)
            if actor.role != "manager" or actor.id == row.submitted_by:
                raise DomainError("FORBIDDEN", "A different manager must decide", 403)
            if row.version != data.version or row.state != "pending":
                raise DomainError("CONFLICT", "Version conflict — reload this record", 409)
            changed = row.model_copy(update={"state": data.decision, "decided_by": actor.id,
                                            "version": row.version + 1})
            self.store.update(connection, actor.tenant_id, "freight_approvals", approval_id, changed)
            self.store.audit(connection, actor, row.shipment_id, "approval." + data.decision,
                             f"{row.kind}: {self.store.utilities.money(row.amount_minor)}", request_id)
        return changed
