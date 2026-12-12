"""PostgreSQL repository composed from independent read and transaction helpers."""
from freightline.repository.interface import Repository
from freightline.utilities.interface import (Approval, ApprovalCreate, ApprovalDecision,
    AuditEvent, Incident, IncidentChange, IncidentCreate, Principal, Shipment, ShipmentDetail, Utilities)
from .store import Store
from .queries import Queries
from .mutations import Mutations
from .seed import seed


class PostgresRepository:
    def __init__(self, database_url: str, utilities: Utilities) -> None:
        self.store = Store(database_url, utilities)
        self.queries = Queries(self.store)
        self.mutations = Mutations(self.store)

    def initialize(self) -> None:
        self.store.pool.open(wait=True, timeout=10)
        self.store.schema()
        seed(self.store)

    def close(self) -> None:
        self.store.pool.close()

    def health(self) -> bool:
        with self.store.pool.connection() as connection:
            return connection.execute("SELECT 1").fetchone() == (1,)

    def shipments(self, actor: Principal, query: str = "", status: str = "") -> list[Shipment]:
        return self.queries.shipments(actor, query, status)

    def detail(self, actor: Principal, shipment_id: str) -> ShipmentDetail:
        return self.queries.detail(actor, shipment_id)

    def incidents(self, actor: Principal) -> list[Incident]:
        return self.queries.incidents(actor)

    def create_incident(self, actor: Principal, data: IncidentCreate, request_id: str) -> Incident:
        return self.mutations.create_incident(actor, data, request_id)

    def change_incident(self, actor: Principal, incident_id: str, data: IncidentChange, request_id: str) -> Incident:
        return self.mutations.change_incident(actor, incident_id, data, request_id)

    def approvals(self, actor: Principal) -> list[Approval]:
        return self.queries.approvals(actor)

    def create_approval(self, actor: Principal, data: ApprovalCreate, request_id: str) -> Approval:
        return self.mutations.create_approval(actor, data, request_id)

    def decide_approval(self, actor: Principal, approval_id: str, data: ApprovalDecision, request_id: str) -> Approval:
        return self.mutations.decide_approval(actor, approval_id, data, request_id)

    def audit(self, actor: Principal) -> list[AuditEvent]:
        return self.queries.audit(actor)


def build(database_url: str, utilities: Utilities) -> Repository:
    return PostgresRepository(database_url, utilities)
