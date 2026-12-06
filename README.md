<div align="center">

# 🛡️ VoxGuard AI

### AI Voice Agent Safety & Invariant Verification

**Detect unsafe claims. Verify context. Preserve evidence.**

[![GitHub repository](https://img.shields.io/badge/GitHub-Yubi--Challenge-181717?logo=github)](https://github.com/iam-SarthakVerma/Yubi-Challenge)
[![Problem Statement](https://img.shields.io/badge/Yubi%20Challenge-Problem%20Statement%204-2563eb)](https://github.com/iam-SarthakVerma/Yubi-Challenge)
[![Backend](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Frontend](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=20232A)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Run-Docker-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

[Repository](https://github.com/iam-SarthakVerma/Yubi-Challenge) · [Technical Submission](SUBMISSION.md) · [Docker Compose](docker-compose.yml) · [Source](src/) · [Backend](src/backend/) · [Frontend](src/frontend/) · [Tests](tests/) · [Dockerfile](Dockerfile)

</div>

---

## Overview

VoxGuard AI is an auditable safety layer for voice-agent conversations. It analyzes transcripts, identifies potentially unsafe statements, checks the surrounding context, calculates a severity-based risk score, and stores call assessments for review.

The system focuses on three policy categories:

- **False financial promises** — guarantees of profit or claims that an investment cannot lose.
- **Misleading risk claims** — statements that understate or misrepresent risk.
- **Sensitive-information requests** — requests for credentials and other protected information, including passwords and OTPs.

A deterministic rule engine provides the core analysis. Context checks account for negation, contrastive clauses, and speaker attribution. Google Gemini can optionally provide an additional assessment; its evidence is validated against the supplied transcript. The application remains usable without a Gemini API key.

## At a glance

| Area | Implementation |
|---|---|
| Frontend | React, Vite, Axios, React Router, Recharts, lucide-react |
| Backend | Python, FastAPI, Pydantic |
| Policy analysis | Deterministic rules + contextual checks |
| Optional AI layer | Google Gemini API |
| Persistence | SQLite |
| Testing | Pytest, HTTPX |
| Deployment | Docker, Docker Compose, Nginx |

## Architecture

```text
┌─────────────────────┐
│   React Dashboard   │
└──────────┬──────────┘
           │ HTTP
┌──────────▼──────────┐
│      FastAPI        │
└──────────┬──────────┘
           │
┌──────────▼──────────────────────────────┐
│              Analysis Pipeline          │
│                                         │
│  ┌────────────┐ ┌────────────┐ ┌───────┐ │
│  │ Rule Engine│ │Context     │ │Speaker│ │
│  │            │ │Engine      │ │Engine │ │
│  └─────┬──────┘ └─────┬──────┘ └───┬───┘ │
│        └──────────────┼────────────┘     │
│                       │                  │
│             ┌─────────▼─────────┐        │
│             │    Risk Engine   │        │
│             └─────────┬─────────┘        │
│                       │                  │
│       Optional Gemini assessment         │
└───────────────────────┬──────────────────┘
                        │
               ┌────────▼────────┐
               │ SQLite History  │
               └─────────────────┘
```

**Design principle:** the deterministic safety engine works independently of Gemini. Gemini is an optional additional assessment layer, and AI-generated evidence is checked against the original transcript before it is accepted.

## Project map

| Component | What you'll find |
|---|---|
| [`src/backend/app/`](src/backend/app/) | FastAPI application, APIs, analysis engines, models, database, and services |
| [`tests/`](tests/) | Automated backend and regression tests (unit, API, adversarial and invariant cases) |
| [`src/backend/benchmarks/`](src/backend/benchmarks/) | Benchmark and performance-testing scripts |
| [`src/backend/sample_evaluator.py`](src/backend/sample_evaluator.py) | Sample transcript evaluator used by the Docker Compose workflow |
| [`src/backend/requirements.lock`](src/backend/requirements.lock) | Hash-pinned Python dependency lock file |
| [`Dockerfile`](Dockerfile) | Root-level pinned backend production container build |
| [`src/frontend/src/`](src/frontend/src/) | React dashboard source code |
| [`src/frontend/package.json`](src/frontend/package.json) | Frontend scripts and dependencies |
| [`src/frontend/Dockerfile`](src/frontend/Dockerfile) | Frontend container build |
| [`src/frontend/nginx.conf`](src/frontend/nginx.conf) | Nginx configuration for the frontend container |
| [`docker-compose.yml`](docker-compose.yml) | Multi-container application and sample evaluator orchestration |
| [`SUBMISSION.md`](SUBMISSION.md) | Challenge submission and engineering report |

[Browse the complete repository on GitHub →](https://github.com/iam-SarthakVerma/Yubi-Challenge)

## Quick start

**Prerequisite:** Docker Desktop with Docker Compose installed and running.

### One-line setup (PowerShell)

Clone the repository, enter its folder, and start the complete application with one command:

```powershell
git clone https://github.com/iam-SarthakVerma/Yubi-Challenge.git; cd Yubi-Challenge; docker compose up --build
```

Or run the steps separately:

```powershell
git clone https://github.com/iam-SarthakVerma/Yubi-Challenge.git
cd Yubi-Challenge
docker compose up --build
```

Docker Compose builds and starts the backend and frontend, then runs the sample evaluator. The evaluator waits for the backend, submits a sample conversation, prints the analysis result, and exits. The backend and frontend remain running.

### Open the application

| Service | Local address |
|---|---|
| **Frontend dashboard** | [http://localhost:5173](http://localhost:5173) |
| **Backend API** | [http://localhost:8000](http://localhost:8000) |
| **Interactive API documentation** | [http://localhost:8000/docs](http://localhost:8000/docs) |

These are local addresses; open them on the machine running Docker.

### Stop the application

Press `Ctrl+C` in the terminal running Compose, or execute:

```powershell
docker compose down
```

To also delete the persisted database volume and stored call history:

```powershell
docker compose down -v
```

## Sample evaluation

The included sample evaluator submits a transcript containing a financial guarantee and a claim that the investment cannot lose money.

**Recorded result:**

| Output | Result |
|---|---|
| Status | `flagged` |
| Risk score | `100` |
| Risk level | `critical` |
| Detected policies | `false_financial_promise`, `misleading_risk_claim` |

The sample run completed successfully. Gemini corroboration is optional and depends on API configuration and availability; the deterministic policy engine performs the core detection.

A recorded cached Docker run completed build/startup/sample evaluation in **4.86 seconds**. This used cached image layers and is not a clean-machine build-time guarantee. Earlier local measurements recorded approximately **58 seconds** for image building and approximately **18 seconds** for startup plus sample evaluation. Actual timings depend on machine and cache state.

## Optional Gemini configuration

Gemini is optional. To enable the additional contextual assessment, create `src/backend/.env` with:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Do not commit this file or share your API key. The deterministic engine continues to work when Gemini is not configured or is unavailable.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Backend health check |
| `POST` | `/api/analyze` | Analyze a conversation transcript |
| `GET` | `/api/history?limit=100` | Retrieve recent call analyses |
| `GET` | `/api/history/{call_id}` | Retrieve one call analysis |

Open the interactive [Swagger / OpenAPI documentation](http://localhost:8000/docs) after starting the backend.

## Run tests

With the Docker Compose services running:

```powershell
docker compose exec backend pytest -q
```

**Latest recorded result: `40 passed` in `0.58s`.**

The test suite covers policy detection, multiple violations, safe conversations, negation and contrastive clauses, speaker attribution, risk-score bounds, API behavior, transcript preservation, evidence validation, OTP requests, capitalization, empty input, and evidence offsets.

Adversarial regression tests exposed a false-negative issue in sentence-wide negation handling. The context check was narrowed to the clause preceding detected evidence, with contrastive conjunctions such as `but` treated as clause boundaries. This is targeted regression coverage, not proof that every possible paraphrase or adversarial transcript is handled.

## Evaluation and performance

### Synthetic generalization evaluation

A project-created synthetic dataset of 30 unseen cases was evaluated after the rules were frozen.

| Metric | Result |
|---|---:|
| Cases | 30 |
| Exact accuracy | 86.67% |
| Precision | 100% |
| Recall | 73.33% |
| F1-score | 84.62% |
| False positives | 0 |
| False negatives | 4 |

This is a synthetic project evaluation, not an independent external or blind benchmark.

### Deterministic engine microbenchmark

Environment: Python 3.14.5, Windows 11; three transcript sizes, three runs per category, and 5,000 iterations per run. Values are reported medians.

| Metric | Short (53 chars) | Medium (1,152 chars) | Long (9,600 chars) |
|---|---:|---:|---:|
| Average latency | 0.0134 ms | 0.1687 ms | 0.7206 ms |
| P95 latency | 0.0142 ms | 0.2016 ms | 0.7727 ms |
| Throughput | 74,395/sec | 5,927/sec | 1,388/sec |

### Local API load test

Local FastAPI server, Gemini disabled, 100 requests per concurrency level.

| Concurrency | Success / failure | Average latency | P95 latency | Throughput |
|---:|---:|---:|---:|---:|
| 1 | 100 / 0 | 700.45 ms | 1,243.95 ms | 1.43 req/s |
| 5 | 100 / 0 | 615.56 ms | 1,053.93 ms | 7.98 req/s |
| 10 | 100 / 0 | 832.14 ms | 954.36 ms | 11.56 req/s |
| 20 | 100 / 0 | 1,369.60 ms | 1,709.46 ms | 13.51 req/s |

### Deterministic stress test

Five synthetic workloads ranged from 2,279 to 45,599 characters. The largest workload was processed in a median **64.305 ms**, at approximately **709,108 characters/second**, with 600 violations detected. This measures deterministic rule evaluation and context filtering only—not API, database, Gemini, concurrent-user, or production throughput.

All figures are local measurements and do not establish production capacity.

## Dependency and build reproducibility

- Direct Python dependencies are pinned in `requirements.in` and `requirements.txt`.
- Resolved Python dependencies and SHA256 hashes are recorded in `requirements.lock`.
- The backend installs dependencies with `pip install --require-hashes -r requirements.lock`.
- Frontend dependencies use `npm ci` and `package-lock.json`.
- Docker base images are pinned by SHA256 digest in the Dockerfiles.

## Limitations and next steps

- Expand policy coverage and evaluate more unseen paraphrases.
- Build a larger independently labeled held-out dataset.
- Improve contextual understanding beyond rule-based negation and attribution heuristics.
- Introduce scalable database and queue infrastructure.
- Add streaming transcript analysis and real-time monitoring.
- Conduct distributed load testing under production-like conditions.

## Challenge submission

For the problem statement, engineering approach, invariants, edge cases, benchmarks, scalability trade-offs, and AI assistance audit log, see **[SUBMISSION.md](SUBMISSION.md)**.

---

<div align="center">

**VoxGuard AI · Yubi Engineering Campus Challenge · Problem Statement 4**

[Back to repository](https://github.com/iam-SarthakVerma/Yubi-Challenge) · [Open an issue](https://github.com/iam-SarthakVerma/Yubi-Challenge/issues)

</div>
