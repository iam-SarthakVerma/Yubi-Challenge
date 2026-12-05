# VoxGuard AI

**AI Voice Agent Safety & Invariant Verification**

VoxGuard AI is an AI-powered safety and compliance monitoring platform that analyzes voice-agent conversation transcripts, detects potentially unsafe statements, evaluates contextual risks, and maintains an auditable history of call assessments.

Developed for **Problem Statement 4: AI Voice Agent Safety & Invariant Verification**.

## Key Features

- **Policy Violation Detection:** Identifies false financial promises, sensitive information requests, and misleading risk claims.
- **Contextual Analysis:** Uses negation and speaker-attribution checks to reduce false positives.
- **LLM-Assisted Evaluation:** Integrates Google Gemini for additional contextual assessments.
- **Evidence Validation:** Checks AI-generated evidence against the original transcript.
- **Risk Scoring:** Assigns severity levels and risk scores to analyzed calls.
- **Call History:** Stores analysis results for historical auditing.
- **Monitoring Dashboard:** Provides an interface for reviewing calls, violations, and risk analytics.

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
      +---- Rule Engine
      |
      +---- Context Engine
      |
      +---- Speaker Engine
      |
      +---- Gemini LLM Engine
      |
      +---- Risk Engine
      |
      v
 SQLite Database
```
## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, Axios, Recharts |
| Backend | Python, FastAPI, Pydantic |
| AI Evaluation | Google Gemini API |
| Database | SQLite |
| Testing | Pytest |
| API Documentation | Swagger UI |

## Project Structure

`	ext
voxguard-ai/
|
+-- backend/
|   +-- app/
|   |   +-- api/
|   |   +-- database/
|   |   +-- engines/
|   |   +-- models/
|   |   +-- services/
|   |   +-- main.py
|   +-- benchmarks/
|   +-- tests/
|   +-- requirements.txt
|
+-- frontend/
|   +-- src/
|   |   +-- pages/
|   |   +-- services/
|   |   +-- App.jsx
|   |   +-- main.jsx
|   +-- package.json
|   +-- package-lock.json
|
+-- .gitignore
+-- README.md
+-- SUBMISSION.md
`

## Getting Started

### Prerequisites

- Python 3.14 or a compatible Python version
- Node.js and npm
- Git

### 1. Clone the Repository

`ash
git clone <repository-url>
cd voxguard-ai
`

### 2. Start the Backend

Open a terminal:

`powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt

python -m uvicorn app.main:app --reload
`

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 3. Start the Frontend

Open another terminal:

`powershell
cd frontend

npm ci

npm run dev
`

Frontend URL: http://localhost:5173

### 4. Configure Gemini (Optional)

Add your Gemini API credentials to the backend environment configuration to enable LLM-assisted evaluation.

The deterministic policy engine can operate without Gemini credentials.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Backend health check |
| POST | /api/analyze | Analyze a conversation transcript |
| GET | /api/history | Retrieve previous call analyses |
| GET | /api/history/{call_id} | Retrieve a specific call analysis |

Interactive API documentation is available at /docs.

## Testing

Run the backend test suite:

`powershell
cd backend

.\venv\Scripts\Activate.ps1

python -m pytest -v
`

The current automated test suite contains 21 tests covering policy detection, contextual handling, risk scoring, API behavior, and evidence validation.

## Performance Evaluation

VoxGuard AI includes deterministic engine benchmarks and API load-testing scripts.

The deterministic engine was evaluated using short, medium, and long transcripts. Separate API tests measured request latency and throughput at different concurrency levels.

See [SUBMISSION.md](SUBMISSION.md) for benchmark methodology, measurements, testing results, and implementation limitations.

**Note:** Local benchmark results are not production-capacity guarantees.

## Limitations and Future Improvements

- Expand policy coverage across additional industries and compliance frameworks.
- Improve contextual understanding beyond rule-based negation and attribution heuristics.
- Introduce scalable database and queue infrastructure for higher-volume workloads.
- Add streaming transcript analysis and real-time monitoring.
- Conduct distributed load testing under production-like conditions.

## Submission

See [SUBMISSION.md](SUBMISSION.md) for the engineering submission, safety invariants, test coverage, and performance evaluation.
