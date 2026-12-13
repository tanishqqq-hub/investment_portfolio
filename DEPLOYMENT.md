# Deployment readiness and operator steps

This repository is prepared to build and validate a containerized release, but **no deployment has been performed**. Use these steps only after selecting a hosting provider and completing the release approvals below.

## Included deployment baseline

- Multi-stage backend and frontend images; the API container runs as a non-root user and has a read-only root filesystem in Compose.
- Nginx serves the SPA, forwards `/api/*` to the backend without colliding with client-side routes, applies browser security headers, and rate-limits login/registration.
- MySQL 8.4 with a persistent named local volume and a health check.
- A one-shot, version-tracked MySQL migration runner gates API startup.
- Environment-based configuration, Argon2 password hashing, signed expiring JWTs, owner-scoped portfolio reads, generic internal errors, and liveness/readiness routes.
- CI validates lint, frontend tests/build, real-MySQL backend tests, and Playwright journeys. CI does not deploy.

Local Compose connections to the bundled MySQL use encrypted TLS without certificate verification. This local-only fallback is not appropriate for hosted environments; production startup requires `DB_SSL_CA` and verifies the certificate and database identity.

When using TiDB Cloud, configure `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` in the ignored root `.env` for local container testing. For TiDB Serverless on the Debian backend image, the system trust bundle is `/etc/ssl/certs/ca-certificates.crt`; use a cluster CA file at `/app/certs/ca.pem` only when the TiDB tier provides one. The local `certs/` folder is mounted read-only and ignored by Git.

## Release blockers / sign-off required

1. **Financial correctness and compliance:** obtain qualified review of allocation weights, duration/liquidity adjustments, existing-holding behavior, minimum investments, disclosures, and applicable advice/marketing regulations. The current rules are deterministic software behavior, not independently validated financial advice.
2. **Choose and configure a hosting provider:** decide container registry, runtime/orchestration, network boundaries, DNS, HTTPS termination, secret injection, health checks, scaling, and rollback procedure. No provider-specific infrastructure is committed.
3. **Production secrets and database:** create unique managed secrets, provision private MySQL with TLS, least-privilege DB credentials, automated backups, and a tested restore procedure. The sample `.env` values are local-only and must never be used in a hosted environment.
4. **Operations and policy:** set up alerting, log retention/redaction, incident ownership, privacy/data-retention terms, account recovery/support, and an external-edge rate limit/WAF. Nginx rate limiting protects the included web/API path; do not expose the API container directly to the internet.

## Local release validation (without deploying)

1. Copy `.env.example` to `.env`; set private local passwords and a random JWT key.
2. Run `docker compose config -q` to validate Compose interpolation.
3. Run `docker compose up --build -d` and wait for `docker compose ps` to show `db`, `api`, and `web` healthy. Confirm `/health` and `/ready` through `http://localhost:8080`.
4. Run `docker compose --profile test run --build --rm test`.
5. In `frontend/`, run `npm ci`, `npm run lint`, `npm run test -- --run`, `npm run build`, install Chromium with `npx playwright install chromium`, and run `npm run test:e2e`.
6. Review test output, generated browser traces on failure, container logs, allocation policy, and data-removal behavior. Stop with `docker compose down`; it preserves the database volume.

## Provider-neutral production sequence

