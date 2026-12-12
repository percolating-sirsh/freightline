"""Maker/checker policy backed by atomic repository validation."""
from freightline.repository.interface import Repository
from freightline.utilities.interface import Approval, ApprovalCreate, ApprovalDecision, DomainError, Principal


class ApprovalService:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def queue(self, actor: Principal) -> list[Approval]:
        return self.repository.approvals(actor)

    def create(self, actor: Principal, data: ApprovalCreate, request_id: str) -> Approval:
        if actor.role not in {"operator", "manager"}:
            raise DomainError("FORBIDDEN", "Operator or manager role required", 403)
        return self.repository.create_approval(actor, data, request_id)

    def decide(self, actor: Principal, approval_id: str, data: ApprovalDecision, request_id: str) -> Approval:
        if actor.role != "manager":
            raise DomainError("FORBIDDEN", "Manager role required", 403)
        current = next((row for row in self.repository.approvals(actor) if row.id == approval_id), None)
        if current is None:
            raise DomainError("NOT_FOUND", "Approval not found", 404)
        if current.submitted_by == actor.id:
            raise DomainError("FORBIDDEN", "A different manager must decide", 403)
        return self.repository.decide_approval(actor, approval_id, data, request_id)


def build(repository: Repository) -> ApprovalService:
    return ApprovalService(repository)
