# InvestmentPortfolio — Personalized Investment Recommendation Platform

**InvestmentPortfolio** is a full-stack investment portfolio recommendation platform that generates personalized asset allocations based on an investor’s **risk profile, investment horizon, liquidity requirements, capital, and existing holdings**.

The system combines a **FastAPI backend, MySQL-based rule engine, and React + TypeScript frontend** to provide an end-to-end workflow from investor onboarding to portfolio recommendation and visualization.

> **Deployment warning:** This repository is not production-ready yet. The authentication implementation is not secure for public use, and the SQL files do not currently create the schema expected by the API. Review [DEPLOYMENT.md](./DEPLOYMENT.md) before hosting it.

---

## 🎯 Project Overview

InvestmentPortfolio addresses the challenge of translating an investor’s financial preferences into a structured portfolio allocation.

The platform collects investor-specific parameters and evaluates them against a **rule-based portfolio recommendation engine** to generate risk-aware allocations for different investor profiles, including **Conservative, Balanced, and Aggressive** strategies.

The application follows a modular architecture with clear separation between:

* **Frontend** — Investor interaction and portfolio visualization
* **Backend** — API layer and recommendation processing
* **Database** — User, portfolio, and allocation-rule persistence
* **Recommendation Engine** — Rule-based allocation logic

---

## 🚀 Key Features

### Personalized Portfolio Recommendations

* Generates portfolio allocations based on investor-specific parameters.
* Considers:

  * Risk appetite
  * Investment horizon
  * Liquidity requirements
  * Investment capital
  * Investment type
  * Existing holdings

### Risk-Aware Allocation

* Supports multiple investor risk profiles:

  * Conservative
  * Balanced
  * Aggressive
* Applies predefined financial planning rules to determine appropriate allocations.

### User Authentication

* Signup and login workflows.
* Backend API endpoints for account management and authentication.

### Interactive Dashboard

* React-based interface for collecting investor information.
* Structured forms with client-side validation.
* Portfolio recommendations presented through interactive visualizations.

### Portfolio Visualization

* Displays recommended asset allocation in a structured dashboard.
* Uses charts to make portfolio composition easier to interpret.

### Database-Driven Recommendation Engine

* MySQL stores portfolio rules, user information, and recommendation-related data.
* Recommendation logic is separated from the presentation layer, allowing rules to be modified without redesigning the frontend.

---

## 🏗️ System Architecture

```text
┌──────────────────────────────┐
│       React + TypeScript     │
│                              │
│  Investor Form / Dashboard   │
│  Portfolio Visualization     │
└──────────────┬───────────────┘
               │
               │ REST API
               ▼
┌──────────────────────────────┐
│          FastAPI             │
│                              │
│  Authentication              │
│  Investor Profile Processing │
│  Portfolio Recommendation    │
│  Request Validation           │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│      Recommendation Engine   │
│                              │
│  Risk Rules                  │
│  Horizon Constraints         │
│  Liquidity Constraints       │
│  Existing Holdings           │
│  Allocation Logic            │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│            MySQL             │
│                              │
│  Users                       │
│  Portfolio Rules             │
│  Allocation Data             │
│  Investor Profiles           │
└──────────────────────────────┘
```

---

## 🛠️ Technology Stack

### Backend

| Technology                 | Purpose                  |
| -------------------------- | ------------------------ |
| **Python**                 | Backend development      |
| **FastAPI**                | REST API framework       |
| **Pydantic**               | Request/data validation  |
| **MySQL**                  | Persistent data storage  |
| **mysql-connector-python** | Python–MySQL integration |
| **Uvicorn**                | ASGI application server  |

### Frontend

| Technology          | Purpose                        |
| ------------------- | ------------------------------ |
| **React**           | UI development                 |
| **TypeScript**      | Type-safe frontend development |
| **Vite**            | Frontend build tooling         |
| **React Router**    | Client-side routing            |
| **React Hook Form** | Form management                |
| **Zod**             | Schema validation              |
| **Zustand**         | Application state management   |
| **Recharts**        | Portfolio visualization        |
| **Tailwind CSS**    | UI styling                     |

---

## 📁 Repository Structure

```text
Investment_portfolio/
│
├── backend/
│   ├── app.py
│   │
│   └── sql/
│       ├── Schema_01.sql
│       ├── 02_DATA.sql
│       ├── engine_test.sql
│       └── test_03.sql
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
│
└── README.md
```

---

## ⚙️ Installation & Setup

### Prerequisites

Make sure the following are installed:

* Python **3.10+**
* Node.js **18+**
* MySQL Server
* npm

