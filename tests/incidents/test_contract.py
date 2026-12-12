import pytest
from fakes.repository import FakeRepository
from freightline.utilities.interface import DomainError, IncidentCreate, IncidentChange
from tests.util import real


def test_roles_and_stale_incident_updates() -> None:
    """INC-1: Viewer cannot create; operators create and stale updates conflict."""
    repo = FakeRepository()
    service = real("incidents")(repo)
    data = IncidentCreate(shipment_id="s1", title="Heat excursion", severity="critical", description="Reefer exceeded threshold")
    with pytest.raises(DomainError) as denied:
        service.create(repo.actor.model_copy(update={"role": "viewer"}), data, "r1")
    assert denied.value.status == 403
    row = service.create(repo.actor, data, "r2")
    change = IncidentChange(version=1, owner="Dispatch", state="investigating")
    assert service.change(repo.actor, row.id, change, "r3").version == 2
    with pytest.raises(DomainError) as conflict:
        service.change(repo.actor, row.id, change, "r4")
    assert conflict.value.status == 409
