# Formula E Energy Strategy Optimizer

A portfolio-grade full-stack race engineering product that turns circuit and battery constraints into an actionable Formula E energy plan.

The product combines:

- A segment-level vehicle physics simulator
- Dynamic-programming energy allocation
- Lift-and-coast and regeneration recommendations
- Battery temperature and degradation forecasts
- A historical random-forest finishing classifier
- JWT accounts with persisted strategy runs
- A responsive, animated race-engineering dashboard

## Why the architecture is split

The repository's historical dataset contains race results, not high-frequency telemetry. Mixing synthetic energy values into a supervised model would create impressive-looking but indefensible predictions.

The system therefore has two explicit modeling boundaries:

1. **Strategy engine:** a configurable physics model searches segment-by-segment control actions. Dynamic programming finds a minimum-time strategy while respecting the finish reserve and thermal/risk penalties.
2. **Historical classifier:** a scikit-learn pipeline estimates top-ten probability from seven seasons of real race results.

This makes every output traceable and gives real telemetry or an RL policy a clean integration point later.

## Product capabilities

- Four representative circuit models: Berlin, Monaco, London, and Diriyah
- Adjustable race length, usable battery energy, start/finish charge, temperature, attack mode, safety-car risk, and risk tolerance
- Dynamic-programming and fast heuristic comparison modes
- Lap-level state of charge, consumption, time, operating mode, and battery temperature
- Ranked lift-and-coast points with energy/time trade-offs
- Braking-zone regeneration targets
- Race-cycle degradation and finish-risk estimates
- Demo access without registration
- Authenticated strategy history with deletion controls
- Historical driver and team visualizations

## Stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS |
| Interaction | Zustand, Axios, Framer Motion |
| Visualization | Recharts |
| Backend | FastAPI, Pydantic, SQLAlchemy |
| Security | JWT, bcrypt |
| Optimization | Python dynamic programming and physics simulation |
| ML | pandas, scikit-learn random forest |
| Persistence | SQLite locally; SQLAlchemy supports PostgreSQL via `DATABASE_URL` |
| Deployment | Multi-stage Docker images and Docker Compose |

## Repository structure

```text
backend/app/
  api/          HTTP route boundaries
  core/         configuration and security
  database/     engine and session lifecycle
  models/       persisted domain entities
  schemas/      validated API contracts
  services/     analytics and strategy domain logic
  ml/           trained model registry and inference
frontend/src/
  components/   feature-oriented UI components
  services/     typed API clients
  store/        focused Zustand state containers
ml/
  preprocessing/
  training/
  reports/
  saved_models/
```

## Milestones

- [x] Historical data preparation and finish classifier
- [x] Physics-based circuit/energy simulation
- [x] Dynamic-programming optimizer
- [x] Battery, regeneration, and lift-and-coast outputs
- [x] Premium responsive dashboard
- [x] Authentication and saved strategy runs
- [x] Docker deployment and automated optimizer tests
- [ ] Telemetry ingestion and calibration pipeline
- [ ] Gymnasium-compatible environment and offline RL policy
- [ ] Monte Carlo safety-car/weather scenarios
- [ ] PostgreSQL, migrations, background workers, and team workspaces

## Local development

Requirements: Python 3.12+, Node.js 22+.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

Copy `.env.example` to `.env`, replace the JWT secret, then start the API:

```powershell
cd backend
uvicorn app.main:app --reload
```

In another terminal:

```powershell
cd frontend
Copy-Item .env.example .env.local
npm ci
npm run dev
```

Open `http://localhost:3000`. Interactive API documentation is at `http://localhost:8000/docs`.

On Windows, both services can also be started together:

```powershell
.\scripts\start-dev.ps1
```

The browser calls same-origin `/api/*` routes. Next.js proxies those requests to
`API_INTERNAL_URL`, which defaults to `http://127.0.0.1:8000`.

## Verification

```powershell
cd backend
python -m unittest discover -s tests -v
python -m compileall app

cd ..\frontend
npm run lint
npm run build
```

## Docker deployment

Set a strong secret and launch both services:

```powershell
$env:JWT_SECRET = "replace-with-a-long-random-secret"
docker compose up --build
```

The API is health-checked before the web container starts. Account and strategy data persist in the `strategy_data` volume.

For a public deployment:

- Deploy the frontend to Vercel or a Node container.
- Deploy the API container to Render, Railway, Fly.io, or AWS.
- Replace SQLite with managed PostgreSQL by setting `DATABASE_URL`.
- Set `CORS_ORIGINS` to the exact frontend origin.
- Store `JWT_SECRET` in the platform's secret manager.
- Set `API_INTERNAL_URL` to the private/internal FastAPI origin. The backend does
  not need to be publicly exposed to the browser.

## Recruiter-facing talking points

- The optimization objective explicitly trades race time against reserve, thermal load, battery stress, and risk tolerance.
- Model boundaries prevent synthetic simulator data from contaminating the empirical classifier.
- The frontend is accessible, responsive, reduced-motion aware, and uses optimistic micro-interactions without hiding errors.
- Anonymous users can evaluate the core product immediately; authenticated users get persistence.
- Domain logic is framework-independent and unit tested, making it suitable for batch experiments or a future RL environment.

## High-impact future enhancements

1. **RL policy comparison:** wrap the simulator in a Gymnasium environment and compare PPO/SAC against the DP oracle using regret, constraint violations, and inference latency.
2. **Telemetry calibration:** ingest 10–100 Hz speed, throttle, brake, GPS, and battery channels; fit drag, efficiency, thermal, and degradation parameters per car.
3. **Uncertainty:** run Monte Carlo simulations across safety cars, temperature, traffic, and efficiency, then display confidence bands and Pareto fronts.
4. **Live race mode:** consume streaming telemetry through Kafka/WebSockets and re-optimize after incidents.
5. **Collaboration:** shared team workspaces, strategy annotations, scenario diffs, audit history, and exportable engineering reports.
