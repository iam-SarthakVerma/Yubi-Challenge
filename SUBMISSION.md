
# VoxGuard AI — Engineering Submission

## 1. Problem Statement

Problem Statement 4: AI Voice Agent Safety & Invariant Verification.

VoxGuard AI is a safety and compliance monitoring platform designed to identify potentially unsafe statements made by AI voice agents. It combines deterministic policy checks with contextual AI evaluation to support reliable auditing of agent conversations.

## 2. Solution Overview

The platform analyzes voice-agent conversation transcripts and identifies potential policy violations.

Core capabilities:
- Detects false financial promises.
- Identifies sensitive information requests, including passwords and OTPs.
- Detects misleading risk claims.
- Applies contextual checks to reduce false positives.
- Uses Gemini for additional contextual evaluation.
- Validates AI-generated evidence against the original transcript.
- Calculates risk scores and classifies calls by severity.
- Stores analysis results for historical auditing.

## 3. Architecture

The system consists of:

- Frontend: React dashboard for call monitoring and risk visualization.
- Backend: FastAPI for analysis and history APIs.
- Rule Engine: Regex-based deterministic policy detection.
- Context Engine: Negation and attribution checks.
- LLM Engine: Gemini-based contextual evaluation.
- Risk Engine: Severity-based risk scoring.
- Database: SQLite for storing call analysis and audit history.

The deterministic safety engine operates independently of Gemini.

## 4. Safety and Invariant Verification

The implementation includes:
- Detection of prohibited financial promises.
- Detection of requests for sensitive information.
- Contextual handling of negated statements.
- Clause-level handling of semicolon-separated statements.
- Basic handling of customer-attributed quoted questions.
- Validation of LLM evidence against the original transcript.

The system distinguishes confirmed deterministic violations from potential or disputed LLM assessments.

## 5. Testing

The backend currently has 21 automated tests covering:
- Confirmed and potential violations.
- Safe conversations.
- Multiple policy violations.
- Customer and agent speaker handling.
- Transcript preservation.
- Fabricated LLM evidence rejection.
- Risk scoring.
- Negation handling.
- Quoted customer questions.
- Genuine agent violations following customer questions.

Latest recorded result: 21 tests passed.


## 6. Performance Benchmark

The deterministic analysis engine was benchmarked using three transcript sizes. Each category was tested across three runs, with 5,000 iterations per run. Median results are reported.

| Metric | Short | Medium | Long |
|---|---:|---:|---:|
| Transcript size | 53 chars | 1,152 chars | 9,600 chars |
| Average latency | 0.0134 ms | 0.1687 ms | 0.7206 ms |
| P95 latency | 0.0142 ms | 0.2016 ms | 0.7727 ms |
| Throughput | 74,395/sec | 5,927/sec | 1,388/sec |

Environment:
- Python 3.14.5
- Windows 11
- Three benchmark runs per category

These measurements represent sequential local execution of the deterministic analysis engine. They exclude API, database, network, and LLM overhead and do not establish concurrent production capacity.


## 7. API Load Testing

The FastAPI application was tested with 100 requests at each concurrency level.

| Concurrency | Successful | Failed | Average Latency | P95 Latency | Throughput |
|---:|---:|---:|---:|---:|---:|
| 1 | 100 | 0 | 700.45 ms | 1243.95 ms | 1.43 req/s |
| 5 | 100 | 0 | 615.56 ms | 1053.93 ms | 7.98 req/s |
| 10 | 100 | 0 | 832.14 ms | 954.36 ms | 11.56 req/s |
| 20 | 100 | 0 | 1369.60 ms | 1709.46 ms | 13.51 req/s |

Testing used the local FastAPI server with Gemini disabled. Results represent a local development environment and are not production capacity guarantees.

## 8. Conclusion

VoxGuard AI demonstrates a hybrid approach to voice-agent safety monitoring by combining deterministic policy enforcement, contextual evaluation, evidence validation, risk scoring, and audit history.

The architecture prioritizes explainable detections and verifiable evidence while allowing further extension toward enterprise-scale monitoring.