1. **Prepare the environment.** Create separate staging and production environments, a container registry, private application/database networking, DNS, TLS certificates, and a verified recovery/rollback plan.
2. **Set runtime configuration through a secret manager.** Set `APP_ENV=production`, `JWT_SECRET_KEY` to a generated secret with at least 32 characters (never a value beginning `local-only-`), `JWT_ACCESS_TOKEN_MINUTES` between 1 and 1440, exact `CORS_ORIGINS` and `ALLOWED_HOSTS`, and the `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` for the managed database. Configure `DB_SSL_CA` to a certificate path mounted/readable inside the API and migration containers. Do not copy `.env.example` into a hosted environment.
3. **Provision the database.** Restrict inbound database traffic to the application network, require TLS certificate and identity verification, grant the application account only the needed schema permissions, enable automated backups/retention, and test a restore to a separate database.
4. **Build and scan images.** Build from the reviewed commit, scan dependencies and container images, record image digests, and promote the same immutable images from staging to production. Keep registry access and runtime credentials in the provider's secret manager.
5. **Apply migrations as a release step.** Run the `migrate` service/job once against the target database, check its exit status and schema version, and only then start API workers. Do not run multiple concurrent migration jobs. Back up the database before schema changes.
6. **Build/serve the frontend.** For a same-origin deployment, leave `VITE_API_URL` empty and route `/api/*` through the selected reverse proxy without removing the `/api` prefix. Keep `/health` and `/ready` mapped to their API routes. If the API uses a separate HTTPS origin, set `VITE_API_URL` at build time to the API origin (without an `/api` suffix), add the frontend origin to `CORS_ORIGINS`, and update the Content Security Policy `connect-src` allowlist. Never permit wildcard CORS for authenticated traffic.
7. **Expose only the edge.** Publish the HTTPS reverse proxy/frontend. Keep MySQL and the API private; use a trusted edge/WAF for TLS, forwarded host handling, request limits, and rate limits. Configure `ALLOWED_HOSTS` to match the host header arriving at the API proxy. Do not use Uvicorn reload in production.
8. **Run staging acceptance.** Exercise health/readiness, signup, invalid login, authenticated generation, persistence/read-back, cross-account denial, expected rate limiting, backup restore, and rollback. Confirm browser security headers, no secrets in logs, and no open database/API ports.
9. **Approve and roll out.** Obtain financial/compliance and operational sign-off, deploy gradually using the provider's release process, monitor errors/latency/availability, and retain a tested rollback path. This repository does not initiate any of these deployment actions.

## Required environment settings

| Variable | Requirement |
|---|---|
| `APP_ENV` | `production` for a hosted release |
| `JWT_SECRET_KEY` | Secret, at least 32 characters, not a local placeholder |
| `JWT_ACCESS_TOKEN_MINUTES` | 1–1440; default 30 |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Private managed MySQL endpoint and least-privilege credentials |
| `DB_SSL_CA` | Mounted CA certificate path; required in production |
| `CORS_ORIGINS` | Explicit frontend origin(s); no `*` |
| `ALLOWED_HOSTS` | Explicit external host header(s); no `*` |
| `VITE_API_URL` | Empty for same-origin proxy, or HTTPS API origin when split-origin |

### Render Web Service

The backend exposes `/api/*` routes directly:

| Method | Route | Authentication |
|---|---|---|
| `GET` | `/health` | None |
| `GET` | `/ready` | None |
| `POST` | `/api/signup` | None |
| `POST` | `/api/login` | None |
| `POST` | `/api/generate-portfolio` | Bearer token |
| `GET` | `/api/portfolios/{profile_id}` | Bearer token; owner only |

For the current Vercel/Render services, set `VITE_API_URL=https://investment-portfolio-api.onrender.com` in the Vercel project and `CORS_ORIGINS=https://investment-portfolio-sage.vercel.app` in the Render dashboard. These values are origins only: do not append `/api` to `VITE_API_URL`, and do not add a trailing path to `CORS_ORIGINS`. Rebuild the frontend after changing its variable and redeploy the backend after changing its routes or CORS settings.

Render provides `RENDER_EXTERNAL_HOSTNAME` for Web Services; the app adds that exact hostname to its trusted-host allowlist when `ALLOWED_HOSTS` is not set, and also retains it when you provide additional custom hosts. Do not set `ALLOWED_HOSTS=*`. The backend Docker command binds to Render's `PORT` environment variable.

## Local operating notes

- `docker compose down` stops containers but retains `mysql_data`.
- `docker compose down -v` deletes the persistent local database; use only when explicitly resetting local data.
- The Compose MySQL host port defaults to `127.0.0.1:3307`, not a public interface.
- `/health` is liveness; `/ready` checks database connectivity.
- API docs are disabled when `APP_ENV=production`.
