"""Tenant-scoped shipment queries delegated through the repository boundary."""
from freightline.repository.interface import Repository
from freightline.utilities.interface import AuditEvent, Principal, Shipment, ShipmentDetail


class ShipmentService:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def manifest(self, actor: Principal, query: str = "", status: str = "") -> list[Shipment]:
        return self.repository.shipments(actor, query, status)

    def detail(self, actor: Principal, shipment_id: str) -> ShipmentDetail:
        return self.repository.detail(actor, shipment_id)

    def audit(self, actor: Principal) -> list[AuditEvent]:
        return self.repository.audit(actor)

    def health(self) -> bool:
        return self.repository.health()


def build(repository: Repository) -> ShipmentService:
    return ShipmentService(repository)
