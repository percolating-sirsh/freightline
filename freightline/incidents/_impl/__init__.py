"""Role policy for freight exceptions; repository serializes state transitions."""
from freightline.repository.interface import Repository
from freightline.utilities.interface import DomainError, Incident, IncidentChange, IncidentCreate, Principal


class IncidentService:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def queue(self, actor: Principal) -> list[Incident]:
        return self.repository.incidents(actor)

    def create(self, actor: Principal, data: IncidentCreate, request_id: str) -> Incident:
        self._authorize(actor)
        return self.repository.create_incident(actor, data, request_id)

    def change(self, actor: Principal, incident_id: str, data: IncidentChange, request_id: str) -> Incident:
        self._authorize(actor)
        return self.repository.change_incident(actor, incident_id, data, request_id)

    def _authorize(self, actor: Principal) -> None:
        if actor.role not in {"operator", "manager"}:
            raise DomainError("FORBIDDEN", "Operator or manager role required", 403)


def build(repository: Repository) -> IncidentService:
    return IncidentService(repository)
