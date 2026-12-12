import pytest
from fakes.repository import FakeRepository
from freightline.utilities.interface import DomainError
from tests.util import real


def test_tenant_manifest_and_detail() -> None:
    """SHI-1: Manifest filters and missing foreign tenant details stay isolated."""
    repo = FakeRepository()
    service = real("shipments")(repo)
    assert len(service.manifest(repo.actor, "FL-2048", "held")) == 1
    outsider = repo.actor.model_copy(update={"tenant_id": "south"})
    assert service.manifest(outsider) == []
    with pytest.raises(DomainError):
        service.detail(outsider, "s1")
