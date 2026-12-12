"""Real PostgreSQL risks: tenant isolation, races, atomic audit and durable state."""
import os
from collections.abc import Iterator
from freightline.repository.interface import Repository
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import pytest
import psycopg
from tests.util import real
from freightline.utilities.interface import (ApprovalCreate, ApprovalDecision, DomainError,
    IncidentChange, IncidentCreate, Principal)


class Clock:
    def utc_now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def money(self, amount_minor: int) -> str:
        return f"GBP {amount_minor // 100}.{amount_minor % 100:02}"


@pytest.fixture
def repository() -> Iterator[Repository]:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL required for isolated PostgreSQL checks")
    if not psycopg.conninfo.conninfo_to_dict(url).get("dbname", "").endswith("_test"):
        pytest.fail("Repository tests require a database ending _test")
    repo = real("repository")(url, Clock())
    repo.initialize()
    yield repo
    repo.close()


def actor(role: str = "operator", tenant: str = "north") -> Principal:
    return Principal(id=role, name=role, role=role, tenant_id=tenant)


def test_tenant_reads_and_foreign_writes(repository: Repository) -> None:
    """REP-1: Tenant isolation applies to reads and forged shipment writes."""
    north, south = actor(), actor(tenant="south")
    shipment = repository.shipments(north)[0]
    assert len(repository.shipments(north)) == 18
    assert len(repository.shipments(south)) == 2
    with pytest.raises(DomainError) as denied:
        repository.create_incident(south, IncidentCreate(shipment_id=shipment.id,
            title="Foreign shipment", description="Must be refused", severity="high"), "foreign")
    assert denied.value.status == 404
    assert all(event.request_id != "foreign" for event in repository.audit(south))


def test_concurrent_version_and_atomic_audit(repository: Repository) -> None:
    """REP-2: Exactly one competing version update succeeds and appends one audit."""
    user = actor()
    row = repository.create_incident(user, IncidentCreate(shipment_id="s001", title="Concurrent test",
        description="Two operations race", severity="high"), "race-create")
    change = IncidentChange(version=row.version, owner="Desk A", state="investigating")
    def update() -> int:
        try:
            repository.change_incident(user, row.id, change, "race-" + row.id)
            return 200
        except DomainError as error:
            return error.status
    with ThreadPoolExecutor(max_workers=2) as workers:
        assert sorted(workers.map(lambda _: update(), range(2))) == [200, 409]
    assert sum(event.request_id == "race-" + row.id for event in repository.audit(user)) == 1
    repository.initialize()
    assert next(item for item in repository.incidents(user) if item.id == row.id).version == 2


def test_maker_checker_and_immutable_audit(repository: Repository) -> None:
    """REP-1: A manager cannot approve their own request; audit rejects mutation."""
    manager = actor("manager")
    own = repository.create_approval(manager, ApprovalCreate(shipment_id="s001", kind="reroute",
        amount_minor=19000, reason="Manager request"), "maker-test")
    with pytest.raises(DomainError) as denied:
        repository.decide_approval(manager, own.id, ApprovalDecision(version=1, decision="approved"), "self")
    assert denied.value.status == 403
    other = repository.create_approval(actor(), ApprovalCreate(shipment_id="s001", kind="reroute",
        amount_minor=19000, reason="Operator request"), "checker-test")
    decided = repository.decide_approval(manager, other.id, ApprovalDecision(version=1, decision="approved"), "valid")
    assert decided.state == "approved" and decided.version == 2
    with psycopg.connect(os.environ["TEST_DATABASE_URL"]) as connection:
        with pytest.raises(psycopg.errors.RaiseException):
            connection.execute("UPDATE freight_audit SET record=record WHERE tenant_id='north'")
