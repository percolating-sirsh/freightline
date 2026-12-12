"""APP-1: Operator/manager may submit; only a different manager can decide pending approvals.
APP-2: Exact positive minor-unit amounts and optimistic versions prevent duplicate decisions.
Build: build(repository: Repository) -> Approvals. Forbidden role/self-decision => FORBIDDEN 403.
"""
from typing import Protocol
from freightline.utilities.interface import Principal, Approval, ApprovalCreate, ApprovalDecision

class Approvals(Protocol):
    def queue(self, actor: Principal) -> list[Approval]: ...
    def create(self, actor: Principal, data: ApprovalCreate, request_id: str) -> Approval: ...
    def decide(self, actor: Principal, approval_id: str, data: ApprovalDecision, request_id: str) -> Approval: ...
