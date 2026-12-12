# HTTP contract
All payloads are utilities/interface.py Pydantic models. IDs are opaque strings.
All requests are same-origin, session cookie included. Errors: ErrorBody {code,message,request_id}.
X-Request-ID echoed on all responses. Auth required except health/login/static assets.

| Method | Path | Request | Response |
|---|---|---|---|
| POST | /api/session | Login | Session |
| GET | /api/session | — | Session |
| DELETE | /api/session | — | Message |
| GET | /api/health | — | Health |
| GET | /api/shipments?q=&status= | — | Manifest |
| GET | /api/shipments/{id} | — | ShipmentDetail |
| GET | /api/incidents | — | IncidentQueue |
| POST | /api/incidents | IncidentCreate | Incident |
| PATCH | /api/incidents/{id} | IncidentChange | Incident |
| GET | /api/approvals | — | ApprovalQueue |
| POST | /api/approvals | ApprovalCreate | Approval |
| POST | /api/approvals/{id}/decision | ApprovalDecision | Approval |
| GET | /api/audit | — | AuditTrail |

Demo login: operator, manager, viewer (north); outsider (south); password freightline.
submitted_by/decided_by contain Principal.id. Owner is an operational display string.
401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR.
Resolved incidents cannot reopen. Only another manager can approve/reject a pending approval.
