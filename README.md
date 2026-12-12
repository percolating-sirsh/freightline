# FREIGHTLINE / Exception control

A multi-tier freight operations application built through the p8 board. A black, white and acid-yellow terminal interface exposes tenant-scoped manifests, incidents, maker/checker monetary approvals and an immutable audit trail.

## Run locally

```
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
docker compose up -d db
export DATABASE_URL=postgresql://freightline:freightline_local_dev@127.0.0.1:5456/freightline
export SESSION_SECRET=freightline-local-demo-change-before-deployment
uvicorn freightline.app:app --host 127.0.0.1 --port 8762
```

Open http://127.0.0.1:8762. Demo users operator, manager, viewer, outsider all use password `freightline`. Outsider belongs to a separate tenant. These credentials and signed local cookies demonstrate role isolation, not production identity provisioning. Use a proper identity provider, secret management and TLS before deployment.

## Boundaries

FastAPI is the HTTP tier. Shipments, incidents and approvals are the domain tier. The repository owns parameterized PostgreSQL transactions; all successful mutations append audit events in the same transaction. Identity and telemetry are injected aspects. Utilities provide validated wire models, exact minor-unit money and UTC clocks. App composes these parts; console provides static assets.

Tests cover tenant isolation, role enforcement, maker/checker approval, optimistic conflict and persistence. The p8 schematic records arrows and ownership; each agent claims its own board card and publishes through scratch files. PostgreSQL uses a named Docker volume; `docker compose down` preserves it.
