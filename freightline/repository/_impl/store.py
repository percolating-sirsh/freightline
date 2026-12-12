"""Tenant-keyed SQL primitives; model snapshots retain their validated shapes."""
from pathlib import Path
from typing import TypeVar
from psycopg import Connection, sql
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool
from freightline.utilities.interface import AuditEvent, DomainError, Principal, Utilities, Value
from uuid import uuid4

T = TypeVar("T", bound=Value)


class Store:
    def __init__(self, database_url: str, utilities: Utilities) -> None:
        self.utilities = utilities
        self.pool = ConnectionPool(database_url, min_size=1, max_size=6, timeout=5, open=False)

    def schema(self) -> None:
        source = Path(__file__).parent / "sql" / "001_schema.sql"
        with self.pool.connection() as connection:
            connection.execute(source.read_text())

    def get(self, connection: Connection, tenant: str, table: str, key: str,
            model: type[T], lock: bool = False) -> T:
        suffix = sql.SQL(" FOR UPDATE") if lock else sql.SQL("")
        query = sql.SQL("SELECT record FROM {} WHERE tenant_id=%s AND id=%s").format(sql.Identifier(table))
        row = connection.execute(query + suffix, (tenant, key)).fetchone()
        if row is None:
            raise DomainError("NOT_FOUND", "This record is not available.", 404)
        return model.model_validate(row[0])

    def insert(self, connection: Connection, tenant: str, table: str, value: Value,
               shipment_id: str | None = None, seed: bool = False) -> None:
        columns = ["tenant_id", "id", "record"]
        parameters: list[object] = [tenant, value.model_dump()["id"], Jsonb(value.model_dump())]
        if shipment_id is not None:
            columns.append("shipment_id")
            parameters.append(shipment_id)
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(sql.Identifier(table),
            sql.SQL(",").join(map(sql.Identifier, columns)),
            sql.SQL(",").join(sql.Placeholder() for _ in parameters))
        if seed:
            query += sql.SQL(" ON CONFLICT (tenant_id,id) DO NOTHING")
        connection.execute(query, parameters)

    def update(self, connection: Connection, tenant: str, table: str, key: str, value: Value) -> None:
        query = sql.SQL("UPDATE {} SET record=%s WHERE tenant_id=%s AND id=%s").format(sql.Identifier(table))
        connection.execute(query, (Jsonb(value.model_dump()), tenant, key))

    def audit(self, connection: Connection, actor: Principal, shipment_id: str,
              action: str, detail: str, request_id: str) -> None:
        event = AuditEvent(id=uuid4().hex, shipment_id=shipment_id, actor=actor.name,
            action=action, detail=detail, occurred_at=self.utilities.utc_now(), request_id=request_id)
        self.insert(connection, actor.tenant_id, "freight_audit", event, shipment_id)