---

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Investment_portfolio
```

---

### 2. Configure the Backend

Create and activate a virtual environment:

```bash
python -m venv venv
```

**Windows:**

```bash
venv\Scripts\activate
```

Install the backend dependencies:

```bash
python -m pip install -r requirements.txt
```

Configure the backend through environment variables (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, and `CORS_ORIGINS`). See [`backend/.env.example`](./backend/.env.example) for names and local examples. The app does not load `.env` files automatically.

---

### 3. Configure MySQL

The API expects a database named `investment_engine`. The SQL files in `backend/sql/` are currently commented-out drafts and do not create a working schema or the `final_portfolio` view. Do not treat them as a production database setup; create and verify versioned migrations before using the API.

For local development, create a least-privilege database account and set its connection values in your shell before starting the API.

---

### 4. Start the Backend

```bash
cd backend
uvicorn app:app --reload
```

The FastAPI server is available at `http://localhost:8000`. `/health` is a liveness check; `/ready` checks database connectivity.

---

### 5. Install Frontend Dependencies

Open a second terminal:

```bash
cd frontend
npm ci
```

For local development, create `frontend/.env.local` from `frontend/.env.example` and keep the API URL pointed at the local backend.

Start the development server:

```bash
npm run dev
```

The Vite development server typically runs at:

```text
http://localhost:5173
```

---

## 🔌 API Endpoints

| Method | Endpoint              | Description                                                        |
| ------ | --------------------- | ------------------------------------------------------------------ |
| `POST` | `/signup`             | Creates a new user account                                         |
| `POST` | `/login`              | Authenticates an existing user                                     |
| `POST` | `/generate-portfolio` | Processes investor inputs and generates a portfolio recommendation |
| `GET`  | `/health`             | Liveness check                                                      |
| `GET`  | `/ready`              | Database readiness check                                            |

---

## 🔄 Application Workflow

```text
User Registration / Login
          ↓
Investor Profile Collection
          ↓
Risk & Financial Preference Validation
          ↓
Portfolio Recommendation Engine
          ↓
Rule-Based Allocation
          ↓
MySQL Persistence
          ↓
API Response
          ↓
React Dashboard
          ↓
Portfolio Visualization
```

### Example Flow

1. The investor creates an account or logs in.
2. The dashboard collects financial preferences and investment requirements.
3. The backend validates the submitted information using Pydantic.
4. The recommendation engine evaluates the investor profile against allocation rules.
5. The system generates a risk-appropriate portfolio allocation.
6. The recommendation is returned through the FastAPI API.
7. The React dashboard visualizes the recommended allocation.

---

## 💡 Engineering Highlights

* Designed a **full-stack architecture** separating frontend, API, recommendation logic, and persistence layers.
* Implemented a **rule-based recommendation engine** for risk-aware portfolio allocation.
* Integrated **FastAPI with MySQL** for persistent investor and portfolio data.
* Used **Pydantic validation** to enforce structured API inputs.
* Built interactive investor forms using **React Hook Form and Zod**.
* Implemented client-side state management using **Zustand**.
* Added portfolio visualization using **Recharts**.
* Configured **CORS** to support communication between the React development server and FastAPI backend.
* Structured SQL schema and seed data to support repeatable local development and recommendation-engine testing.

---

## 🔮 Future Improvements

### Security

* Implement secure password hashing using Argon2 or bcrypt.
* Replace basic authentication with properly managed JWT/OAuth-based authentication.
* Move database credentials and secrets to environment variables.
* Add authentication and authorization middleware.

### Recommendation Engine

* Incorporate additional financial constraints and asset classes.
* Add tax-aware and goal-based portfolio planning.
* Introduce historical portfolio backtesting.
* Add portfolio risk metrics such as volatility, Sharpe ratio, and maximum drawdown.
* Explore ML-based recommendation models alongside the existing rule-based engine.

### Analytics

* Historical portfolio performance tracking.
* Benchmark comparison.
* Portfolio rebalancing recommendations.
* Risk/return analytics.
* Interactive performance dashboards.

### Engineering

* Add automated unit and integration testing.
* Add API documentation and validation tests.
* Containerize the application using Docker.
* Introduce CI/CD pipelines.
* Deploy the application using a cloud infrastructure provider.

---

## 📌 Project Summary

**InvestmentPortfolio** demonstrates the development of a full-stack financial recommendation application by integrating **React, TypeScript, FastAPI, Python, MySQL, and a rule-based recommendation engine**.

The project focuses on translating structured investor requirements into **personalized, risk-aware portfolio allocations** while maintaining a modular architecture that can be extended toward advanced portfolio analytics, backtesting, automated rebalancing, and machine-learning-based recommendations.

---

## 👨‍💻 Technical Skills Demonstrated

**Python · FastAPI · REST APIs · React · TypeScript · MySQL · SQL · Pydantic · State Management · Data Validation · Rule-Based Systems · Portfolio Recommendation · Data Visualization · Full-Stack Development**
