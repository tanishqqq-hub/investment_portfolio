# Production readiness and deployment steps

Deployment is intentionally not performed. This repository is a React/Vite frontend with a FastAPI API and MySQL database. The steps below are provider-neutral; choose a hosting provider before applying its network, container, and domain-specific setup.

## Current release blockers

Do not expose the current backend to the public internet until these are resolved:

1. **Authentication is not production-safe.** `backend/app.py` stores passwords as submitted and issues predictable, non-expiring tokens. Add a password-hashing scheme, signed short-lived access tokens (or a managed identity provider), authorization checks, rate limiting, and a password-reset flow. Plan a safe migration for any existing plaintext passwords; never keep a plaintext compatibility path.
2. **The database setup is not reproducible.** The schema and seed scripts in `backend/sql/` are commented-out drafts, and the API expects tables and a `final_portfolio` view that are not created by those scripts. Create versioned migrations and test them against a clean MySQL instance before deployment.
3. **Recommendation results are not release-validated.** Verify that every supported input combination produces a valid, normalized allocation and that constraints are respected. Have the financial rules and required investor disclosures reviewed before presenting results as recommendations.
4. **There are no backend automated tests or end-to-end checks.** Add tests for authentication, database failures, input validation, and portfolio generation before release.

## Deployment sequence

1. **Choose the hosting target and domain layout.** Decide whether the frontend and API share an origin or use separate domains. Configure HTTPS and a private network path from the API to MySQL.
2. **Provision MySQL.** Use a managed database where possible, restrict network access to the API, create a least-privilege application account, enable encrypted connections, and configure automated backups with a tested restore procedure.
3. **Apply reviewed database migrations.** Create the schema and seed only the reviewed reference data. Do not use the draft SQL scripts as production migrations. Verify uniqueness, foreign keys, data retention, and rollback behavior.
4. **Configure backend secrets and settings.** Supply `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, and `CORS_ORIGINS` through the host's secret/configuration manager. `backend/.env.example` is a local template only; the application does not load `.env` files automatically. Never commit real credentials.
5. **Build the frontend.** Run `npm ci` and `npm run build` in `frontend/`. Set `VITE_API_URL` to the HTTPS API base URL at build time, and ensure the backend CORS allowlist contains the exact frontend origin.
6. **Deploy the API and static frontend.** Use a supported Python runtime, a production ASGI process configuration, health checks, TLS, and the provider's recommended process/container limits. Do not run Uvicorn with `--reload` in production.
7. **Verify before opening public traffic.** Check `GET /health` and `GET /ready`, then exercise signup, login, and portfolio generation against a non-production database. Confirm invalid requests fail safely and that allocation totals and ownership controls pass the approved test cases.
8. **Set operational safeguards.** Configure structured logs without passwords or tokens, error/latency alerts, dependency and secret scanning, backup/restore drills, a rollback procedure, and a documented incident contact/process.
9. **Roll out gradually.** Use a staging environment first, then a limited production rollout. Monitor errors and latency, and keep the previous frontend/API release available for rollback.

## Local checks

From `frontend/`, run:

```powershell
npm ci
npm run lint
npm test -- --run
npm run build
```

The frontend environment example is `frontend/.env.example`. The backend expects its environment variables to be set in the shell or injected by the deployment platform.

## Readiness status

Environment-based database configuration, restricted configurable CORS, generic database/API errors, and liveness/readiness endpoints have been added. Authentication, schema migrations, recommendation-rule validation, backend tests, and target-specific infrastructure remain release blockers. This repository is **not yet production-ready** until those items are completed and verified.
