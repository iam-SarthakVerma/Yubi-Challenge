# Yubi Challenge --- VoxGuard AI

**Submission Header:** Problem Statement 4 Ã¢â‚¬â€ AI Voice Agent Safety & Invariant Verification
**Candidate Name:** Sarthak Verma
**Institution & Roll Identifier:** VIT University Bhopal | 23BAI10827
**GitHub Repository Link:** https://github.com/iam-SarthakVerma/Yubi-Challenge
**Target Commit Hash:** `7f6b34e85a282e893e99719b00fb3d67539e8256`

## 1. Problem Definition

AI voice agents may make unsafe financial claims, request sensitive information, or misrepresent risk. VoxGuard AI analyzes transcripts, preserves evidence, assesses severity, and supports audit review.

## 2. Solution Approach with Use Case

1. An operator submits or reviews a voice-agent transcript through the dashboard/API.
2. Speaker-aware processing isolates agent statements where speaker labels are available.
3. A deterministic rule engine identifies candidate policy violations.
4. Context checks consider negation, clause boundaries, and customer attribution.
5. Gemini can provide an additional contextual assessment. Its evidence is checked against the original transcript.
6. The risk engine aggregates violation severity into a bounded score and risk category.
7. The result is stored in SQLite and made available through call history.

The deterministic engine works without Gemini, keeping baseline checks explainable and independent of an external API. Regex and heuristic rules, however, have finite language coverage.

## 3. User Interface Design

The React dashboard presents calls, risk analytics, violations, and history. FastAPI exposes Swagger/OpenAPI at `/docs`.

## 4. System Architecture & Technical Approach

The system uses React/Vite, FastAPI/Pydantic, deterministic rule and context engines, optional Gemini, a risk engine, and SQLite. Regex rules produce evidence spans and policy labels. Context checks use clause context and speaker attribution. LLM evidence is checked against the original transcript before corroboration.

Severity weights are critical 100, high 70, medium 40, and low 15; scores are summed, capped at 100, and mapped to risk levels. SQLite and Docker Compose keep the challenge deployment self-contained.

## 5. Invariants, Concurrency & Edge Conditions

- Risk scores remain within 0Ã¢â‚¬â€œ100.
- Repeated analysis of identical inputs is deterministic for the rule/risk engines.
- LLM evidence must be present in the supplied transcript to be corroborated.
- Customer-only unsafe statements should not be attributed as agent violations when speaker labels are available.
- Context filtering must not let a negation in one clause suppress an unsafe statement in a later contrastive clause.
- Tests cover empty/whitespace input, capitalization, multiple violations, negated statements, OTP requests after a password warning, customer attribution, evidence offsets, and fabricated LLM evidence.

The latest backend Docker run passed **40 tests in 0.55 seconds**. This is regression coverage, not proof of every invariant. Distributed high-concurrency operation has not been validated.

## 6. Empirical Benchmarks & Performance Metrics

**Deterministic engine benchmark:** Python 3.14.5 on Windows 11; three transcript sizes; three runs per category; 5,000 iterations per run; medians reported.

| Metric | Short (53 chars) | Medium (1,152 chars) | Long (9,600 chars) |
|---|---:|---:|---:|
| Average latency | 0.0134 ms | 0.1687 ms | 0.7206 ms |
| P95 latency | 0.0142 ms | 0.2016 ms | 0.7727 ms |
| Throughput | 74,395/sec | 5,927/sec | 1,388/sec |

**API load test:** Local FastAPI server, Gemini disabled, 100 requests per concurrency level.

| Concurrency | Success/failure | Average latency | P95 latency | Throughput |
|---:|---:|---:|---:|---:|
| 1 | 100/0 | 700.45 ms | 1,243.95 ms | 1.43 req/s |
| 5 | 100/0 | 615.56 ms | 1,053.93 ms | 7.98 req/s |
| 10 | 100/0 | 832.14 ms | 954.36 ms | 11.56 req/s |
| 20 | 100/0 | 1,369.60 ms | 1,709.46 ms | 13.51 req/s |

The deterministic benchmark excludes API, database, network, and LLM overhead; these local results do not establish production capacity. Precision/recall/F1 is not claimed because no labeled held-out evaluation has been measured.

## 7. Trade-Off Analysis & Scalability Limits

Regex rules are fast and explainable but less flexible than semantic models. Gemini adds latency, cost, availability dependence, and nondeterminism; evidence validation limits unsupported claims. SQLite may become a write-contention bottleneck. At 10Ãƒâ€” volume, synchronous analysis, LLM calls, and database writes are likely pressure points. Proposed remediation: durable queue, stateless horizontally scaled workers, production relational database with pooling, bounded LLM concurrency/timeouts, and caching/idempotency. This design is not load-tested.

## 8. AI Assistance Audit Log

- **ChatGPT:** Used for implementation guidance, test design, debugging, and documentation.
- **Google Gemini API:** Used by the application for optional contextual conversation assessment.

An initial negation check treated a whole sentence as negated if it contained a negation phrase. It suppressed a later violation in Ã¢â‚¬Å“We do not guarantee a profit, but we guarantee you a profit.Ã¢â‚¬Â Adversarial tests exposed this false negative. The check now scopes negation to the clause before the evidence and treats Ã¢â‚¬Å“butÃ¢â‚¬Â as a clause boundary. The suite passed 40 tests; this does not prove complete language generalization.
