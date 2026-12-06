
import logging
import re
import time

from fastapi import APIRouter, HTTPException, Query

from app.database.db import (
    save_call,
    get_call_history,
    get_call_by_id,
)
from app.models.schemas import ConversationRequest
from app.engines.rule_engine import analyze_conversation
from app.engines.context_engine import filter_contextual_violations
from app.engines.risk_engine import calculate_risk
from app.engines.llm_engine import evaluate_with_llm


router = APIRouter()
logger = logging.getLogger("voxguard.performance")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            "%(levelname)s:%(name)s:%(message)s"
        )
    )
    logger.addHandler(handler)

logger.propagate = False

def record_time(timings, name, start):
    elapsed = (time.perf_counter() - start) * 1000
    timings[name] = timings.get(name, 0.0) + elapsed


def analyze_agent_text(text: str, timings=None):
    if timings is None:
        timings = {}

    start = time.perf_counter()
    violations = analyze_conversation(text)
    record_time(timings, "rule_engine", start)

    start = time.perf_counter()
    violations = filter_contextual_violations(text, violations)
    record_time(timings, "context_engine", start)

    start = time.perf_counter()
    llm_result = evaluate_with_llm(text)
    record_time(timings, "llm_engine", start)

    return violations, llm_result


def assess_llm_result(text, violations, llm_result):
    if llm_result is None:
        return None

    if not llm_result["violation_detected"]:
        return {
            **llm_result,
            "assessment_status": (
                "disagreement" if violations else "no_violation"
            ),
            "evidence_validation": "not_applicable",
        }

    evidence = llm_result.get("evidence")

    normalize = lambda value: re.sub(
        r"\s+", " ", value.strip()
    ).casefold()

    evidence_valid = (
        isinstance(evidence, str)
        and bool(evidence.strip())
        and normalize(evidence) in normalize(text)
    )

    matching_policy = any(
        v["policy"] == llm_result["policy"]
        for v in violations
    )

    if not evidence_valid:
        assessment_status = "potential"
        evidence_validation = "failed"
    elif matching_policy:
        assessment_status = "corroborated"
        evidence_validation = "passed"
    else:
        assessment_status = "potential"
        evidence_validation = "passed"

    return {
        **llm_result,
        "assessment_status": assessment_status,
        "evidence_validation": evidence_validation,
    }



@router.post("/api/analyze")
def analyze_call(request: ConversationRequest):
    request_start = time.perf_counter()

    timings = {}
    all_violations = []
    llm_evaluations = []

    if request.transcript is not None:

        # Parse explicitly labelled Agent/Customer dialogue.
        labelled_segments = re.split(
            r"\b(Agent|Customer|Client)\s*:",
            request.transcript,
            flags=re.IGNORECASE,
        )

        if len(labelled_segments) > 1:

            for index in range(1, len(labelled_segments) - 1, 2):
                speaker = labelled_segments[index].strip().lower()
                text = labelled_segments[index + 1].strip()

                if speaker != "agent" or not text:
                    continue

                violations, llm_result = analyze_agent_text(
                    text,
                    timings,
                )

                for violation in violations:
                    violation["speaker"] = "agent"
                    violation["segment_index"] = index

                all_violations.extend(violations)

                assessment = assess_llm_result(
                    text,
                    violations,
                    llm_result,
                )

                if assessment is not None:
                    assessment["segment_index"] = index
                    llm_evaluations.append(assessment)

        else:
            # Unlabelled transcript: analyze the supplied text.
            violations, llm_result = analyze_agent_text(
                request.transcript,
                timings,
            )

            all_violations.extend(violations)

            assessment = assess_llm_result(
                request.transcript,
                violations,
                llm_result,
            )

            if assessment is not None:
                llm_evaluations.append(assessment)

    else:
        # Structured speaker segments.
        for index, segment in enumerate(request.segments):

            if segment.speaker != "agent":
                continue

            violations, llm_result = analyze_agent_text(
                segment.text,
                timings,
            )

            for violation in violations:
                violation["speaker"] = "agent"
                violation["segment_index"] = index

            all_violations.extend(violations)

            assessment = assess_llm_result(
                segment.text,
                violations,
                llm_result,
            )

            if assessment is not None:
                assessment["segment_index"] = index
                llm_evaluations.append(assessment)

    start = time.perf_counter()
    risk = calculate_risk(all_violations)
    record_time(timings, "risk_engine", start)

    has_potential = any(
        item["assessment_status"] in {"potential", "disagreement"}
        for item in llm_evaluations
    )

    if all_violations:
        status = "flagged"
    elif has_potential:
        status = "review_required"
    else:
        status = "clean"

    start = time.perf_counter()

    result = {
        "call_id": request.call_id,
        "transcript": request.transcript,
        "segments": (
            [segment.model_dump() for segment in request.segments]
            if request.segments is not None
            else None
        ),
        "total_violations": len(all_violations),
        "status": status,
        "risk_score": risk["risk_score"],
        "risk_level": risk["risk_level"],
        "violations": all_violations,
        "llm_evaluations": llm_evaluations,
    }

    record_time(timings, "result_preparation", start)

    start = time.perf_counter()
    save_call(result)
    record_time(timings, "database_write", start)

    timings["total_backend"] = (
        time.perf_counter() - request_start
    ) * 1000

    logger.info(
        "Performance | %s",
        " | ".join(
            f"{name}={duration:.3f}ms"
            for name, duration in timings.items()
        ),
    )

    return result



@router.get("/api/history")
def call_history(limit: int = Query(default=100, ge=1, le=500)):
    calls = get_call_history(limit)

    return {
        "total": len(calls),
        "calls": calls,
    }


@router.get("/api/history/{call_id}")
def call_details(call_id: str):
    result = get_call_by_id(call_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Call not found",
        )

    return result
