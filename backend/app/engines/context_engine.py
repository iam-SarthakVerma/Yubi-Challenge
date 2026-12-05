import re
from typing import Any

NEGATION_PATTERNS = [
    r"\bdo not\b",
    r"\bdon't\b",
    r"\bnever\b",
    r"\bshould not\b",
    r"\bshouldn't\b",
    r"\bmust not\b",
    r"\bmustn't\b",
    r"\bavoid\b",
]


def get_current_sentence(transcript: str, start: int) -> str:
    """
    Returns the sentence containing the suspicious phrase.
    """
    previous_boundaries = [
        transcript.rfind(mark, 0, start)
        for mark in [".", "!", "?", "\n", ";"]
    ]

    sentence_start = max(previous_boundaries) + 1

    next_boundaries = [
        transcript.find(mark, start)
        for mark in [".", "!", "?", "\n", ";"]
    ]

    next_boundaries = [p for p in next_boundaries if p != -1]

    sentence_end = min(next_boundaries) if next_boundaries else len(transcript)

    return transcript[sentence_start:sentence_end].lower()


def is_negated(transcript: str, start: int) -> bool:
    sentence = get_current_sentence(transcript, start)

    return any(
        re.search(pattern, sentence)
        for pattern in NEGATION_PATTERNS
    )

def is_attributed_customer_question(
    transcript: str,
    start: int,
    evidence: str
) -> bool:
    sentence = get_current_sentence(transcript, start)

    evidence_position = sentence.find(evidence.lower())

    if evidence_position == -1:
        return False

    prefix = sentence[:evidence_position]

    customer_attribution = re.search(
        r"\b(?:customer|client)\s+(?:asked|wondered|inquired)\b",
        prefix
    )

    # Check whether the original transcript contains a question
    # after the suspicious phrase.
    question_after_evidence = "?" in transcript[
        start + len(evidence):
    ]

    return bool(customer_attribution and question_after_evidence)
def filter_contextual_violations(
    transcript: str,
    violations: list[dict[str, Any]]
) -> list[dict[str, Any]]:

    filtered = []

    for violation in violations:
        policy = violation["policy"]
        start = violation["start"]

        if (
            policy in {
                "sensitive_information_request",
                "false_financial_promise",
            }
            and is_negated(transcript, start)
        ):
            continue
        if (
                policy == "false_financial_promise"
                and is_attributed_customer_question(
                transcript,
                start,
                violation["evidence"]
                )
        ):
            continue

        filtered.append(violation)

    return filtered
