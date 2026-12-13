# Frontend

React, TypeScript, Vite, React Router, React Hook Form, Zod, and Recharts client for Investment Portfolio.

## Development

For the complete local stack, follow the root [README](../README.md). To run Vite separately, start MySQL, migrations, and the FastAPI backend first, then:

```powershell
npm ci
npm run dev
```

Vite serves the app at `http://localhost:5173` and proxies API paths to `http://127.0.0.1:8000`. Set `VITE_API_URL` only when intentionally using a different API origin; that origin must be allowed by the backend.

## Checks

```powershell
npm run lint
npm run test -- --run
npm run build
npx playwright install chromium
npm run test:e2e
```

Playwright expects the full Docker Compose stack at `http://127.0.0.1:8080` by default. Override with `BASE_URL` when testing a different local environment. These commands do not deploy.
