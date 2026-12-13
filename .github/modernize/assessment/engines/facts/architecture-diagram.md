# Architecture Diagram

Portfolio.AI is a React and TypeScript application backed by a FastAPI service. The hosted application uses Vercel for the frontend, Render for the API, and TiDB Cloud for managed MySQL-compatible persistence.

## Application Architecture

The following diagram illustrates the high-level production architecture, including infrastructure boundaries, application layers, authentication, portfolio generation, and database persistence.

```mermaid
flowchart TB

    subgraph CLIENT["CLIENT LAYER"]
        Investor["Investor"]
        Browser["Web Browser"]
        Investor --> Browser
    end

    subgraph FRONTEND["FRONTEND HOSTING | VERCEL"]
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
        Middleware["CORS + Trusted Host Middleware"]
        Validation["Pydantic Request Validation"]
        Auth["Authentication Service"]
        JWT["JWT Access Token"]
        PortfolioAPI["Portfolio API Endpoints"]
        Health["Health and Readiness Endpoints"]

        FastAPI --> Middleware
        Middleware --> Validation
        Validation --> Auth
        Validation --> PortfolioAPI
        FastAPI --> Health
    end

    subgraph BUSINESS["BUSINESS LOGIC LAYER"]
        Profile["Investor Profile Processing"]
        Engine["Rule-Based Allocation Engine"]
        Constraints["Risk, Duration, Liquidity and Holdings Constraints"]
        Normalization["Allocation Weight Normalization"]
        Analysis["Portfolio Analysis and Metrics"]

        Profile --> Engine
        Engine --> Constraints
        Constraints --> Normalization
        Normalization --> Analysis
    end

    subgraph DATA["DATA PERSISTENCE | TIDB CLOUD"]
        Repository["MySQL Database Access Layer"]
        Users[("User Accounts")]
        Portfolios[("Portfolio Allocations")]
        Migrations["Versioned SQL Migrations"]

        Repository --> Users
        Repository --> Portfolios
        Migrations -.-> Users
        Migrations -.-> Portfolios
    end

    Browser -->|"HTTPS Application Access"| SPA
    SPA -->|"HTTPS REST / JSON"| FastAPI

    Auth -->|"Signed Access Token"| JWT
    JWT -->|"Bearer Token"| Browser

    PortfolioAPI -->|"Validated Investor Profile"| Profile
    Analysis -->|"Generated Allocation"| PortfolioAPI

    Auth -->|"Account Operations"| Repository
    PortfolioAPI -->|"Portfolio Read / Write"| Repository
    Health -->|"Database Connectivity Check"| Repository

    Repository -->|"TLS MySQL Protocol"| Users
    Repository -->|"TLS MySQL Protocol"| Portfolios

    PortfolioAPI -->|"JSON Response"| Browser

    classDef client fill:#1e293b,stroke:#64748b,color:#ffffff
    classDef frontend fill:#172554,stroke:#3b82f6,color:#ffffff
    classDef backend fill:#312e81,stroke:#818cf8,color:#ffffff
    classDef business fill:#064e3b,stroke:#10b981,color:#ffffff
    classDef database fill:#713f12,stroke:#f59e0b,color:#ffffff

    class Investor,Browser client
    class SPA,Router,State,Forms,Charts frontend
    class FastAPI,Middleware,Validation,Auth,JWT,PortfolioAPI,Health backend
    class Profile,Engine,Constraints,Normalization,Analysis business
    class Repository,Users,Portfolios,Migrations database
```

### Technology Stack Summary

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Client | React and TypeScript | React 18, TypeScript 5 | Interactive single-page experience |
| Frontend build | Vite | 7.x | Development server and production bundle |
| Frontend hosting | Vercel | Managed | Public web application hosting |
| API | Python and FastAPI | Python 3.12, FastAPI 0.128.8 | REST endpoints, validation, and application lifecycle |
| API hosting | Render | Managed | Public API service |
| Validation | Pydantic | 2.13.5 | Request and response models |
| Authentication | pwdlib Argon2 and PyJWT | pwdlib 0.2.1, PyJWT 2.15.1 | Password hashing and signed access tokens |
| Data access | MySQL Connector/Python | 9.4.0 | Parameterized SQL access and transactions |
| Production database | TiDB Cloud | Managed | Hosted MySQL-compatible persistence |
| Local development | Docker Compose and MySQL | MySQL 8.4 | Repeatable local database and service orchestration |
| Browser delivery | Nginx | Unprivileged container image | Static asset serving and same-origin API proxy in Compose |

### Data Storage & External Services

Production account and portfolio data is stored in TiDB Cloud using the MySQL protocol over TLS with certificate and server identity verification. Schema changes are applied by the versioned migration runner. Local Compose development uses a MySQL 8.4 container; it is separate from the hosted production database unless `DB_HOST` is explicitly configured otherwise. No external generative-AI API is used by the current allocation engine.

