"""UTI-1: Shared validated values, UTC clocks and exact minor-unit money.
All shared domain values and errors below are the cross-module boundary.
Build: build() -> Utilities. Boundary models reject unknown fields.
"""
from typing import Literal, Protocol
from pydantic import BaseModel, ConfigDict, Field

Role = Literal["viewer", "operator", "manager"]
Status = Literal["on_time", "at_risk", "held", "delivered"]
Severity = Literal["critical", "high", "medium", "low"]
IncidentState = Literal["open", "investigating", "resolved"]

class Value(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

class Principal(Value):
    id: str
    name: str
    role: Role
    tenant_id: str

class Login(Value):
    username: str
    password: str

class Shipment(Value):
    id: str
    reference: str
    origin: str
    destination: str
    carrier: str
    cargo: str
    status: Status
    eta: str
    progress: int = Field(ge=0, le=100)
    temperature_c: float
    value_minor: int = Field(ge=0)
    version: int = Field(ge=1)

class Incident(Value):
    id: str
    shipment_id: str
    title: str
    severity: Severity
    state: IncidentState
    owner: str
    description: str
    created_at: str
    version: int = Field(ge=1)

class IncidentCreate(Value):
    shipment_id: str
    title: str = Field(min_length=3, max_length=120)
    severity: Severity
    description: str = Field(min_length=3, max_length=2000)
    owner: str = "Unassigned"

class IncidentChange(Value):
    version: int = Field(ge=1)
    owner: str = Field(min_length=1, max_length=80)
    state: IncidentState

class Approval(Value):
    id: str
    shipment_id: str
    kind: Literal["reroute", "compensation"]
    amount_minor: int = Field(gt=0)
    reason: str
    submitted_by: str
    decided_by: str | None = None
    state: Literal["pending", "approved", "rejected"]
    created_at: str
    version: int = Field(ge=1)

class ApprovalCreate(Value):
    shipment_id: str
    kind: Literal["reroute", "compensation"]
    amount_minor: int = Field(gt=0, le=100000000)
    reason: str = Field(min_length=3, max_length=2000)

class ApprovalDecision(Value):
    version: int = Field(ge=1)
    decision: Literal["approved", "rejected"]

class AuditEvent(Value):
    id: str
    shipment_id: str
    actor: str
    action: str
    detail: str
    occurred_at: str
    request_id: str

class ShipmentDetail(Value):
    shipment: Shipment
    incidents: list[Incident]
    approvals: list[Approval]
    timeline: list[AuditEvent]

class Manifest(Value):
    shipments: list[Shipment]

class IncidentQueue(Value):
    incidents: list[Incident]

class ApprovalQueue(Value):
    approvals: list[Approval]

class AuditTrail(Value):
    events: list[AuditEvent]

class Session(Value):
    user: Principal

class Message(Value):
    message: str

class Health(Value):
    status: str
    database: bool

class ErrorBody(Value):
    code: str
    message: str
    request_id: str

class DomainError(Exception):
    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status

class Utilities(Protocol):
    def utc_now(self) -> str: ...
    def money(self, amount_minor: int) -> str: ...
