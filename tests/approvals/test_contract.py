import pytest
from fakes.repository import FakeRepository
from freightline.utilities.interface import ApprovalCreate, ApprovalDecision, DomainError
from tests.util import real


def test_maker_checker_and_duplicate_decision() -> None:
    """APP-1: Only a different manager may decide a pending approval once."""
    repo = FakeRepository()
    service = real("approvals")(repo)
    maker = repo.actor.model_copy(update={"role": "manager"})
    row = service.create(maker, ApprovalCreate(shipment_id="s1", kind="reroute", amount_minor=14500, reason="Avoid terminal delay"), "r1")
    decision = ApprovalDecision(version=1, decision="approved")
    with pytest.raises(DomainError) as denied:
        service.decide(maker, row.id, decision, "r2")
    assert denied.value.status == 403
    checker = maker.model_copy(update={"id": "checker"})
    assert service.decide(checker, row.id, decision, "r3").state == "approved"
    with pytest.raises(DomainError) as conflict:
        service.decide(checker, row.id, decision, "r4")
    assert conflict.value.status == 409
