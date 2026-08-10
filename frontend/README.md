# InvestmentPortfolio — Frontend

A modern **React + TypeScript frontend** for the InvestmentPortfolio platform, providing an end-to-end investor experience from authentication and financial profile collection to personalized portfolio recommendations and allocation visualization.

The frontend communicates with a **FastAPI backend** through REST APIs and is designed around reusable components, typed data models, schema-based validation, centralized state management, and responsive UI development.

---

## 🚀 What It Does

The application provides a complete investor workflow:

**Landing Page → Authentication → Investor Profile → Portfolio Generation → Recommendation Dashboard**

Users can:

* Create an account and sign in.
* Enter investment preferences and financial profile information.
* Submit their profile to the portfolio recommendation engine.
* View personalized allocation recommendations.
* Explore portfolio allocations through interactive visualizations.

---

## ✨ Key Features

### 🔐 Authentication

* Signup and login workflows.
* Client-side form validation.
* Backend API integration through Axios.
* Route-based navigation between authentication and application flows.

### 📋 Investor Onboarding

The dashboard collects the inputs required by the recommendation engine:

* Age
* Risk level
* Investment capital
* Investment duration
* Liquidity requirements
* Existing holdings
* Investment type/preferences

### 📊 Portfolio Dashboard

* Presents generated portfolio recommendations.
* Displays asset allocation in a structured format.
* Uses interactive charts for portfolio visualization.
* Converts backend recommendation data into an accessible investor-facing dashboard.

### ✅ Form Validation

* **React Hook Form** for form management.
* **Zod** for schema-based validation.
* Typed request and response models using TypeScript.
* Validation before API submission to reduce invalid requests.

### 🔌 API Integration

* REST communication with the FastAPI backend.
* Centralized Axios configuration.
* Request/response interceptor support.
* Structured API types for maintainable frontend-backend contracts.

### 📱 Responsive UI

* Responsive layouts using Tailwind CSS.
* Reusable React components.
* Modular page and component structure.
* Designed for consistent behavior across screen sizes.

### 🧪 Automated Testing

* **Vitest** for test execution.
* **Testing Library** for component testing.
* Dedicated test structure for frontend utilities and components.

---

## 🖥️ Application Flow

```text
┌──────────────────┐
│   Landing Page   │
└────────┬─────────┘
         │
         ▼
┌─────────────────────────┐
│   Login / Registration  │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Investor Dashboard    │
│                         │
│ Risk Profile            │
│ Capital                 │
│ Duration                │
│ Liquidity               │
│ Existing Holdings       │
└───────────┬─────────────┘
            │
            │ REST API
            ▼
┌─────────────────────────┐
│    FastAPI Backend      │
│                         │
│ Portfolio Engine        │
└───────────┬─────────────┘
            │
            │ Recommendation
            ▼
┌─────────────────────────┐
│  Portfolio Dashboard    │
│                         │
│ Allocation              │
│ Charts                  │
│ Portfolio Summary       │
└─────────────────────────┘
```

---

## 🏗️ Frontend Architecture

```text
src/
│
├── api/
│   ├── axios.ts
│   └── interceptors.ts
│
├── app/
│
├── components/
│
├── constants/
│
├── context/
│
├── hooks/
│
├── pages/
│
├── schemas/
│
├── tests/
│
├── types/
│
└── utils/
```

### Architecture Responsibilities

| Layer         | Responsibility                                  |
| ------------- | ----------------------------------------------- |
| `api/`        | Axios configuration, API requests, interceptors |
| `app/`        | Application-level configuration                 |
| `components/` | Reusable UI components                          |
| `pages/`      | Route-level application views                   |
| `schemas/`    | Zod validation schemas                          |
| `types/`      | TypeScript interfaces and API contracts         |
| `hooks/`      | Reusable React hooks                            |
| `context/`    | Shared application context                      |
| `constants/`  | Shared application constants                    |
| `utils/`      | Reusable utility functions                      |
| `tests/`      | Unit and component tests                        |

This structure keeps **UI, business-facing data models, validation, API communication, and reusable logic separated**, making the frontend easier to maintain and extend.

---

## 🧭 Routes

