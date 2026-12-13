# Runtime Validation Report

**Generated**: 2026-12-13T21:08:27+05:30  
**Target**: `C:\Users\TANISHQ\Desktop\Projects\Investment_portfolio`

## Summary

| Step | Status | Exit Code | Details |
|---|---|---:|---|
| Startup | PASS | 0 | Existing Compose stack healthy; `/health` and `/ready` both returned HTTP 200. Startup elapsed time was not measured. |
| Backend integration | PASS | 0 | `docker compose --profile test run --build --rm test`: 281 passed, 0 failed. Runs against local MySQL 8.4. |
| Frontend lint | PASS | 0 | `npm run lint`. |
| Frontend unit tests | PASS | 0 | `npm run test -- --run`: 54 passed across 6 files. |
| Production build | PASS | 0 | `npm run build`; TypeScript check and Vite bundle completed. |
| Dependency audit | PASS | 0 | `npm audit`: 0 vulnerabilities. |
| Browser E2E | PASS | 0 | `npm run test:e2e`: 3 passed, 0 failed; Chromium. |
| Hosted TiDB connection | PASS | 0 | Read-only `SELECT 1` returned 1 over TLS with certificate and identity verification. No migrations or schema changes were run against TiDB. |

**Overall**: NEEDS SIGN-OFF — technical checks passed. Do not treat this report as approval to deploy. Financial-policy/compliance review, provider-specific infrastructure and secrets, production database CA configuration, backups/restore, monitoring, and release approval remain outstanding.

## Environment and capability evidence

- Docker: AVAILABLE — Docker Engine 29.2.1; daemon responded to `docker info`.
- Node.js: AVAILABLE — v25.0.0.
- Playwright: AVAILABLE — 1.66.0; Chromium 1259 installed.
- Infrastructure tier: PRIMARY — Docker Compose and real MySQL 8.4.
- Browser tier: PRIMARY — Playwright browser E2E; no fallback used.

## Journeys exercised

1. Register an account and sign in.
2. Verify protected dashboard redirect and invalid-credential rejection.
3. Generate an authenticated portfolio, verify SPA navigation, and read persisted allocations back; the allocation sum is asserted to be 100%.

Backend integration tests also verify authentication requirements, database persistence, account ownership isolation, password hashing, token validation, and allocation policy constraints.

## Issues and remaining risks

- Production release is blocked on the sign-offs and deployment-specific work listed in [DEPLOYMENT.md](./DEPLOYMENT.md).
- The frontend build emits non-fatal Rollup warnings about third-party Zod pure-annotation comments. The build still exits successfully.
- Backend tests emit one Starlette/AnyIO deprecation warning; tests pass.
- The hosted TiDB connection was verified after correcting the local credentials. No schema migration was applied; confirm the target database is dedicated/backed up before starting the full Compose stack because that starts the migration job.
- No production environment, hosted database, backup restore, external edge/WAF, or live-provider deployment has been tested. Nothing was deployed or pushed.
