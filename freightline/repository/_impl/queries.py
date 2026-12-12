"""Read views always constrain tenant identity in SQL."""
from psycopg import Connection, sql
from freightline.utilities.interface import Approval, AuditEvent, Incident, Principal, Shipment, ShipmentDetail
from .store import Store, T


class Queries:
    def __init__(self, store: Store) -> None:
        self.store = store

    def records(self, connection: Connection, actor: Principal, table: str,
                model: type[T], shipment_id: str | None = None) -> list[T]:
        query = sql.SQL("SELECT record FROM {} WHERE tenant_id=%s").format(sql.Identifier(table))
        parameters: list[str] = [actor.tenant_id]
        if shipment_id is not None:
            query += sql.SQL(" AND shipment_id=%s")
            parameters.append(shipment_id)
        query += sql.SQL(" ORDER BY record->>\'created_at\' DESC, id")
        return [model.model_validate(row[0]) for row in connection.execute(query, parameters).fetchall()]

    def shipments(self, actor: Principal, query: str = "", status: str = "") -> list[Shipment]:
        with self.store.pool.connection() as connection:
            rows = self.records(connection, actor, "freight_shipments", Shipment)
        needle = query.casefold()
        return [row for row in rows if (not status or row.status == status)
            and needle in " ".join((row.reference, row.origin, row.destination, row.carrier, row.cargo)).casefold()]

    def detail(self, actor: Principal, shipment_id: str) -> ShipmentDetail:
        with self.store.pool.connection() as connection:
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            shipment = self.store.get(connection, actor.tenant_id, "freight_shipments", shipment_id, Shipment)
            return ShipmentDetail(shipment=shipment,
                incidents=self.records(connection, actor, "freight_incidents", Incident, shipment_id),
                approvals=self.records(connection, actor, "freight_approvals", Approval, shipment_id),
                timeline=self.records(connection, actor, "freight_audit", AuditEvent, shipment_id))

    def incidents(self, actor: Principal) -> list[Incident]:
        with self.store.pool.connection() as connection:
            return self.records(connection, actor, "freight_incidents", Incident)

    def approvals(self, actor: Principal) -> list[Approval]:
        with self.store.pool.connection() as connection:
            return self.records(connection, actor, "freight_approvals", Approval)

    def audit(self, actor: Principal) -> list[AuditEvent]:
        with self.store.pool.connection() as connection:
            events = self.records(connection, actor, "freight_audit", AuditEvent)
        return sorted(events, key=lambda event: event.occurred_at, reverse=True)
