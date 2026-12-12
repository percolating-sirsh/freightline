# FREIGHTLINE ↗

Freight exception operations, with a black, white and signal-yellow terminal interface. Inspect shipments, assign incidents, request rerouting or compensation, and approve decisions through an independent manager. Each successful write is stored in PostgreSQL alongside an immutable audit event.

## Start the complete application

```sh
docker compose up --build -d
```

Open **http://127.0.0.1:8762**. API documentation is at `/docs`; `/api/health` checks the database. Both app and database bind to loopback. PostgreSQL uses a named volume: `docker compose down` stops the application without deleting its records. Initialization inserts missing demonstration records and never overwrites your changes.

| Demo account | Role | Tenant |
|---|---|---|
| operator | Operator | North |
| manager | Manager | North |
| viewer | Read only | North |
| outsider | Operator | South |

All passwords are `freightline`. Try an operator request followed by a manager decision; a manager cannot approve their own request. Concurrent edits carry a version, so the second stale write receives a conflict instead of overwriting the first.

This is an enterprise architecture demonstration, not a production identity system. Accounts are seeded in code, sessions are signed local cookies, and the default secret/database password are public local-development values. Production deployment requires an identity provider, externally managed secrets, HTTPS with secure cookies, operational backups, monitoring and deployment-specific access controls. Never expose the default stack to the public internet.

## Layers, tiers and cross-cutting aspects

```mermaid
flowchart TD
  Console[Distinctive operations console] --> API[FastAPI transport / tier 2]
  API --> Shipments[Shipment domain / tier 1]
  API --> Incidents[Incident domain / tier 1]
  API --> Approvals[Approval domain / tier 1]
  Shipments --> Repository[PostgreSQL repository / tier 0]
  Incidents --> Repository
  Approvals --> Repository
  Repository --> DB[(PostgreSQL 17 / Docker volume)]
  Identity[Identity aspect / signed sessions] --> API
  Telemetry[Telemetry aspect / request IDs] --> API
  Utilities[Utilities / typed values, UTC, minor-unit money] -.-> API
  Utilities -.-> Repository
```

`freightline/app.py` composes injected interfaces and owns resource lifecycle. The repository uses tenant keys in parameterized SQL, row locks for optimistic updates, and transactions for state plus audit. Audit UPDATE/DELETE is rejected by a database trigger. No domain module imports another module's implementation. The p8 schematic records permitted arrows and file ownership; agents claim board cards and publish through scratch transactions.

## Develop without containerizing Python

Use Python 3.12+ and keep PostgreSQL in Docker:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
docker compose up -d db
export DATABASE_URL=postgresql://freightline:freightline_local_dev@127.0.0.1:5456/freightline
export SESSION_SECRET=freightline-local-demo-change-before-deployment
uvicorn freightline.app:create_app --factory --host 127.0.0.1 --port 8762
```

The host Python server and Compose app share port 8762; run one at a time.

## Verify against an isolated database

Create the test database once, then run tests. Tests require a database name ending `_test`; they do not reset the operational database.

```sh
docker compose exec -T db createdb -U freightline freightline_test
export TEST_DATABASE_URL=postgresql://freightline:freightline_local_dev@127.0.0.1:5456/freightline_test
python -B -m pytest -q -p no:cacheprovider tests
```

The main-only GitHub build provisions PostgreSQL, runs the p8 schematic/quality check and contracts plus acceptance, then builds the Docker image. Local PostgreSQL tests cover tenant isolation, competing edits, maker/checker decisions and immutable audit; application acceptance covers HTTP authorization and persisted records across restart. Without `TEST_DATABASE_URL`, database tests explicitly skip, so that mode alone is not full verification.
