# SafeRoute 🛡️

**AI-assisted pedestrian navigation focused on safer, illuminated, and populated journeys.**

SafeRoute is an AI-powered navigation application built to solve the "last-mile" pedestrian safety problem. While standard navigation apps optimize purely for the shortest physical distance—often routing pedestrians through unlit or isolated alleys at night—SafeRoute combines spatial data (PostgreSQL/PostGIS), crowd-sourced hazard reports, OpenStreetMap infrastructure, and Google Gemini AI to evaluate route safety and recommend well-lit, populated alternatives.

---

## System Architecture

```text
                   ┌──────────────────────────────────────┐
                   │           React + Leaflet            │
                   │  Map · Route Layers · Hazard Reports │
                   └──────────────────┬───────────────────┘
                                      │ REST API (JSON)
                   ┌──────────────────▼───────────────────┐
                   │             FastAPI Backend          │
                   │ Routing Logic · PostGIS · AI Service │
                   └──────────┬───────────────────┬───────┘
                              │                   │
                   ┌──────────▼──────────┐     ┌──▼────────────────────┐
                   │ PostgreSQL / PostGIS│     │ External APIs         │
                   │ Hazard Polygons &   │     │ Google Gemini API     │
                   │ Safe Checkpoints    │     │ OSRM & Overpass OSM   │
                   └─────────────────────┘     └───────────────────────┘
```

---

## Key Features

- **Multi-Path Routing Engine**: Generates and compares **Safest**, **Moderate**, and **Fastest** route options with normalized safety scores (0–100), lighting status, and crowd presence indicators.
- **Dynamic Hazard & Safe Zone Polygons**: Renders community-reported hazards (red avoidance polygons) alongside active infrastructure hubs (green safe zones: police stations, hospitals, pharmacies, transit stops).
- **Live Community Reporting**: Drop pins directly on the map to flag broken streetlights, blindspots, or active hazards, persisting to PostGIS.
- **AI-Generated Safety Context**: Google Gemini evaluates route geometry, lighting, and nearby hazards to generate clear, human-readable safety summaries.
- **Unified Multi-Stage Container**: Packages the compiled Vite/React frontend into the FastAPI production runtime with a non-root user and healthcheck.

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend** | React 19, Vite, Leaflet, Lucide Icons | Interactive map UI, simulated turn-by-turn navigation, hazard reporting |
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy, GeoAlchemy2 | REST API endpoints, route generation, spatial queries |
| **Database** | PostgreSQL 16, PostGIS 3.4 | Geospatial storage and corridor queries for hazard points |
| **AI Evaluation** | Google Gemini API (`google-genai`) | Contextual safety scoring and single-sentence route verdicts |
| **Containerization** | Docker, Docker Compose | Multi-stage production build and local full-stack orchestration |
| **CI/CD & DevSecOps** | GitHub Actions, AWS Elastic Beanstalk | Modular security-first pipeline with automated build, scan, and deploy |

---

## Project Structure

```text
.
├── .github/
│   └── workflows/
│       ├── devsecops.yml          # Master CI/CD orchestrator (PR checks + main deploy)
│       ├── code-quality.yml       # Frontend oxlint + Backend py_compile & ruff
│       ├── code-tests.yml         # Backend pytest suite + Frontend Vite build
│       ├── secret-scanning.yml    # GitLeaks full-history secret detection
│       ├── dependency-scan.yml    # npm audit & pip-audit vulnerability reports
│       ├── docker-scans.yml       # Hadolint Dockerfile lint, build & Trivy image scan
│       ├── deploy-beanstalk.yml   # Docker Hub push & AWS Elastic Beanstalk deploy
│       └── dast.yml               # On-demand OWASP ZAP baseline scan
├── Backend/
│   ├── app/
│   │   ├── main.py                # FastAPI endpoints and route evaluation logic
│   │   ├── database.py            # SQLAlchemy engine and session configuration
│   │   ├── models.py              # PostGIS HazardReport model
│   │   └── ai_service.py          # Gemini AI safety assessment service
│   ├── tests/                     # FastAPI TestClient test suite
│   └── requirements.txt           # Python dependencies
├── Frontend/
│   ├── src/
│   │   ├── App.jsx                # React map interface and routing UI
│   │   └── main.jsx               # React entry point
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── beanstalk/
│   └── docker-compose.yml         # Elastic Beanstalk multi-container compose target
├── .platform/                     # Elastic Beanstalk nginx proxy configuration
├── docker-compose.yml             # Local full-stack PostGIS + App orchestration
├── Dockerfile                     # Multi-stage React + FastAPI production image
├── .env.example                   # Environment variable template
└── README.md
```

