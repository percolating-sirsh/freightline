"""INC-1: Viewer is read-only; operator/manager may create and change incidents.
INC-2: Resolved incidents cannot reopen; stale writes conflict without audit mutation.
Build: build(repository: Repository) -> Incidents.
"""
from typing import Protocol
from freightline.utilities.interface import Principal, Incident, IncidentCreate, IncidentChange

class Incidents(Protocol):
    def queue(self, actor: Principal) -> list[Incident]: ...
    def create(self, actor: Principal, data: IncidentCreate, request_id: str) -> Incident: ...
    def change(self, actor: Principal, incident_id: str, data: IncidentChange, request_id: str) -> Incident: ...
