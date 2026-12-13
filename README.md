# Portfolio.AI

**A full-stack investment portfolio allocation platform.** Portfolio.AI turns an investor profile into a diversified allocation, then presents the result in an interactive dashboard with a transparent breakdown of each instrument.

<p align="left">
  <a href="https://investment-portfolio-sage.vercel.app"><strong>Open the live application</strong></a>
  &nbsp;·&nbsp;
  <a href="https://investment-portfolio-api.onrender.com/health">API health</a>
  &nbsp;·&nbsp;
  <a href="https://investment-portfolio-api.onrender.com/ready">API readiness</a>
</p>

| Frontend | Backend API | Production database |
|---|---|---|
| [Vercel](https://investment-portfolio-sage.vercel.app) | [Render](https://investment-portfolio-api.onrender.com) | TiDB Cloud |

> **Important:** Portfolio allocations are illustrative software output, not financial advice or a recommendation to buy or sell any asset. The current allocation engine is deterministic and rules-based; it does not call a generative AI service.

## Product walkthrough

Screenshots follow the main investor journey from discovery through portfolio analysis.

### 1. Explore the product

<p align="center"><img src="docs/screenshots/01-landing.png" alt="Portfolio.AI landing page" width="900"></p>

### 2. Create an account

<p align="center"><img src="docs/screenshots/02-signup.png" alt="Portfolio.AI account registration" width="900"></p>

### 3. Sign in

<p align="center"><img src="docs/screenshots/03-login.png" alt="Portfolio.AI sign-in page with account details redacted" width="900"></p>

### 4. Set an investor profile

Choose a risk level, investment amount and strategy, time horizon, liquidity needs, and existing holdings.

<p align="center"><img src="docs/screenshots/04-profile-configuration.png" alt="Portfolio.AI investor profile and investment configuration" width="900"></p>

### 5. Review the allocation

Explore the generated allocation through summary metrics, an allocation chart, and an instrument-level breakdown.

<p align="center"><img src="docs/screenshots/05-portfolio-results.png" alt="Portfolio.AI generated portfolio analysis and allocation breakdown" width="900"></p>

## Architecture

The React single-page application is hosted on Vercel and communicates with the FastAPI service on Render over HTTPS. The backend handles authentication, request validation, and portfolio generation through a dedicated business logic layer. The production API persists user accounts and portfolio allocations in TiDB Cloud over a TLS-protected MySQL connection.

```mermaid
flowchart TB

    subgraph CLIENT["CLIENT LAYER"]
        User["Investor"]
        Browser["Web Browser"]
        User --> Browser
    end

    subgraph FRONTEND["FRONTEND | VERCEL"]
        SPA["React 18 + TypeScript"]
        Router["React Router"]
        State["Zustand State Management"]
        Forms["React Hook Form + Zod"]
        Charts["Recharts Analytics Dashboard"]

        SPA --> Router
        SPA --> State
        SPA --> Forms
        SPA --> Charts
    end

    subgraph API["BACKEND API | RENDER"]
        FastAPI["FastAPI Application"]
        Middleware["CORS + Host Validation"]
        Validation["Pydantic Request Validation"]
        Auth["Authentication Service"]
        JWT["JWT Access Token"]
        PortfolioAPI["Portfolio API Endpoints"]

        FastAPI --> Middleware
        Middleware --> Validation
        Validation --> Auth
        Auth --> JWT
        Validation --> PortfolioAPI
    end

    subgraph BUSINESS["BUSINESS LOGIC LAYER"]
        Profile["Investor Profile Processing"]
        Engine["Rule-Based Allocation Engine"]
        Constraints["Risk, Duration & Liquidity Constraints"]
        Normalization["Allocation Weight Normalization"]
        Analysis["Portfolio Analysis & Metrics"]

        Profile --> Engine
        Engine --> Constraints
        Constraints --> Normalization
        Normalization --> Analysis
    end

    subgraph DATA["DATA PERSISTENCE | TIDB CLOUD"]
        Repository["Database Access Layer"]
        Users[("User Accounts")]
        Portfolios[("Portfolio Allocations")]
        Migrations["Versioned SQL Migrations"]

        Repository --> Users
        Repository --> Portfolios
        Migrations -.-> Users
        Migrations -.-> Portfolios
    end

    Browser -->|"HTTPS"| SPA
    SPA -->|"HTTPS REST / JSON"| FastAPI
    JWT -->|"Access Token"| Browser
    PortfolioAPI -->|"Validated Investor Profile"| Profile
    Analysis -->|"Allocation Results"| PortfolioAPI
    PortfolioAPI --> Repository
    Repository -->|"TLS MySQL Connection"| Users
    Repository -->|"TLS MySQL Connection"| Portfolios
    PortfolioAPI -->|"JSON Response"| Browser

    classDef client fill:#1e293b,stroke:#64748b,color:#ffffff
    classDef frontend fill:#172554,stroke:#3b82f6,color:#ffffff
    classDef backend fill:#312e81,stroke:#818cf8,color:#ffffff
    classDef business fill:#064e3b,stroke:#10b981,color:#ffffff
    classDef database fill:#713f12,stroke:#f59e0b,color:#ffffff

    class User,Browser client
    class SPA,Router,State,Forms,Charts frontend
    class FastAPI,Middleware,Validation,Auth,JWT,PortfolioAPI backend
    class Profile,Engine,Constraints,Normalization,Analysis business
    class Repository,Users,Portfolios,Migrations database
```

For the detailed component map, data flows, and technology inventory, see the [architecture diagram](./.github/modernize/assessment/engines/facts/architecture-diagram.md).

## Highlights

- **Investor profile inputs:** risk tolerance, age, investment amount, monthly or lump-sum strategy, time horizon, liquidity needs, and existing holdings.
- **Rule-based allocation engine:** applies risk, duration, liquidity, investment type, and existing-holding constraints; output weights are normalized to 100%.
- **Portfolio analysis UI:** summary metrics, sector distribution chart, and instrument-level allocation table.
- **Account security:** Argon2 password hashing, short-lived JWT access tokens, authenticated portfolio operations, and owner-scoped reads.
- **Validated API:** FastAPI and Pydantic request validation, structured error responses, health/readiness endpoints, and explicit CORS/host allowlists.
- **Hosted persistence:** production runs on TiDB Cloud; local development can use the included MySQL 8.4 service.
- **Deployment-minded workflow:** Docker Compose, versioned schema migrations, container health checks, and CI validation without an automatic deploy step.

## API

| Method | Route | Description | Access |
|---|---|---|---|
| `GET` | `/health` | Process liveness | Public |
| `GET` | `/ready` | Database readiness | Public |
| `POST` | `/api/signup` | Create an account | Public |
| `POST` | `/api/login` | Authenticate and receive an access token | Public |
| `POST` | `/api/generate-portfolio` | Generate and persist an allocation | Bearer token |
| `GET` | `/api/portfolios/{profile_id}` | Retrieve a saved allocation | Bearer token; owner only |

Interactive API documentation is enabled only in non-production environments.

## Technology

| Area | Technologies |
|---|---|
| Frontend | React 18, TypeScript, Vite, React Router, Zustand, React Hook Form, Zod, Recharts |
| Backend | Python 3.12, FastAPI, Pydantic, Uvicorn |
| Authentication | Argon2 password hashing, JWT access tokens |
| Database | TiDB Cloud in production; MySQL 8.4 for local Compose development |
| Database access | MySQL Connector/Python, versioned SQL migrations, TLS certificate and identity verification in production |
| Delivery | Vercel, Render, Docker, Docker Compose, Nginx |
| Quality | pytest, Vitest, Testing Library, Playwright, ESLint, TypeScript |

## Run locally

### Docker Compose

Prerequisite: Docker Desktop with Docker Compose v2.

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
```

Open [http://localhost:8080](http://localhost:8080). The default `.env.example` uses the local MySQL service. Review `DB_HOST` before starting the stack: the migration service applies the schema to whichever database is configured. See [DEPLOYMENT.md](./DEPLOYMENT.md) for hosted database, TLS, and release guidance.

Stop the stack with `docker compose down`. The named database volume is preserved; `docker compose down -v` deletes it.

### Run the frontend and API separately

Start the database and migration job with Compose, then run the FastAPI service and Vite in separate PowerShell terminals. Set the backend environment variables from `.env` before starting Uvicorn.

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

Vite runs at [http://localhost:5173](http://localhost:5173) and proxies `/api/*` to the local backend.

## Quality checks

```powershell
# Frontend
Set-Location frontend
npm ci
npm run lint
npm run test -- --run
npm run build
npx playwright install chromium
npm run test:e2e
```

Backend integration tests use the real MySQL service:

```powershell
Set-Location ..
docker compose --profile test run --build --rm test
```

The browser suite covers registration, sign-in, authorization, portfolio generation, and persisted allocation read-back. CI runs lint, frontend tests/build, backend/MySQL tests, and Playwright; it does not deploy.

## Repository map

```text
backend/
  portfolio_api/       FastAPI app, auth, database, migrations, allocation engine
  tests/               Backend unit and MySQL integration tests
frontend/
  src/                 React application, forms, charts, API client
  e2e/                 Playwright browser journeys
docs/
  screenshots/         Ordered product walkthrough images
.github/
  modernize/           Detailed architecture documentation
compose.yaml           Local MySQL, migrations, API, Nginx frontend, test runner
DEPLOYMENT.md          Deployment checklist and provider configuration
```

## Data and responsible use

The deployed backend uses a managed TiDB Cloud database. Credentials are supplied through environment configuration and are not stored in this repository. Local Compose defaults to MySQL; do not point migrations at a hosted database without checking the target and backing up existing data.

The allocation engine encodes deterministic rules and is not independently validated investment advice. Review its assumptions, suitability, disclosures, and regulatory requirements with qualified professionals before relying on or commercializing its output.

## License

This project is available under the [MIT License](./LICENSE).