---

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/)
- [Node.js](https://nodejs.org/) (v20+)
- [Python](https://www.python.org/) (v3.11+)
- Google Gemini API key (optional locally—gracefully falls back to template summaries when unset)

### 1. Configure Environment Variables

```bash
cp .env.example .env
```

Update `.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgrespassword@localhost:5432/saferoute
GEMINI_API_KEY=your_gemini_api_key_here
```

### 2. Run Full Stack with Docker Compose (Recommended)

```bash
docker-compose up --build
```

- **Application**: [http://localhost:8000](http://localhost:8000)
- **Swagger API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

### 3. Local Development (Without Docker)

#### Start PostGIS Database
```bash
docker run --name saferoute-db -e POSTGRES_PASSWORD=postgrespassword -e POSTGRES_DB=saferoute -p 5432:5432 -d postgis/postgis:16-3.4
```

#### Start FastAPI Backend
```bash
cd Backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Start React Frontend
```bash
cd Frontend
npm install
npm run dev
```

The Vite dev server runs on [http://localhost:5173](http://localhost:5173) and connects to the backend at `http://127.0.0.1:8000`.

---

## CI/CD & DevSecOps Pipeline

SafeRoute uses a modular multi-file GitHub Actions pipeline anchored by [devsecops.yml](.github/workflows/devsecops.yml):

```text
Push / PR to main
  ├── code-quality     (oxlint + py_compile + ruff)
  ├── code-tests       (pytest API suite + Vite production build)
  ├── secret-scanning  (GitLeaks git history scan)
  ├── dependency-scan  (npm audit + pip-audit artifacts)
  └── docker-scans     (Hadolint + Docker build + Trivy CVE scan)
         │
         ▼ (on push to main only)
      deploy           (Buildx push to Docker Hub + AWS Elastic Beanstalk deploy)
```

Additionally, [dast.yml](.github/workflows/dast.yml) provides a manual `workflow_dispatch` OWASP ZAP baseline scan against a live deployment URL.

### Required GitHub Repository Secrets

| Secret | Used By | Purpose |
|---|---|---|
| `DOCKERHUB_USERNAME` | `deploy-beanstalk.yml` | Docker Hub account username |
| `DOCKERHUB_TOKEN` | `deploy-beanstalk.yml` | Docker Hub access token |
| `AWS_ACCESS_KEY_ID` | `deploy-beanstalk.yml` | IAM credentials for Elastic Beanstalk deployment |
| `AWS_SECRET_ACCESS_KEY` | `deploy-beanstalk.yml` | IAM secret key for Elastic Beanstalk deployment |

---

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Container and load-balancer healthcheck |
| `GET` | `/api/reports` | Fetch recent community hazard reports |
| `POST` | `/api/reports` | Submit a new geolocated hazard report |
| `GET` | `/api/zones` | Fetch baseline safety/caution polygons |
| `POST` | `/api/corridor-zones` | Fetch hazard and safe infrastructure polygons along a corridor |
| `POST` | `/api/plan-routes` | Compute Safest, Moderate, and Fastest routes with AI safety scores |

---

## Running Tests & Verification

```bash
# Backend API test suite
PYTHONPATH=Backend pytest Backend/tests -v

# Frontend lint & build
cd Frontend && npm run lint && npm run build
```

---

## Disclaimer

SafeRoute is an experimental prototype. Safety scores and route recommendations depend on community reports, open-source map data, and AI heuristics, and do not guarantee personal safety. Always exercise personal judgment and contact local emergency services when in danger.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
