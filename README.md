# Yubi Challenge --- VoxGuard AI

**Problem Statement 4: AI Voice Agent Safety & Invariant Verification**

VoxGuard AI is a safety and compliance monitoring platform that analyzes voice-agent conversations, detects potentially unsafe statements, evaluates contextual risks, and maintains an auditable history of call assessments.

## Key Features

- **Policy violation detection:** Identifies false financial promises, sensitive-information requests (including passwords and OTPs), and misleading risk claims.
- **Contextual analysis:** Applies negation handling, clause boundaries, and speaker attribution to reduce false positives.
- **LLM-assisted evaluation:** Integrates Google Gemini for additional contextual assessment.
- **Evidence validation:** Checks AI-generated evidence against the original transcript before accepting an assessment.
- **Risk scoring:** Calculates severity-based risk scores and classifies interactions.
- **Call history:** Stores analysis results for historical auditing.
- **Monitoring dashboard:** Provides an interface for reviewing calls, violations, and risk analytics.
- **Automated sample evaluation:** Docker Compose starts a sample evaluator that submits a sample conversation to the backend.
- **Automated testing:** Includes API, rule-engine, risk-engine, contextual, and adversarial tests.

## Architecture

```text
                         React Dashboard
                                |
                                v
                              FastAPI
                                |
                                v
                        Analysis Pipeline
                                |
                 +--------------+--------------+
                 |              |              |
                 v              v              v
             Rule Engine   Context Engine  Speaker Engine
                 |              |              |
                 +--------------+--------------+
                                |
                      +---------+---------+
                      |                   |
                      v                   v
                Gemini LLM Engine     Risk Engine
                      |                   |
                      +---------+---------+
                                |
                                v
                         SQLite Database
```

The deterministic safety engine operates independently of Gemini. Gemini is an additional assessment layer; its evidence is checked against the supplied transcript.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, Axios, React Router, Recharts, lucide-react |
| Backend | Python, FastAPI, Pydantic |
| AI evaluation | Google Gemini API |
| Database | SQLite |
| Testing | Pytest, HTTPX |
| API documentation | Swagger UI / OpenAPI |
| Containerization | Docker, Docker Compose |

## Project Structure

```text
voxguard-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── database/
│   │   ├── engines/
│   │   ├── models/
│   │   ├── services/
│   │   └── main.py
│   ├── benchmarks/
│   ├── tests/
│   ├── sample_evaluator.py
│   ├── requirements.in
│   ├── requirements.txt
│   ├── requirements.lock
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── README.md
└── SUBMISSION.md
```

## Getting Started

### Prerequisites

**Recommended:** Docker Desktop with Docker Compose.

**Manual development:** Python 3.12, Node.js, npm, and Git.

### Clone the repository

```bash
git clone https://github.com/iam-SarthakVerma/Yubi-Challenge.git
cd Yubi-Challenge
```

### Run the complete application

```bash
docker compose up --build
```

Docker Compose builds and starts the backend and frontend, then runs the sample evaluator. The evaluator waits for the backend, submits a sample conversation, and prints the result. It exits after the evaluation; the backend and frontend remain running.

| Service | URL |
|---|---|
| Frontend dashboard | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger API documentation | http://localhost:8000/docs |

Stop the application with `Ctrl+C` or:

```bash
docker compose down
```

To also delete the persisted database volume and call history:

```bash
docker compose down -v
```

### Manual development setup

**Backend** (from the project root):

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install --require-hashes -r requirements.lock
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Frontend** (in a second terminal):

```powershell
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173`. These are local development URLs and are available on the machine running the application.

## Gemini Configuration (Optional)

Create `backend/.env`:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Docker Compose loads this file. Keep `.env` out of source control. The deterministic policy engine continues to work when Gemini is not configured or is unavailable.

## Dependency Pinning and Reproducible Builds

