"""Stable demonstration records inserted once without overwriting operational work."""
from datetime import datetime, timedelta, timezone
from psycopg import Connection
from freightline.utilities.interface import Approval, AuditEvent, Incident, Shipment
from .store import Store


def seed(store: Store) -> None:
    routes = (("Rotterdam", "Basel", "DB Cargo", "Cold-chain medicines"),
              ("Hamburg", "Lyon", "DSV", "Precision components"),
              ("Antwerp", "Milan", "Hupac", "Industrial textiles"),
              ("Calais", "Warsaw", "DHL Freight", "Semiconductor tooling"),
              ("London", "Berlin", "Kuehne + Nagel", "Laboratory instruments"))
    states = ("held", "at_risk", "on_time", "on_time", "delivered")
    now = datetime.now(timezone.utc)
    with store.pool.connection() as connection:
        connection.execute("SELECT pg_advisory_xact_lock(726814)")
        for index in range(20):
            tenant = "north" if index < 18 else "south"
            origin, destination, carrier, cargo = routes[index % len(routes)]
            shipment = Shipment(id=f"s{index + 1:03}", reference=f"FL-{2048 + index}",
                origin=origin, destination=destination, carrier=carrier, cargo=cargo,
                status=states[index % 5], eta=(now + timedelta(hours=4 + index)).isoformat(),
                progress=min(100, 30 + index * 4), temperature_c=9.1 if index % 5 == 0 else 4.2,
                value_minor=12000000 + index * 42500, version=1)
            store.insert(connection, tenant, "freight_shipments", shipment, seed=True)
            event = AuditEvent(id=f"seed-event-{index}", shipment_id=shipment.id, actor="Network intake",
                action="shipment.received", detail=f"Manifest received: {origin} → {destination}",
                occurred_at=(now - timedelta(hours=12)).isoformat(), request_id=f"seed-{index}")
            store.insert(connection, tenant, "freight_audit", event, shipment.id, True)
            if index % 5 < 2:
                seed_exception(store, connection, tenant, shipment, index, now.isoformat())


def seed_exception(store: Store, connection: Connection, tenant: str, shipment: Shipment,
                   index: int, timestamp: str) -> None:
    incident = Incident(id=f"i{index:03}", shipment_id=shipment.id,
        title="Temperature excursion" if index % 5 == 0 else "Customs documentation incomplete",
        severity="critical" if index % 5 == 0 else "high", state="open", owner="Unassigned",
        description="Carrier response required before onward movement.", created_at=timestamp, version=1)
    store.insert(connection, tenant, "freight_incidents", incident, shipment.id, True)
    approval = Approval(id=f"a{index:03}", shipment_id=shipment.id, kind="reroute",
        amount_minor=85000 + index * 1000, reason="Alternative refrigerated onward transport",
        submitted_by="operator", state="pending", created_at=timestamp, version=1)
    store.insert(connection, tenant, "freight_approvals", approval, shipment.id, True)
