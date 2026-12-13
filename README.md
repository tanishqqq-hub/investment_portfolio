# Investment Portfolio

A full-stack portfolio-allocation application with a React/TypeScript frontend, FastAPI service, and MySQL persistence. The repository includes local Docker Compose orchestration, versioned database migrations, automated checks, and container hardening. **Nothing is deployed by this project workflow.**

## Stack and structure

```text
backend/
  portfolio_api/       FastAPI app, auth, settings, engine, migrations
  tests/                Backend unit and MySQL integration tests
frontend/
  src/                  React application
  e2e/                  Playwright browser journeys
compose.yaml            MySQL, migrations, API, Nginx frontend, test runner
```

The API uses Argon2 password hashes and signed, expiring JWTs. Portfolio reads are scoped to the signed-in owner. MySQL schema changes are applied once by the migration service. The browser reaches the API through the same origin in the Compose setup.

Local Compose database connections use TLS encryption without certificate verification to support the bundled MySQL development container. Production requires a mounted trusted CA through `DB_SSL_CA` and verifies both certificate and server identity.

### Connect to a hosted TiDB Cloud database

The app and migration job use `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` when set. In your ignored root `.env`, set these to the values from TiDB Cloud's **Connect** dialog. The bundled local MySQL container may still start, but the API and migrations connect to `DB_HOST`; they do not fall back to the local database when a hosted host is configured.

For the TiDB Cloud Starter/Essential (Serverless) endpoint, the official client guidance uses the Debian system CA bundle already in the backend image:

```dotenv
DB_SSL_CA=/etc/ssl/certs/ca-certificates.crt
```

`DB_SSL_CA` is a path **inside the backend container**, not a Windows path. If your TiDB tier instead supplies a cluster-specific CA certificate, save it as `certs/ca.pem` in the project and set `DB_SSL_CA=/app/certs/ca.pem`; Compose mounts that folder read-only into the API and migration containers. Do not commit the certificate or add database credentials to source control.

Before running migrations against a hosted database, test only the connection with this read-only query:

```powershell
docker compose run --build --rm --no-deps --entrypoint python api -c "from portfolio_api.database import open_connection; connection = open_connection(); cursor = connection.cursor(); cursor.execute('SELECT 1'); print('Database connection OK:', cursor.fetchone()[0]); cursor.close(); connection.close()"
```

This command does not create tables. `docker compose up` starts the migration job, which creates the application's schema in whichever database `DB_HOST` points to; back up existing data and confirm the target database before running it. TiDB Cloud may also require your current public IP to be allowed in its network access settings.

## Run locally with Docker (recommended)

Prerequisites: Docker Desktop with Compose v2.

PowerShell:

```powershell
Copy-Item .env.example .env
# Keep the example values for a private local-only run. Change them before sharing
# the machine or using any non-local environment.
docker compose up --build -d
docker compose ps
```

Open [http://localhost:8080](http://localhost:8080). The API health endpoints are `http://localhost:8080/health` and `http://localhost:8080/ready`. View logs with `docker compose logs -f`; stop services with `docker compose down`.

The named MySQL volume persists across `docker compose down`. **Do not use `docker compose down -v` unless you intend to permanently delete the local database.**

## Run the frontend/backend separately

Use the Compose database and migration job, then run the backend and Vite development server in separate PowerShell terminals. Set the backend environment values to match your local `.env` file; the Python app intentionally does not read `.env` files itself.

```powershell
docker compose up -d db
docker compose run --build --rm migrate

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-dev.txt

$env:APP_ENV = "development"
$env:JWT_SECRET_KEY = "<same value as JWT_SECRET_KEY in .env>"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3307"
$env:DB_USER = "portfolio_app"
$env:DB_PASSWORD = "<same value as MYSQL_PASSWORD in .env>"
$env:DB_NAME = "investment_engine"
$env:CORS_ORIGINS = "http://localhost:5173,http://localhost:8080"
$env:ALLOWED_HOSTS = "localhost,127.0.0.1,testserver,api,web"
uvicorn portfolio_api.main:app --reload --app-dir backend
```

In another terminal:

```powershell
Set-Location frontend
npm ci
npm run dev
```

Vite runs at [http://localhost:5173](http://localhost:5173) and proxies API routes to the backend on port 8000.

## Quality checks

Frontend:

```powershell
Set-Location frontend
npm ci
npm run lint
npm run test -- --run
npm run build
```

Backend integration tests use a real MySQL container and clean up their own test accounts:

```powershell
docker compose --profile test run --build --rm test
```

Browser tests exercise signup, login, authorization, portfolio generation, and persisted read-back against the running Compose stack:

```powershell
Set-Location frontend
npx playwright install chromium
npm run test:e2e
```

GitHub Actions runs lint, frontend tests/build, backend/MySQL tests, and Playwright. It has no deploy job.

## API

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/health` | Process liveness |
| `GET` | `/ready` | Database readiness |
| `POST` | `/api/signup` | Register an account |
| `POST` | `/api/login` | Issue a short-lived access token |
| `POST` | `/api/generate-portfolio` | Generate and persist an allocation (bearer token required) |
| `GET` | `/api/portfolios/{profile_id}` | Read an owned allocation (bearer token required) |

Interactive API documentation is available at `/docs` in non-production environments only.

## Before a real production release

See [DEPLOYMENT.md](./DEPLOYMENT.md) for a provider-neutral checklist. At minimum, configure real secrets, a managed/private TLS-enabled MySQL database, exact CORS/host allowlists, HTTPS, backups and restoration, monitoring, and a reviewed release process. The allocation rules and investor disclosures still require qualified financial/product and jurisdictional review; passing software tests does not establish financial suitability or regulatory compliance.