- Direct Python dependencies are pinned in `requirements.in` and `requirements.txt`.
- Resolved Python dependencies and SHA256 hashes are recorded in `requirements.lock`.
- The Docker backend installs packages using `pip install --require-hashes -r requirements.lock`.
- Frontend dependencies are installed with `npm ci` using `package-lock.json`.
- Docker base images are pinned by SHA256 digest in the Dockerfiles.

These controls reduce unexpected dependency changes and improve build consistency.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend health check |
| POST | `/api/analyze` | Analyze a conversation transcript |
| GET | `/api/history` | Retrieve previous call analyses |
| GET | `/api/history/{call_id}` | Retrieve a specific call analysis |

Interactive documentation: http://localhost:8000/docs

## Testing

Run the backend suite in Docker:

```powershell
docker compose exec backend pytest -q
```

Run locally:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m pytest -v
```

**Latest recorded Docker test result: 40 passed in 0.55 seconds.**

Coverage includes:

- Policy violation detection and multiple independent violations.
- Safe conversations, negation, and contrastive clauses.
- Agent/customer speaker attribution and customer-attributed questions.
- Risk scoring, deterministic behavior, and score bounds.
- API behavior, transcript preservation, and evidence validation.
- Adversarial cases involving negation scope, OTP requests, capitalization, and empty input.
- Evidence presence and valid transcript offsets.

The adversarial tests caught a false-negative issue in sentence-wide negation handling. The context check was narrowed to the clause preceding the detected evidence, with contrastive conjunctions such as “but” treated as clause boundaries. The tests are a targeted regression suite; they do not prove coverage of every possible paraphrase or adversarial transcript.

## Performance Evaluation

A local deterministic-engine benchmark used three transcript sizes, with three runs per category and 5,000 iterations per run. The reported values are medians.

| Metric | Short | Medium | Long |
|---|---:|---:|---:|
| Transcript size | 53 chars | 1,152 chars | 9,600 chars |
| Average latency | 0.0134 ms | 0.1687 ms | 0.7206 ms |
| P95 latency | 0.0142 ms | 0.2016 ms | 0.7727 ms |
| Throughput | 74,395/sec | 5,927/sec | 1,388/sec |

**Environment:** Python 3.14.5, Windows 11. Sequential local execution of the deterministic analysis engine; excludes API, database, network, and LLM overhead.

A separate local FastAPI load test used 100 requests at each concurrency level with Gemini disabled:

| Concurrency | Successful | Failed | Average latency | P95 latency | Throughput |
|---:|---:|---:|---:|---:|---:|
| 1 | 100 | 0 | 700.45 ms | 1,243.95 ms | 1.43 req/s |
| 5 | 100 | 0 | 615.56 ms | 1,053.93 ms | 7.98 req/s |
| 10 | 100 | 0 | 832.14 ms | 954.36 ms | 11.56 req/s |
| 20 | 100 | 0 | 1,369.60 ms | 1,709.46 ms | 13.51 req/s |

A previously measured Docker run recorded a 58.4-second fresh image build and 17.66-second startup plus sample evaluation (76.06 seconds combined). A later no-cache build after base-image pinning took 57.8 seconds; that result is reported separately. The sample evaluator returned HTTP 200 and detected two violations.

These are local development measurements, not production capacity guarantees. The deterministic microbenchmark excludes API and persistence overhead. The API load test is a small local test, not distributed or production-scale testing. Docker base images were already available locally during the recorded build measurements; clean-machine timings may differ.

## Limitations and Future Improvements

- Expand policy coverage and evaluate more unseen paraphrases.
- Build a labeled held-out dataset and report precision, recall, and F1-score.
- Improve contextual understanding beyond rule-based negation and attribution heuristics.
- Introduce a scalable database and queue infrastructure for higher-volume workloads.
- Add streaming transcript analysis and real-time monitoring.
- Conduct distributed load testing under production-like conditions.

## Submission

See [SUBMISSION.md](SUBMISSION.md) for the concise engineering report, including invariants, edge cases, benchmarks, scalability trade-offs, and the AI assistance audit log.
