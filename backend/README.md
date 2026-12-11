# FinAudit AI API - Development

## Requirements

- Python 3.12 or later
- SQL Server
- Microsoft ODBC Driver 18 for SQL Server and the operating-system ODBC driver manager
- Values for the application environment in the project-root `.env`

The project-root `.env` is ignored by Git and should be readable only by its owner (`chmod 600 .env`). Do not print or commit it.

## Environment

Copy `.env.example` to the project root as `.env`, then set the SQL Server credentials locally. Passwords containing `@` or `#` should be quoted, for example `SQLSERVER_PASSWORD='replace@me#locally'`. The SQLAlchemy URL is built with SQLAlchemy's `URL.create`, which safely encodes these characters.

Generate a signing secret and add it as `CSRF_SIGNING_SECRET`:

```sh
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Do not use the example placeholder as a real secret. Production requires secure session and CSRF cookies and a signing secret of at least 32 characters.

## Install and run

From `backend/`:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The `FinAuditAI` database must exist before applying Alembic migrations. The migration creates the single default organization and the Employee, Finance Auditor, and Administrator role records. It does not create the SQL Server database.

If SQL Server or its ODBC driver is not configured, backend endpoint and migration testing cannot be considered SQL Server integration verification.

## Controlled account provisioning

Public registration creates only a Pending Employee. After applying migrations, provision an active account or the first Administrator using the local setup command:

```sh
cd backend
.venv/bin/python -m app.cli --name "FinAudit Admin" --email admin@example.com --role administrator
```

The command prompts for the password without echoing it. Use this controlled process for Finance Auditor and Administrator accounts; the public registration endpoint cannot assign privileged roles.

## CSRF and browser cookies

The frontend first calls `GET /auth/csrf`. The server sets a signed, JavaScript-readable CSRF cookie and returns its token; the frontend holds the token in memory and sends it in the configured CSRF header for state-changing requests. The session cookie is separate, HttpOnly, and contains the opaque session token. Only the session-token hash is stored in SQL Server.

Credentialed CORS must list exact trusted frontend origins. Do not configure wildcard origins.

## Tests

```sh
cd backend
.venv/bin/python -m pytest
```

Authentication tests use an isolated in-memory SQLite database. This supports unit/API behavior testing but does not replace the required SQL Server migration and connection verification.