| Route        | Description                                     |
| ------------ | ----------------------------------------------- |
| `/`          | Landing page                                    |
| `/login`     | User authentication                             |
| `/signup`    | User registration                               |
| `/dashboard` | Investor profile and portfolio generation       |
| `/portfolio` | Portfolio recommendation and allocation details |

---

## 🛠️ Tech Stack

### Core

* **React 18** — UI framework
* **TypeScript** — Static typing
* **Vite** — Development and build tooling

### Routing & State

* **React Router** — Client-side routing
* **Zustand** — Application state management

### Forms & Validation

* **React Hook Form** — Form management
* **Zod** — Schema validation

### API & Data

* **Axios** — REST API communication
* **TypeScript types** — API request/response contracts

### UI & Visualization

* **Tailwind CSS** — Responsive styling
* **Recharts** — Portfolio visualization

### Testing

* **Vitest** — Test runner
* **Testing Library** — Component testing

---

## 🔗 Backend Integration

The frontend communicates with the InvestmentPortfolio FastAPI backend through REST endpoints.

### Core API Operations

| Method | Endpoint              | Frontend Usage           |
| ------ | --------------------- | ------------------------ |
| `POST` | `/signup`             | Account registration     |
| `POST` | `/login`              | User authentication      |
| `POST` | `/generate-portfolio` | Portfolio recommendation |

### API Layer

API configuration is centralized in:

```text
src/api/axios.ts
```

Request and response handling can be extended through:

```text
src/api/interceptors.ts
```

The frontend expects the backend to be available at:

```text
http://localhost:8000
```

or at the URL configured in the Axios client.

---

## ⚙️ Getting Started

### Prerequisites

* Node.js **18+**
* npm
* InvestmentPortfolio FastAPI backend

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

The application typically runs at:

```text
http://localhost:5173
```

Start the backend separately:

```bash
cd ../backend
uvicorn app:app --reload
```

---

## 📦 Available Scripts

```bash
# Development server
npm run dev

# Production build
npm run build

# Preview production build
npm run preview

# Lint
npm run lint

# Run tests
npm run test

# Test coverage
npm run test:coverage
```

---

## 🧪 Testing

The frontend uses **Vitest + Testing Library** to validate components and utility functionality.

Run the test suite:

```bash
npm run test
```

Generate coverage information:

```bash
npm run test:coverage
```

The testing architecture is designed to allow frontend functionality to be validated independently from the complete backend application.

---

## 💡 Engineering Highlights

* Built a **typed React + TypeScript application** for a financial recommendation workflow.
* Designed modular routing for authentication, onboarding, dashboard, and portfolio results.
* Implemented structured financial forms using **React Hook Form and Zod**.
* Established centralized REST API communication using **Axios**.
* Implemented application state management with **Zustand**.
* Developed reusable responsive UI components using **Tailwind CSS**.
* Built interactive portfolio allocation visualizations with **Recharts**.
* Defined typed API contracts using TypeScript.
* Added automated component and utility testing using **Vitest and Testing Library**.
* Structured the frontend into modular API, UI, validation, state, type, and utility layers.

---

## 🔮 Future Improvements

### Security & Authentication

* Implement secure token storage and refresh-token handling.
* Add protected routes and authorization guards.
* Improve authentication error handling.
* Introduce production-grade authentication flows.

### Portfolio Experience

* Add portfolio rebalancing workflows.
* Add historical performance visualization.
* Add benchmark comparisons.
* Add risk/return analytics.
* Add portfolio performance tracking.

### Testing & Engineering

* Expand unit and integration test coverage.
* Add end-to-end testing with Playwright or Cypress.
* Introduce environment-specific configuration.
* Add CI/CD pipelines.
* Containerize the application for deployment.

---

## 🔗 Related Project

The frontend is part of the larger **InvestmentPortfolio full-stack application**.

**Backend:** FastAPI · Python · MySQL · Portfolio Recommendation Engine

**Frontend:** React · TypeScript · Zustand · Zod · Tailwind CSS · Recharts

Together, they provide an end-to-end workflow for collecting investor requirements and generating personalized portfolio allocation recommendations.