### Key Architectural Decisions

- The frontend and API are deployed independently; split-origin API access is protected by explicit CORS and trusted-host allowlists.
- Portfolio allocations are generated by deterministic business rules, validated at the API boundary, and persisted for owner-scoped retrieval.
- Database credentials and TLS configuration are provided through environment settings rather than source-controlled files.

## Component Relationships

The following diagram provides a more detailed view of the internal application components and their interactions across the presentation, API, business logic, and data access layers.

```mermaid
flowchart TB

    subgraph PRESENTATION["PRESENTATION LAYER"]
        Pages["React Router Pages"]
        Hooks["React Hooks and Form State"]
        APIClient["Axios API Client"]
        Token["Bearer Token Management"]

        Pages --> Hooks
        Hooks --> APIClient
        APIClient --> Token
    end

    subgraph API["API LAYER"]
        App["FastAPI Application"]
        Middleware["CORS and Trusted Host Middleware"]
        AuthRouter["Authentication Router"]
        PortfolioRouter["Portfolio Router"]
        HealthRouter["Health Router"]
        Schemas["Pydantic Request and Response Schemas"]

        App --> Middleware
        Middleware --> AuthRouter
        Middleware --> PortfolioRouter
        Middleware --> HealthRouter

        AuthRouter --> Schemas
        PortfolioRouter --> Schemas
    end

    subgraph BUSINESS["BUSINESS LOGIC LAYER"]
        Security["Argon2 Password Hashing and JWT Security"]
        Profile["Investor Profile Processing"]
        Engine["Rule-Based Allocation Engine"]
        Constraints["Risk and Investment Constraints"]
        Normalization["Weight Normalization"]

        Profile --> Engine
        Engine --> Constraints
        Constraints --> Normalization
    end

    subgraph DATA["DATA ACCESS LAYER"]
        Repository["MySQL Database Connector"]
        AccountRepository["Account Data Operations"]
        PortfolioRepository["Portfolio Data Operations"]
        MigrationRunner["Versioned SQL Migration Runner"]
        Database[("TiDB Cloud")]

        Repository --> AccountRepository
        Repository --> PortfolioRepository

        AccountRepository --> Database
        PortfolioRepository --> Database
        MigrationRunner -.->|"Schema Changes"| Database
    end

    APIClient -->|"HTTPS JSON Requests"| App

    AuthRouter -->|"Credential Operations"| Security
    AuthRouter -->|"Account Queries"| AccountRepository

    PortfolioRouter -->|"Profile Validation"| Profile
    PortfolioRouter -->|"Portfolio Persistence"| PortfolioRepository
    HealthRouter -->|"Connectivity Check"| Repository

    Security -->|"Account Operations"| AccountRepository

    Normalization -->|"Allocation Results"| PortfolioRouter

    PortfolioRouter -->|"JSON Response"| APIClient
    AuthRouter -->|"JWT Response"| APIClient

    classDef presentation fill:#172554,stroke:#3b82f6,color:#ffffff
    classDef api fill:#312e81,stroke:#818cf8,color:#ffffff
    classDef business fill:#064e3b,stroke:#10b981,color:#ffffff
    classDef data fill:#713f12,stroke:#f59e0b,color:#ffffff

    class Pages,Hooks,APIClient,Token presentation
    class App,Middleware,AuthRouter,PortfolioRouter,HealthRouter,Schemas api
    class Security,Profile,Engine,Constraints,Normalization business
    class Repository,AccountRepository,PortfolioRepository,MigrationRunner,Database data
```

### Component Inventory

| Component | Layer | Type | Responsibility |
|---|---|---|---|
| React Router pages | Presentation | UI pages | Landing, authentication, investor profile, and portfolio analysis screens |
| React hooks and forms | Presentation | Hooks and form state | Submit auth and portfolio requests, manage loading and errors |
| Axios API client | Presentation | HTTP client | Send JSON requests and attach bearer tokens |
| FastAPI application | API | Application entry point | Configure middleware, lifecycle, exception handling, and routers |
| Authentication router | API | REST router | Register accounts and issue access tokens on login |
| Portfolio router | API | REST router | Generate, persist, and retrieve owner-scoped portfolios |
| Health router | API | REST router | Expose liveness and database-readiness checks |
| Pydantic schemas | API | Request and response models | Validate inputs and shape API responses |
| CORS and trusted host middleware | API | Middleware | Restrict browser origins and accepted host headers |
| Argon2 and JWT security | Business Logic | Security utilities | Hash passwords, verify credentials, create and decode access tokens |
| Rule based allocation engine | Business Logic | Domain module | Apply risk, duration, liquidity, investment type, and holdings rules |
| MySQL connector | Data Access | Database adapter | Open connections and execute parameterized SQL transactions |
| Versioned migration runner | Data Access | Schema tooling | Apply ordered database schema changes |
| TiDB Cloud | Data Access | Managed database | Store account and portfolio records for the deployed application |