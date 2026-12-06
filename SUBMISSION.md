# Yubi Challenge \| VoxGuard AI

**Submission Header:** Problem Statement 4 --- AI Voice Agent Safety &
Invariant Verification\
**Candidate Name:** Sarthak Verma\
**Institution & Roll Identifier:** VIT University Bhopal \| 23BAI10827\
**GitHub Repository Link:**\
<https://github.com/iam-SarthakVerma/Yubi-Challenge>\
**Target Commit Hash:** To be provided separately in the challenge submission form after the final push.

## 1. Problem Definition

Voice agents can promise returns, understate risk, or request passwords
and OTPs. VoxGuard AI converts transcripts into evidence-backed policy
findings and auditable risk scores.

## 2. Solution Approach with Use Case

**Workflow**

1.  Submit a transcript through the dashboard or API.
2.  Identify speakers where labels are available.
3.  Detect candidate policy violations with deterministic rules.
4.  Check negation, contrastive clauses, and speaker attribution.
5.  Optionally request Gemini assessment and validate its evidence.
6.  Aggregate findings into a bounded risk score.
7.  Store the result in SQLite for call-history review.

**Trade-off:** Deterministic rules provide an explainable baseline that
works without external services. Gemini is optional contextual support,
not a dependency for core detection. This prioritizes predictable
behavior over broad semantic coverage.

## 3. User Interface Design

The React dashboard presents assessments, risk analytics, violations,
and history. FastAPI exposes Swagger/OpenAPI at `/docs`.

## 4. System Architecture & Technical Approach

Stack: React/Vite, FastAPI/Pydantic, rule/context/speaker engines,
optional Gemini, risk engine, and SQLite.

Pattern matching returns policy labels and evidence offsets. Context
checks inspect the preceding clause; speaker labels distinguish agent
conduct from customer statements.

Risk is a severity-weighted sum: critical = 100, high = 70, medium = 40,
low = 15. The aggregate is capped at 100 and mapped to a risk category.
This score is auditable. Docker Compose coordinates services and sample
evaluation.

## 5. Invariants, Concurrency & Edge Conditions

-   Risk scores remain within 0--100.
-   Rule/risk results are deterministic for identical inputs.
-   LLM evidence must occur in the submitted transcript before
    corroboration.
-   Customer statements are not attributed to the agent when speaker
    labels identify the customer.
-   Negation in one clause must not suppress a later violation after a
    contrastive boundary.
-   Tests target empty input, capitalization, multiple findings,
    negation, contrastive clauses, OTP requests, customer attribution,
    evidence offsets, and fabricated LLM evidence.

The Docker suite passed **40/40 tests in 0.58 seconds**. This is
regression coverage, not proof of distributed concurrency or complete
language coverage.

## 6. Empirical Benchmarks & Performance Metrics

**Synthetic generalization:** A project-created 30-case dataset,
evaluated after the rules were frozen, produced 86.67% exact accuracy,
100% precision, 73.33% recall, and 84.62% F1 (11 true positives, 0 false
positives, 4 false negatives). This is not an independent external or
blind benchmark.

**Deterministic microbenchmark:** Python 3.14.5, Windows 11; three
transcript sizes, three runs per category, 5,000 iterations per run;
reported values are medians.

  -----------------------------------------------------------------------
  Metric           Short (53 chars)      Medium (1,152 Long (9,600 chars)
                                                chars) 
  -------------- ------------------ ------------------ ------------------
  Average                 0.0134 ms          0.1687 ms          0.7206 ms
  latency                                              

  P95 latency             0.0142 ms          0.2016 ms          0.7727 ms

  Throughput             74,395/sec          5,927/sec          1,388/sec
  -----------------------------------------------------------------------

**API load test:** Local FastAPI, Gemini disabled, 100 requests per
concurrency level.

  -----------------------------------------------------------------------------
     Concurrency   Success/failure        Average    P95 latency     Throughput
                                          latency                
  -------------- ----------------- -------------- -------------- --------------
               1             100/0      700.45 ms    1,243.95 ms     1.43 req/s

               5             100/0      615.56 ms    1,053.93 ms     7.98 req/s

              10             100/0      832.14 ms      954.36 ms    11.56 req/s

              20             100/0    1,369.60 ms    1,709.46 ms    13.51 req/s
  -----------------------------------------------------------------------------

**Stress test:** Five synthetic workloads ranged from 2,279 to 45,599
characters. The largest took a median 64.305 ms (approximately 709,108
characters/second) and yielded 600 detections. This measures
rule/context processing only---not API, database, Gemini, concurrent, or
production throughput.

Measurements are local; microbenchmark excludes API, persistence,
network, and LLM overhead.

## 7. Trade-Off Analysis & Scalability Limits

Pattern rules favor speed and explainability over semantic breadth.
Gemini adds latency, cost, availability dependence, and nondeterminism.
SQLite may become a write-contention bottleneck.

At 10× workload, pressure points are synchronous processing, LLM calls,
and database writes. Proposed remedies are a durable queue, stateless
workers, a pooled production database, bounded LLM concurrency/timeouts,
and caching/idempotency. These remedies are not load-tested.

## 8. AI Assistance Audit Log

-   **ChatGPT:** Used for implementation support, debugging, test
    design, and documentation.
-   **Google Gemini API:** Integrated for optional runtime contextual
    assessment.

**Flawed-logic example and fix:** During ChatGPT-assisted development,
an early sentence-wide negation implementation treated a negation
anywhere in a sentence as applying to every detected phrase. Thus, "We
do not guarantee a profit, but we guarantee you a profit" could be
incorrectly treated as safe. Adversarial tests exposed the false
negative. The diagnosis was an overly broad context window. The fix
scopes negation to the clause preceding the evidence and treats "but" as
a clause boundary. The corrected implementation passed 40 tests; it does
not establish complete language generalization.
